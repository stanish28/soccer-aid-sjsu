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
| `cuts.example.json` | Example cuts file for scenes 1 to 13 at the script's target timings (4:40 total) |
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
