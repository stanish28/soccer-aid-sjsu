# Demo video script

The judged demo for SJSU Fetch-a-thon 2026: **one real ASI:One chat with LaunchKit, from the first message to a confirmed supplier order**, in about 4 minutes 30 seconds (the limit is 3 to 5 minutes).

- **Script approved by the team:** by Sat 5:00 AM. Nothing gets recorded before that (`docs/PLAYBOOK.md`, rules).
- **Recorded:** by Sat 8:00 AM, from the same chat whose share link goes in the submission.
- **Who:** one person drives the chat and records the screen. The voiceover can be recorded live or added after.

## Team approval

Don't edit this file to approve (it's lane D's, and several people editing one file at once is how conflict markers reach `main`). Instead, write "approved `docs/DEMO_SCRIPT.md`", or the changes you want, in your own board file under Requests for lane D. Lane D ticks the boxes below as the approvals come in.

- [x] Lane A (board A, with the scene 6 fallback and the `@` prefix fix folded in)
- [x] Lane B (board B, with the scene 7 wording folded in)
- [x] Lane C (board C, with the scene 7 line and the scene 8 scroll folded in)
- [ ] Lane D

## Rules for this video

- **Only real behaviour.** Every result on screen comes from the live agents. The voiceover reads numbers off the screen; it never adds its own.
- **Anything not built is "next".** If a scene's feature isn't working by the 6:00 AM freeze, cut the scene and mention it once in the close as coming next.
- **Waiting can be cut, not faked.** Jump past long waits and show a small "skipped ahead N seconds" caption, so nobody thinks it was faster than it is.
- **No secrets on screen.** No `.env`, no Stripe dashboard keys, no terminal lines that print a key. `run_all` logs don't print keys, but check before recording.
- **The Demo Supplier is always called simulated.** It says so in its name; the voiceover says it too.

## The founder

> "I want to sell custom printed tote bags in San Jose, CA with $2,000"

Same line as the demo persona in `AGENTS.md`. Type it exactly, so the agents' cached research (Apify results are kept for 72 hours) makes the recorded run fast.

## Scenes

Times are targets. Words in angle brackets, like `<price>`, are read off the screen during the take.

| # | Time | On screen | You do | Voiceover |
|---|---|---|---|---|
| 1 | 0:00–0:15 | ASI:One, empty chat | Nothing yet | "This is LaunchKit, a team of Fetch.ai agents that takes one person from an idea to a researched, priced, branded side hustle with a website, inside one ASI:One chat." |
| 2 | 0:15–0:35 | Same | Nothing | "Starting a side hustle means finding out who already sells it, finding a supplier, working out whether the numbers add up, and building a brand and a website. LaunchKit does that work and asks before it spends anything." |
| 3 | 0:35–0:55 | LaunchKit's Agentverse profile: name, `@launchkit`, README with both badges. Scroll to "The team behind it" | Open the profile, scroll slowly | "LaunchKit is registered on Agentverse with the Agent Chat Protocol, so any ASI:One user can reach it. Behind it are seven specialist agents: market, supplier, finance, brand, website, social, and a simulated supplier." |
| 4 | 0:55–1:20 | ASI:One chat. The review card: Selling, Where, Budget, Channel | Type `@launchkit I want to sell custom printed tote bags in San Jose, CA with $2,000`, send. Click **Yes, start** | "I tell it what I want to sell, where and my budget. It reads that into a brief and asks me to confirm before doing anything." |
| 5 | 1:20–1:45 | "Free preview of your market: …" with Etsy price, local shops, demand line. Under it the card "Unlock your full Launch Kit?" | Wait for it (under 30 s). Read the preview, then click **Unlock for $49** | "First a free preview: shops near San Jose from Google Maps, what totes sell for on Etsy, `<price>`, and whether they're selling right now. I only pay if I want the rest." |
| 6 | 1:45–2:05 | ASI:One's payment panel: "Pay with Stripe, 49.00 USD" | Click **Confirm Payment**. Pay with test card 4242 4242 4242 4242, any future date, any CVC | "The full Launch Kit is $49, paid through Fetch's Agent Payment Protocol with Stripe. This is test mode, so no real money moves." |
| 7 | 2:05–2:30 | Results landing one by one: Suppliers, Finances, Brand, Website, Social kit. Optionally a few seconds of the `run_all` terminal showing each agent picking up its job | Wait. Cut long gaps with a "skipped ahead" caption | "Now the orchestrator hands the brief to the specialists. Suppliers come from real Alibaba listings: `<supplier>` at `<unit cost>` a unit, minimum `<moq>`, the factory price before shipping and printing. Finance works out the margin after Etsy's fees and the break-even: `<break-even>` sales. The brand agent names it `<brand>` and checks which .com names are still unregistered. The social agent writes a bio and three launch posts with sign-up links." |
| 8 | 2:30–2:45 | The Launch Kit card, then the live website on a phone-sized window | Click **Open your website**. Scroll the site slowly from top to bottom so the motion shows | "Then it writes and publishes a one-page site for the brand, live at a real link." |
| 9 | 2:45–3:30 | "Asking the supplier's agent for a quote…", the quote and the counter, then the approval card | Click **Get a supplier quote**. Read the card. Click **Approve and pay deposit** | "Now it orders stock. It asks a supplier's agent for a quote and counters once. This supplier is a simulated demo agent, standing in for a real factory's agent. Before any money moves I get an approval card: amount, who gets it, and that it's test funds. One approval, one action." |
| 10 | 3:30–3:45 | "Order confirmed by Demo Supplier (simulated): reference PO-…" | Wait | "The purchase order goes agent to agent, the deposit is paid over the Payment Protocol, and the supplier confirms the order with a reference and a ship date." |
| 11 | 3:45–4:05 | The Buy link approval card (Product, Price, Payments go to, Money moved now, Can it be undone, Mode), then "Your Buy link is live: …", then "Your website now has a Shop button that opens your Buy link: …", then the site and Stripe's test checkout | Type `create a buy link` (or click **Create a Buy link** on the kit card). Read the card. Click **Approve and create link**. Wait for the Shop button message, open the site, click **Shop `<brand>`** | "Now I want to sell. It makes a Stripe Buy link for `<product>` at `<price>`, and again asks first: the money goes to LaunchKit's Stripe test account, nothing moves now, and I can switch it off any time. Once I approve, it rebuilds my site with a Shop button that opens Stripe's checkout, in test mode with card 4242." |
| 12 | 4:05–4:20 | The action log | Click **What have you done so far?** | "Everything it did on my behalf is logged, with whether I approved it." |
| 13 | 4:20–4:40 | LaunchKit's Agentverse profile again, or a title card | Nothing | "LaunchKit: one person, one chat, a side hustle ready to sell, and nothing spent without your say. Built at SJSU Fetch-a-thon 2026." |

## Before you record

- [ ] Agents running on the lead's MacBook (`docs/HOSTING.md`), eight of them in `pgrep -fl 'launchkit.agents\.'`.
- [ ] All mailboxes connected, and the profiles published after the last README change (Connect again if in doubt).
- [ ] One full rehearsal of the exact founder line, start to finish. It warms the research cache and shows which scenes work. In the rehearsal, also check:
  - Does the review card show the product as "custom printed tote bags"? LaunchKit strips a leading `@launchkit` before reading the brief, so the `@` prefix is safe; this just confirms it.
  - Do button taps work? Card taps arrive as clean selections only on a direct @mention; through ASI:One's planner they can arrive as prose. If a tap doesn't do anything, type the reply instead ("yes", "approve", "get a supplier quote") and use typing in the take.
- [ ] Start the recorded chat fresh: say **restart** to LaunchKit, or open a new ASI:One chat.
- [ ] Browser: one window, zoom 110 to 125%, bookmarks bar hidden, other tabs closed, notifications off (Do Not Disturb).
- [ ] Nothing secret visible: no `.env`, no Stripe dashboard, no terminal history with keys.
- [ ] Stripe in test mode, test card ready: 4242 4242 4242 4242.

## Recording

- **Mac:** QuickTime Player → File → New Screen Recording, or OBS. Record the browser window at 1080p or higher.
- **Voiceover:** read it live while clicking, or record the screen silently and add the voice after. A second take of only the voice is easier to get right.
- **Captions:** add the "skipped ahead N seconds" captions in the editor, plus one caption in scene 6 saying "Stripe test mode, no real money".
- **Length check:** 3:00 minimum, 5:00 maximum. Aim for 4:30.
- **Upload:** YouTube (unlisted) or Google Drive (anyone with the link can view). Paste the link into board D.
- **One person watches it all the way through** with sound before it's submitted.

## If a scene breaks

| Scene | What could go wrong | What to do |
|---|---|---|
| 4 | The intake or review card doesn't render | The text version arrives in the same message. Reply **yes** in text |
| 5 | The market preview times out | It says the part didn't finish and still offers the kit. Show that honestly, or rerun after a minute (results are cached once they succeed) |
| 5 | The **Unlock for $49** tap does nothing | Type **unlock** instead |
| 6 | ASI:One doesn't show the Stripe checkout | Type **payment link**. LaunchKit replies with a Stripe-hosted page for the same $49 (test mode). Pay there with 4242 4242 4242 4242, come back and type **paid**. It checks with Stripe before starting, and refuses a "paid" Stripe doesn't confirm. Show this on camera instead; never fake a payment screen |
| 7 | A specialist times out after 2 minutes | The kit arrives without that part and says so. Keep it in; it shows the agents are reliable, not magic |
| 8 | The website isn't online (Vercel) | Skip scene 8. Say "the site is written; publishing it is next" in the close |
| 9 | No supplier quote arrives | Check the Demo Supplier agent is running. Rerun **get a supplier quote** |
| 11 | No Buy link card, "I couldn't create the Buy link", or "I couldn't add the Shop button" | No card means Stripe isn't set up or the kit has no price; a failed link can be retried with **create a buy link**. If the Shop button didn't land, open the Buy link from the chat instead. If it still fails, cut the scene and mention it once in the close as coming next |
| Any | Something breaks mid-take | Stop, say **restart**, record again. Use the rehearsal recording as the backup |

## After recording

- [ ] Share the chat in ASI:One: search icon → Current chat → **Share chat**. Put the link in board D.
- [ ] Upload the video and put the link in board D.
- [ ] Hand both to lane A for the submission by 9:30 AM.
