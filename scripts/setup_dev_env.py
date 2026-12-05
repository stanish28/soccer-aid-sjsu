"""Create a .env for a DEVELOPMENT copy of LaunchKit, with eight fresh seeds, then check it.

    python scripts/setup_dev_env.py            (Windows: .\\.venv\\Scripts\\python scripts\\setup_dev_env.py)
    python scripts/setup_dev_env.py --force    replace an existing .env (it is kept as .env.bak first)

What it does:
1. Copies .env.example to .env, keeping its comments and order.
2. Makes eight new random seeds, one per agent. They are written to .env and never printed.
3. Asks for ASI1_API_KEY, the Stripe TEST keys, VERCEL_TOKEN and APIFY_TOKEN. Typing stays hidden, Enter skips
   one, and a Stripe key that isn't a test key (sk_test_, rk_test_, pk_test_) is refused. No value is ever printed.
4. Sets LIVE_MODE=false.
5. Safety check: works out the eight agent addresses from the new seeds (the same code as
   `python -m launchkit.run_all --addresses`) and compares them with every agent1... address in README.md, which
   lists the submitted agents. On any match it deletes the .env it just wrote and stops: those are the submission
   seeds, and two machines running them break the live agents.
6. Runs `python -m launchkit.run_all --check` and shows what it says.

Standard library plus python-dotenv (through launchkit.config) only. Works on Windows and macOS.
"""

from __future__ import annotations

import argparse
import getpass
import os
import re
import secrets
import shutil
import subprocess
import sys
from contextlib import contextmanager
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

SEED_NAMES = ["ORCHESTRATOR_SEED", "MARKET_SEED", "SUPPLIER_SEED", "FINANCE_SEED", "BRAND_SEED", "WEBSITE_SEED",
              "SOCIAL_SEED", "DEMO_SUPPLIER_SEED"]

# (variable, what to paste, accepted prefixes or None)
KEYS = [
    ("ASI1_API_KEY", "ASI:One API key (asi1.ai/developer)", None),
    ("STRIPE_SECRET_KEY", "Stripe TEST secret key (sk_test_... or restricted rk_test_...)", ("sk_test_", "rk_test_")),
    ("STRIPE_PUBLISHABLE_KEY", "Stripe TEST publishable key (pk_test_...)", ("pk_test_",)),
    ("VERCEL_TOKEN", "Vercel token", None),
    ("APIFY_TOKEN", "Apify token", None),
]

ADDRESS = re.compile(r"\bagent1[0-9a-z]{20,}\b")
REFUSAL = "these are the submission seeds; never run them on this laptop"


class SetupError(SystemExit):
    """Stops setup with a message and a non-zero exit code."""

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


def new_seeds(make=lambda: secrets.token_hex(32)) -> dict[str, str]:
    return {name: make() for name in SEED_NAMES}


def submission_addresses(readme_text: str) -> set[str]:
    """Every agent1... address in README.md: the submitted agents' table (and its links) list them."""
    return set(ADDRESS.findall(readme_text))


@contextmanager
def _seeds_in_env(seeds: dict[str, str]):
    saved = {name: os.environ.get(name) for name in seeds}
    os.environ.update(seeds)
    try:
        yield
    finally:
        for name, value in saved.items():
            if value is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = value


def addresses_for(seeds: dict[str, str]) -> dict[str, str]:
    """The agents' addresses for these seeds, via the code behind `run_all --addresses`."""
    from launchkit import run_all

    with _seeds_in_env(seeds):
        return run_all.addresses()


def matches(addresses: dict[str, str], readme_text: str) -> list[tuple[str, str]]:
    """(agent, address) for every address that is also a submitted agent's address."""
    taken = submission_addresses(readme_text)
    return [(name, address) for name, address in addresses.items() if address in taken]


def ask_keys(ask=getpass.getpass, say=print) -> dict[str, str]:
    values = {}
    say("Paste each key and press Enter. What you paste stays hidden. Press Enter alone to skip one.")
    for name, label, prefixes in KEYS:
        while True:
            value = ask(f"  {label}: ").strip()
            if value and prefixes and not value.startswith(prefixes):
                say(f"    Not saved: {name} must start with {' or '.join(prefixes)}. Only Stripe TEST keys are "
                    "allowed here. Paste a test key, or press Enter to skip.")
                continue
            if value and (not value.isascii() or not value.isprintable() or any(c.isspace() for c in value)):
                say(f"    Not saved: that {name} has characters a key can't contain. Copy the full key again.")
                continue
            break
        values[name] = value
        say(f"    {name}: {'saved' if value else 'skipped'}")
    return values


def render_env(example: str, values: dict[str, str]) -> str:
    """The .env.example text with values filled in; comments, blank lines and order kept."""
    lines, written = [], set()
    for line in example.splitlines():
        name = line.partition("=")[0].strip()
        if "=" in line and not line.lstrip().startswith("#") and name in values:
            line = f"{name}={values[name]}"
            written.add(name)
        lines.append(line)
    lines += [f"{name}={value}" for name, value in values.items() if name not in written]
    return "\n".join(lines) + "\n"


def setup(folder: Path = REPO, force: bool = False, ask=getpass.getpass, say=print,
          make_seed=lambda: secrets.token_hex(32)) -> Path:
    env, example, readme = folder / ".env", folder / ".env.example", folder / "README.md"
    if env.exists():
        if not force:
            raise SetupError(f"{env} already exists, so I haven't changed it. Run again with --force to replace it "
                             "(the old one is kept as .env.bak).")
        backup = folder / ".env.bak"
        shutil.copy2(env, backup)
        say(f"Kept the old .env as {backup.name}.")
    if not example.is_file():
        raise SetupError(f"{example} not found. Run this from a clone of the repo.")
    if not readme.is_file():
        raise SetupError(f"{readme} not found, so I can't check the seeds against the submitted agents.")

    seeds = new_seeds(make_seed)
    say("Made 8 new seeds for this laptop (written to .env, not shown).")
    values = {**seeds, **ask_keys(ask, say), "LIVE_MODE": "false"}
    env.write_text(render_env(example.read_text(encoding="utf-8"), values), encoding="utf-8")
    try:
        env.chmod(0o600)
    except OSError:
        pass  # Windows keeps its own file permissions

    clash = matches(addresses_for(seeds), readme.read_text(encoding="utf-8"))
    if clash:
        env.unlink()
        names = ", ".join(f"{name} ({address})" for name, address in clash)
        raise SetupError(f"Deleted the new .env. Agent address matches a submitted agent: {names}. {REFUSAL}.")
    say(f"Saved {env}. Safety check passed: none of the 8 addresses is a submitted agent's. LIVE_MODE=false.")
    return env


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Create a .env with fresh dev seeds for a development copy of LaunchKit.")
    ap.add_argument("--force", action="store_true", help="replace an existing .env (kept as .env.bak first)")
    ap.add_argument("--no-check", action="store_true", help="skip `python -m launchkit.run_all --check` at the end")
    args = ap.parse_args(argv)
    try:
        setup(force=args.force)
    except SetupError as exc:
        print(exc.message, file=sys.stderr)
        return 1
    if args.no_check:
        return 0
    print("\nRunning python -m launchkit.run_all --check ...\n", flush=True)
    return subprocess.call([sys.executable, "-m", "launchkit.run_all", "--check"], cwd=REPO)


if __name__ == "__main__":
    sys.exit(main())
