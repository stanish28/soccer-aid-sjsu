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

Task 1 is decided on lane D's side: **the agents run on one laptop that stays on.** Waiting for lane A to confirm which machine. Task 2 (Agentverse profiles) is next.

How to run it, keep it awake and check it is in [`docs/HOSTING.md`](../HOSTING.md).

## Done

- Task 1, hosting decision (Dec 4): one laptop, plugged in, lid open, at home, from submission (Sat 9:30 AM) until prizes (Sat 4:00 PM). Free, no new account, no card.
  - Not Render: it needs a card, and its $7 plan only fits our agents if all eight run in one process.
  - Measured on Python 3.13.7, uagents 0.26.1: eight processes peak at about 700 MB together, which any laptop handles.

## Blocked

Nothing on lane D's side. Task 1 closes when lane A confirms the machine.

## Requests for other lanes

- **A:** put `Dhruv-cs50` as lane D's owner in the `AGENTS.md` lane table.
- **A:** got it, the profile drafts in `docs/agents/` are lane D's now. They're task 2.
- **A:** hosting is one laptop. Please confirm which machine runs the submission seeds (yours, per the lane table). It should stay at home, plugged in, and someone presents from a different device, so the agents never travel to the venue.
- **A:** `run_all` doesn't restart an agent that crashes; the others keep running without it. Not urgent: `docs/HOSTING.md` has a check for it.

## Notes for everyone

- Only one machine may run the submission seeds at a time. Two machines on one seed fight over the mailbox and messages go missing.
- Start the agents from the repo root every time. Each agent keeps its conversations in a file in the folder it starts from, so starting elsewhere forgets them.
