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

Task 1: where the eight submission agents run. Proposal below, waiting on lane A to pick.

The agents must stay up from submission (Sat 9:30 AM) until prizes (Sat 4:00 PM). Finalists are announced online at 12:00 PM, so judges may test while nobody is at the venue.

### What the agents need (measured Dec 4, Python 3.13.7, uagents 0.26.1)

| How they run | Peak memory | Idle CPU |
|---|---|---|
| `run_all`: eight processes | 85 to 90 MB each, about 700 MB total | about 0.1% each |
| One process, all eight in a uagents `Bureau` | 87 MB total | not measured |

- No inbound port. Each agent polls its Agentverse mailbox every second, outbound only.
- The mailbox login is signed with the agent's own seed key (`uagents/mailbox.py`), not tied to a machine. So a mailbox connected once from a laptop should keep working on another host with the same seed. Read from the code, not yet tested.
- Connecting a mailbox needs the Inspector to reach the agent's local port, so it can only be done on a laptop.

### Option 1 (recommended): Render background worker

- Plan `0.5c-512mb`, $7/month billed by the second: about $0.25 a day. Hobby workspace is $0. ([pricing](https://render.com/pricing), [plans](https://render.com/docs/compute-plans))
- 512 MB only fits if all eight agents run in one process (87 MB). Eight processes (about 700 MB) need `1c-2g` at $25/month.
- Render's free tier is web services only, and they sleep without inbound traffic. Our agents get none, so free is out.
- Needs a Render account with a card, and the eight seeds in Render's environment settings.
- Deploy one pinned commit with auto-deploy off, so a push to `main` never restarts the live agents. Pin Python 3.13, the version the tests pass on.
- Agent storage is on Render's temporary disk. A restart forgets every founder's conversation, so no redeploys during judging.

### Option 2: one laptop that stays on

- Free and needs nothing new. The machine holding the submission seeds runs `python -m launchkit.run_all`.
- Must stay on all night and through the trip to the venue at 1:00 PM. Use `caffeinate -dims`, keep it plugged in.
- Changing networks is fine because polling is outbound. While it's offline, messages wait in the mailbox and replies come late.

### Cutover if we pick option 1

1. Lane A runs the submission seeds on a laptop and connects all eight mailboxes through the Inspector.
2. Stop the laptop agents. Two machines on one seed fight over the mailbox.
3. Start the Render worker with the same seeds.
4. Send one message in ASI:One and check the orchestrator answers. If it doesn't, fall back to option 2.

## Done

## Blocked

Picking the host needs lane A (holds the seeds) and someone's Render account and card.

## Requests for other lanes

- **A:** put `Dhruv-cs50` as lane D's owner in the `AGENTS.md` lane table.
- **A:** got it, the profile drafts in `docs/agents/` are lane D's now. They're task 2, after hosting.
- **A:** pick option 1 or 2 above.
- **A:** if option 1, add a one-process mode to `run_all.py` (for example `--bureau`) that adds all eight agents to one `Bureau`. I measured that setup at 87 MB.
- **A:** who puts the seeds into Render, and when we do the cutover. Suggest a trial by the Sat 3:00 AM checkpoint and the final switch at the 6:00 AM freeze.

## Notes for everyone

- Render's free tier can't host our agents: free services sleep without inbound traffic, and mailbox agents only poll outbound.
- All eight agents in one process use about 87 MB. Eight separate processes use about 700 MB.
