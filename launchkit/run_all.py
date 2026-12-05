"""Start every agent, one process each, and restart any that crash. Ctrl+C stops them all.

    python -m launchkit.run_all                 all agents
    python -m launchkit.run_all orchestrator    just the ones you name
    python -m launchkit.run_all --addresses     print each agent's address and exit
    python -m launchkit.run_all --setup         create or complete .env: asks for each key, typing stays hidden
    python -m launchkit.run_all --new-seeds     print eight fresh seed lines to paste into .env
    python -m launchkit.run_all --check         say what's set in .env and what's missing (never prints values)
"""

import getpass
import os
import secrets
import subprocess
import sys
import time

from pathlib import Path

from launchkit import config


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


def setup(folder: Path, ask=getpass.getpass) -> Path:
    """Create or complete .env. Keeps every value already there, makes missing seeds, asks for missing keys."""
    env_path, example = folder / ".env", folder / ".env.example"
    values = _read_env(env_path)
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


def main() -> None:
    args = sys.argv[1:]
    if args == ["--setup"]:
        setup(Path(__file__).resolve().parent.parent)
        raise SystemExit(subprocess.call([sys.executable, "-m", "launchkit.run_all", "--check"]))
    if args == ["--new-seeds"]:
        for name in config.PORTS:
            print(f"{name.upper()}_SEED={secrets.token_urlsafe(32)}")
        return
    if args == ["--check"]:
        raise SystemExit(check())
    if args == ["--addresses"]:
        for name in config.PORTS:
            print(f"{name:14} {config.address(name)}")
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
