# AGENTS.md

Shared instructions for every coding agent on this repo (Claude Code, Cursor, Codex, Copilot). Four teammates work here in parallel, each with their own agent. `CLAUDE.md` imports this file, so Claude Code loads it at the start of every session. Read all of it before changing anything.

## What we are building

**LaunchKit**: a team of Fetch.ai agents that takes one person from "I want to sell tote bags" to a researched, priced, branded side hustle with a website online, inside one ASI:One chat. Entry for SJSU Fetch-a-thon 2026.

**Submission deadline: Saturday Dec 5, 10:00 AM PST.** The venue closes at 5:00 PM, which is not the deadline. Feature freeze is 6:00 AM.

The pitch is a consumer one: **one person, a side hustle, under $2,000**. The judges asked for consumer and end to end, not business tooling. Demo persona: "I want to sell custom printed tote bags in San Jose with $2,000."

How it runs, how to test it and the file layout are in `README.md`. Tools and the submission checklist are in `docs/PLAYBOOK.md`.

## Right now: the morning plan (Saturday Dec 5, PST)

**The product is built and has run end to end in real ASI:One. Don't start new features.** What's left is the video, the shared chats and the submission. Tell your human their job from this table as soon as your session starts.

The live agents run on the lead's MacBook, but **anyone can chat with `@launchkit` from their own ASI:One account, on their own laptop**. Each person's chat is separate.

| Who | Job | By |
|---|---|---|
| stanish28 (lead) | Create the team in the Submission Agent and send the Team ID to the group | Overnight |
| stanish28 (lead) | On the MacBook: `git pull`, then `bash scripts/update_agents.sh` (checks the keys, restarts the agents on the new code, keeps the Mac awake, opens the eight Inspector pages). Click Connect in each. Post "agents updated" in the group chat | 6:15 AM |
| Aditya03Soni (backup: Dhruv-cs50) | Record the demo video from your own laptop and ASI:One account, after "agents updated": one rehearsal, then the take, following `docs/DEMO_SCRIPT.md`. Upload it, share the recorded chat, post both links in the group chat and on your board | 8:00 AM |
| singhprabal1 | After "agents updated": run one full chat with a different product (candles, mugs, hoodies or stickers) and share it. Extra shared chats count as bonus. Ask the organisers in the ASI:One Sphere whether Devpost is also required | 8:00 AM |
| Dhruv-cs50 | One last read of `README.md` and `docs/WRITEUP.md` against the product. If free, a second bonus chat, or split the video with Aditya | 8:30 AM |
| Lane A's session | Put the video and shared chat links into `README.md` and `docs/WRITEUP.md` as soon as they're on a board | 8:45 AM |
| Everyone but the lead | Join with the Team ID in the Submission Agent | 9:15 AM |
| stanish28 (lead) | Edit details: add the video and the shared chats. Check the status says Submitted | 9:30 AM |

- If "agents updated" hasn't come by 7:00 AM, record anyway. The live agents then show the 10:30 PM flow (no Unlock card, a long block of text above the kit card), which works.
- Test payments: card 4242 4242 4242 4242, any future date, any CVC. No real money moves.
- How to share a chat and what the form needs: `docs/SUBMISSION.md`.
- If the group chat says something different from this table, go by the group chat.

## Lanes

One lane per person. A lane owns its files. **Edit only your lane's files.**

| Lane | Owner | Owns | Job |
|---|---|---|---|
| **A: Orchestrator and core** | stanish28 (team lead) | `launchkit/agents/orchestrator.py`, `launchkit/{models,config,cards,actions,state,intake,llm,worker,run_all,try_agent}.py`, `launchkit/tools/stripe_kit.py`, `tests/`, `AGENTS.md` | The chat flow, approvals, both payment flows, wiring other lanes' work in. Runs the submission agents and creates the team in the Submission Agent |
| **B: Research** | singhprabal1 | `launchkit/agents/market.py`, `launchkit/agents/supplier.py`, `launchkit/agents/demo_supplier.py`, new `launchkit/tools/apify.py` | Real competitors and price for the market preview. Real suppliers with unit cost and minimum order |
| **C: Brand, site, social** | Aditya03Soni | `launchkit/agents/brand.py`, `launchkit/agents/website.py`, `launchkit/agents/social.py`, `launchkit/agents/finance.py`, `launchkit/tools/vercel.py`, new `launchkit/templates/` | Brand names that are good, a site that looks good and goes live on Vercel, the social starter kit |
| **D: Actions and shipping** | Dhruv-cs50 | new files in `launchkit/tools/`, deploy config (`render.yaml`, `Procfile`), `README.md`, `docs/` except `docs/board/` | Hosting the agents, Agentverse profiles, one action tool, README addresses, demo video, writeup, submission package |

Tasks for each lane, in order, are in `docs/board/<lane>.md`.

### Files everyone touches

- `requirements.txt` and `.env.example`: add your own lines only, in the same commit as the code that needs them. Never reorder or reformat.
- Anything else outside your lane: don't edit it. Write the change you need under **Requests** in your board file and have your human tell the owner.

## How the agents coordinate

Coding agents can't message each other. Everything goes through git.

1. **Before you start, and before every push:** `git pull --rebase origin main`, then read every file in `docs/board/`.
2. **Your board file is your voice.** `docs/board/<your lane>.md` holds what you're doing now, what's done, what's blocked, and requests for other lanes. Edit only your own. Update it in the same push as the work it describes.
3. **Check for requests addressed to your lane** in the other three board files every time you pull. Answer in your own file.
4. **Ship to `main` in small pieces, at least once an hour.** `main` must always run. If your session can only push to its own branch, open a pull request straight away and have your human tell the lead. Work that sits on a branch is invisible to the other three.
5. **Before every push:** `python -m pytest tests/test_units.py` (one second). **Before pushing a change another agent consumes:** `python -m pytest` (about two minutes, plays three whole conversations).
6. Something everyone needs to know (an API quirk, a decision) goes under **Notes for everyone** in your own board file. **Only lane A edits `AGENTS.md`**, and copies the notes that matter into **Decisions and notes** below. Three people appending to this file at once put merge conflict markers on `main`, so this is now a hard rule.
7. **Never commit a file that contains `<<<<<<<`, `=======` or `>>>>>>>` lines.** If a pull or a stash leaves those in a file, fix the file first.

## The contract between agents

This is what lets four people build without talking.

- A specialist is one function: `async def run(ctx, brief, inputs) -> (summary, data)` in its file under `launchkit/agents/`.
  - `brief` has `idea`, `product`, `location`, `budget_usd`, `sales_channel`.
  - `inputs` has the `data` of the agents it waits for. Finance gets `market` and `supplier`. Website and social get `brand`.
  - `summary` is one or two sentences the founder reads in chat. `data` is what other agents read.
- The keys each agent's `data` must have are in `CONTRACT` in `launchkit/models.py`. Extra keys are fine. **Never rename or drop a contract key.** If you need a contract change, request it from lane A.
- Nothing real to return? **Raise.** The orchestrator tells the founder that part didn't finish and carries on. Never return invented competitors, suppliers, prices, reviews or handles.
- You have about 115 seconds per task. Slower than that counts as a timeout.
- Test your agent alone, with your real keys, no other agents running:

```bash
python -m launchkit.try_agent supplier "custom printed tote bags" "San Jose, CA" 2000
```

- An action tool (anything that costs money, signs, files or registers something) goes through the gate in `launchkit/actions.py`: register `@actions.executor("kind")`, and the chat trigger calls `actions.propose(...)` with the rows for the approval card. Lane D writes the tool and the executor; lane A adds the chat trigger. Start every tool with `config.require_test_mode("provider")`.

## Rules

- **Never commit `.env`, API keys, seeds or the organisers' promo codes.** This repo is public.
- **Seeds.** A seed decides an agent's address. While developing, use your own eight seeds in your own `.env`. The submission seeds run on **one machine only** (lane A decides which). Two machines running the same seed fight over the same mailbox and messages go missing.
- **Test mode only.** `LIVE_MODE=false` stays. Stripe test keys, sandbox endpoints, test funds.
- **No money moves without an approval card** showing the amount, the recipient and whether it can be undone. One approval, one action.
- **Never ask for or store** an SSN, ITIN, bank login, card number or password in chat. Use hosted links.
- **No bot sign-ups** on Instagram, TikTok or X. Hand the founder a link.
- The Demo Supplier stays labelled as simulated everywhere it appears.
- Read secrets with `os.getenv` through `launchkit/config.py`. The ASI:One key is `ASI1_API_KEY`.
- Check your `.env` with `python -m launchkit.run_all --check`. It prints what is set and what is missing, never the values.
- Replies go to a chat UI: short, plain text or light markdown. Every card also sends plain text.
- Prefer working and demoable over complete.

## Checkpoints (PST)

| When | What must be true |
|---|---|
| Fri 9:30 PM | A: one real chat through the orchestrator in ASI:One. B: market and supplier pass `try_agent` with real data. C: brand and website pass `try_agent` with real keys, site live. D: hosting chosen, team created in the Submission Agent |
| Sat 12:00 AM | The whole kit runs end to end in ASI:One with real data |
| Sat 3:00 AM | Supplier order and one action tool work in ASI:One. First shared chat saved |
| Sat 6:00 AM | **Feature freeze.** Bug fixes only |
| Sat 8:00 AM | Demo video recorded, README has every agent's address |
| Sat 9:30 AM | Submitted, every teammate joined with the Team ID, status shows Submitted |

## Decisions and notes

Newest first. One line each, with the date.

- 2026-12-04, 11 PM: Lane C's `media/` tools (launch video, site checks) are merged. They were built before the hackathon, which the organisers allow; README and writeup must say so. The finance numbers stay as they are (lead's call): no estimated printing cost.
- 2026-12-04, 9:47 PM: The whole kit ran end to end in real ASI:One on the submission agents, including the $49 Stripe test checkout inside the chat. ASI:One quirks: text sent in the same turn as a payment request gets replaced by its payment panel (so the checkout is now its own step after an **Unlock for $49** card), single line breaks collapse (use a blank line), and cards show `**` as typed (keep card text plain).
- 2026-12-05: The organisers said in person that teams may use tools they built before the hackathon, so the launch video and site scripts from another repo are allowed. Say which parts are reused in the README and writeup. The scope call (only after the core kit works end to end) is still lane A's.
- 2026-12-04: Demo line changed to "custom printed tote bags". Real supplier data prices a blank tote at $0.69, which isn't a handmade bag.
- 2026-12-04: Hosting decided (lane D): the submission agents run on one laptop that stays on, plugged in, lid open, in one place, from submission until 4:00 PM Saturday. That laptop is the lead's MacBook. Runbook in `docs/HOSTING.md`.
- 2026-12-04 (lane D): Agentverse profiles (name, description, handle, README) are published only when someone clicks Connect in an agent's Inspector, not on restart. After changing them, click Connect again on each agent.
- 2026-12-04: Pitch locked: one person, a side hustle, under $2,000. Demo: tote bags in San Jose with $2,000.
- 2026-12-04: The submission deadline is 10:00 AM PST Saturday (event schedule). An earlier version of this file said 5:00 PM, which is when the venue closes.
- 2026-12-04: Product decided: LaunchKit, a side hustle launcher. The starter `agent.py` and `brain.py` are gone; the code lives in `launchkit/`.
- 2026-12-04: `uagents` 0.26 installs and runs. Each agent's mailbox needs connecting once through its Inspector link, by a person, in a browser.
