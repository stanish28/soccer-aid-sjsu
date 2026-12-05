#!/usr/bin/env bash
# Update the submission agents on the machine that hosts them (the lead's MacBook).
#
# It pulls main, checks the keys, and only then swaps the running agents for the new code, so a
# failed pull or a bad key leaves the old agents running. The new agents run in the background,
# keep the Mac awake, and log to ~/launchkit-agents.log. Last, it opens each agent's Inspector
# page, where a person clicks Connect to publish the updated agent pages.
#
#   bash scripts/update_agents.sh               the whole thing
#   bash scripts/update_agents.sh --status      only say what is running
#   bash scripts/update_agents.sh --stop        stop the agents
#   bash scripts/update_agents.sh --no-open     don't open the Inspector pages
#   bash scripts/update_agents.sh --skip-check  don't test the keys first (only if the check itself is broken)
set -uo pipefail
cd "$(dirname "$0")/.."

LOG="${LAUNCHKIT_LOG:-$HOME/launchkit-agents.log}"
EXPECTED=8
PY=python3
[ -x venv/bin/python ] && PY=venv/bin/python
[ -x .venv/bin/python ] && PY=.venv/bin/python

OPEN=1 CHECK=1 MODE=update
for arg in "$@"; do
  case "$arg" in
    --status) MODE=status ;;
    --stop) MODE=stop ;;
    --no-open) OPEN=0 ;;
    --skip-check) CHECK=0 ;;
    *) echo "Unknown option: $arg"; sed -n '2,15p' "$0"; exit 2 ;;
  esac
done

say() { printf '\n== %s\n' "$*"; }
running() { pgrep -f 'launchkit\.agents\.' 2>/dev/null | wc -l | tr -d ' '; }

status() {
  local n; n=$(running)
  echo "$n of $EXPECTED agents running."
  ps ax -o command= | grep -o 'launchkit\.agents\.[a-z_]*' | sed 's/launchkit\.agents\./  /' | sort -u
  echo "Code: $(git log -1 --format='%h, %ar: %s')"
  [ "$n" -eq "$EXPECTED" ]
}

stop_agents() {
  # The launcher first, or it would restart the agents as they stop.
  pkill -f 'launchkit\.run_all' 2>/dev/null
  pkill -f 'launchkit\.agents\.' 2>/dev/null
  for _ in 1 2 3 4 5 6 7 8 9 10; do
    [ "$(running)" -eq 0 ] && return 0
    sleep 1
  done
  pkill -9 -f 'launchkit\.agents\.' 2>/dev/null
  sleep 1
  [ "$(running)" -eq 0 ]
}

if [ "$MODE" = status ]; then status; exit $?; fi
if [ "$MODE" = stop ]; then stop_agents && echo "Agents stopped." || { echo "Some agents would not stop."; exit 1; }; exit 0; fi

say "1 of 5: getting the latest code"
before=$(git rev-parse HEAD)
if ! git pull --ff-only origin main; then
  echo "The pull failed, so nothing was changed and the agents were left alone."
  echo "Usual cause: an edited file on this machine. See it with: git status"
  exit 1
fi
after=$(git rev-parse HEAD)
if [ "$before" = "$after" ]; then
  echo "Already up to date ($(git log -1 --format='%h')). Restarting anyway."
else
  echo "$(git rev-list --count "$before..$after") new commits, now at $(git log -1 --format='%h: %s')."
  if ! git diff --quiet "$before" "$after" -- requirements.txt; then
    say "requirements.txt changed: installing"
    "$PY" -m pip install -q -r requirements.txt || { echo "Install failed. The agents were left alone."; exit 1; }
  fi
fi

if [ "$CHECK" -eq 1 ]; then
  say "2 of 5: checking .env and testing each key"
  if ! "$PY" -m launchkit.run_all --check; then
    echo
    echo "The check failed, so the agents were left running on the old code."
    echo "Fix the FIX lines above, then run this script again."
    exit 1
  fi
else
  say "2 of 5: key check skipped"
fi

say "3 of 5: stopping the agents"
stop_agents || { echo "Some agents would not stop. See them with: pgrep -fl launchkit"; exit 1; }
echo "Stopped."

say "4 of 5: starting the agents"
touch "$LOG"
from_line=$(( $(wc -l < "$LOG" | tr -d ' ') + 1 ))
keep_awake=""
command -v caffeinate >/dev/null 2>&1 && keep_awake="caffeinate -is"   # macOS: no sleep while the agents run
# shellcheck disable=SC2086
PYTHONUNBUFFERED=1 nohup $keep_awake "$PY" -m launchkit.run_all >> "$LOG" 2>&1 &
for _ in $(seq 1 60); do
  [ "$(running)" -ge "$EXPECTED" ] && break
  sleep 2
done
sleep 5   # an agent that dies on startup does it in its first seconds
if ! status; then
  echo
  echo "Not all agents are up. Last lines of $LOG:"
  tail -n 25 "$LOG"
  exit 1
fi
[ -n "$keep_awake" ] && echo "The Mac will stay awake while they run. Keep it plugged in, lid open."
echo "Log: $LOG"

say "5 of 5: Inspector pages"
links=$(tail -n +"$from_line" "$LOG" | grep -o 'https\{0,1\}://[^[:space:]]*/inspect/[^[:space:]]*' | sort -u)
if [ -z "$links" ]; then
  echo "No Inspector links in the log yet. Find them later with: grep 'inspector available' $LOG | tail -n 8"
elif [ "$OPEN" -eq 1 ] && command -v open >/dev/null 2>&1; then
  for link in $links; do open "$link"; sleep 1; done
  echo "Opened $(echo "$links" | wc -l | tr -d ' ') Inspector pages in your browser."
else
  echo "$links"
fi

cat <<'EOF'

Done. What is left for a person:
  1. In each Inspector page: Connect, then Mailbox. That publishes the updated agent pages.
     The agents already answer without it; this only refreshes their Agentverse profiles.
  2. In ASI:One: send "@launchkit restart", then the demo line, as far as the "Unlock for $49" card.
  3. Tell the team: "agents updated".
EOF
