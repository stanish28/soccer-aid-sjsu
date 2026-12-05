#!/usr/bin/env node
// Render a launch-video page to MP4 (frame by frame, so every frame is exact), or to preview stills.
//
//   node scripts/render.js projects/myapp/video.html --out projects/myapp/video.mp4
//   node scripts/render.js projects/myapp/video.html --stills 3,14,26,40   (writes stills + sheet.jpg)
//
// Options: --fps 30, --width 1080 --height 1350 (must match the page's #stage size).
const path = require('path');
const fs = require('fs');
const { spawn, execFileSync } = require('child_process');
const { launchBrowser } = require('./lib/browser');
const ffmpeg = require('ffmpeg-static');

const argv = process.argv.slice(2);
const page = argv.find(a => !a.startsWith('--') && !argv[argv.indexOf(a) - 1]?.startsWith('--'));
const opt = k => { const i = argv.indexOf('--' + k); return i >= 0 ? argv[i + 1] : undefined; };
if (!page) { console.error('usage: node scripts/render.js <video.html> [--out file.mp4 | --stills 1,5,9]'); process.exit(1); }

const FPS = +(opt('fps') || 30), W = +(opt('width') || 1080), H = +(opt('height') || 1350);
const abs = path.resolve(page), dir = path.dirname(abs);

(async () => {
  const browser = await launchBrowser();
  const p = await browser.newPage({ viewport: { width: W, height: H } });
  p.on('pageerror', e => console.error('page error:', e.message));
  await p.goto('file://' + abs + '?render');
  await p.evaluate(() => window.ready);

  if (opt('stills')) {
    const outDir = path.join(dir, 'stills');
    fs.rmSync(outDir, { recursive: true, force: true }); fs.mkdirSync(outDir, { recursive: true });
    const times = opt('stills').split(',').map(Number);
    for (const [i, t] of times.entries()) {
      await p.evaluate(t => window.seek(t), t);
      await p.screenshot({ path: path.join(outDir, `still-${String(i).padStart(3, '0')}-${t}s.jpg`), type: 'jpeg', quality: 85 });
    }
    await browser.close();
    // contact sheet: up to 5 per row at 40% size (tile pads empty cells with black)
    const cols = Math.min(5, times.length), rows = Math.ceil(times.length / cols);
    const sheet = path.join(dir, 'sheet.jpg');
    execFileSync(ffmpeg, ['-y', '-loglevel', 'error', '-framerate', '1', '-pattern_type', 'glob', '-i', path.join(outDir, '*.jpg'),
      '-vf', `scale=${Math.round(W * .4)}:${Math.round(H * .4)},tile=${cols}x${rows}`, '-frames:v', '1', sheet]);
    console.log(`wrote ${times.length} stills + ${path.relative(process.cwd(), sheet)}`);
    return;
  }

  const out = path.resolve(opt('out') || path.join(dir, 'video.mp4'));
  const dur = await p.evaluate(() => window.DURATION);
  const total = Math.round(dur * FPS);
  const ff = spawn(ffmpeg, ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-i', '-',
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'medium', '-movflags', '+faststart', out],
    { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let f = 0; f < total; f++) {
    await p.evaluate(t => window.seek(t), f / FPS);
    const buf = await p.screenshot({ type: 'png' });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (f % (FPS * 5) === 0) process.stdout.write(`\r${Math.round(f / total * 100)}%`);
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await browser.close();
  console.log(`\rwrote ${path.relative(process.cwd(), out)} (${dur.toFixed(1)}s, ${W}x${H}, ${FPS}fps)`);
})().catch(e => { console.error(e); process.exit(1); });
