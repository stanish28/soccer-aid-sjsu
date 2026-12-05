# media: launch videos and website checks

Tools for the launch video, the demo reel and the project website. Every video is an HTML page animated with GSAP, recorded frame by frame into an MP4 (so no frames are dropped), then given music cut to the beat. The process and the rules are in [docs/PLAYBOOK.md](../docs/PLAYBOOK.md).

Adapted from a personal launch-video toolkit: hardcoded paths and personal branding removed, a loudness option and a general site checker added.

## Set up (once)

Needs Node 22+ and FFmpeg 6.1+ (only for the plain FFmpeg commands; the scripts bring their own copy).

```bash
cd media
npm ci
npx playwright install chromium   # skip if you already have Chrome; or set CHROME_PATH
```

## Launch video (4:5, 1080×1350)

```bash
# 1. start a project from the template
cp -r projects/_template projects/myapp

# 2. screenshots of the running app, at 2x (use demo data, never real private data)
node scripts/screenshot.js --url http://localhost:3000 --out projects/myapp/assets/screen.png

# 3. edit projects/myapp/video.html: brand colour, text, scenes, timing (comments at the top)
#    open it in Chrome for a live preview

# 4. preview stills at chosen seconds: writes projects/myapp/stills/ and sheet.jpg
node scripts/render.js projects/myapp/video.html --stills 2,8,14,20,26

# 5. render (use a new version number each time; never overwrite an earlier one)
node scripts/render.js projects/myapp/video.html --out projects/myapp/myapp-4x5-v1.mp4

# 6. music: check the tempo and beat drop, then fit the track to the video
node scripts/music.js analyze ~/Downloads/track.mp3
node scripts/music.js fit --video projects/myapp/myapp-4x5-v1.mp4 --track ~/Downloads/track.mp3 \
  --out projects/myapp/myapp-4x5-v1-music.mp4 --lufs -14
```

`--lufs -14` is the loudness Reels, Shorts and TikTok expect; the default is -16. The beat drop lands 4.6 s in unless you pass `--drop-at`.

The scene engine is `engine/engine.js` (timeline, end card, `window.seek` for the renderer) with the shared look in `engine/components.css`. Anything switched by a class (ticks, toggles, step highlights) goes in `states(t)`, because the renderer jumps to arbitrary times.

## Reel of a live page (9:16, 1080×1920)

```bash
# write a shot list (copy reels/example-shots.js): the page URL, length, scroll keyframes, taps, hook text, end card
node reels/record.js reels/example-shots.js out/reel-frames
ffmpeg -framerate 30 -i out/reel-frames/f%04d.jpg -c:v libx264 -pix_fmt yuv420p -crf 18 -movflags +faststart reel.mp4
```

The recorder runs the page on a fake clock, so animations and 3D stay smooth even when the browser is slow.

## Website check before publishing

```bash
node sites/check.mjs ../site            # or: node sites/check.mjs <folder> / /about/
```

It serves the folder, opens each route at desktop, tablet, phone and phone with reduced motion, scrolls through it, and fails on script errors, broken links or images, a missing title, sideways scrolling, or keyboard focus that can't enter the page. Desktop and phone screenshots go to `<folder>/_check/`.

## Title and end cards (optional)

[HyperFrames](https://github.com/heygen-com/hyperframes) is installed with the other packages. `node scripts/hf.js <args>` runs its CLI with this folder's own FFmpeg, for example `node scripts/hf.js render --output out.mp4` inside a HyperFrames project.

## Checking a finished video

```bash
npx ffmpeg-skill   # installs the ffmpeg-skill tools for your coding agent (see its README for where they land)
python3 <ffmpeg-skill>/scripts/check.py final.mp4 --platform reels
```

Nobody on the team should post a video until a person has listened to it once: coding agents can measure loudness and sync but can't hear.

## Licences

- Fonts in `fonts/`: Inter, Space Mono and Playfair Display, under the SIL Open Font License 1.1 (texts in `fonts/licenses/`).
- GSAP, Playwright, ffmpeg-static and HyperFrames come from npm under their own licences.
- Music is never committed (`*.mp3`, `*.wav`, `*.m4a` are ignored). Use Pixabay, or a CC BY track with its credit line.
