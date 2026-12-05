# AGENTS.md

Shared instructions for every coding agent working on this repo (Claude Code, Cursor, Codex, Copilot, etc.). Four teammates work here in parallel, each with their own agent. Read this whole file before making changes, and keep it current.

## What this project is

Our entry for the SJSU Fetch-a-thon 2026 (Dec 4 to 5). **Submissions close Saturday Dec 5, 5:00 PM PST.** Tools, site and video process, and the submission checklist are in `docs/PLAYBOOK.md`. Prefer working and demoable over complete.

It is a chat agent on Fetch.ai uAgents (`uagents>=0.26,<0.27`). It speaks the Agent Chat Protocol and runs with an Agentverse mailbox, which is what makes it reachable from ASI:One, the hackathon's chat client.

## Layout

- `agent.py` handles the protocol only: receive a `ChatMessage`, send a `ChatAcknowledgement`, call `brain.respond()`, send the reply plus an `EndSessionContent`. Change it only for protocol-level work.
- `brain.py` holds `async def respond(text: str, sender: str) -> str`. All product behavior goes here, or in new modules imported from here. `sender` is the caller's agent address; use it as the per-user key for any state.
- `.env.example` is the config template. `.env` is real config and is gitignored.

## Setup and run

```bash
./setup.sh             # agent + media tools; --extras adds faster-whisper and earshot
                       # then set AGENT_SEED and ASI_ONE_API_KEY in .env
.venv/bin/python agent.py
```

On startup it prints the agent address and an Agent Inspector link. Opening that link and connecting the mailbox to Agentverse is a one-time manual step that a person has to do in a browser. Until then the log shows `Agent mailbox not found`, which is expected. The `not enough funds to register on Almanac contract` warning is harmless.

## Rules

- **Never commit `.env`, API keys or the shared `AGENT_SEED`.** The seed decides the agent's address. The submitted agent uses one seed the team shares privately. For local testing, use your own seed (and a different `AGENT_PORT` if two agents run on one machine), so you don't hijack the submission agent's address.
- Keep the `respond(text, sender) -> str` signature stable. Other people's work calls it.
- Add new dependencies to `requirements.txt` with a version range, in the same commit as the code that uses them.
- Read secrets from the environment (`os.getenv`) and add each new variable name, with an empty value and a comment, to `.env.example`.
- `respond()` must not raise for normal input. `agent.py` catches exceptions, but the user then sees an error message.
- Replies go to a chat UI: plain text or light markdown, short.

## Working together (4 people, 4 agents)

Agents don't talk to each other directly. They coordinate through git and through the **Team board** below.

1. `git pull --rebase` before starting work and before every push.
2. Work on a branch named `<your-name>/<topic>`. Merge into `main` in small, frequent pieces. `main` must always run.
3. Before starting a task, add or update your row on the Team board and push that change right away, so others see it.
4. Stay inside the files you claimed on the board. If you need to change someone else's file, say so on the board first.
5. When you finish or hand off, update your row with what's done, what's left, and anything others need to know.
6. If you learn something everyone needs (an API quirk, a setup step, a decision), add it to **Decisions and notes**, not just your chat.

## Team board

Each teammate (or their agent) keeps one row up to date. Edit only your own row.

| Who | Working on | Files claimed | Status / handoff notes |
|-----|------------|---------------|------------------------|
| _name_ | | | |
| _name_ | | | |
| _name_ | | | |
| _name_ | | | |

## Decisions and notes

Newest first. One line each, with the date.

- 2026-12-05: Added `setup.sh` (one-command install), `openai` in `requirements.txt`, `requirements-media.txt` (faster-whisper), and three.js, Lenis and ffmpeg-skill in `media/package.json`. Tested from a fresh copy.
- 2026-12-05: Added `media/`: video render, music fit, reel recorder and site checker (see `media/README.md`). Run them from inside `media/` after `npm ci`. No website templates yet.
- 2026-12-05: Deadline confirmed as 5:00 PM PST (HackPack and event page). Added `docs/PLAYBOOK.md`.
- 2026-12-04: Repo verified to install and run with `uagents` 0.26. The agent starts, publishes the chat protocol manifest and registers on the Almanac API. Mailbox still needs connecting through the Inspector.
- 2026-12-04: Product idea for "soccer aid" is **not decided yet**. Record it here once it is.
