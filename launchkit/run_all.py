"""Start every agent, one process each. Ctrl+C stops them all.

    python -m launchkit.run_all                 all agents
    python -m launchkit.run_all orchestrator    just the ones you name
    python -m launchkit.run_all --addresses     print each agent's address and exit
"""

import subprocess
import sys

from launchkit import config


def main() -> None:
    args = sys.argv[1:]
    if args == ["--addresses"]:
        for name in config.PORTS:
            print(f"{name:14} {config.address(name)}")
        return
    names = args or list(config.PORTS)
    unknown = [name for name in names if name not in config.PORTS]
    if unknown:
        raise SystemExit(f"Unknown agent: {', '.join(unknown)}. Choose from: {', '.join(config.PORTS)}")
    procs = [subprocess.Popen([sys.executable, "-m", f"launchkit.agents.{name}"]) for name in names]
    try:
        for proc in procs:
            proc.wait()
    except KeyboardInterrupt:
        pass
    finally:
        for proc in procs:
            proc.terminate()


if __name__ == "__main__":
    main()
