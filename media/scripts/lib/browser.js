// Finds a Chromium to drive: $CHROME_PATH, then Playwright's own download, then installed Google Chrome.
const { chromium } = require('playwright');
const fs = require('fs');

async function launchBrowser() {
  const tries = [];
  if (process.env.CHROME_PATH) tries.push({ executablePath: process.env.CHROME_PATH });
  tries.push({});                       // Playwright-managed Chromium (npx playwright install chromium)
  tries.push({ channel: 'chrome' });    // regular Google Chrome
  for (const dir of ['/opt/pw-browsers']) {   // cloud sandboxes with a preinstalled browser
    if (!fs.existsSync(dir)) continue;
    for (const d of fs.readdirSync(dir).filter(d => /^chromium-\d+$/.test(d)).sort().reverse())
      tries.push({ executablePath: `${dir}/${d}/chrome-linux/chrome` });
  }
  let last;
  for (const o of tries) {
    try { return await chromium.launch(o); } catch (e) { last = e; }
  }
  throw new Error('No browser found. Run `npx playwright install chromium`, or set CHROME_PATH.\n' + (last && last.message));
}
module.exports = { launchBrowser };
