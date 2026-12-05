"""Run one specialist by hand. No other agents, no mailbox, no ASI:One needed.

    python -m launchkit.try_agent market "custom printed tote bags" "San Jose, CA" 2000
    python -m launchkit.try_agent finance "tote bags" "San Jose, CA" 2000 \
        --inputs '{"supplier": {"unit_cost_usd": 6.2, "moq": 100}}'

It uses the keys in your .env, prints the summary the founder would see and the data
other agents would get, and checks that data against the contract in models.py.
Exits 1 if the specialist fails or breaks the contract.
"""

import argparse
import asyncio
import importlib
import json
import logging
import os
import sys
import tempfile
import time

os.environ.setdefault("LAUNCHKIT_LOCAL", "1")  # default seeds, nothing registered anywhere

from launchkit import config  # noqa: E402
from launchkit.models import CONTRACT, Brief, contract_problems  # noqa: E402


class _Ctx:
    """The little bit of a uagents Context a specialist is allowed to use."""

    logger = logging.getLogger("try_agent")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("agent", choices=sorted(CONTRACT))
    parser.add_argument("product")
    parser.add_argument("location")
    parser.add_argument("budget", type=float)
    parser.add_argument("--inputs", default="{}", help="JSON: results of the agents this one waits for")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

    here = os.getcwd()
    os.chdir(tempfile.mkdtemp(prefix="launchkit-try-"))  # the Agent object's storage file lands here
    module = importlib.import_module(f"launchkit.agents.{args.agent}")
    os.chdir(here)

    brief = Brief(idea=f"I want to sell {args.product} in {args.location}", product=args.product,
                  location=args.location, budget_usd=args.budget)
    started = time.monotonic()
    try:
        summary, data = asyncio.run(asyncio.wait_for(module.run(_Ctx(), brief, json.loads(args.inputs)),
                                                     config.TASK_TIMEOUT - 5))
    except Exception as exc:
        print(f"FAILED after {time.monotonic() - started:.1f}s: {type(exc).__name__}: {exc}")
        print("The founder would see this part as not finished, and the rest of the kit carries on.")
        return 1
    print(f"SUMMARY ({time.monotonic() - started:.1f}s)\n{summary}\n\nDATA")
    print(json.dumps({k: (v[:200] + "..." if isinstance(v, str) and len(v) > 200 else v) for k, v in data.items()},
                     indent=2, default=str))
    problems = contract_problems(args.agent, data)
    if problems:
        print("\nCONTRACT BROKEN: " + "; ".join(problems))
        return 1
    print("\nContract OK.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
