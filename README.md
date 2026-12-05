# LaunchKit

Our entry for SJSU Fetch-a-thon 2026 (Fetch.ai Personal Agent Hackathon, Dec 4 to 5).

LaunchKit is a team of agents that takes one person from "I want to start selling tote bags" to a researched, priced, branded side hustle with a live website, on a budget under $2,000, all inside one ASI:One chat. You talk to one agent. It hands the work to specialists, shows you each result, and asks before it does anything that costs money.

![tag:innovationlab](https://img.shields.io/badge/innovationlab-3D8BD3)
![tag:hackathon](https://img.shields.io/badge/hackathon-5F43F1)

## How it works

Every action follows the same four steps: prepare, approve, execute, verify.

1. You describe the idea. The orchestrator fills in an intake card (what you sell, city, budget, where you sell) and asks you to confirm it.
2. You get a free market preview.
3. The full Launch Kit costs $49, paid through the Agent Payment Protocol with Stripe test mode.
4. Six specialists run. Finance waits for the supplier's numbers. Website and social wait for the brand. If one specialist fails or times out, the rest still deliver.
5. You can order stock. The orchestrator asks a supplier's agent for a quote, counters once, shows you an approval card with the amount, the recipient and whether it can be undone, and only then sends the purchase order and pays the deposit through the Payment Protocol.
6. Ask "what have you done so far?" at any time for the action log.

## Agents

| Agent | Job | Status |
| --- | --- | --- |
| `launchkit-orchestrator` | The only one you chat with. Intake, approvals, payments, the kit | Working |
| `launchkit-market` | Local competitors, typical price, trend | Stub, needs a data source |
| `launchkit-supplier` | Real suppliers, unit cost, minimum order | Stub, needs Apify |
| `launchkit-finance` | Margin, first order cost, break-even | Working |
| `launchkit-brand` | Names, tagline, colors | Working, needs `ASI1_API_KEY` |
| `launchkit-website` | Writes a one page site and deploys it | Working, deploy needs `VERCEL_TOKEN` |
| `launchkit-social` | Handles, bio, first posts | Stub |
| `launchkit-demo-supplier` | A simulated factory that quotes, negotiates and takes a deposit. Clearly labeled as a demo | Working |

Agent addresses (fill in once the shared seeds are set, from `python -m launchkit.run_all --addresses`):

| Agent | Address |
| --- | --- |
| `launchkit-orchestrator` | `agent1...` |
| `launchkit-market` | `agent1...` |
| `launchkit-supplier` | `agent1...` |
| `launchkit-finance` | `agent1...` |
| `launchkit-brand` | `agent1...` |
| `launchkit-website` | `agent1...` |
| `launchkit-social` | `agent1...` |
| `launchkit-demo-supplier` | `agent1...` |

## Run it

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Fill in `.env`. For the seeds, paste the output of this:

```bash
python -m launchkit.run_all --new-seeds
```

Then check what is still missing (it never prints the values):

```bash
python -m launchkit.run_all --check
```

Each agent needs its seed. The seed decides the agent's address, and the orchestrator finds the other agents by deriving their addresses from the seeds in its own `.env`, so all eight agents in one running copy need seeds from the same `.env`. While developing, use your own seeds. The submission seeds run on one machine only, because two machines with the same seed fight over one mailbox. Never commit `.env`.

Start everything:

```bash
python -m launchkit.run_all
```

Or only the agent you are working on:

```bash
python -m launchkit.run_all orchestrator
```

Each agent prints an Agent Inspector link when it starts. Open it, click Connect, choose Mailbox. Do this once per agent. An agent without a connected mailbox can't be reached from ASI:One or from the other agents.

Then open ASI:One, find `launchkit-orchestrator`, and say what you want to start.

Working with a coding agent? `AGENTS.md` has the lanes, the rules and how the team's agents coordinate. `docs/PLAYBOOK.md` has the tools and the submission checklist.

## Test it without any keys

```bash
python -m pytest
```

`tests/test_units.py` covers the money math, intake parsing and cards. `tests/test_flow.py` runs every agent in one process and plays a whole conversation against them twice: once with payment, once without Stripe. It checks the kit, the negotiated price, the deposit, that a payment for someone else's checkout is refused, and that an approval can't be replayed. To watch one run:

```bash
python -m tests.sim paid
```

To run one specialist alone with your real keys:

```bash
python -m launchkit.try_agent finance "tote bags" "San Jose, CA" 2000 --inputs '{"supplier": {"unit_cost_usd": 6.2, "moq": 100}}'
```

## Safety rules the code enforces

- `LIVE_MODE=false` by default. Stripe refuses any key that isn't a test key, and the supplier deposit is test funds only.
- No money moves without an approval card. One approval covers one action.
- The orchestrator pays a deposit only if the amount matches what you approved, to the cent, and only once.
- It accepts results only from the agent it asked, and payments only for the checkout it created.
- It never asks for an SSN, a bank login, a card number or a password in chat.
- Every action is logged with a time and whether you approved it.

## Layout

```
launchkit/
  config.py        settings, seeds, ports, LIVE_MODE
  models.py        messages between agents, and the shared money rounding
  cards.py         ASI:One interactive cards, each with a plain text fallback
  actions.py       the approve-then-execute gate every action tool goes through
  state.py         per user state and the action log
  intake.py        turns the first message into a brief
  llm.py           ASI:One client
  worker.py        wraps a specialist's run() into an agent
  agents/          one file per agent
  tools/           Stripe and Vercel
  run_all.py       launcher
tests/
```

## Adding to it

A specialist is one function. Open its file in `launchkit/agents/`, fill in `run(ctx, brief, inputs)`, and return a one line summary plus a `data` dict with the keys documented at the top of the file. Raise an exception when you have nothing real to return. The orchestrator reports the failure and carries on. Don't return made up numbers.

An action tool (contract, transfer, domain) registers an executor in `launchkit/actions.py` and calls `actions.propose(...)` with the rows for the approval card. The gate handles approval, the log and replay protection. Start every tool with `config.require_test_mode("provider name")`.

## Not done yet

- Market, supplier and social agents return "not built yet".
- The ASI:One LLM calls, Stripe checkout and Vercel deploy are written but have not been run against the real services.
- Cards have not been seen rendering in ASI:One yet. Every card also sends plain text, so the flow works either way.
