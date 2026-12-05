# soccer-aid-sjsu

Our entry for SJSU Fetch-a-thon 2026 (Dec 4 to 5). Submissions close Saturday, Dec 5, at 5:00 PM PST. See [docs/PLAYBOOK.md](docs/PLAYBOOK.md) for the tools, how we build the websites and launch videos, and the submission checklist.

Right now this is a starter chat agent built on Fetch.ai uAgents. It speaks the Agent Chat Protocol and echoes messages back. The real behavior goes in `brain.py`.

## Run it

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Put any long random string in `.env` as `AGENT_SEED`, then:

```bash
python agent.py
```

The agent prints its address and an Agent Inspector link on startup. Open that link to connect the mailbox to your Agentverse account, which is what makes the agent reachable from ASI:One.

Use one shared `AGENT_SEED` for the agent we submit, since the seed decides the agent's address. Never commit `.env`.

## Layout

- `agent.py` handles the protocol: receives chat messages, acknowledges them, sends the reply.
- `brain.py` has `respond(text, sender)`, which returns the reply. This is where the agent logic goes.
