# Playbook: tools, websites and launch videos

How we build, test and submit our SJSU Fetch-a-thon 2026 entry. It covers every tool we use, how the Fetch.ai agent side works, how the websites and launch videos are made, and what goes into the submission.

**Submissions close at 5:00 PM PST on Saturday, Dec 5, 2026.** Get the agent working in ASI:One first, then save at least 1.5 hours for the submission package.

Sources: [HackPack](https://www.fetch.ai/events/hackathons/sjsu-fetch-a-thon-2026-lwmhcc0qbwrsaef/hackpack) · [organisers' resources doc](https://docs.google.com/document/d/1SuZoVLABs4H6hfuOjoiO6jZBKd74EB5HkYSN7LPH3iw) · [submission doc](https://docs.google.com/document/d/1lMuekQIzmhLzGKai-Qb5j0zrsqhHTKh_mOY6f4ymifQ) · [event page](https://luma.com/fetch-mldq) · [uAgents ASI:One example](https://uagents.fetch.ai/docs/examples/asi-1)

---

## 1. The hackathon brief

SJSU Fetch-a-thon 2026 ("The Personal Agent Hackathon") runs Dec 4, 2:00 PM to Dec 5, 5:00 PM PST at Boccardo Business Center (BBC), Building 106. There is one track: **build an AI agent that gets hired**. That means an agent or multi-agent system that solves a real problem and takes real actions (tools, multi-step plans, other agents), not just chat.

The judged product is the agent working **inside ASI:One**. The main user workflow must happen entirely in an ASI:One chat, with no custom frontend. A website and a launch video can show it off, but the agent has to do the work.

### Must-haves for prize eligibility

1. At least one agent registered on Agentverse.
2. The Agent Chat Protocol implemented.
3. Discoverable and usable through ASI:One.
4. Solves a clearly defined real-world problem.
5. Real tool execution or multi-agent orchestration.
6. Main workflow completed entirely in an ASI:One conversation.
7. Public GitHub repo with clear run and test instructions.

### Judging

| Criterion | Weight | What it rewards |
|---|---|---|
| Real-world impact and hireability | 30% | A real problem someone would pay an agent to solve |
| Functionality and technical implementation | 25% | It works, end to end |
| Use of Fetch.ai technology | 20% | Agentverse, chat protocol, ASI:One workflow; extra credit for Payment Protocol, multi-agent, Interactive Cards |
| User experience and presentation | 15% | Clear flow, good demo |
| Innovation and creativity | 10% | A fresh idea |

### Deliverables

- A submission through the ASI:One **Fetch-a-thon Submission agent**. The team lead creates the team and gets a Team ID.
- A **demo video, 3 to 5 minutes**, of the agent doing its main task inside ASI:One.
- A **public GitHub repo** whose README lists each agent's name and address, the extra resources needed to run it, and these two badges:
  `![tag:innovationlab](https://img.shields.io/badge/innovationlab-3D8BD3)` and `![tag:hackathon](https://img.shields.io/badge/hackathon-5F43F1)`.
- A **writeup link**: what it does and who it's for.
- **Agentverse profile URLs** and **ASI:One shared-chat URLs**. More agents and more shared chats earn bonus points.

Prizes for Best Use of Fetch.ai are $750, $500 and $250. The organisers handed out promo codes for ASI:One Pro and Agentverse Pro in their resources doc; we keep them out of this public repo. Agentverse Pro is only needed for more than 8 agents. Team chat is in ASI:One spheres.

---

## 2. Tools

Everything below is free, except where the cost column says otherwise. **`./setup.sh` installs every tool marked `setup.sh`** (`./setup.sh --extras` for the optional ones); you only install Python, Node and FFmpeg yourself and sign up for the accounts.

| Tool | What it's for | Install or get it | Cost |
|---|---|---|---|
| Python 3.10+ | Runs the agents | [python.org](https://python.org) | Free |
| uAgents 0.26.1 (includes uagents-core) | Agent framework and the chat protocol | `setup.sh` (`requirements.txt`) | Free |
| OpenAI Python SDK | Talks to ASI:One's model through its OpenAI-compatible API (`https://api.asi1.ai/v1`, model `asi1`) | `setup.sh` (`requirements.txt`) | Free |
| ASI:One account + API key | Where users chat with the agent; also the model | [asi1.ai](https://asi1.ai) | Free; Pro with the organisers' code |
| Agentverse account | Registers and hosts the agent's profile and mailbox | [agentverse.ai](https://agentverse.ai) | Free up to 8 agents |
| Node.js 22+ | Site templates, recording scripts, HyperFrames | [nodejs.org](https://nodejs.org) | Free |
| Playwright + Chromium | Screenshots the site, records the video frames | `setup.sh` (`media/package.json` + Chromium) | Free |
| FFmpeg 6.1+ | Encodes video, adds music, sets loudness | Bundled for the `media/` scripts by `setup.sh`; install it yourself for plain `ffmpeg` commands: `brew install ffmpeg` / `sudo apt install ffmpeg` | Free |
| ffmpeg-skill | Tested FFmpeg tools for Claude Code: cut, captions, 9:16, loudness, platform checks | `setup.sh` (`media/package.json`; `npm run check-video`). `npx ffmpeg-skill` also gives your coding agent its editing tools | Free |
| GSAP 3, three.js, Lenis | Animation, 3D and smooth scroll on the generated sites | `setup.sh` (`media/package.json`) | Free |
| `media/` tools | Render a page to MP4, fit music to the beat, record a reel of a live site, check a site | `setup.sh` (see [media/README.md](../media/README.md)) | Free |
| Vercel CLI | Publishes each generated site and returns a live URL | No install: `npx vercel@68 deploy --prod` (logs in the first time) | Free hobby plan |
| GitHub | Public repo (required); GitHub Pages as a backup host | [github.com](https://github.com) | Free |
| HyperFrames (optional) | Title and end cards for the launch video | `setup.sh` (`media/package.json`; `node scripts/hf.js`) | Free |
| faster-whisper (optional) | Captions from a voiceover | `setup.sh --extras` (`requirements-media.txt`) | Free |
| earshot (optional) | Checks music sync and loudness | `setup.sh --extras` (needs [uv](https://docs.astral.sh/uv/)); then `earshot doctor --fetch` once (~1.1 GB) | Free |
| Licensed music | Background track for the launch video | Kevin MacLeod ([incompetech](https://incompetech.com), CC BY 4.0) or [Pixabay](https://pixabay.com/music/) | Free, credit line required |
| Screen recorder | The 3 to 5 minute demo of the ASI:One chat | QuickTime (Mac) or OBS | Free |
| Claude Code (or another coding agent) | Writes and tests all of the above with you | See [AGENTS.md](../AGENTS.md) | Your plan |

> **Where the tools are:** the video and site tools are in [`media/`](../media/README.md): `scripts/render.js` (page to MP4), `scripts/music.js` (fit music to the beat), `scripts/screenshot.js`, `reels/record.js` (record a live page as a reel) and `sites/check.mjs` (check a site before publishing). All commands below run from inside `media/`. There are no website templates with `{{slots}}` yet; build the first one in `media/sites/` and claim that on the Team board in `AGENTS.md`.

---

## 3. How the Fetch.ai side works

Each agent is a small Python program built with uAgents. It speaks the **Agent Chat Protocol**, registers on **Agentverse** through a mailbox, and users reach it by chatting in **ASI:One**.

In this repo, `agent.py` already does the protocol part. Put the behavior in `brain.respond()`. To use ASI:One's model there:

```python
# brain.py
import os
from openai import AsyncOpenAI

llm = AsyncOpenAI(base_url="https://api.asi1.ai/v1", api_key=os.environ["ASI_ONE_API_KEY"])

async def respond(text: str, sender: str) -> str:
    result = await llm.chat.completions.create(
        model="asi1",
        messages=[{"role": "system", "content": "You are ..."},
                  {"role": "user", "content": text}],
    )
    return result.choices[0].message.content
```

`openai` is already in `requirements.txt` and `ASI_ONE_API_KEY` in `.env.example`. Keep the seed phrase and API key in `.env`, never in the repo.

### Registering and testing

1. Run the agent: `python agent.py`. The log prints its address (`agent1…`) and an "Agent inspector" link.
2. Open the inspector, click **Connect**, choose **Mailbox**. The log shows "Successfully registered as mailbox agent in Agentverse".
3. In **Agent Profile** on Agentverse, set the name, handle and description, and put it under **Innovation Lab**.
4. Click **Chat with Agent** to open it in ASI:One. Keep the program running while you test and demo.
5. Share the working chat (search icon → Current chat → **Share chat**) and copy the profile URL. Both go in the submission.

### Long jobs

A video render takes a few minutes. The agent should reply at once ("Building your page…"), do the work in the background, then send a second message with the link.

`agent.py` currently ends every reply with `EndSessionContent`, which closes the chat. For long jobs, leave it off the first reply so the agent can send the link later in the same chat.

Agents talk to each other with the same `ctx.send` messages, so one agent can hand work to another and pass its result back to the user. The [fetch-hackathon-quickstarter](https://github.com/fetchai/innovation-lab-examples/tree/main/fetch-hackathon-quickstarter) has a multi-agent starter, and the [Innovation Lab docs](https://innovationlab.fetch.ai/resources/docs/intro) cover Interactive Cards and the [Payment Protocol](https://innovationlab.fetch.ai/resources/docs/examples/agent-transaction/stripe-horoscope-payment-protocol).

---

## 4. How to build the websites

Every site starts from a **tested template**, not a blank page, so it's fast, phone-first and checked before anyone sees it. This works whether a person or an agent fills the template.

1. **Make two or three templates first.** Single `index.html` files with slots: `{{name}}`, `{{tagline}}`, `{{features}}`, `{{cta}}`, plus colour tokens (`--accent`, `--bg`, `--ink`). Use plain HTML, CSS and JavaScript, GSAP for motion, and three.js only when a product needs 3D. Support light and dark mode. No page builder.
2. **Turn the brief into slot values.** Ask the model (ASI:One or Claude) for JSON only: name, one-line tagline, three features of up to 8 words each, call to action, two hex colours. Validate the JSON before using it, and ask again if it's broken.
3. **Fill the template.** Escape every value (no raw HTML from a model), drop it into the slots, check the colours have enough contrast, and save `sites/<slug>/index.html`.
4. **Check it like a person would.** `node sites/check.mjs <site-folder>` opens the page at 1440×900, 768×1024 and 390×844 (plus reduced motion), fails on script errors, broken images, sideways scrolling and the like, and saves desktop and phone screenshots.
5. **Publish.** `vercel deploy --prod` from the site folder (or a GitHub Pages branch) returns a live URL. Vercel needs a token from your account.
6. **Revise.** "Make it darker" changes only the colour tokens; "new tagline" changes one slot. Each version gets its own URL, so nothing earlier breaks.

Rules for every page: say who made it, no invented reviews, users or prices, and only the user's own claims in the slots.

---

## 5. How to make the launch videos

Every launch video follows the same six steps, whether it shows a website, an app or an agent. The default is 15 to 20 seconds at 1080×1920 (vertical, for Reels, Shorts and LinkedIn); 4:5 at 1080×1350 works better on desktop LinkedIn.

**Storyboard first:** write the scene list and get it approved by the team before rendering anything.

1. **Shot list from the storyboard.** A fixed recipe the code fills in: hero at 0 s, slow scroll through the three features, a tap on the call to action, end card with name and URL.
2. **Record frame by frame.** `reels/record.js` opens the live page in headless Chromium with a fake clock, scrolls on cue, and saves 30 frames a second. Recording frames, not the screen, means no dropped frames and the same result every time.
3. **Captions.** One short line per scene from the slot values (for example "Plan every class. One calm app."), burned in near the top so phone app buttons don't cover them.
4. **Music.** A CC BY or Pixabay track, cut to length with `scripts/music.js fit ... --lufs -14`, faded out, loudness set to −14 LUFS for Reels and Shorts (the script's default is −16, which fails the Reels check).
5. **Encode and check.** FFmpeg to H.264, then the ffmpeg-skill platform check (`check.py out.mp4 --platform reels`, from wherever `npx ffmpeg-skill` installed it) must pass before the agent sends the link.
6. **Deliver.** Upload the MP4 (for example next to the site on Vercel) and keep the music credit line with it wherever it's posted.

For a video made outside `media/`, the core FFmpeg steps look like this:

```bash
# frames (frame_00001.png, ...) at 30 fps -> H.264, vertical, web-friendly
ffmpeg -framerate 30 -i frames/frame_%05d.png -c:v libx264 -pix_fmt yuv420p -crf 18 -movflags +faststart video.mp4
```

```bash
# add music, fade out over the last 2 s of a 20 s video, normalise to -14 LUFS
ffmpeg -i video.mp4 -i track.mp3 -filter_complex "[1:a]atrim=0:20,afade=t=out:st=18:d=2,loudnorm=I=-14:TP=-1.5:LRA=11[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest out.mp4
```

The **3 to 5 minute demo video** for judging is different: screen-record the real agent doing its main task in an ASI:One chat (QuickTime or OBS), from the first message to the final result.

---

## 6. Submission checklist

### Step 1: agent live in ASI:One (about 1 hour)

- [ ] ASI:One account + API key; Agentverse account; Pro codes applied
- [ ] `./setup.sh`; `.env` filled in; the agent runs locally
- [ ] Mailbox connected; profile named, described, set to Innovation Lab
- [ ] One test chat in ASI:One gets a real reply

### Step 2: submission package (save at least 1.5 hours)

- [ ] Public GitHub repo: README with what it does, who it's for, how to run and test, each agent's name and address, both badges
- [ ] At least one ASI:One **shared chat** of the full workflow (more chats = bonus)
- [ ] Agentverse profile URL for every agent
- [ ] Demo video, 3 to 5 minutes, uploaded (YouTube unlisted or Drive, viewable by link)
- [ ] Writeup link (the repo README or a short doc)
- [ ] Team lead submits through the **Fetch-a-thon Submission agent** in ASI:One and shares the Team ID; teammates join with it
- [ ] Also submit on Devpost, per the organisers' resources doc
- [ ] Status shows **Submitted** before 5:00 PM

---

## 7. Rules while building

- **Storyboard before any video.** The team approves the scene list before anything is rendered.
- **No made-up proof.** No invented users, reviews, results or numbers on the generated sites, in the README or in the demo. Sample brands are labelled as samples.
- **Music only with a licence that allows it,** with the credit line in the description. Never a popular song without rights.
- **Show what really works.** The demo shows the real agent in ASI:One. Anything not built yet is called "next", not shown as done.
- **Secrets stay out of the repo:** the ASI:One key, the agent seed phrases and the Vercel token go in environment variables.
- **Someone listens once.** Coding agents can measure sync and loudness but can't hear; a person listens to every video before it's submitted.
