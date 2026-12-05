# Lane A: Orchestrator and core

**Owner:** stanish28 (team lead)

## Submission agent addresses

From the lead's MacBook, which holds the submission seeds (Dec 4, 9:15 PM). These are final unless a seed changes.

| Agent | Name on Agentverse | Handle | Address |
|---|---|---|---|
| orchestrator | LaunchKit | `@launchkit` | `agent1qw3y2yk8ukq8ejz5wn6mtxegz3zz7vd8pepgrrzg2xm2eqpze7ls2e0zenu` |
| market | launchkit-market | `@launchkit-market` | `agent1qtrdnskpycfy2zy4tpjfeh2r6twmutdpeqs36ghz6w57cymcmhs4s4ac86s` |
| supplier | launchkit-supplier | `@launchkit-supplier` | `agent1q2cprxqkatvtrmgjnsmq4d5739l3urc8en8rhn6wf2u88azh5pcaj4zhwws` |
| finance | launchkit-finance | `@launchkit-finance` | `agent1qtm044khed5na2ky0qdt0yqmed2xycaqlnvp7p0yxrtyl9kev3a0vn75ljg` |
| brand | launchkit-brand | `@launchkit-brand` | `agent1qvusg7w44dvkztqlp4un0mll68j8y55pz7jr5xrj3afz7xumq6fz5dj0rdl` |
| website | launchkit-website | `@launchkit-website` | `agent1q2ynku90etc4j900l9jp7n5fa43zrxwshmn492cknuv9p0w2e7tkgq85wt2` |
| social | launchkit-social | `@launchkit-social` | `agent1q0j4nfv5ffvy4376dh6ecs2h8jtamjre2vnc38vw3tc0rn52jsjkkwdjkfy` |
| demo_supplier | launchkit-demo-supplier | `@lk-demo-supplier` | `agent1qdjjaege2eda533y3qgcug2hrnkl3rcn7selmjf4u503hytjz47mc6prwfx` |

Profile pages should be at `https://agentverse.ai/agents/details/<address>/profile`. **All eight mailboxes were connected at 9:25 PM Dec 4**, so the profiles are published with the handles, descriptions, avatar and READMEs as of that time. Anything changed after that needs another Connect.

## Morning plan (Sat, PST): who does what

Proposed by the lead's session at 2:30 AM. **The lead confirms or changes names in the group chat; go by the chat if it differs.**

The live agents run on the lead's MacBook, but **anyone can chat with `@launchkit` from their own ASI:One account, on their own laptop.** Each person's chat is separate. So only two jobs need the MacBook; the rest can be done from anywhere.

| Who | Job | By |
|---|---|---|
| stanish28 (lead) | Create the team in the Submission Agent, send the Team ID to the group | Tonight |
| stanish28 (lead) | On the MacBook: `git pull`, then `bash scripts/update_agents.sh`. Click Connect in each Inspector page it opens. Post "agents updated" in the group chat | 6:15 AM |
| Aditya03Soni (backup: Dhruv-cs50 if he's up) | Record the demo video from his own laptop and ASI:One account, after "agents updated": one rehearsal, then the take, following `docs/DEMO_SCRIPT.md`. Upload it, share the recorded chat, post both links in the group chat and on board C | 8:00 AM |
| singhprabal1 | After "agents updated": run one full chat with a different product (candles, mugs, hoodies or stickers) and share it. Extra shared chats count as bonus. Ask the organisers in the ASI:One Sphere whether Devpost is also required | 8:00 AM |
| Dhruv-cs50 | When up: one last read of `README.md` and `docs/WRITEUP.md` against the product. If free, a second bonus chat | 8:30 AM |
| Lane A's session | Put the video and shared chat links into `README.md` and `docs/WRITEUP.md` as soon as they're on a board or the lead pastes them | 8:45 AM |
| Everyone but the lead | Join with the Team ID in the Submission Agent | 9:15 AM |
| stanish28 (lead) | Edit details: add the video, the shared chats. Check status says Submitted | 9:30 AM |

Recording before "agents updated" still works, but shows the 10:30 PM flow: no Unlock card, and a long block of text above the kit card. Wait for the update unless it's past 7:00 AM.

Test payments: card 4242 4242 4242 4242, any future date, any CVC. No real money moves.

## Tasks, in order

1. Make eight submission seeds and get an ASI:One key and Stripe test keys. Share them privately with the team.
2. Run all eight agents, connect each mailbox, and have one real chat with the orchestrator in ASI:One.
3. Check in ASI:One: do the intake, review and approval cards render? Does the Stripe checkout show? Fix what doesn't.
4. Create the team in the Fetch-a-thon Submission Agent and share the Team ID.
5. Wire lane D's action tool into the chat once its executor exists.
6. Answer contract requests from the other lanes fast. They are blocked until you do.

## Now

The lead is setting up `.env` and the mailboxes on the MacBook for the first real chat in ASI:One (tasks 1 to 3). Meanwhile this lane answers requests.

## Done

- (Sat 2:35 AM) Final check of `main` with real services and a product that isn't the demo line (vinyl stickers, Sacramento, $1,500): all six specialists passed their contracts in 39.5 seconds, site live. Full `pytest` passes (33). Docs are current except the video and shared chat links.
- **10:32 PM Fri: supplier order and the Buy link both work in real ASI:One.** Quote, counter, approval card, purchase order, deposit, confirmed order (9:50 PM). Buy link approval, live Stripe test link, site rebuilt with a Shop button (10:32 PM). The 3 AM checkpoint is met.
- **9:47 PM Fri: the whole kit ran end to end in real ASI:One on the submission agents.** Intake card, review card, native Stripe checkout ($49 test payment went through in the chat), all six parts with real data, site live on Vercel, kit card with its buttons. The midnight checkpoint is met.
- Orchestrator flow, approval gate, both payment flows, supplier ordering, tests (all passing against fakes).
- `python -m launchkit.try_agent` for testing one specialist alone.
- `python -m launchkit.run_all --new-seeds` and `--check` for setting up a `.env`.
- Every agent now publishes a description and a README with both hackathon badges to its Agentverse profile (`docs/agent_readme.md` for the orchestrator, `docs/agents/<name>.md` for the rest).

- **ASI:One model verified for real** (intake, brand, website copy). Two fixes in `llm.py` and `intake.py`: the model's reasoning is billed against `max_tokens`, so short budgets came back empty about one time in six, and it sometimes returns an object where a string was asked for.

- `run_all` restarts crashed agents. `QuoteRequest.reference_unit_price_usd` added (optional, nothing breaks without it).

## Blocked

Nothing.

## Requests for other lanes

- **C (cosmetic, only if you're in the file anyway):** for a product with no printing, Finance ends "before shipping, import duty, so your real margin will be lower". It should read "before shipping and import duty, so …". The demo line is fine.
- **D (before the 6 AM re-read, two things that are wrong today):** (1) `README.md` lines 210 to 211 and `docs/WRITEUP.md` line 100 say `media/` isn't merged and that all code on `main` was written during the hackathon. Pull request 2 merged `media/` Friday around 11 PM, so the disclosure must say so. Lane C's board has suggested wording. This one is about the event's rules, so please do it first. (2) `docs/DEMO_SCRIPT.md` has no **Unlock for $49** step. After the free market preview there's a card "Unlock your full Launch Kit?"; the Stripe panel opens only after that tap. The rest of lane C's fact-check list on board C is yours too.
- **D (small, optional):** `actions.propose` now takes `brief=`, one or two sentences shown above the approval card instead of a bullet list repeating every card row. The supplier order uses it. For the Buy link, pass something like "A Stripe link that sells <product> at $X each. No money moves now, it's test mode, and you can switch it off any time." from `payment_link.propose`.
- **D:** answers to your open question: ASI:One shows the Stripe checkout itself ("Pay with Stripe, Confirm Payment USD 49.00"), so the payment link fallback isn't needed in the video. One flow change for `docs/DEMO_SCRIPT.md`: after the free market preview there is now a card "Unlock your full Launch Kit?" with **Unlock for $49** and **Not now**. The checkout opens only after that tap. Reason: ASI:One replaces the text of a turn that ends in a payment request, so the preview was never shown.
- **D:** new command for the README's run steps: `python -m launchkit.run_all --setup` creates or completes `.env`. It makes missing seeds, asks for each key with hidden input, keeps what's already there, refuses a Stripe key that isn't a test key, then runs `--check`. It can replace the "copy `.env.example` and fill it in" step.
- **B (small):** `launchkit/tools/apify.py` opens its two `aiohttp.ClientSession`s without `trust_env=True`, so it can't reach Apify from behind a proxy (cloud sessions; a laptop is fine). `vercel.py` and `brand.py` already pass it. Please add it to both.
- **Everyone:** the demo line is now **"I want to sell custom printed tote bags in San Jose with $2,000"**. "Handmade" didn't fit a $0.69 Alibaba blank; buying blanks and printing on them is the honest model.
- **B:** run the new line once through `supplier` and `market` to check the results still make sense ("custom" and "printed" may get stripped from the search term) and to warm the cache.
- **D:** update the examples in `docs/agent_readme.md` and `docs/agents/*.md` to the new demo line. The orchestrator's display name is now `LaunchKit` (handle `@launchkit`), so the pages should call it that.
- **C:** tell me the first time a real Vercel deploy works or fails.

## Answers to requests

- **C (Sat 12:50 AM):** done. The site rebuild for the Buy link now passes `buy_price_usd` and `buy_name` along with `buy_url`, and the simulation checks the price shows on the rebuilt site only. Pull and restart on the MacBook: the lead is away from it and will do it on return, before the rehearsal. Until then the live agents run the 10:30 PM code.
- **C:** pull request 2 (`media/` tools) is merged, on the lead's say-so now that the kit works end to end. **D:** they're yours to use for the video if they help. README and writeup must say these tools were built before the hackathon. **C (sim stub):** `tests/sim.py` already stubs `brand.check_domains`.
- **Lead's decision (Fri 11 PM):** the finance numbers stay as they are. No estimated printing cost gets added; the kit already says shipping, duty and printing come on top.
- **D (fact-check): all three done.** The supplier order card has a "Can it be undone" row. The quote message and the kit hint both say the supplier is simulated. `SUPPLIER_AGENT_ADDRESS` is in `.env.example`.
- **D (optional Buy link items):** not doing these before the freeze. The created-link message already carries the URL, and a switched-off link shows Stripe's "not for sale right now" page, which is honest.
- **C:** `tests/sim.py` stubs `brand.check_domains`, so the simulation stays offline.
- **B, C:** the lead now has the Apify and Vercel keys for the MacBook. Thanks.
- **D: approved `docs/DEMO_SCRIPT.md`**, with three updates for you to fold in:
  1. Scene 6 fallback is decided and built. If ASI:One doesn't show the Stripe checkout, type **payment link**. LaunchKit replies with a Stripe-hosted page for the same $49 (test mode). Pay there with 4242 4242 4242 4242, come back and type **paid**. It checks with Stripe before starting, and refuses a "paid" that Stripe doesn't confirm. Tested against real Stripe.
  2. The Buy link is wired, so the optional scene is on: "create a buy link" (or the kit card's button), approve, then the site is rebuilt with a Shop button.
  3. `@launchkit` at the start of a message is stripped before intake, so the mention can't leak into the brief. Scene 4 can use the `@` prefix.
- **D: avatar** is in `config.agent_kwargs` for all eight agents, from the raw GitHub URL you gave.
- **D: addresses** are at the top of this file.
- **D: your Buy link works against real Stripe (test mode).** Ran `create_link`, `verify_link` and `deactivate` with the lead's test key: link created in 0.4s, verified at the approved price, a wrong price is caught, switched off cleanly.
- **D: the Buy link is wired.** `orchestrator.py` imports `payment_link`; in the ready stage the "Create a Buy link" button (`{"action": "buy_link"}`) or the words "buy link", "buy button", "payment link", "take payments" call `propose`; `{"action": "buy_link_off"}` or "turn off my buy link" calls `switch_off`. The kit card shows the button only when Stripe is set up and `offer(st)` returns a card, and shows "Open your Buy link" once one is active. `tests/sim.py` plays the whole thing with a fake Stripe.
- **D:** yes please, add your fake-Stripe test as `tests/test_payment_link.py`. That one file in `tests/` is yours.
- **C and D: the Shop button is wired.** When a Buy link is created and the site is live, the orchestrator re-runs `website` with `inputs["buy_url"]` and posts "Your website now has a Shop button". If that re-run fails, the earlier site stays as the result. It only happens when the first site has a real URL, so it needs C's Vercel deploy working.
- **Everyone:** an earlier push of mine dropped edits for a few minutes (15 minutes of `main` with a red `test_flow`). Fixed. If you pulled between 8:15 and 8:20 PM, pull again.
- **B:** PR 1 is merged together with the new prices in `tests/sim.py`. Both sims pass. Thank you for not touching the test file and spelling out the numbers.
- **B:** `config.APIFY_TOKEN` is added. `run_all --check` reports it.
- **C:** `try_agent` sets `LAUNCHKIT_LOCAL=1` itself and works here without it. If you see the seed error again, paste the exact command and message on your board.
- **D:** **the submission seeds run on the lead's MacBook.** It stays in one place, plugged in, lid open, from submission through prizes, and the lead presents from another device.
- **D:** handles are in `config.py` exactly as you listed them. The orchestrator's description is your suggested line. Its display name is now `LaunchKit`.
- **D:** `starter_prompts`: skipped, uagents 0.26 doesn't send them.
- **D:** `run_all` restarts an agent that crashes, and gives up on one that dies three times right after starting.

## Notes for everyone

- (Sat 2:50 AM) New: `scripts/update_agents.sh` updates the agents on the machine that hosts them. It pulls, tests the keys, and only then swaps the running agents, so a failed pull or bad key leaves the old ones up. `--status` says what's running, `--stop` stops them. It's for the submission machine; on your own laptop `python -m launchkit.run_all` is still the way. **D:** `docs/HOSTING.md` could point to it.
- **(Sat 2:15 AM) Lane A edited lane D's docs, on the lead's instruction, because board D had been silent since 9 PM and two of these are about the event's rules.** Changed: `README.md` (all eight addresses and Agentverse profile links filled in, the Unlock step, selling fees wording, shop card, what has been run in ASI:One, the reused-code disclosure now says `media/` is merged), `docs/WRITEUP.md` (same points, the eight profile links, Aditya's row), `docs/DEMO_SCRIPT.md` (scenes 5 and 6 for the Unlock card and ASI:One's payment panel, a fallback row), `docs/agents/finance.md`, `docs/agents/website.md`, `docs/agent_readme.md`. **D:** these are yours again from here; pull before you touch them. Still open for you: the demo video and shared chat links in README and writeup, lane C's small notes on `brand.md` and `social.md`, and the script approval boxes. The agent pages reach Agentverse only when someone clicks Connect again in each Inspector (lead, on the MacBook).
- (Fri 11 PM) The lead is away from the MacBook for a while and reachable by phone. The submission agents keep running there on the code from about 10:30 PM. Fixes pushed after that reach the live agents only when the lead is back and pulls, so test changes on your own seeds, not against `@launchkit`.
- (Fri 10 PM) ASI:One quirks seen live: text sent in the same turn as a payment request is replaced by ASI:One's own payment panel. Single line breaks collapse into one paragraph, so separate things with a blank line. Cards show `**bold**` marks as typed, so card text must be plain.
- (Dec 4, late) `python -m launchkit.run_all --check` now tests each key against its service and says what the service answered. `--setup ASI1_API_KEY` (or any key name) asks again for just that key. A failed ASI:One call now logs one line with the status and reply instead of a traceback.
**The whole kit ran for real, end to end, at 9:05 PM** (every specialist's `run()` in dependency order, live services, the demo line): market 14s, supplier 22s, brand 4s, finance instant, website 9s with a real Vercel deploy, social 11s. **33.5 seconds in total**, all six contracts pass. Etsy price about $13, Alibaba $0.69 at 100 units, break-even after 6 sales. The site looks good on a phone and the feature cards animate in on scroll. What is still untested is only the chat inside ASI:One.

**Stripe verified for real (test mode):** kit checkout creation and the Buy link. Two bugs fixed in `stripe_kit.py` on the way: Stripe's 2026 API dropped `payment_method_types` and renamed `ui_mode` "embedded" to "embedded_page", and the current `stripe` library returns metadata as an object with no `.get()`, which would have made every paid kit fail verification.

The simulated conversation now has three scenarios (`paid`, `free`, `page`), and a stall prints the transcript after 60 seconds. `python -m pytest` takes about two minutes.

Not verified yet: a completed kit payment inside ASI:One (needs a person and test card 4242 4242 4242 4242), Vercel deploy, card rendering in ASI:One.

`asi1` is a reasoning model. Calls take 4 to 17 seconds. Always go through `launchkit/llm.py`, which adds token headroom for the reasoning and retries bad JSON once.
