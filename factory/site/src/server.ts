// The factory's review site (PLAN.md 18): a loopback-only server. It shows what waits on the user, turns each
// reference into a form, and hands the submitted answer to `factory answer`. Start: `node src/server.ts`.
import { serve } from '@hono/node-server';
import { Hono } from 'hono';
import { readdir, readFile, realpath, writeFile } from 'node:fs/promises';
import { stripTypeScriptTypes } from 'node:module';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { compose, parseDraft, parseNewTask, parseNote, parsePriority, parseSubmission } from './answer.ts';
import * as factory from './factory.ts';
import { parseRef, renderMd } from './refdoc.ts';
import * as views from './views.ts';

// Loopback only, always: the site has no sign-in, so it must never listen on another interface (no env override).
const HOST = '127.0.0.1';
const PORT = Number(process.env.FACTORY_SITE_PORT ?? 4747);
const PUBLIC = fileURLToPath(new URL('../public/', import.meta.url));
const BEAD = /^[a-z]{1,8}-[a-z0-9.]{1,12}$/;
const TYPES: Record<string, string> = { '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.gif': 'image/gif',
  '.webp': 'image/webp', '.ogg': 'audio/ogg', '.mp3': 'audio/mpeg', '.wav': 'audio/wav', '.mp4': 'video/mp4', '.webm': 'video/webm',
  '.txt': 'text/plain; charset=utf-8', '.md': 'text/plain; charset=utf-8', '.json': 'application/json', '.css': 'text/css', '.html': 'text/html; charset=utf-8' };

export const app = new Hono();
const origins = () => [`http://${HOST}:${PORT}`, `http://localhost:${PORT}`];

// Only this machine's browser, on this site's own pages: a request with another Host (DNS rebinding) or a write
// from another origin (a web page posting to localhost) is refused.
app.use('*', async (c, next) => {
  const host = c.req.header('host') ?? '';
  if (!origins().some(o => o === `http://${host}`)) return c.text('forbidden host', 403);
  if (c.req.method !== 'GET' && c.req.method !== 'HEAD') {
    if (!origins().includes(c.req.header('origin') ?? '')) return c.text('forbidden origin', 403);
    if (!(c.req.header('content-type') ?? '').startsWith('application/json')) return c.text('json only', 415);
  }
  await next();
  c.header('Content-Security-Policy', "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; media-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'");
  c.header('X-Content-Type-Options', 'nosniff');
  c.header('Referrer-Policy', 'no-referrer');
  c.header('Cache-Control', 'no-store');
});

/** A file under `root`, or null when the path leaves it (also through a symlink). */
async function inside(root: string, rel: string): Promise<string | null> {
  try {
    const base = await realpath(root);
    const file = await realpath(path.join(base, rel));
    return file.startsWith(base + path.sep) ? file : null;
  } catch { return null; }                       // a missing file is a 404 for the caller, not an error
}

async function loadRef(d: factory.Data, id: string) {
  const file = await inside(d.refs, path.join(id, 'ref.md'));
  return parseRef(file ? await readFile(file, 'utf8') : '');
}

app.get('/', async c => c.html(views.home(await factory.data())));
app.get('/queue', async c => c.html(views.queue(await factory.data())));
app.get('/api/count', async c => c.json({ items: (await factory.data()).items.map(i => i.gate) }));

app.get('/new', c => c.html(views.newRequest()));
app.get('/new/manual', async c => c.html(views.newTask(await factory.data())));

app.get('/history', async c => {
  const d = await factory.data();
  const rows: views.Past[] = [];
  for (const bead of await readdir(d.refs).catch(() => [] as string[])) {     // no refs folder yet: no history
    if (!BEAD.test(bead)) continue;
    for (const name of (await readdir(path.join(d.refs, bead))).filter(n => /^answer-.*\.json$/.test(n))) {
      try {
        const a = JSON.parse(await readFile(path.join(d.refs, bead, name), 'utf8')) as { at?: string; text?: string };
        rows.push({ bead, at: a.at ?? '', text: a.text ?? '' });
      } catch (err) {
        console.warn('unreadable answer file', bead, name, err);
      }
    }
  }
  return c.html(views.history(rows.sort((x, y) => y.at.localeCompare(x.at)).slice(0, 100)));
});

app.post('/api/prio/:id', async c => {
  const id = c.req.param('id');
  if (!BEAD.test(id)) return c.notFound();
  let n: number;
  try {
    n = parsePriority(await c.req.json());
  } catch (err) {
    return c.json({ error: err instanceof Error ? err.message : String(err) }, 400);
  }
  try {
    await factory.prio(id, n);
    return c.json({ ok: true, priority: n });
  } catch (err) {
    console.error('prio failed', err);
    return c.json({ error: err instanceof Error ? err.message : String(err) }, 502);
  }
});

app.post('/api/add', async c => {
  const d = await factory.data();
  let task: factory.NewTask | ReturnType<typeof parseNote>;
  try {
    const body = await c.req.json() as Record<string, unknown>;
    task = body && typeof body === 'object' && 'note' in body ? parseNote(body) : parseNewTask(body, d.areas);
  } catch (err) {
    return c.json({ error: err instanceof Error ? err.message : String(err) }, 400);
  }
  try {
    return c.json({ ok: true, id: await factory.add(task), ready: !('draft' in task) && Boolean(task.acceptance && task.areas.length) });
  } catch (err) {
    console.error('add failed', err);
    return c.json({ error: err instanceof Error ? err.message : String(err) }, 502);
  }
});

app.get('/review/:id', async c => {
  const id = c.req.param('id');
  if (!BEAD.test(id)) return c.notFound();
  let d = await factory.data();
  let item = d.items.find(i => i.id === id);
  if (!item) {                                   // not in the last read: it may be newer than that
    d = await factory.data(true);
    item = d.items.find(i => i.id === id);
  }
  if (!item) return c.html(views.gone(id), 404);
  if (item.kind === 'draft' && item.draft) return c.html(views.draft(item, item.draft, d));
  return c.html(views.review(item, await loadRef(d, id), d));
});

app.post('/api/draft/:id', async c => {
  const id = c.req.param('id');
  if (!BEAD.test(id)) return c.notFound();
  const d = await factory.data(true);
  const item = d.items.find(i => i.id === id && i.kind === 'draft');
  if (!item) return c.json({ error: `${id} has no draft waiting on you` }, 409);
  let form: ReturnType<typeof parseDraft>;
  try {
    form = parseDraft(await c.req.json(), d.areas);
    if (form.gate !== item.gate) return c.json({ error: 'this page is out of date: the draft changed. Reload it.' }, 409);
  } catch (err) {
    return c.json({ error: err instanceof Error ? err.message : String(err) }, 400);
  }
  try {
    return c.json({ ok: true, text: await factory.draft(id, form) });
  } catch (err) {
    console.error('draft answer failed', id, err);
    return c.json({ error: err instanceof Error ? err.message : String(err) }, 502);
  }
});

app.post('/api/answer/:id', async c => {
  const id = c.req.param('id');
  if (!BEAD.test(id)) return c.notFound();
  const d = await factory.data(true);
  const item = d.items.find(i => i.id === id);
  if (!item) return c.json({ error: `${id} is no longer waiting on you` }, 409);
  const doc = await loadRef(d, id);
  let text: string;
  try {
    const sub = parseSubmission(await c.req.json(), doc);
    if (sub.gate !== item.gate) return c.json({ error: 'this page is out of date: the question changed. Reload it.' }, 409);
    text = compose(sub, doc, item.kind, item.free ?? []);
    const dir = await inside(d.refs, id);
    if (dir) await writeFile(path.join(dir, `answer-${item.gate}.json`), JSON.stringify({ at: new Date().toISOString(), ...sub, text }, null, 1));
  } catch (err) {
    return c.json({ error: err instanceof Error ? err.message : String(err) }, 400);
  }
  try {
    await factory.answer(id, text);
  } catch (err) {
    console.error('answer failed', id, err);
    return c.json({ error: err instanceof Error ? err.message : String(err) }, 502);
  }
  return c.json({ ok: true, text });
});

app.get('/refs/:id/:file{.+}', async c => {
  const id = c.req.param('id');
  if (!BEAD.test(id)) return c.notFound();
  const d = await factory.data();
  const file = await inside(d.refs, path.join(id, c.req.param('file')));
  const type = file && TYPES[path.extname(file).toLowerCase()];
  if (!file || !type) return c.notFound();
  if (path.extname(file).toLowerCase() === '.md' && c.req.query('raw') === undefined) {      // a document is read rendered; ?raw gives the file
    const rel = c.req.param('file');
    const base = `/refs/${id}/${rel.includes('/') ? rel.slice(0, rel.lastIndexOf('/') + 1) : ''}`;
    return c.html(views.doc(path.basename(file), renderMd(await readFile(file, 'utf8'), base), `/review/${id}`, `${c.req.path}?raw`));
  }
  return c.body(await readFile(file), 200, { 'Content-Type': type });
});

app.get('/static/:file', async c => {
  const file = await inside(PUBLIC, c.req.param('file'));
  if (!file) return c.notFound();
  const src = await readFile(file, 'utf8');
  if (file.endsWith('.ts')) return c.body(stripTypeScriptTypes(src), 200, { 'Content-Type': 'text/javascript; charset=utf-8' });
  if (file.endsWith('.css')) return c.body(src, 200, { 'Content-Type': 'text/css; charset=utf-8' });
  return c.notFound();
});

app.onError((err, c) => {
  console.error(err);
  const text = `The site could not read the factory: ${err.message}`;
  // a page's script reads every /api/ reply as JSON: an error there is JSON too, so the page shows the cause
  return c.req.path.startsWith('/api/') ? c.json({ error: `${text} Reload the page: if the item is still there, send it again.` }, 502) : c.text(text, 500);
});

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  serve({ fetch: app.fetch, hostname: HOST, port: PORT }, info => console.log(`factory site on http://${HOST}:${info.port}/`));
  factory.data().catch(err => console.error('first read failed', err));   // so the first page does not wait for it
}
