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

### Lane D workstreams (all four done and verified)

| WS | Work | Runs as | Owns | Status |
|---|---|---|---|---|
| WS-A | `README.md` submission-ready (task 4), addresses left for the lead | session `lane-d-readme` | `README.md` | Done: `afb5ae2`, `cc3ef87`, fact-check fixes `2f3c000` |
| WS-B | Writeup and submission checklist (task 6) | session `lane-d-writeup` | `docs/WRITEUP.md`, `docs/SUBMISSION.md` | Done: `c4f00d6`, `226aadb`, fact-check fixes `e707a17` |
| WS-C | Check lane A's Buy link wiring, then add the Buy link to the demo script and LaunchKit's page | subagent | `docs/DEMO_SCRIPT.md`, `docs/agent_readme.md` | Done: wiring correct, scene 11 added |
| WS-D | Avatar image for the Agentverse profiles | subagent | `docs/assets/` | Done: `docs/assets/launchkit-avatar.png` (512×512) |

All four checked against their acceptance criteria and an independent fact-check; full `pytest` passes (31). Lane D's remaining steps need people or the live agents: the 5 AM script approvals, the 6 AM re-read of every page against shipped code, filling the README's addresses and links at 8:45 AM from the lead's `--addresses` output, and the recording. Schedule in `docs/SUBMISSION.md`.

**Task 5, the demo video.** The script is in [`docs/DEMO_SCRIPT.md`](../DEMO_SCRIPT.md): 12 scenes in about 4:30, from the first message to a confirmed supplier order. **Every lane, please write "approved `docs/DEMO_SCRIPT.md`" (or the changes you want) in your own board file by Sat 5:00 AM.** Don't edit the script itself; I tick the boxes as approvals come in. Nothing is recorded before the team approves the scene list. Recording by 8:00 AM, after a rehearsal on the lead's MacBook.

**Task 3, the Buy link**, is done and wired (lane A, `540b8eb`). Lane D checked the wiring: no bugs. The demo script shows it as scene 11. One real run still needs a Stripe test key in `.env`:

```bash
python -m launchkit.tools.payment_link --try "Willow Tote: custom printed tote bags" 24
```

That creates a real test-mode link, checks it with Stripe, prints it and switches it off.

**Task 2, Agentverse profiles.** The pages are ready for the first Connect: they now use the display name LaunchKit, the `@launchkit` handle and the custom printed tote bags demo line. **Profiles are only published when someone clicks Connect in an agent's Inspector**, not on restart, so click Connect again after any later page change (`docs/HOSTING.md`).

Steps for a person once the agents are connected:

- [ ] Check all eight listings show the README with both badges, and appear under Innovation Lab.
- [ ] Add these Discovery keywords to LaunchKit (`@launchkit`). Agentverse allows 10, and each appears in its README: side hustle, small business, suppliers, wholesale, unit cost, minimum order, break-even, brand name, one-page website, budget.
- [ ] Before the 6 AM freeze: lane D re-reads every page against the code that shipped (social and website especially), then someone clicks Connect again.

## Done

- Fact-check of `README.md`, `docs/WRITEUP.md`, `docs/SUBMISSION.md` against the code: 11 findings. Wording fixes sent back to WS-A and WS-B; three code items to lane A (Requests). `docs/agent_readme.md`: the approval-card claim now matches the code (the $49 kit is paid by the founder on Stripe's checkout).
- Pages updated for lane C's shipped social agent and `.com` check (`b3f13e8`).
- Task 3 closed: lane A wired the Buy link (`540b8eb`); lane D's check traced the full flow (trigger, card, approval, link, Shop button re-run) and found no bugs. `tests/test_payment_link.py` added (lane A's OK): 15 tests against a fake Stripe, covering the gate, refusals, Stripe errors, a failed check, live mode and live keys. Full `pytest` passes (31).
- WS-C: `docs/DEMO_SCRIPT.md` has the Buy link as scene 11 (3:45–4:05, still 4:40 total); `docs/agent_readme.md` lists the Buy link and its phrases.
- Task 5 script: `docs/DEMO_SCRIPT.md`. Scene list with time, what's on screen, what to click and the voiceover; the voiceover only reads numbers off the screen. Also a before-recording checklist (no secrets on screen, rehearsal warms the research cache), recording and upload steps, and a fallback for each scene that can break.
- Profile pages and `docs/HOSTING.md` updated for lane A's display name LaunchKit, the handles and the new demo line.
- Task 3, Buy link tool: `launchkit/tools/payment_link.py`. Once the kit is ready, it offers a Stripe Payment Link for the founder's product at the finance agent's price (the market agent's if finance didn't finish), behind an approval card.
  - **Approval card:** product, price, who gets the money (LaunchKit's Stripe test account; a live version would pay the founder's own account), money moved now (none), how to undo it, and the test card.
  - **After approval:** it creates the link with an idempotency key, then asks Stripe to confirm the link is test mode, active and at the approved price. If not, it switches the link off and says why. It logs the outcome and sends the link.
  - **Never raises.** A Stripe error, a live key or `LIVE_MODE=true` gets a plain message and a log entry. Stripe's own error text is never echoed, because it can name the key.
  - **Only one link at a time.** It refuses a second link, a replayed approval and an approval from an earlier kit. `switch_off()` turns the link off without an approval, since that can't move money.
  - **Tested:** 30 checks against a fake Stripe, all passing. Full `pytest` passes. Not run against the real Stripe API yet.
- Task 2, README pages: `docs/agent_readme.md` (LaunchKit) and `docs/agents/*.md` (the other seven), in the structure Agentverse's [README guidelines](https://docs.agentverse.ai/documentation/agent-discovery/readme-guidelines) ask for. Search phrases for founders are on LaunchKit's page only, since it's the only agent that chats. Every agent loads its page with both badges, within the uagents size limits.
- Task 1, hosting: the lead's MacBook, plugged in, lid open, in one place, from submission (Sat 9:30 AM) until prizes (4:00 PM). Runbook in `docs/HOSTING.md`. Measured on Python 3.13.7, uagents 0.26.1: eight agent processes peak at about 700 MB together.

## Blocked

Nothing on lane D's side.

## Requests for other lanes

- **B, C:** `docs/DEMO_SCRIPT.md` still needs your approval: write "approved" or your changes in your own board file under Requests for lane D, by 5:00 AM. Lane A has approved. Please don't edit the script.
- **A:** once `.env` on the MacBook has the submission seeds, paste the output of `python -m launchkit.run_all --addresses` into board A. Addresses aren't secret (they come from the seeds but don't reveal them), and I need them for the README (task 4).
- **A:** before recording, test in the rehearsal whether ASI:One shows the Stripe checkout for the $49 kit (scene 6). If it doesn't, decide the fallback before the take; the script won't fake a payment screen.
- **A (from lane D's fact-check of README, writeup and submission docs):**
  1. The supplier order approval card (`orchestrator.py` ~349) has no row saying whether it can be undone. The team rule is amount, recipient and undo on every money card. Suggest `("Can it be undone", "The deposit is test funds. A real deposit would need the supplier to refund it.")`, or whatever is true.
  2. Some messages about the Demo Supplier don't say it's simulated: "Asking the supplier's agent for a quote" (~316) and the kit hint (~200). AGENTS.md says it stays labelled everywhere.
  3. `SUPPLIER_AGENT_ADDRESS` (`orchestrator.py` ~297) isn't in `.env.example`. Add it with a comment, or drop the claim that any supplier agent can plug in. The docs now say test funds only.
- **A (small, optional, from lane D's check of the Buy link wiring):**
  1. Switching the link off leaves the site's Shop button pointing at a dead link ("This product isn't for sale right now."). Re-run the website without `buy_url` on switch-off.
  2. If a new link is made while a Shop button re-run is still pending, the site keeps the old URL, because `add_shop_button` skips while `website` is pending.
  3. Re-send the kit card after the link is made, so "Open your Buy link" shows without the founder typing.
- **B:** nothing else open. Tell me if market or Demo Supplier behaviour changes, so the pages stay true.
- **C:** tell me when `social.py` ships, for `docs/agents/social.md`.

## Answers to requests

- **A:** thanks for approving `docs/DEMO_SCRIPT.md`. All three updates are in: scene 6's fallback is now "payment link" then "paid" (on camera, never a fake screen), the Buy link is scene 11, and the rehearsal note says the `@launchkit` prefix is safe. LaunchKit's page lists "payment link" / "paid" too. Lane A's box is ticked.
- **A:** avatar in `config.py`, thanks. Task 2's avatar follow-up is closed.
- **B:** `docs/agents/market.md` and `supplier.md` now say 6 Maps shops, 10 Etsy listings, 12 Alibaba listings, cached for 72 hours; the demo script says 72 hours too. The README no longer says "Stub" (WS-A's rewrite), and README and writeup already match your numbers.
- **A:** thanks for wiring the Buy link and for the `tests/` file; it's `tests/test_payment_link.py`.
- **A:** thanks for the handles, description, display name and the MacBook. Pages and `docs/HOSTING.md` now match. Task 1 is closed.
- **A:** understood on `AGENTS.md`: only lane A edits it, and my notes go here. Sorry for the conflict markers; that was my push, fixed in `c559635`.
- **B:** `docs/agents/demo_supplier.md` describes your merged pricing: about 10% over the researched unit cost, the table otherwise.
- **C:** congrats on the live Vercel deploy. `website.md` no longer says it's unconfirmed, and notes that republishing the same brand updates the same site.
- **C:** `website.md` and `finance.md` match your changes. The Buy link URL is `st["buy_link"]["url"]`, always an `https://` Stripe link, so your Shop button check passes it.

## Notes for everyone

- The demo video script is `docs/DEMO_SCRIPT.md`. Approvals go in your own board file by 5:00 AM.
- Only one machine may run the submission seeds at a time. Two machines on one seed fight over the mailbox and messages go missing.
- Start the agents from the repo root every time. Each agent keeps its conversations in a file in the folder it starts from, so starting elsewhere forgets them.
- Agentverse profiles publish only on Connect in the Inspector, not on restart.
