// shot.mjs <url> <out.png> [wait ms] [n] [every ms]: open the game, start it from the title, take n screenshots.
// Playwright and Chromium are found the way the game repo's scripts/sitesWalkBrowser.ts finds them:
//   PLAYWRIGHT_MODULE (a path to playwright's index.mjs), else `playwright` / `playwright-core` if resolvable, else the
//   newest copy in the npx cache (`npx playwright install chromium` puts one there);
//   CHROME_PATH, else the newest Chromium Playwright has installed, else Playwright's own default.
import { existsSync, readdirSync } from 'node:fs';
import { homedir } from 'node:os';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';

const NPX = join(homedir(), '.npm', '_npx');
const BROWSERS = join(homedir(), 'Library', 'Caches', 'ms-playwright');

async function findChromium() {
  const tries = ['playwright', 'playwright-core'];
  if (process.env.PLAYWRIGHT_MODULE) tries.unshift(pathToFileURL(process.env.PLAYWRIGHT_MODULE).href);
  if (existsSync(NPX)) {
    for (const d of readdirSync(NPX).sort().reverse()) {
      const p = join(NPX, d, 'node_modules', 'playwright', 'index.mjs');
      if (existsSync(p)) tries.push(pathToFileURL(p).href);
    }
  }
  const errors = [];
  for (const t of tries) {
    try {
      const m = await import(t);
      const c = m.chromium ?? m.default?.chromium;
      if (c) return c;
    } catch (e) {
      errors.push(`${t}: ${e.message.split('\n')[0]}`);
    }
  }
  throw new Error(`shot.mjs needs Playwright (npx playwright install chromium, or PLAYWRIGHT_MODULE):\n  ${errors.join('\n  ')}`);
}

function chromePath() {
  if (process.env.CHROME_PATH) return process.env.CHROME_PATH;
  if (!existsSync(BROWSERS)) return undefined;
  for (const d of readdirSync(BROWSERS).filter((n) => /^chromium-\d+$/.test(n)).sort().reverse()) {
    const app = join(BROWSERS, d, 'chrome-mac-arm64', 'Google Chrome for Testing.app', 'Contents', 'MacOS', 'Google Chrome for Testing');
    if (existsSync(app)) return app;
  }
  return undefined;
}

const chromium = await findChromium();
const [, , url, out, wait = '8000', n = '1', every = '700'] = process.argv;
const b = await chromium.launch({ executablePath: chromePath(), args: ['--use-gl=angle'] });
const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
const msgs = [];
p.on('console', (m) => { if (['error', 'warning'].includes(m.type())) msgs.push(`${m.type()}: ${m.text()}`); });
p.on('pageerror', (e) => msgs.push(`pageerror: ${e.message}`));
await p.goto(url, { timeout: 90000 });
await p.waitForTimeout(4000); for (const k of ['ArrowDown', 'ArrowDown', 'Enter']) { await p.keyboard.press(k); await p.waitForTimeout(300); } await p.waitForTimeout(+wait);
for (let i = 0; i < +n; i++) { await p.screenshot({ path: out.replace('.png', `_${i}.png`) }); await p.waitForTimeout(+every); }
console.log(msgs.slice(0, 20).join('\n') || 'no warnings');
await b.close();
