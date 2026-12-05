#!/usr/bin/env node
// Take crisp (2x) screenshots of your running app for use in a video.
//
//   node scripts/screenshot.js --url http://localhost:3000/dashboard --out projects/myapp/assets/dashboard.png
//        [--width 1280 --height 860]      browser window size
//        [--wait 3000]                    ms to wait after load (let charts/data finish)
//        [--crop x,y,w,h]                 crop in CSS pixels (e.g. cut off a sidebar)
//        [--storage key=value]            set localStorage before loading (e.g. a demo login token); repeatable
//        [--click "#tab-live"]            click an element before the shot; repeatable
//
// Tip: run your app against a throwaway demo database, not your real one, so no private data ends up in a video.
const path = require('path');
const fs = require('fs');
const { launchBrowser } = require('./lib/browser');

const argv = process.argv.slice(2);
const opt = k => { const i = argv.indexOf('--' + k); return i >= 0 ? argv[i + 1] : undefined; };
const all = k => argv.flatMap((a, i) => (a === '--' + k ? [argv[i + 1]] : []));
const url = opt('url'), out = opt('out');
if (!url || !out) { console.error('usage: node scripts/screenshot.js --url <url> --out <file.png> [options]'); process.exit(1); }

(async () => {
  const browser = await launchBrowser();
  const p = await browser.newPage({ viewport: { width: +(opt('width') || 1280), height: +(opt('height') || 860) }, deviceScaleFactor: 2 });
  const storage = all('storage').map(s => { const i = s.indexOf('='); return [s.slice(0, i), s.slice(i + 1)]; });
  if (storage.length) {
    await p.goto(url);
    await p.evaluate(kv => kv.forEach(([k, v]) => localStorage.setItem(k, v)), storage);
  }
  await p.goto(url, { waitUntil: 'networkidle' }).catch(() => {});
  for (const sel of all('click')) { await p.click(sel); await p.waitForTimeout(800); }
  await p.waitForTimeout(+(opt('wait') || 2500));
  fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true });
  const c = opt('crop') && opt('crop').split(',').map(Number);
  await p.screenshot({ path: out, ...(c ? { clip: { x: c[0], y: c[1], width: c[2], height: c[3] } } : {}) });
  await browser.close();
  console.log('wrote', out);
})().catch(e => { console.error(e); process.exit(1); });
