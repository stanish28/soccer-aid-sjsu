# LaunchKit

![tag:innovationlab](https://img.shields.io/badge/innovationlab-3D8BD3)
![tag:hackathon](https://img.shields.io/badge/hackathon-5F43F1)

Start a side hustle in one chat. LaunchKit is a team of Fetch.ai agents that takes one person from an idea to a researched, priced, branded side hustle with a live website, on a budget under $2,000, inside one ASI:One chat.

Our entry for SJSU Fetch-a-thon 2026 (Fetch.ai Personal Agent Hackathon, December 4 to 5).

## Links

| What | Link |
| --- | --- |
| Demo video | _to be added_ |
| ASI:One shared chat | _to be added_ |
| LaunchKit on Agentverse (`@launchkit`) | https://agentverse.ai/agents/details/agent1qw3y2yk8ukq8ejz5wn6mtxegz3zz7vd8pepgrrzg2xm2eqpze7ls2e0zenu/profile |
| Other agents on Agentverse | One per agent, in the Profile column under [Agents](#agents) |

## Who it's for

One person with a product idea and under $2,000: a student who wants to sell at campus pop-ups, or someone with a craft idea who wants a supplier, a price and a website without hiring help. They want to know whether the numbers work before they spend anything.

The demo line:

> I want to sell custom printed tote bags in San Jose, CA with $2,000

## What it does

You talk to one agent, LaunchKit. It hands the work to six specialist agents, posts each result back into the same chat, and asks before anything costs money.

1. **Intake.** You say what you want to sell, your city, your budget and where you'll sell. LaunchKit fills in an intake card and asks you to confirm it.
2. **Free market preview.** Local shops already selling the product (Google Maps), the typical online price (Etsy) and what Etsy keeps in fees per sale, and whether it's selling right now.
3. **The $49 Launch Kit.** Under the preview is a card: **Unlock for $49** or **Not now**. Only when you unlock does LaunchKit send a payment request through the Agent Payment Protocol with a Stripe test checkout. Without Stripe keys this step is skipped and the kit runs for free.
4. **Specialists run.** Supplier finds real wholesale listings (Alibaba) with unit cost and minimum order. Finance waits for market and supplier, then works out price, margin after selling fees (Etsy's when you sell online, card fees when you sell in person), first order cost and break-even. Brand suggests names, a tagline and colors, and checks up to four .com names for the pick against the .com registry (RDAP). Website waits for brand, writes a one-page site with a shop card for the product and puts it on Vercel. Social waits for brand too, and writes a bio, three launch posts and handle ideas with a sign-up link per platform; you create the accounts yourself. If one specialist fails or times out, the rest still deliver, and the kit says which part is missing.
5. **Buy link.** On request, LaunchKit creates a Stripe test Payment Link for the product at the finance price, behind an approval card, and adds a Shop button to the site.
6. **First stock order.** On request, LaunchKit asks a supplier's agent for a quote, counters once, and shows an approval card with the supplier, unit price, order total, deposit due now and delivery time, marked test funds only. Only after you approve does it send the purchase order and pay the deposit, agent to agent, through the Payment Protocol. The supplier in this step is the Demo Supplier, which is simulated.
7. **Action log.** Ask "what have you done so far?" at any time.

## Agents

| Agent | Name | Handle | Job | Address | Profile |
| --- | --- | --- | --- | --- | --- |
| `orchestrator` | `LaunchKit` | `@launchkit` | The only agent you chat with: intake, approvals, payments, the kit | `agent1qw3y2yk8ukq8ejz5wn6mtxegz3zz7vd8pepgrrzg2xm2eqpze7ls2e0zenu` | [profile](https://agentverse.ai/agents/details/agent1qw3y2yk8ukq8ejz5wn6mtxegz3zz7vd8pepgrrzg2xm2eqpze7ls2e0zenu/profile) |
| `market` | `launchkit-market` | `@launchkit-market` | Local competitors, typical price, demand | `agent1qtrdnskpycfy2zy4tpjfeh2r6twmutdpeqs36ghz6w57cymcmhs4s4ac86s` | [profile](https://agentverse.ai/agents/details/agent1qtrdnskpycfy2zy4tpjfeh2r6twmutdpeqs36ghz6w57cymcmhs4s4ac86s/profile) |
| `supplier` | `launchkit-supplier` | `@launchkit-supplier` | Real suppliers, unit cost, minimum order | `agent1q2cprxqkatvtrmgjnsmq4d5739l3urc8en8rhn6wf2u88azh5pcaj4zhwws` | [profile](https://agentverse.ai/agents/details/agent1q2cprxqkatvtrmgjnsmq4d5739l3urc8en8rhn6wf2u88azh5pcaj4zhwws/profile) |
| `finance` | `launchkit-finance` | `@launchkit-finance` | Price, margin after selling fees, first order cost, break-even | `agent1qtm044khed5na2ky0qdt0yqmed2xycaqlnvp7p0yxrtyl9kev3a0vn75ljg` | [profile](https://agentverse.ai/agents/details/agent1qtm044khed5na2ky0qdt0yqmed2xycaqlnvp7p0yxrtyl9kev3a0vn75ljg/profile) |
| `brand` | `launchkit-brand` | `@launchkit-brand` | Name ideas, tagline, colors, free .com names | `agent1qvusg7w44dvkztqlp4un0mll68j8y55pz7jr5xrj3afz7xumq6fz5dj0rdl` | [profile](https://agentverse.ai/agents/details/agent1qvusg7w44dvkztqlp4un0mll68j8y55pz7jr5xrj3afz7xumq6fz5dj0rdl/profile) |
| `website` | `launchkit-website` | `@launchkit-website` | Writes a one-page site and puts it online | `agent1q2ynku90etc4j900l9jp7n5fa43zrxwshmn492cknuv9p0w2e7tkgq85wt2` | [profile](https://agentverse.ai/agents/details/agent1q2ynku90etc4j900l9jp7n5fa43zrxwshmn492cknuv9p0w2e7tkgq85wt2/profile) |
| `social` | `launchkit-social` | `@launchkit-social` | Bio, three launch posts, handle ideas and sign-up links for Instagram, TikTok and X | `agent1q0j4nfv5ffvy4376dh6ecs2h8jtamjre2vnc38vw3tc0rn52jsjkkwdjkfy` | [profile](https://agentverse.ai/agents/details/agent1q0j4nfv5ffvy4376dh6ecs2h8jtamjre2vnc38vw3tc0rn52jsjkkwdjkfy/profile) |
| `demo_supplier` | `launchkit-demo-supplier` | `@lk-demo-supplier` | Demo Supplier (simulated): quotes, negotiates and takes a test deposit | `agent1qdjjaege2eda533y3qgcug2hrnkl3rcn7selmjf4u503hytjz47mc6prwfx` | [profile](https://agentverse.ai/agents/details/agent1qdjjaege2eda533y3qgcug2hrnkl3rcn7selmjf4u503hytjz47mc6prwfx/profile) |

These are the submission agents, running on the lead's MacBook. An address comes from its agent's seed, so it can only be printed where the eight seeds are in `.env`:

```bash
python -m launchkit.run_all --addresses
```

Its output lists the agents by the key in the first column.

## What you need to run it

Python 3.13 (the version the tests pass on) and these accounts. Put each value in `.env`, which is never committed.

| `.env` variable | What it's for | Where to get it | Without it |
| --- | --- | --- | --- |
| `ORCHESTRATOR_SEED`, `MARKET_SEED`, `SUPPLIER_SEED`, `FINANCE_SEED`, `BRAND_SEED`, `WEBSITE_SEED`, `SOCIAL_SEED`, `DEMO_SUPPLIER_SEED` | One seed per agent. The seed decides the agent's address | `python -m launchkit.run_all --new-seeds` prints eight fresh lines to paste in | The agents don't start |
| `LIVE_MODE` | Must stay `false`. The supplier deposit and the Buy link refuse to run in live mode; the $49 checkout accepts only test keys while it's `false` | Already `false` in `.env.example` | |
| `ASI1_API_KEY` | The ASI:One model: intake parsing, brand names, website copy, social posts | [asi1.ai/developer](https://asi1.ai/developer) | Brand, website and social fail; intake falls back to simple parsing |
| `APIFY_TOKEN` | Google Maps, Etsy and Alibaba data for market and supplier | [console.apify.com](https://console.apify.com), your account's API token | Market and supplier research can't run |
| `STRIPE_SECRET_KEY`, `STRIPE_PUBLISHABLE_KEY` | Test keys only (`sk_test_...`, `pk_test_...`): the $49 checkout and the Buy link | [Stripe dashboard](https://dashboard.stripe.com/test/apikeys) in test mode | The $49 step is skipped and no Buy link is offered |
| `VERCEL_TOKEN`, `VERCEL_TEAM_ID` | Puts the website online | [vercel.com/account/tokens](https://vercel.com/account/tokens); the team ID is in the team's settings | The site is written but not put online |

You also need an [Agentverse](https://agentverse.ai) account to connect each agent's mailbox, which is how ASI:One and the other agents reach it.

Optional settings, with their defaults: `TASK_TIMEOUT=120` (seconds the orchestrator waits for one specialist), `KIT_PRICE_USD=49`, `ASI1_MODEL=asi1`.

## Run it

```bash
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Fill in `.env`. For the seeds, paste the output of:

```bash
python -m launchkit.run_all --new-seeds
```

Check what's set and what's missing. It prints names, never values:

```bash
python -m launchkit.run_all --check
```

It prints a `FIX` line and exits 1 until the eight seeds and `ASI1_API_KEY` are set. Stripe, Vercel and Apify show `warn` when missing, and Stripe shows `FIX` if only one key is set or a key isn't a test key.

Start all eight agents, one process each. `run_all` restarts any agent that crashes:

```bash
python -m launchkit.run_all
```

Or only the ones you name:

```bash
python -m launchkit.run_all orchestrator finance
```

Start them from the repo root every time: each agent keeps its conversations in a file in the folder it starts from.

Each agent prints an Agent Inspector link when it starts. Open it, click Connect, choose Mailbox. Do this once per agent. Connecting also publishes the agent's Agentverse profile (name, handle, description and README); restarting does not, so click Connect again after changing a profile page.

Then open ASI:One, find LaunchKit (`@launchkit`), and send the demo line.

Two machines must never run the same seeds at once: they fight over one mailbox and messages go missing. The submission agents run on one machine only; the runbook is [docs/HOSTING.md](docs/HOSTING.md).

## Test it

These need no keys and no `.env`:

```bash
python -m pytest tests/test_units.py
```

Money math, intake parsing, cards and the Stripe helpers. A few seconds.

```bash
python -m pytest
```

Everything, about 100 seconds. `tests/test_flow.py` runs `tests/sim.py` twice, once with a (fake) Stripe payment and once without Stripe. The sim plays a founder against the real orchestrator, finance, brand, website and Demo Supplier code in one process. The ASI:One model, Stripe and Vercel are faked, market and supplier are replaced by fakes with fixed numbers, and social is replaced by an agent that never answers, to exercise the timeout. It checks the kit, the negotiated price, the deposit, that a payment for someone else's checkout is refused, and that an approval can't be replayed.

```bash
python -m tests.sim paid
```

Plays one whole conversation with a fake Stripe, a fake Vercel and a Buy link, shows the agents' logs as it goes, and ends with `SIM OK (paid): 23 checks passed`. About 50 seconds. `python -m tests.sim free` plays it without Stripe. Both start a local test server on port 8799, so run one at a time on a machine.

```bash
python -m launchkit.try_agent finance "custom printed tote bags" "San Jose, CA" 2000 --inputs '{"supplier": {"unit_cost_usd": 6.2, "moq": 100}}'
```

Runs one specialist alone, with no other agents and no mailbox, prints what the founder would read and the data other agents would get, and checks it against the contract in `launchkit/models.py`. Finance needs no keys.

These need keys in `.env`:

| Command | Needs |
| --- | --- |
| `python -m launchkit.try_agent market "custom printed tote bags" "San Jose, CA" 2000` | `APIFY_TOKEN` |
| `python -m launchkit.try_agent supplier "custom printed tote bags" "San Jose, CA" 2000` | `APIFY_TOKEN` |
| `python -m launchkit.try_agent brand "custom printed tote bags" "San Jose, CA" 2000` | `ASI1_API_KEY` |
| `python -m launchkit.try_agent social "custom printed tote bags" "San Jose, CA" 2000 --inputs '{"brand": {"name": "Willow Tote", "tagline": "Bags that carry your week"}}'` | `ASI1_API_KEY` |
| `python -m launchkit.try_agent website "custom printed tote bags" "San Jose, CA" 2000 --inputs '{"brand": {"name": "Willow Tote", "tagline": "Bags that carry your week", "colors": ["#FAF7F2", "#1F2933", "#C2410C"]}}'` | `ASI1_API_KEY`; `VERCEL_TOKEN` to put it online |
| `python -m launchkit.tools.payment_link --try "Willow Tote: custom printed tote bags" 24` | `STRIPE_SECRET_KEY` (test key) |
| `python -m launchkit.run_all --addresses` | The eight seeds |

The Buy link try creates a real test-mode Payment Link, checks it with Stripe, prints it and switches it off. Without a Stripe key it prints `FAILED: Stripe isn't set up on this deployment. (PaymentLinkError)` and exits 1.

## Fetch.ai technology used

- **uAgents** (0.26). Eight agents, each its own process with its own seed and address.
- **Agent Chat Protocol.** LaunchKit talks to the founder in ASI:One through it.
- **Agent Payment Protocol**, in both roles:
  - Seller: the founder buys the $49 Launch Kit. LaunchKit sends a payment request with a Stripe test checkout and verifies the payment with Stripe before starting.
  - Buyer: LaunchKit pays the Demo Supplier's deposit, agent to agent, in test funds, only after the founder approves the exact amount.
- **Interactive Cards** in ASI:One for intake, the brief review, the Launch Kit and every approval. Each card also sends plain text, so the chat works if a card doesn't render.
- **Agentverse** mailboxes, so ASI:One and the other agents can reach each agent, and profiles with a name, handle, description and README for each agent, with both badges.
- **The ASI:One model** (`asi1`) for intake parsing, brand names, website copy and social posts.
- **Multi-agent orchestration with timeouts.** LaunchKit sends tasks to six specialists (market, supplier, finance, brand, website, social) and negotiates with the eighth agent, the simulated Demo Supplier. Finance waits for market and supplier; website and social wait for brand. A specialist that takes longer than `TASK_TIMEOUT` (120 seconds) is reported as not finished and the rest of the kit carries on. LaunchKit accepts results only from the agent it asked.

Other services: Apify for Google Maps, Etsy and Alibaba data, Stripe in test mode, Vercel for the website.

## Status

Test mode and simulated parts:

- **Stripe is in test mode.** The $49 kit, the Buy link and the supplier deposit move no real money. `LIVE_MODE=false`, and the Stripe code refuses a key that isn't a test key.
- **The Demo Supplier is simulated.** It calls itself "Demo Supplier (simulated)" in its quotes, so that name shows in the chat lines about its quotes and on the approval card, and its Agentverse description says it's not a real business. It stands in for a real supplier's agent in the ordering step. Its quote is based on the unit cost the supplier research found.
- **Supplier prices are factory prices.** They are Alibaba list prices at the minimum order, before shipping, import duty and the founder's own printing or finishing. The supplier and finance summaries both say so.

- **Social handles are not checked.** The social kit suggests handles but never checks whether they're free and never signs up anywhere. The founder tries each handle on the platform's sign-up page.

Tested against the real services: market and supplier research with live Apify data; brand names, website copy and social posts with the ASI:One model; the website deploy to Vercel; creating the $49 kit checkout and the Buy link with Stripe's test API.

Run in real ASI:One on the submission agents on Dec 4: the intake and review cards, the Stripe checkout inside the chat with a completed $49 test payment, all six specialists with real data, the Launch Kit card, the supplier order with its approval card, the Buy link with the Shop button, and the action log. The tests also cover both payment flows and the Buy link against a fake Stripe.

Next:

- Real supplier agents in place of the simulated one.
- Domain checks beyond .com, trademark checks for brand names, and handle availability for the social kit.

## Safety rules the code enforces

- `LIVE_MODE=false` by default. The Buy link and the supplier deposit call `config.require_test_mode` first and refuse to run in live mode. While `LIVE_MODE` is false, the $49 checkout refuses a Stripe key that isn't a test key and accepts only a test-mode payment. The Buy link refuses a non-test key every time, and the supplier deposit is test funds only.
- The supplier deposit and the Buy link go through the approval gate in `launchkit/actions.py`: nothing happens until the founder approves a card showing the amount and who gets it (the Buy link card also says whether it can be undone). One approval covers one action, and an approval can't be replayed.
- The $49 kit doesn't go through the gate: the founder pays it themselves on Stripe's own checkout, and LaunchKit starts only after Stripe confirms the payment.
- LaunchKit pays a deposit only if the amount matches what the founder approved, to the cent, and only once.
- It accepts results only from the agent it asked, and payments only for the checkout it created.
- It never asks for an SSN, a bank login, a card number or a password in chat.
- Every action is logged with a time and whether the founder approved it.

## Reused code

The organisers said teams may use tools built before the hackathon, as long as they say which parts are reused.

- The agents, the tools they call, the tests and the docs were written during the hackathon.
- `media/` (launch-video and site-check tooling) is adapted from a personal launch-video toolkit built before the hackathon. It was merged into `main` on Dec 4 after the organisers said earlier tools are allowed. The agents don't use it.

## Layout

```
launchkit/
  config.py        settings, seeds, names, handles, LIVE_MODE
  models.py        messages between agents, the data contract, money rounding
  cards.py         ASI:One interactive cards, each with a plain text fallback
  actions.py       the approve-then-execute gate every action tool goes through
  state.py         per-founder state and the action log
  intake.py        turns the first message into a brief
  llm.py           ASI:One client
  worker.py        wraps a specialist's run() into an agent
  agents/          one file per agent
  templates/       the website page
  tools/           Apify, Stripe checkout, the Buy link, Vercel
  run_all.py       launcher, --check, --new-seeds, --addresses
  try_agent.py     runs one specialist alone
tests/             unit tests, the two whole-conversation tests, sim.py
docs/              hosting runbook, demo script, playbook, Agentverse profile pages, team boards
```

## Adding to it

A specialist is one function, `async def run(ctx, brief, inputs) -> (summary, data)`, in its file in `launchkit/agents/`. The keys its `data` must have are in `CONTRACT` in `launchkit/models.py`. Raise an exception when there's nothing real to return; the orchestrator reports the missing part and carries on. Never return made-up numbers.

An action tool registers an executor in `launchkit/actions.py` and calls `actions.propose(...)` with the rows for the approval card. The gate handles approval, the log and replay protection. Start every tool with `config.require_test_mode("provider name")`.

## More

- [AGENTS.md](AGENTS.md): lanes, rules and how the team's coding agents coordinate.
- [docs/HOSTING.md](docs/HOSTING.md): how the submission agents are hosted during judging.
- [docs/DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md): the demo video script.
- [docs/PLAYBOOK.md](docs/PLAYBOOK.md): tools and the submission checklist.
- [docs/WRITEUP.md](docs/WRITEUP.md): the project writeup.
- [docs/SUBMISSION.md](docs/SUBMISSION.md): the submission package checklist.

Built by stanish28, singhprabal1, Aditya03Soni and Dhruv-cs50.
