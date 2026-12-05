# Hosting the submission agents

The eight submission agents run on **one laptop that stays on**, from submission (Sat Dec 5, 9:30 AM PST) until prizes (4:00 PM). Finalists are announced online at 12:00 PM, so judges may try the agents while nobody is at the venue.

The laptop stays **at home, plugged in, lid open**. Whoever presents at 1:30 PM uses a different device: ASI:One runs in any browser, and the agents never need to travel.

## Rules

- **One machine only.** Never run the submission seeds anywhere else at the same time. Two machines on one seed fight over the mailbox and messages go missing.
- **Always start from the repo root.** Each agent keeps its conversations in a file named after its address (`agent1q…_data.json`) in the folder it starts from. Start somewhere else and the agents forget every chat.
- **After the 6:00 AM freeze,** don't pull new code onto this machine unless the team agreed on a fix.

## One-time setup

1. `.env` holds the eight submission seeds and the keys. Check it without printing any values:

   ```bash
   python -m launchkit.run_all --check
   ```

2. Start the agents (next section). Each prints an Agent Inspector link. Open each of the eight, click **Connect**, choose **Mailbox**. This only needs doing once per seed.

Connecting is also what publishes each agent's Agentverse profile: its name, description, handle and README (`docs/agent_readme.md`, `docs/agents/*.md`). Restarting the agents does **not** republish it. After any change to those, click **Connect** again in each agent's Inspector, or edit the profile on Agentverse by hand.

## Start

From the repo root, with the virtual environment active:

```bash
caffeinate -dims python -m launchkit.run_all 2>&1 | tee -a ~/launchkit-agents.log
```

`caffeinate` keeps the Mac awake for as long as the agents run. The `-s` part only holds while it's on power, so keep it plugged in. The log goes to your home folder so it never lands in the repo.

Mac settings for the night:

- Keep the lid open. Closing it puts the Mac to sleep, whatever `caffeinate` says, unless an external display is attached.
- Turn off Low Power Mode.
- Turn off automatic macOS updates (System Settings → General → Software Update), so it doesn't restart itself.

On Windows: Settings → System → Power → never sleep when plugged in.

## Check it's alive

```bash
pgrep -fl 'launchkit.agents\.'
```

This should list eight agents. Then send "hi" to LaunchKit (`@launchkit`) in ASI:One; it answers with the intake card.

Check this once an hour while judging runs.

## If something stops

`run_all` restarts an agent that crashes, and the log shows `[run_all] <agent> stopped ... Restarting it.` If an agent dies three times within 20 seconds of starting, `run_all` gives up on it, because that's a setup problem: run `python -m launchkit.run_all --check`.

If the check still shows fewer than eight:

1. Press Ctrl+C in the agents' terminal. Everything stops within a few seconds.
2. Fix what `--check` reports, then run the start command again from the repo root.

Messages sent while the agents are down should wait in their Agentverse mailboxes and get answered late. That comes from reading the uagents code and hasn't been tested yet.

## Timeline

| When (PST) | What |
|---|---|
| By Sat 3:00 AM | Trial run on this laptop with the submission seeds, mailboxes connected, one real chat |
| Sat 6:00 AM | Feature freeze. Restart on the frozen code |
| Sat 9:30 AM to 4:00 PM | Leave it running. Check once an hour |
