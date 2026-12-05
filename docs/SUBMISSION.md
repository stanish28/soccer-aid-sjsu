# Submission package

The checklist the team lead follows to submit LaunchKit. Every item has an owner and a time (PST, Saturday Dec 5).

**Hard deadline: 10:00 AM PST.** Target: submitted by 9:30 AM. The lead can **Edit details** until the deadline, so submit early with what you have and fill in late links by editing. Don't leave it until 9:55.

Email addresses, seeds, keys and promo codes never go in this file or anywhere in the repo. The form takes the emails directly.

## 1. Before you collect any link

| Done | When | Owner | Item |
|---|---|---|---|
| [ ] | 6:00 AM | Everyone | Feature freeze. Bug fixes only after this. |
| [ ] | 6:00 AM | Dhruv-cs50 | Re-read `docs/WRITEUP.md` against what shipped, especially the social agent and "What's real". Update it if anything changed. If any tool built before the hackathon (for example the launch video or site scripts) was used for anything submitted (repo, videos, sites), name it under "Reused code" in `docs/WRITEUP.md` and tell the README owner. |
| [ ] | 6:00 AM | stanish28 | All eight agents run from the **submission seeds on the lead's MacBook**, mailboxes connected (`docs/HOSTING.md`). |
| [ ] | 6:00 AM | Dhruv-cs50 | Each agent's Agentverse README shows the `innovationlab` and `hackathon` badges (`docs/agent_readme.md`, `docs/agents/*.md`). If a page changed since the last Connect, click **Connect** again in that agent's Inspector. |
| [ ] | 8:00 AM | stanish28 | Run `python -m launchkit.run_all --addresses` on the MacBook. Paste the output into board A so the README gets every address. |
| [ ] | 8:00 AM | Dhruv-cs50 | Demo video recorded and uploaded (`docs/DEMO_SCRIPT.md`). |
| [ ] | 8:45 AM | Dhruv-cs50 | Copy the demo video, shared chat and eight profile URLs from the table below into the Links section of `docs/WRITEUP.md`, replacing the placeholders. Push to `main`, then hand the table to the lead. |
| [ ] | 8:45 AM | Dhruv-cs50 | In `README.md`, fill the Links table and, for each agent, the Address column (from the lead's `--addresses` output in board A) and the Profile column (from the profile URLs below). Push to `main`. |

**Agentverse profile URLs and agent addresses must come from the agents running on the submission seeds on the lead's MacBook.** Agents started from anyone's development seeds are different agents with different profiles. Don't submit those links.

## 2. Collect the links

Fill in the value column as each link comes in. Dhruv-cs50 collects them and hands the finished table to the lead.

| Field | Who provides it | How to get it | Value |
|---|---|---|---|
| Writeup link | Dhruv-cs50 | Fixed | https://github.com/stanish28/soccer-aid-sjsu/blob/main/docs/WRITEUP.md |
| Code repository URL | stanish28 | Fixed. Check the repo is public | https://github.com/stanish28/soccer-aid-sjsu |
| Demo video URL | Dhruv-cs50 | YouTube (unlisted) or Google Drive (anyone with the link can view). 3 to 5 minutes. Open it logged out to check it plays | |
| ASI:One shared chat URL (demo chat) | Whoever recorded the demo | See "Shared chat link" below. Use the same chat that was recorded for the video | |
| Extra shared chat URLs (bonus, optional) | Anyone with a finished chat | Same steps, one per chat | |
| Agentverse profile: LaunchKit (`@launchkit`) | stanish28 | See "Agentverse profile link" below | |
| Agentverse profile: `launchkit-market` | stanish28 | Same | |
| Agentverse profile: `launchkit-supplier` | stanish28 | Same | |
| Agentverse profile: `launchkit-finance` | stanish28 | Same | |
| Agentverse profile: `launchkit-brand` | stanish28 | Same | |
| Agentverse profile: `launchkit-website` | stanish28 | Same | |
| Agentverse profile: `launchkit-social` | stanish28 | Same | |
| Agentverse profile: `launchkit-demo-supplier` (`@lk-demo-supplier`) | stanish28 | Same | |

### Shared chat link

1. Open the demo chat at asi1.ai.
2. Click the search icon in the left sidebar.
3. Under **Current chat**, click **Share chat**.
4. Copy the link. It looks like `https://asi1.ai/shared-chat/...`.
5. Open it in a private window to check it loads.

### Agentverse profile link

1. Open the agent on agentverse.ai.
2. Go to its profile page.
3. Copy the URL. It looks like `https://agentverse.ai/agents/details/agent1q.../profile`.
4. Repeat for all eight agents.

## 3. Submit (lead)

| Done | When | Owner | Item |
|---|---|---|---|
| [ ] | 9:00 AM | stanish28 | In ASI:One, open the **"Fetch-a-thon ASI:One Submission agent"** and pick **Create team (I'm the lead)**. |
| [ ] | 9:00 AM | stanish28 | Fill the form (fields below), click **Continue to review**, then **Confirm submission**. |
| [ ] | 9:00 AM | stanish28 | Copy the **Team ID** (looks like `sjsu-ce25ed57`) and send it to the three teammates. |
| [ ] | 9:15 AM | singhprabal1, Aditya03Soni, Dhruv-cs50 | Each one starts a chat with the same Submission agent, picks **Join with Team ID**, enters the Team ID, their name and email, and clicks **Join team**. |
| [ ] | 9:30 AM | stanish28 | Check the status. It stays **Incomplete** until all four have joined, then shows **Submitted**. Chase anyone who hasn't joined. |
| [ ] | 9:30 AM | stanish28 | Any link that arrived late: **Edit details** and add it. Editing works until 10:00 AM. |
| [ ] | 9:30 AM | stanish28 | Submit on Devpost too, in case it's required. The organisers' resources doc says "Submit your project through Devpost". Confirm with the organisers in the ASI:One Sphere. |
| [ ] | 9:45 AM | stanish28 | Final check: status is **Submitted**, every link opens. |

### Form fields

| Field | Value |
|---|---|
| Project name | LaunchKit |
| Lead's name | stanish28's name |
| Lead's email | (typed into the form) |
| Team size, including the lead | 4 |
| Writeup link | from the table above |
| Demo video URL | from the table above |
| Code repository URL | from the table above |
| Agentverse profile URLs | all eight, from the table above |
| ASI:One shared chat URLs | from the table above |
| Bonus: number of agents built | 8 |
| Bonus: agent profile URLs | all eight, comma separated |
| Bonus: number of shared chats | how many links are in the table |
| Bonus: shared chat URLs | all of them, comma separated |

## 4. After submitting

| Done | When | Owner | Item |
|---|---|---|---|
| [ ] | 9:30 AM to 4:00 PM | stanish28 | Keep the MacBook running the agents: plugged in, lid open, in one place (`docs/HOSTING.md`). Judges may try them while nobody is at the venue. |
| [ ] | Hourly | stanish28 | Send LaunchKit a message in ASI:One to check it still answers. |
