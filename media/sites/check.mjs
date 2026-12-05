// Checks a static website folder like a visitor would, before it is published.
//
//   node sites/check.mjs <site-folder> [route ...]      e.g. node sites/check.mjs ../site / /about/
//
// Serves the folder locally, opens each route (default: /) at desktop 1440x900, tablet 768x1024 and
// phone 390x844, plus phone with reduced motion, scrolls through the page, and fails on: script errors,
// console errors, broken requests, missing title, sideways scrolling, broken images, or keyboard focus
// that can't enter the page. Saves desktop and phone screenshots to <site-folder>/_check/.
// Exit code 0 = all passed, 1 = something failed (details printed).
import { createServer } from 'node:http';
import { readFile, stat, mkdir } from 'node:fs/promises';
import { createRequire } from 'node:module';
import path from 'node:path';

const require = createRequire(import.meta.url);
const { launchBrowser } = require('../scripts/lib/browser.js');

const [folder, ...requested] = process.argv.slice(2);
if (!folder) { console.error('usage: node sites/check.mjs <site-folder> [route ...]'); process.exit(1); }
const root = path.resolve(folder);
const routes = requested.length ? requested : ['/'];
const shots = path.join(root, '_check');
const viewports = {
  desktop: { width: 1440, height: 900 },
  tablet: { width: 768, height: 1024 },
  phone: { width: 390, height: 844 },
};
const mime = new Map([
  ['.html', 'text/html; charset=utf-8'], ['.js', 'text/javascript; charset=utf-8'], ['.mjs', 'text/javascript; charset=utf-8'],
  ['.css', 'text/css; charset=utf-8'], ['.svg', 'image/svg+xml'], ['.webp', 'image/webp'], ['.json', 'application/json'],
  ['.jpg', 'image/jpeg'], ['.jpeg', 'image/jpeg'], ['.png', 'image/png'], ['.gif', 'image/gif'], ['.mp4', 'video/mp4'],
  ['.woff2', 'font/woff2'], ['.ico', 'image/x-icon'], ['.xml', 'application/xml; charset=utf-8'], ['.txt', 'text/plain; charset=utf-8'],
]);

const server = createServer(async (req, res) => {
  try {
    const url = new URL(req.url || '/', 'http://127.0.0.1');
    let rel = decodeURIComponent(url.pathname).replace(/^\/+/, '');
    if (!rel || rel.endsWith('/')) rel += 'index.html';
    let file = path.resolve(root, rel);
    if (file !== root && !file.startsWith(root + path.sep)) throw new Error('outside the site folder');
    try { if ((await stat(file)).isDirectory()) file = path.join(file, 'index.html'); }
    catch { if (!path.extname(file)) file += '.html'; }
    const body = await readFile(file);
    res.writeHead(200, { 'content-type': mime.get(path.extname(file).toLowerCase()) || 'application/octet-stream' });
    res.end(body);
  } catch {
    res.writeHead(404, { 'content-type': 'text/plain; charset=utf-8' });
    res.end('Not found');
  }
});
await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
const base = `http://127.0.0.1:${server.address().port}`;
await mkdir(shots, { recursive: true });
const browser = await launchBrowser();
const failures = [];
const external = new Set();

async function check(route, label, viewport, reducedMotion = 'no-preference') {
  const runLabel = `${route} [${label}${reducedMotion === 'reduce' ? ', reduced motion' : ''}]`;
  process.stdout.write(`Checking ${runLabel} ... `);
  const context = await browser.newContext({ viewport, reducedMotion });
  const page = await context.newPage();
  page.setDefaultTimeout(10000);
  const errors = [];
  page.on('pageerror', error => errors.push(`script error: ${error.message}`));
  page.on('console', msg => {
    if (msg.type() !== 'error') return;
    if ((msg.location().url || '').endsWith('/favicon.ico')) return;   // browsers ask for one even when the page doesn't use it
    errors.push(`console: ${msg.text()}`);
  });
  page.on('request', req => { const origin = new URL(req.url()).origin; if (origin !== base) external.add(origin); });
  page.on('response', response => {
    const u = new URL(response.url());
    if (u.origin === base && response.status() >= 400) errors.push(`HTTP ${response.status()}: ${u.pathname}`);
  });
  try {
    await page.goto(base + route, { waitUntil: 'load', timeout: 20000 });
    await page.waitForTimeout(400);
    for (const ratio of [0, .25, .5, .75, 1]) {
      await page.evaluate(r => scrollTo(0, (document.documentElement.scrollHeight - innerHeight) * r), ratio);
      await page.waitForTimeout(150);
    }
    const state = await page.evaluate(() => ({
      title: document.title,
      overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth,
      missingImages: [...document.images].filter(img => img.complete && !img.naturalWidth).map(img => img.getAttribute('src')),
    }));
    if (!state.title.trim()) errors.push('missing <title>');
    if (state.overflow > 2) errors.push(`page scrolls sideways by ${state.overflow}px`);
    if (state.missingImages.length) errors.push(`broken images: ${state.missingImages.join(', ')}`);
    await page.keyboard.press('Home');
    await page.keyboard.press('Tab');
    if (await page.evaluate(() => (document.activeElement?.tagName || 'BODY') === 'BODY')) errors.push('keyboard focus did not enter the page');
    if (reducedMotion === 'no-preference' && label !== 'tablet') {
      await page.evaluate(() => scrollTo(0, 0));
      await page.waitForTimeout(300);
      const name = (route.replace(/[^a-z0-9]+/gi, '-').replace(/^-|-$/g, '') || 'home') + `-${label}.png`;
      await page.screenshot({ path: path.join(shots, name) });
    }
  } catch (error) {
    errors.push(error.message);
  }
  const unique = [...new Set(errors)];
  if (unique.length) failures.push(`${runLabel}\n  ${unique.join('\n  ')}`);
  console.log(unique.length ? `FAIL\n  ${unique.join('\n  ')}` : 'ok');
  await context.close();
}

try {
  for (const [label, viewport] of Object.entries(viewports)) for (const route of routes) await check(route, label, viewport);
  for (const route of routes) await check(route, 'phone', viewports.phone, 'reduce');
} finally {
  await browser.close();
  await new Promise(resolve => server.close(resolve));
}

console.log(`Checked ${routes.length} route(s) at desktop, tablet, phone and phone with reduced motion.`);
console.log(`Screenshots: ${path.relative(process.cwd(), shots)}/`);
console.log(`Outside sites contacted: ${[...external].join(', ') || 'none'}`);
if (failures.length) {
  console.error(`\n${failures.length} problem(s):\n${failures.join('\n\n')}`);
  process.exit(1);
}
console.log('All site checks passed.');
