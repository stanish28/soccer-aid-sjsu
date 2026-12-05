# Demo video pipeline

Turns one raw screen recording of a real ASI:One chat with LaunchKit into the finished demo video:
- 1080p MP4 (H.264 + AAC);
- long waits cut out, with a "skipped ahead N seconds" caption at each cut;
- a "Stripe test mode, no real money" caption on the payment scene;
- the voiceover clips placed at their scenes.

The scenes and their wording come from `docs/DEMO_SCRIPT.md`. Its rules apply here too: only real behaviour, never a faked screen or number, and the Demo Supplier is always called simulated.

| File | What it is |
|---|---|
| `edit.py` | The editor. Needs Python 3.9+ and ffmpeg, nothing else |
| `cuts.example.json` | Example cuts file for scenes 1 to 13 at the script's target timings (4:40 total). Its last part ends at 6:03 of the raw take, so it needs a raw take at least 6:03 long; for a test on a shorter clip, add `--fit-to-raw` |
| `voiceover_5_7_11.md` | The three voiceover lines that need numbers from the take |

## Before you record: checklist

- [ ] **The agents are online.**
  - The live `@launchkit` agents run on the lead's MacBook (`docs/HOSTING.md`). There, `bash scripts/update_agents.sh --status` shows all eight running, and their mailboxes must be connected.
  - A development copy is different agents with different addresses: check it never runs the submission seeds (compare `python -m launchkit.run_all --addresses` against the Agents table in `README.md`).
- [ ] **Say "hi" first.** In a throwaway chat, check the agent replies within a few seconds. "Reasoning…" with no reply after a minute means the agents or their mailboxes are down: don't record yet.
- [ ] **Clean screen.** One browser window, zoom 110 to 125%, other tabs closed, notifications off. No `.env`, terminal, keys or Stripe dashboard on screen.
- [ ] **Test mode before any card.** When the payment panel opens, check it says TEST mode *before* anyone types the test card 4242 4242 4242 4242 (any future date, any CVC). If it doesn't say test mode, stop.
- [ ] **New chat.** Start a fresh ASI:One chat for the take (or say **restart** to LaunchKit). Type the founder line exactly:
  `@launchkit I want to sell custom printed tote bags in San Jose, CA with $2,000`

## 1. Record

Record the whole chat in one take, from the empty chat to the action log (scenes 1 to 13).
- **Windows:** ffmpeg's screen capture, for example
  `ffmpeg -f gdigrab -framerate 30 -i desktop -c:v libx264 -preset ultrafast -crf 18 "C:\Users\me\LaunchKit demo\take.mkv"`
  Stop it with `q`.
- **macOS:** QuickTime → File → New Screen Recording.

Write down every number the take shows, for the scene 5, 7 and 11 voiceover:
- Etsy price;
- supplier, unit cost, minimum order;
- break-even;
- brand name;
- Buy link product and price.

## 2. Share the chat

In ASI:One:
1. Click the search icon in the left sidebar.
2. Under **Current chat**, click **Share chat**.
3. Copy the link (`https://asi1.ai/shared-chat/...`).
4. Open it in a private window to check it loads.

## 3. Voiceover

- Put the clips in one folder, named by scene number: `01-intro.mp3`, `02-problem.mp3`, `03-agentverse.mp3`, `04-brief.mp3`, `06-payment.mp3`, `08-website.mp3`, `09-supplier-order.mp3`, `10-order.mp3`, `12-log.mp3`, `13-close.mp3`.
- Add scenes 5, 7 and 11 from `voiceover_5_7_11.md` once you have the numbers.
- A scene without a clip stays silent.

## 4. Fill in cuts.json

1. Copy `cuts.example.json` to `cuts.json`.
2. Watch the raw take and set each scene's `start` and `end` in seconds of the raw take.
3. To cut a long wait, split a scene into two entries and leave a gap between them; the gap gets the "skipped ahead" caption.
4. Optional: add `"caption": "text"` to an entry to show that text for its whole length.

Keep each scene at least as long as its voiceover clip, or the clip runs into the next scene (`edit.py` warns about this).

## 5. Edit

```bash
python demo/edit.py --raw "C:\Users\me\LaunchKit demo\take.mkv" --cuts demo/cuts.json --voiceover "C:\Users\me\LaunchKit demo\voiceover" --out "C:\Users\me\LaunchKit demo\LaunchKit-demo.mp4"
```

- `--fit-to-raw` (testing only) scales every time in the cuts file to fit a shorter raw take, e.g. to try `cuts.example.json` on a 2-minute clip. Don't use it for the real edit.
- `--dry-run` prints the plan (scene start times, captions, warnings) and the ffmpeg command without rendering.
- **Development note:** the video opens with a 6-second note saying it was recorded on a development copy. Pass `--no-dev-note` when the take is from the real `@launchkit` agents.
- **Length check:** `edit.py` warns when the result is outside 3:00 to 5:00.
- **ffmpeg:** it must be on PATH, or set `--ffmpeg` and `--ffprobe`. Windows: `winget install Gyan.FFmpeg`. macOS: `brew install ffmpeg`.

Watch the result once all the way through, with sound, before uploading.

## 6. Upload

1. Upload the MP4 to Google Drive.
2. Share → General access → **Anyone with the link**, Viewer.
3. Open the link in a private window to check it plays.
4. Put the video link and the shared chat link in the Links section of `README.md` and `docs/WRITEUP.md`.
5. Send both links to the lead for **Edit details** in the Submission agent.

## Windows (PowerShell)

Exact commands for a Windows 11 laptop recording a **development copy** (the submitted `@launchkit` agents run only on the lead's MacBook). Needs Python and ffmpeg on PATH (`winget install Gyan.FFmpeg`, then open a new PowerShell window).

**1. Set up once,** in the repo folder:

```powershell
git checkout demo-pipeline
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python scripts\setup_dev_env.py
```

`setup_dev_env.py` does the following:
- writes `.env` with eight new seeds for this laptop (never shown);
- asks for each key, with typing hidden; Enter skips one, and Stripe takes test keys only;
- sets `LIVE_MODE=false`;
- checks the new agent addresses against the submitted ones in `README.md`. If any match, it deletes `.env` and stops;
- finally runs `run_all --check`.

It refuses to touch an existing `.env` unless you add `--force`, which keeps the old one as `.env.bak`. To enter one key again later: `.\.venv\Scripts\python -m launchkit.run_all --setup ASI1_API_KEY`.

**2. Start the agents** in their own PowerShell window, and leave it open, off screen during the take:

```powershell
.\.venv\Scripts\python -m launchkit.run_all
```

Open each agent's Inspector link from its log and click **Connect** (all eight). In ASI:One, chat with this laptop's orchestrator: on its Agentverse page, use **Chat with agent**. Say "hi" and wait for a reply before recording.

**3. Record** in a second PowerShell window:

```powershell
mkdir "$env:USERPROFILE\LaunchKit-demo" -Force
ffmpeg -f gdigrab -framerate 20 -i desktop -c:v libx264 -preset ultrafast -crf 18 -pix_fmt yuv420p "$env:USERPROFILE\LaunchKit-demo\take.mkv"
```

**4. Stop the recording:** click that window and press `q`. Don't close the window first; an `.mkv` survives a hard stop, but `q` ends it cleanly.

**5. Edit**, after filling in `demo\cuts.json` and adding the scene 5, 7 and 11 clips:

```powershell
Copy-Item demo\cuts.example.json demo\cuts.json
.\.venv\Scripts\python demo\edit.py --raw "$env:USERPROFILE\LaunchKit-demo\take.mkv" --cuts demo\cuts.json --voiceover "$env:USERPROFILE\LaunchKit-demo\voiceover" --out "$env:USERPROFILE\LaunchKit-demo\LaunchKit-demo.mp4"
```

Add `--dry-run` first to see the plan without rendering.
