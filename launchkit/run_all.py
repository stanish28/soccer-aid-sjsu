"""Start every agent, one process each, and restart any that crash. Ctrl+C stops them all.

    python -m launchkit.run_all                 all agents
    python -m launchkit.run_all orchestrator    just the ones you name
    python -m launchkit.run_all --addresses     print each agent's address and exit
    python -m launchkit.run_all --setup         create or complete .env: asks for each key, typing stays hidden
    python -m launchkit.run_all --setup ASI1_API_KEY    ask again for the keys you name, keep the rest
    python -m launchkit.run_all --new-seeds     print eight fresh seed lines to paste into .env
    python -m launchkit.run_all --check         say what's set in .env, then test each key against its service
                                                (never prints values)
"""

import asyncio
import getpass
import os
import secrets
import subprocess
import sys
import time

from pathlib import Path

from launchkit import config


def _key_problem(value: str) -> str | None:
    """Why this can't be a real key, judged only by its shape. None when it looks fine."""
    if not value.isascii() or not value.isprintable():
        return "has characters a key can't contain. Was a masked key (with dots or bullets) copied?"
    if any(ch.isspace() for ch in value):
        return "has a space in it"
    if len(value) < 16:
        return f"is only {len(value)} characters long"
    return None


async def _http_ok(url: str, token: str) -> str | None:
    """None when the service accepts the token, else what it said."""
    import aiohttp

    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=20), trust_env=True) as session:
            async with session.get(url, headers={"Authorization": f"Bearer {token}"}) as response:
                return None if response.status < 300 else f"the service answered {response.status}"
    except Exception as exc:
        return f"couldn't reach it ({type(exc).__name__})"


_ASI_PROBE = {"model": config.ASI1_MODEL, "messages": [{"role": "user", "content": "Reply with the word ok."}],
              "max_tokens": 2600}


def _asi_second_opinion() -> str:
    """The same request through Python's own HTTP client, to tell a bad key from a bad client library."""
    import json
    import urllib.error
    import urllib.request

    request = urllib.request.Request(
        config.ASI1_BASE_URL.rstrip("/") + "/chat/completions", data=json.dumps(_ASI_PROBE).encode(),
        headers={"Authorization": f"Bearer {config.ASI1_API_KEY}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            return f"answered {response.status}, so the key is fine and the openai library is the problem"
    except urllib.error.HTTPError as exc:
        body = " ".join(exc.read(300).decode("utf-8", "replace").split())[:200]
        return f"answered {exc.code} (server: {exc.headers.get('server', 'not named')}) {body}"
    except Exception as exc:
        return f"failed too ({type(exc).__name__}: {exc})"


def _asi_details(exc: Exception) -> str:
    """Facts for debugging a refused call. Describes the key's shape, never its value."""
    import re
    from importlib.metadata import version

    key = config.ASI1_API_KEY
    odd = len(re.findall(r"[^A-Za-z0-9_\-.]", key))
    response = getattr(exc, "response", None)
    proxies = [name for name in os.environ if name.lower() in {"http_proxy", "https_proxy", "all_proxy"}]
    lines = [
        f"key: {len(key)} characters, {'starts with sk_' if key.startswith('sk_') else 'does NOT start with sk_'}, "
        f"{odd} that aren't letters, digits, _ . or -",
        f"answered by: {response.headers.get('server', 'not named')} over {response.http_version}" if response is not None else "",
        f"second try with Python's own HTTP client: {_asi_second_opinion()}",
        f"libraries: openai {version('openai')}, python {sys.version.split()[0]}"
        + (f", proxy settings in the environment: {', '.join(proxies)}" if proxies else ""),
    ]
    return "".join(f"\n      {line}" for line in lines if line)


def _live_asi() -> str | None:
    from openai import OpenAI

    from launchkit import llm

    try:
        OpenAI(base_url=config.ASI1_BASE_URL, api_key=config.ASI1_API_KEY, timeout=45).chat.completions.create(**_ASI_PROBE)
        return None
    except Exception as exc:
        return llm.describe_error(exc) + _asi_details(exc)


def _live_stripe() -> str | None:
    import stripe

    try:
        balance = stripe.Balance.retrieve(api_key=config.STRIPE_SECRET_KEY)
        return "that is a LIVE key. Use a test key" if balance.livemode else None
    except Exception as exc:
        return f"Stripe refused the secret key ({type(exc).__name__})"


def live_checks() -> list[tuple[str, str | None]]:
    """Test each key that is set against its service. (name, problem or None)."""
    results = []
    tests = [
        ("ASI1_API_KEY", config.ASI1_API_KEY, _live_asi),
        ("STRIPE_SECRET_KEY", config.STRIPE_SECRET_KEY if config.STRIPE_SECRET_KEY.startswith("sk_test_") else "", _live_stripe),
        ("VERCEL_TOKEN", config.VERCEL_TOKEN,
         lambda: asyncio.run(_http_ok("https://api.vercel.com/v2/user", config.VERCEL_TOKEN))),
        ("APIFY_TOKEN", config.APIFY_TOKEN,
         lambda: asyncio.run(_http_ok("https://api.apify.com/v2/users/me", config.APIFY_TOKEN))),
    ]
    for name, value, test in tests:
        if value:
            results.append((name, _key_problem(value) or test()))
    return results


def check() -> int:
    """What a .env needs before the agents can go on ASI:One. Shows names only, never values."""
    missing_seeds = [name for name in config.PORTS if not os.getenv(f"{name.upper()}_SEED")]
    secret, publishable = config.STRIPE_SECRET_KEY, config.STRIPE_PUBLISHABLE_KEY
    stripe_ok = secret.startswith("sk_test_") and publishable.startswith("pk_test_")
    stripe_note = ("test keys set" if stripe_ok else "not set, the $49 step is skipped" if not (secret or publishable)
                   else "WRONG: need both sk_test_... and pk_test_... (test keys only)")
    rows = [
        ("Agent seeds", not missing_seeds, "all eight set" if not missing_seeds
         else "missing: " + ", ".join(f"{n.upper()}_SEED" for n in missing_seeds), True),
        ("LIVE_MODE", not config.LIVE_MODE, "false" if not config.LIVE_MODE else "must be false", True),
        ("ASI1_API_KEY", bool(config.ASI1_API_KEY), "set" if config.ASI1_API_KEY
         else "not set: brand and website fail, intake falls back to simple parsing", True),
        ("Stripe", stripe_ok, stripe_note, bool(secret or publishable)),
        ("VERCEL_TOKEN", bool(config.VERCEL_TOKEN), "set" if config.VERCEL_TOKEN
         else "not set: the site is written but not put online", False),
        ("APIFY_TOKEN", bool(config.APIFY_TOKEN), "set" if config.APIFY_TOKEN
         else "not set: market and supplier research can't run", False),
    ]
    blocking = False
    for label, ok, note, required in rows:
        blocking |= required and not ok
        print(f"{'ok  ' if ok else 'FIX ' if required else 'warn'}  {label:13} {note}")
    print("\nTesting each key against its service...")
    for name, problem in live_checks():
        blocking |= bool(problem) and name in {"ASI1_API_KEY", "STRIPE_SECRET_KEY"}
        print(f"{'ok  ' if not problem else 'FIX '}  {name:18} {'works' if not problem else problem}")
        if problem:
            print(f"      To enter it again: python -m launchkit.run_all --setup {name}")
    print("\nNot ready: fix the FIX lines." if blocking else "\nReady to run: python -m launchkit.run_all")
    return 1 if blocking else 0


# What --setup asks for: (variable, what to paste, required prefix or None)
_KEYS = [
    ("ASI1_API_KEY", "ASI:One API key (asi1.ai/developer)", None),
    ("STRIPE_SECRET_KEY", "Stripe TEST secret key (starts with sk_test_)", "sk_test_"),
    ("STRIPE_PUBLISHABLE_KEY", "Stripe TEST publishable key (starts with pk_test_)", "pk_test_"),
    ("VERCEL_TOKEN", "Vercel token", None),
    ("VERCEL_TEAM_ID", "Vercel team ID (only if the token belongs to a team; usually empty)", None),
    ("APIFY_TOKEN", "Apify token", None),
]


def _read_env(path: Path) -> dict[str, str]:
    values = {}
    for line in path.read_text().splitlines() if path.is_file() else []:
        if "=" in line and not line.lstrip().startswith("#"):
            name, _, value = line.partition("=")
            values[name.strip()] = value.strip().strip("'\"")
    return values


def setup(folder: Path, ask=getpass.getpass, redo: tuple[str, ...] = ()) -> Path:
    """Create or complete .env. Keeps every value already there, makes missing seeds, asks for missing keys.

    Names in `redo` are asked for again even if they are set.
    """
    env_path, example = folder / ".env", folder / ".env.example"
    values = _read_env(env_path)
    for name in redo:
        values[name] = ""
    made = 0
    for name in config.PORTS:
        if not values.get(f"{name.upper()}_SEED"):
            values[f"{name.upper()}_SEED"] = secrets.token_urlsafe(32)
            made += 1
    print(f"Seeds: made {made} new, kept {len(config.PORTS) - made}." if made else "Seeds: all eight already set, kept.")
    values["LIVE_MODE"] = "false"
    print("Paste each key and press Enter. What you paste stays hidden. Press Enter alone to skip one.\n")
    for name, label, prefix in _KEYS:
        if values.get(name):
            print(f"  {name}: already set, kept.")
            continue
        while True:
            value = ask(f"  {label}: ").strip()
            if value and prefix and not value.startswith(prefix):
                print(f"    That doesn't start with {prefix}, so I haven't saved it. This build only takes test keys.")
                continue
            if value and _key_problem(value):
                print(f"    That {_key_problem(value)}, so I haven't saved it. Copy the full key and try again.")
                continue
            break
        values[name] = value
    # Keep .env.example's layout and comments, fill in the values, then add anything else that was in .env.
    lines, written = [], set()
    for line in example.read_text().splitlines():
        name = line.partition("=")[0].strip()
        if "=" in line and not line.lstrip().startswith("#") and name in values:
            line = f"{name}={values[name]}"
            written.add(name)
        lines.append(line)
    lines += [f"{name}={value}" for name, value in values.items() if name not in written]
    env_path.write_text("\n".join(lines) + "\n")
    env_path.chmod(0o600)
    print(f"\nSaved {env_path}. It is in .gitignore and readable only by you.")
    return env_path


def addresses() -> dict[str, str]:
    """Each agent's address, from the seeds currently in the environment (what --addresses prints)."""
    return {name: config.address(name) for name in config.PORTS}


def main() -> None:
    args = sys.argv[1:]
    if args[:1] == ["--setup"]:
        names = {name for name, _, _ in _KEYS}
        unknown = [name for name in args[1:] if name not in names]
        if unknown:
            raise SystemExit(f"Unknown key: {', '.join(unknown)}. Choose from: {', '.join(sorted(names))}")
        setup(Path(__file__).resolve().parent.parent, redo=tuple(args[1:]))
        raise SystemExit(subprocess.call([sys.executable, "-m", "launchkit.run_all", "--check"]))
    if args == ["--new-seeds"]:
        for name in config.PORTS:
            print(f"{name.upper()}_SEED={secrets.token_urlsafe(32)}")
        return
    if args == ["--check"]:
        raise SystemExit(check())
    if args == ["--addresses"]:
        for name, address in addresses().items():
            print(f"{name:14} {address}")
        return
    names = args or list(config.PORTS)
    unknown = [name for name in names if name not in config.PORTS]
    if unknown:
        raise SystemExit(f"Unknown agent: {', '.join(unknown)}. Choose from: {', '.join(config.PORTS)}")
    def start(name: str) -> subprocess.Popen:
        return subprocess.Popen([sys.executable, "-m", f"launchkit.agents.{name}"])

    procs = {name: start(name) for name in names}
    started = {name: time.monotonic() for name in names}
    quick_exits = dict.fromkeys(names, 0)
    try:
        while procs:
            time.sleep(2)
            for name, proc in list(procs.items()):
                if proc.poll() is None:
                    continue
                # An agent that dies within 20 seconds of starting has a setup problem, not a hiccup.
                quick_exits[name] = quick_exits[name] + 1 if time.monotonic() - started[name] < 20 else 0
                if quick_exits[name] >= 3:
                    print(f"[run_all] {name} keeps stopping right after it starts. Giving up on it. "
                          "Run: python -m launchkit.run_all --check", flush=True)
                    del procs[name]
                    continue
                print(f"[run_all] {name} stopped (exit code {proc.returncode}). Restarting it.", flush=True)
                time.sleep(3)
                procs[name], started[name] = start(name), time.monotonic()
    except KeyboardInterrupt:
        pass
    finally:
        for proc in procs.values():
            proc.terminate()

if __name__ == "__main__":
    main()
