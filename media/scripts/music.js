#!/usr/bin/env node
// Fit a music track to a rendered video: beat drop lands on a chosen moment, quiet breaks are cut
// out on bar lines (so the rhythm never stumbles), the beat loops if the song is too short, then
// fade in/out and normalise loudness (default -16 LUFS; use --lufs -14 for Reels, Shorts and TikTok).
//
//   node scripts/music.js analyze track.mp3
//   node scripts/music.js fit --video projects/x/video.mp4 --track track.mp3 --out projects/x/final.mp4
//        [--drop-at 4.6]          seconds into the video where the beat should kick in (default: first scene change)
//        [--segments "a-b,c-d"]   skip the automatic plan and use these song ranges (seconds) in order
//        [--fade-out 3.5]
//        [--lufs -16]             target loudness; -14 passes the Reels/Shorts platform check
//
// Only use music you have the rights to post (see README: Pixabay is safe for any platform;
// YouTube Audio Library's standard licence is YouTube-only).
const { execFileSync } = require('child_process');
const ffmpeg = require('ffmpeg-static');

const [, , cmd, ...argv] = process.argv;
const opt = k => { const i = argv.indexOf('--' + k); return i >= 0 ? argv[i + 1] : undefined; };

function decode(file, sr) {
  const buf = execFileSync(ffmpeg, ['-v', 'error', '-i', file, '-ac', '1', '-ar', String(sr), '-f', 'f32le', '-'], { maxBuffer: 1 << 30 });
  return new Float32Array(buf.buffer, buf.byteOffset, buf.length / 4);
}
function probeDuration(file) {
  const r = require('child_process').spawnSync(ffmpeg, ['-i', file], { encoding: 'utf8' });
  const m = r.stderr.match(/Duration: (\d+):(\d+):([\d.]+)/);
  return m ? +m[1] * 3600 + +m[2] * 60 + +m[3] : 0;
}

function analyze(file) {
  const SR = 22050, x = decode(file, SR), H = 44, fr = SR / H;       // ~2ms frames
  const E = []; for (let i = 0; i + H <= x.length; i += H) { let s = 0; for (let j = 0; j < H; j++) s += x[i + j] ** 2; E.push(Math.log(1e-9 + s)); }
  const O = E.map((v, i) => (i ? Math.max(0, v - E[i - 1]) : 0));
  const S = O.map((_, i) => { let s = 0; for (let k = -3; k <= 3; k++) s += O[i + k] || 0; return s; });
  const len = x.length / SR;
  // loudness per second (dB)
  const sec = []; for (let t = 0; t + 1 <= len; t++) { let s = 0; for (let i = t * SR; i < (t + 1) * SR; i++) s += x[i] ** 2; sec.push(10 * Math.log10(s / SR + 1e-12)); }
  const sorted = [...sec].sort((a, b) => a - b), loud = sorted[Math.floor(sorted.length * .7)];
  const isLoud = t => sec[t] > loud - 5;
  // beat drop: first second that is loud and stays loud for 4s
  let drop = 0; for (let t = 0; t < sec.length - 4; t++) if ([0, 1, 2, 3].every(k => isLoud(t + k))) { drop = t; break; }
  // tempo: strongest self-similarity lag between 0.4s and 1.0s (one beat), refined over 4 bars
  const corr = (L, t0, t1) => { let s = 0; for (let i = Math.round(t0 * fr); i < Math.min(t1 * fr, S.length - L); i++) s += S[i] * S[i + L]; return s; };
  const a0 = drop + 1, a1 = Math.min(len - 12, drop + 40);
  let beat = 0.5, bs = -1;
  for (let L = Math.round(.4 * fr); L <= 1.0 * fr; L += 2) { const c = corr(L, a0, a1) + corr(2 * L, a0, a1) + corr(4 * L, a0, a1) + corr(8 * L, a0, a1); if (c > bs) { bs = c; beat = L / fr; } }
  let four = beat * 16, fs = -1;
  for (let L = Math.round(beat * 16 * .97 * fr); L <= beat * 16 * 1.03 * fr; L++) { const c = corr(L, a0, a1); if (c > fs) { fs = c; four = L / fr; } }
  const bar = four / 4;
  // snap the drop to the strongest onset within ±0.6s
  let best = -1, dropT = drop;
  for (let i = Math.round((drop - .6) * fr); i < (drop + .6) * fr; i++) if (i > 0 && S[i] > best) { best = S[i]; dropT = i / fr; }
  // quiet breaks after the drop (>= 4s under the loud level)
  const breaks = []; let run = null;
  for (let t = drop; t < sec.length; t++) {
    if (!isLoud(t)) { run = run || [t, t]; run[1] = t + 1; } else if (run) { if (run[1] - run[0] >= 4) breaks.push(run); run = null; }
  }
  let loudEnd = sec.length; if (run) loudEnd = run[0];
  return { len, sec, bpm: 60 / beat, bar, drop: dropT, breaks, loudEnd };
}

function plan(a, videoDur, dropAt) {
  const floorGrid = t => a.drop + Math.floor((t - a.drop) / a.bar + 1e-6) * a.bar;
  const ceilGrid = t => a.drop + Math.ceil((t - a.drop) / a.bar - 1e-6) * a.bar;
  let pos = Math.max(0, a.drop - dropAt), remaining = videoDur;
  const segs = [];
  const loudEnd = floorGrid(a.loudEnd);
  const breaks = a.breaks.filter(b => b[0] < a.loudEnd).map(([s, e]) => [floorGrid(s + .5), ceilGrid(e - .5)]);
  let guard = 0;
  while (remaining > 0.01 && guard++ < 50) {
    const br = breaks.find(b => b[0] > pos + .01);
    const stop = br ? br[0] : loudEnd;
    const take = Math.min(stop - pos, remaining);
    if (take > 0.01) { segs.push([pos, pos + take]); remaining -= take; }
    if (remaining <= 0.01) break;
    if (br) { pos = br[1]; continue; }
    // out of song: loop back a whole number of 4-bar phrases (staying after the drop)
    const phrase = a.bar * 4, maxBack = Math.floor((stop - a.drop) / phrase) * phrase;
    const back = Math.min(maxBack, Math.ceil(remaining / phrase) * phrase);
    if (back <= 0) throw new Error('track too short to loop');
    pos = stop - back;
  }
  return segs;
}

function fit() {
  const video = opt('video'), track = opt('track'), out = opt('out');
  if (!video || !track || !out) { console.error('usage: music.js fit --video v.mp4 --track t.mp3 --out final.mp4 [--drop-at 4.6]'); process.exit(1); }
  const vdur = probeDuration(video);
  let segs;
  if (opt('segments')) segs = opt('segments').split(',').map(r => r.split('-').map(Number));
  else {
    const a = analyze(track);
    console.log(`tempo ${a.bpm.toFixed(1)} BPM (bar ${a.bar.toFixed(3)}s), drop at ${a.drop.toFixed(2)}s, breaks: ${a.breaks.map(b => b.join('-') + 's').join(', ') || 'none'}`);
    segs = plan(a, vdur, +(opt('drop-at') || 4.6));
  }
  console.log('using song ranges:', segs.map(([s, e]) => `${s.toFixed(3)}-${e.toFixed(3)}`).join(', '));
  const fo = +(opt('fade-out') || 3.5), lufs = +(opt('lufs') || -16);
  const parts = segs.map(([s, e], i) => `[1]atrim=${s}:${e},asetpts=PTS-STARTPTS[p${i}];`).join('');
  const joined = segs.length > 1 ? segs.map((_, i) => `[p${i}]`).join('') + `concat=n=${segs.length}:v=0:a=1[m];` : '[p0]anull[m];';
  const fc = parts + joined + `[m]atrim=0:${vdur},afade=t=in:d=0.4,afade=t=out:st=${Math.max(0, vdur - fo)}:d=${fo},loudnorm=I=${lufs}:TP=-1.5:LRA=11[a]`;
  execFileSync(ffmpeg, ['-y', '-v', 'error', '-i', video, '-i', track, '-filter_complex', fc, '-map', '0:v', '-map', '[a]',
    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-shortest', '-movflags', '+faststart', out], { stdio: 'inherit' });
  console.log(`wrote ${out} (${vdur.toFixed(1)}s)`);
}

if (cmd === 'analyze') {
  const a = analyze(argv[0]);
  console.log(`length ${a.len.toFixed(1)}s · tempo ${a.bpm.toFixed(1)} BPM · bar ${a.bar.toFixed(4)}s · beat drop ~${a.drop.toFixed(2)}s`);
  console.log(`quiet breaks: ${a.breaks.map(b => b.join('-') + 's').join(', ') || 'none'} · loud part ends ~${a.loudEnd}s`);
  console.log('loudness per 5s (dB): ' + a.sec.filter((_, i) => i % 5 === 0).map((v, i) => `${i * 5}:${Math.round(v)}`).join(' '));
} else if (cmd === 'fit') fit();
else console.error('usage: node scripts/music.js analyze <track> | fit --video v.mp4 --track t.mp3 --out final.mp4');
