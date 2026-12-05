#!/usr/bin/env node
// Runs the HyperFrames CLI with this repo's own ffmpeg / ffprobe on PATH, so nothing has to be installed system-wide.
//   node scripts/hf.js <hyperframes args…>     e.g. node scripts/hf.js render --quality looks --output out.mp4
// In a HyperFrames project, load GSAP from assets/ (copy node_modules/gsap/dist/gsap.min.js) rather than a CDN.
const { spawnSync } = require('child_process');
const path = require('path');
const dirs = [path.dirname(require('ffmpeg-static')), path.dirname(require('ffprobe-static').path)];
const env = { ...process.env, PATH: dirs.join(path.delimiter) + path.delimiter + process.env.PATH,
  HYPERFRAMES_SKIP_SKILLS: '1' };   // don't let the CLI install its agent skills into the repo on every run
const bin = path.join(__dirname, '..', 'node_modules', '.bin', process.platform === 'win32' ? 'hyperframes.cmd' : 'hyperframes');
const r = spawnSync(bin, process.argv.slice(2), { stdio: 'inherit', env, shell: process.platform === 'win32' });
process.exit(r.status ?? 1);
