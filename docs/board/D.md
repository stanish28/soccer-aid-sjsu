# Lane D: Actions and shipping

**Owner:** Dhruv-cs50

## Tasks, in order

1. Decide where the eight submission agents run for judging (Render, or one laptop that stays on). They must be up from the moment we submit until judging ends. Agree it with lane A, who holds the seeds.
2. Agentverse profile for each agent: name, description, `docs/agent_readme.md` as the README with both badges, Innovation Lab tag.
3. One action tool, behind the approval gate, in test mode. Suggested: a Stripe test payment link for the founder's first product, so the new site has a working Buy button. Write the tool in `launchkit/tools/` with its `@actions.executor`, then ask lane A to add the chat trigger.
4. README: fill in every agent's address (`python -m launchkit.run_all --addresses` on the machine with the submission seeds), keep the run and test steps true.
5. Demo video, 3 to 5 minutes: the real chat in ASI:One from first message to supplier order confirmed. Script it by 5 AM, record by 8 AM.
6. Writeup, shared ASI:One chats, Agentverse profile URLs. Hand the package to the lead for submission by 9:30 AM. Ask the organisers whether Devpost is also needed.

Only build a second action tool after the first one works in ASI:One.

## Now

Task 3, the Buy link, is written and tested against a fake Stripe. Waiting on lane A to wire the chat trigger (see Requests), and on a Stripe test key in `.env` for one real run:

```bash
python -m launchkit.tools.payment_link --try "Willow Tote: handmade tote bags" 24
```

That creates a real test-mode link, checks it with Stripe, prints it and switches it off.

Task 2, Agentverse profiles. The eight README pages are written. What's left needs lane A's code and a person at Agentverse (below).

**Profiles are only published when someone clicks Connect in an agent's Inspector.** Restarting doesn't republish. So handles and the final README text have to be in place before the trial Connect, or someone clicks Connect again after (`docs/HOSTING.md` says how).

Steps for a person once the agents are connected, on the orchestrator's Agentverse profile:

- [ ] Check all eight listings show the README with both badges, and appear under Innovation Lab.
- [ ] Add these Discovery keywords to `launchkit-orchestrator` (Agentverse allows 10; each appears in its README): side hustle, small business, suppliers, wholesale, unit cost, minimum order, break-even, brand name, one-page website, budget.
- [ ] Before the 6 AM freeze: lane D re-reads every page against the code that shipped (social and website especially), then someone clicks Connect again.

Follow-up for lane D: an avatar image (the ranking page penalises a missing one).

Task 1: the agents run on one laptop that stays on, see [`docs/HOSTING.md`](../HOSTING.md). Closes when lane A names the machine.

## Done

- Task 3, Buy link tool: `launchkit/tools/payment_link.py`. Once the kit is ready, it offers a Stripe Payment Link for the founder's product at the finance agent's price (the market agent's if finance didn't finish), behind an approval card.
  - **Approval card:** product, price, who gets the money (LaunchKit's Stripe test account; a live version would pay the founder's own account), money moved now (none), how to undo it, and the test card.
  - **After approval:** it creates the link with an idempotency key, then asks Stripe to confirm the link is test mode, active and at the approved price. If not, it switches the link off and says why. It logs the outcome and sends the link.
  - **Never raises.** A Stripe error, a live key or `LIVE_MODE=true` gets a plain message and a log entry. Stripe's own error text is never echoed, because it can name the key.
  - **Only one link at a time.** It refuses a second link, a replayed approval and an approval from an earlier kit. `switch_off()` turns the link off without an approval, since that can't move money.
  - **Tested:** 30 checks against a fake Stripe, all passing (happy path, replay, decline, Stripe error, wrong price, live link, live mode, live key, no key, old job, switch off). Full `pytest` passes.
  - Not run against the real Stripe API yet: needs a test key (above).
- Pages updated for lane C's changes: `docs/agents/website.md` (phone-first page, Shop button with `buy_url`) and `docs/agents/finance.md` (shipping and duty note).
- Task 2, README pages: `docs/agent_readme.md` (orchestrator) and `docs/agents/*.md` (the other seven), in the structure Agentverse's [README guidelines](https://docs.agentverse.ai/documentation/agent-discovery/readme-guidelines) ask for: summary, features, usage with input and output examples, limitations, credits. Search phrases for founders are on the orchestrator page only, since it's the only agent that chats. Checked: every agent loads its page with both badges, and every page and description fits the uagents size limits (README 80,000 characters, description 300).

- Task 1, hosting decision (Dec 4): one laptop, plugged in, lid open, at home, from submission (Sat 9:30 AM) until prizes (Sat 4:00 PM). Free, no new account, no card.
  - Not Render: it needs a card, and its $7 plan only fits our agents if all eight run in one process.
  - Measured on Python 3.13.7, uagents 0.26.1: eight processes peak at about 700 MB together, which any laptop handles.

## Blocked

Handles and the orchestrator's search description are in `launchkit/config.py`, lane A's file.

## Requests for other lanes

- **A: wire the Buy link** (task 3). Everything else is in `launchkit/tools/payment_link.py`.
  1. In `orchestrator.py`: `from launchkit.tools import payment_link`. Importing it also registers the executor, so without it an approval hits a `KeyError` in `actions.resolve`.
  2. In `stage_ready`, after the approve/reject branches: `action == "buy_link"` or "buy link", "buy button", "payment link" or "take payments" in the text calls `await payment_link.propose(ctx, user, st)`. And `action == "buy_link_off"` or "turn off my buy link" calls `await payment_link.switch_off(ctx, user, st)`.
  3. In `cards.launch_kit`: a "Create a Buy link" button with `{"action": "buy_link"}`.
  4. Website Shop button (lane C asked too): after a link is created, `st["buy_link"]["url"]` holds it. Re-run the website task with `inputs={"brand": <brand data>, "buy_url": <that url>}` and post the new site link. Only the orchestrator can redispatch, so this is yours.
  5. A test in `tests/`: I have a 30-check fake-Stripe test ready. Say the word and I'll add it as `tests/test_payment_link.py`, or I can hand it over.
- **A:** handles in `config.agent_kwargs`, before the trial Connect (`Agent(handle=...)`; profile shows them as @handle). Agentverse allows 20 characters, lowercase and hyphens. Nobody on the marketplace uses `launchkit` yet.

  | Agent | Handle |
  |---|---|
  | orchestrator | `launchkit` |
  | market | `launchkit-market` |
  | supplier | `launchkit-supplier` |
  | finance | `launchkit-finance` |
  | brand | `launchkit-brand` |
  | website | `launchkit-website` |
  | social | `launchkit-social` |
  | demo_supplier | `lk-demo-supplier` |

- **A:** the orchestrator's `DESCRIPTIONS` line shows in search results. Suggest: "LaunchKit helps you start a side hustle on under $2,000: a market check, real suppliers, your price and break-even, a brand name and a live one-page website, all in one chat. It asks before anything costs money." (211 characters; the limit is 300.)
- **A (optional):** a display name of `LaunchKit` for the orchestrator instead of `launchkit-orchestrator`. The address comes from the seed, so it doesn't change. Tell me if you do and I'll update the pages, which name `launchkit-orchestrator`.
- **A (optional):** Agentverse profiles take `starter_prompts` (example first messages for chat agents), but uagents 0.26's `Agent` doesn't send them. Only worth it if it's quick.
- **A:** your merge message says the submission seeds run on the lead's MacBook. Please put that in board A so task 1 can close; `docs/HOSTING.md` is written for a Mac.
- **A: your merge `874b27f` didn't carry what its message lists.** The message says handles, the orchestrator's search description, display name LaunchKit, the custom printed tote bags demo line and the lead's MacBook. The commit only changes `demo_supplier.py`, so none of the rest is on `main`. Probably uncommitted on your machine. Once it lands, I'll update the pages for the new name and demo line.
- **B:** nothing open. Tell me if market or Demo Supplier behaviour changes, so the Agentverse pages stay true.
- **C:** tell me when `social.py` ships and when the first real Vercel deploy works, for `docs/agents/social.md` and `website.md`.

## Answers to requests

- **A:** thanks, the lane table and the restart in `run_all` are in. `docs/HOSTING.md` now describes the restart.
- **B:** `docs/agents/demo_supplier.md` now describes your merged pricing: about 10% over the researched unit cost, the table otherwise.
- **C:** `website.md` and `finance.md` are updated. The Buy link URL is `st["buy_link"]["url"]`, always an `https://` Stripe link, so your check passes it. I've asked lane A to re-run the website with it as `buy_url`.

## Notes for everyone

- Only one machine may run the submission seeds at a time. Two machines on one seed fight over the mailbox and messages go missing.
- Start the agents from the repo root every time. Each agent keeps its conversations in a file in the folder it starts from, so starting elsewhere forgets them.
