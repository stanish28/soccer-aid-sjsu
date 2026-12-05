#!/usr/bin/env bash
# One-command setup for the whole project: the agent (Python) and the media tools (Node).
#
#   ./setup.sh            agent + media tools + browser for rendering
#   ./setup.sh --extras   also faster-whisper (captions) and earshot (audio checks, ~1.1 GB of models on first use)
#
# Safe to run again; it only installs what's missing or out of date.
# Set SKIP_BROWSER=1 to skip the Chromium download (for example when Chrome is installed and CHROME_PATH points at it).
set -euo pipefail
cd "$(dirname "$0")"

EXTRAS=0
for arg in "$@"; do
  case "$arg" in
    --extras) EXTRAS=1 ;;
    -h|--help) sed -n '2,8p' "$0"; exit 0 ;;
    *) echo "unknown option: $arg (try --help)"; exit 1 ;;
  esac
done

say()  { printf '\n==> %s\n' "$*"; }
warn() { printf '  ! %s\n' "$*"; }
need() { command -v "$1" >/dev/null 2>&1; }

say "Checking system tools"
need python3 || { echo "Python 3.10+ is required: https://python.org"; exit 1; }
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' \
  || { echo "Python 3.10+ is required (found $(python3 --version))"; exit 1; }
need node || { echo "Node.js 22+ is required: https://nodejs.org"; exit 1; }
node -e 'process.exit(+process.versions.node.split(".")[0] >= 18 ? 0 : 1)' \
  || { echo "Node.js 18+ is required, 22+ recommended (found $(node --version))"; exit 1; }
need ffmpeg || warn "System FFmpeg not found. The media scripts bring their own copy; install FFmpeg 6.1+ (brew install ffmpeg / sudo apt install ffmpeg) for the plain ffmpeg commands and the video check."
echo "  python $(python3 --version | cut -d' ' -f2), node $(node --version)"

say "Agent: Python environment (.venv)"
[ -d .venv ] || python3 -m venv .venv
.venv/bin/python -m pip install -q --upgrade pip
.venv/bin/python -m pip install -q -r requirements.txt
if [ "$EXTRAS" = 1 ]; then .venv/bin/python -m pip install -q -r requirements-media.txt; fi
if [ ! -f .env ]; then
  cp .env.example .env
  warn "Created .env from .env.example. Fill in AGENT_SEED and ASI_ONE_API_KEY before running the agent."
fi

say "Media tools: Node packages (media/node_modules)"
(cd media && PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 npm ci --no-audit --no-fund --loglevel=error)

if [ "${SKIP_BROWSER:-0}" = 1 ] || [ -n "${CHROME_PATH:-}" ]; then
  say "Browser: skipped (SKIP_BROWSER or CHROME_PATH is set)"
else
  say "Browser: Chromium for rendering and checks"
  (cd media && npx playwright install chromium)
fi

if [ "$EXTRAS" = 1 ]; then
  say "Extras: earshot (audio checks)"
  if need uv; then
    uv tool install --quiet "earshot[mcp] @ git+https://github.com/Leonxlnx/earshot" \
      || warn "earshot install failed; try again later"
    echo "  Run 'earshot doctor --fetch' once to download its models (~1.1 GB)."
  else
    warn "uv not found, so earshot was skipped. Install uv (https://docs.astral.sh/uv/) and run ./setup.sh --extras again."
  fi
fi

say "Done"
cat <<'EOF'
  Run the agent:        .venv/bin/python agent.py
  Render a video:       cd media && npm run render -- projects/_template/video.html --stills 2,8,14
  Check a video:        cd media && npm run check-video -- final.mp4 --platform reels
  Check a site:         cd media && npm run check-site -- <site-folder>
  Publish a site:       cd <site-folder> && npx vercel@68 deploy --prod   (asks you to log in the first time)
  More: media/README.md and docs/PLAYBOOK.md
EOF
