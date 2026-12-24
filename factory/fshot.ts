// Captures of the running game for a sandboxed worker (PLAN.md 20). A browser cannot start inside the worker's
// sandbox, so this one script is excluded from it; it loads only a loopback URL and writes only image files.
//
//   node fshot.ts URL [--size 1280x720] [--wait MS] [--press KEY] [--click X,Y] [--shot FILE.png] ...
//
// Steps run in order; a --shot may come more than once. URL must be http://127.0.0.1:PORT/... or localhost, and
// must carry mute=1. Shots go under $TF_WIP_DIR or /tmp. Playwright is this folder's own copy (site/node_modules),
// which a worker cannot write.
import { realpathSync } from 'node:fs';
import { mkdir } from 'node:fs/promises';
import path from 'node:path';
import { chromium } from './site/node_modules/playwright-core/index.mjs';

const [url, ...steps] = process.argv.slice(2);
const fail = (why: string): never => { console.error(`fshot: ${why}`); process.exit(2); };
if (!url) fail('usage: fshot URL [--size WxH] [--wait MS] [--press KEY] [--click X,Y] [--shot FILE.png] ...');
const u = new URL(url);
if (u.protocol !== 'http:' || !['127.0.0.1', 'localhost'].includes(u.hostname)) fail('the URL must be http on 127.0.0.1 or localhost');
if (u.searchParams.get('mute') !== '1') fail('the URL must carry mute=1');
const wip = process.env.TF_WIP_DIR ?? path.join(process.env.HOME ?? '', 'personal', 'terminal-fantasy-wip');
const roots = [wip, '/tmp', '/private/tmp'].map(r => { try { return realpathSync(r); } catch { return r; } });

async function target(file: string): Promise<string> {
  const abs = path.resolve(file);
  if (!/\.(png|jpe?g)$/i.test(abs)) fail(`${file}: a shot is a .png or .jpg`);
  await mkdir(path.dirname(abs), { recursive: true });
  const dir = realpathSync(path.dirname(abs));
  if (!roots.some(r => dir === r || dir.startsWith(r + path.sep))) fail(`${file}: shots go under ${wip} or /tmp`);
  return path.join(dir, path.basename(abs));
}

let size = { width: 1280, height: 720 };
if (steps[0] === '--size') {
  const [w, h] = (steps[1] ?? '').split('x').map(Number);
  if (!(w > 0 && h > 0 && w <= 4096 && h <= 4096)) fail('--size is WxH');
  size = { width: w, height: h };
  steps.splice(0, 2);
}
for (let i = 0; i < steps.length; i += 2) if (steps[i] === '--shot') await target(steps[i + 1] ?? '');   // refuse before launching
const browser = await chromium.launch({ headless: true, args: ['--mute-audio'] });
try {
  const page = await browser.newPage({ viewport: size });
  // The page may only talk to this machine: a capture never reaches the network.
  await page.route('**/*', route => (['127.0.0.1', 'localhost'].includes(new URL(route.request().url()).hostname) ? route.continue() : route.abort()));
  page.on('pageerror', err => console.log(`pageerror: ${err.message}`));
  page.on('console', msg => { if (msg.type() === 'error') console.log(`console error: ${msg.text()}`); });
  await page.goto(url, { waitUntil: 'load', timeout: 60_000 });
  for (let i = 0; i < steps.length; i += 2) {
    const [step, arg] = [steps[i], steps[i + 1] ?? ''];
    if (step === '--wait') await page.waitForTimeout(Math.min(Number(arg) || 0, 60_000));
    else if (step === '--press') await page.keyboard.press(arg);
    else if (step === '--click') { const [x, y] = arg.split(',').map(Number); await page.mouse.click(x, y); }
    else if (step === '--shot') { const out = await target(arg); await page.screenshot({ path: out }); console.log(`shot: ${out}`); }
    else fail(`unknown step ${step}`);
  }
} finally {
  await browser.close();
}
