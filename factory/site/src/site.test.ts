// The site's tests: the reference parser, the answer text, and the server's guards against a stand-in factory CLI.
import assert from 'node:assert/strict';
import { chmodSync, mkdirSync, mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { test } from 'node:test';
import { compose, parseDraft, parseNewTask, parseNote, parsePriority, parseSubmission } from './answer.ts';
import { parseRef, renderMd } from './refdoc.ts';

const MD = `# tf-x: two calls

Intro text.

<div class="ans">To take every recommendation: <code>factory answer tf-x "1A 2B"</code></div>

## 1. The menu

Body one. ![shot](a.png)

- **A** Keep it (as built).
- **B** Change it.

> Recommend **A**: it is built.

## 2. The name

- **A** Steady
- **B** Fire

> Recommend **B**: shorter.

## Notes

Not a decision.
`;

test('a reference is read as decisions with options and recommendations', () => {
  const doc = parseRef(MD);
  assert.equal(doc.title, 'tf-x: two calls');
  assert.deepEqual(doc.decisions.map(d => [d.id, d.title, d.options.length, d.recommend]), [['1', 'The menu', 2, 'A'], ['2', 'The name', 2, 'B']]);
  assert.match(doc.introMd, /Intro text/);
  assert.doesNotMatch(doc.introMd, /factory answer/);
  assert.match(doc.outroMd, /Not a decision/);
  assert.doesNotMatch(doc.decisions[0].bodyMd, /\*\*A\*\*/);
});

test('a reference with no decisions still parses', () => {
  const doc = parseRef('# t\n\nJust text.\n\n## The question\nWhat now?\n');
  assert.equal(doc.decisions.length, 0);
  assert.match(doc.introMd, /What now/);
});

test('relative pictures point at the bead folder', () => {
  const html = renderMd('![a](p.png) [x](list.txt) [y](https://example.invalid/)', '/refs/tf-x/');
  assert.match(html, /src="\/refs\/tf-x\/p.png"/);
  assert.match(html, /href="\/refs\/tf-x\/list.txt"/);
  assert.match(html, /href="https:\/\/example.invalid\/"/);
});

const doc = parseRef(MD);
const sub = (over: object) => ({ gate: 'g1', verdict: 'approve', note: '', decisions: [{ id: '1', choice: 'A', note: '' }, { id: '2', choice: 'B', note: '' }], ...over });

test('a sign-off with every first option is an approval the dispatcher reads', () => {
  const s = parseSubmission(sub({ decisions: [{ id: '1', choice: 'A', note: '' }, { id: '2', choice: 'A', note: 'fine' }] }), doc);
  const text = compose(s, doc, 'signoff');
  assert.match(text, /^approve: 1A 2A\n/);
  assert.match(text, /The user's note: fine/);
});

test('a sign-off with another option is a change request, never an approval', () => {
  const text = compose(parseSubmission(sub({}), doc), doc, 'signoff');
  assert.match(text, /^changes requested: 1A 2B/);
});

test('one button: the choices decide a sign-off, a follow-up pick keeps the approval, a question is answered', () => {
  const allA = { decisions: [{ id: '1', choice: 'A', note: '' }, { id: '2', choice: 'A', note: '' }] };
  assert.match(compose(parseSubmission(sub({ ...allA, verdict: 'changes' }), doc), doc, 'signoff'), /^approve: 1A 2A/);
  assert.match(compose(parseSubmission(sub({}), doc), doc, 'signoff', ['2']), /^approve: 1A 2B/);
  assert.match(compose(parseSubmission(sub({ decisions: [{ id: '1', choice: 'other', note: 'red roof' }, { id: '2', choice: 'A', note: '' }] }), doc), doc, 'signoff', ['2']), /^changes requested: 1: other 2A/);
  assert.match(compose(parseSubmission(sub({ verdict: 'changes' }), doc), doc, 'question'), /^answered: 1A 2B/);
});

test('a question is answered, a rejection needs a reason, other needs a note', () => {
  assert.match(compose(parseSubmission(sub({}), doc), doc, 'question'), /^answered: 1A 2B/);
  assert.throws(() => parseSubmission(sub({ verdict: 'reject' }), doc), /says why/);
  assert.match(compose(parseSubmission(sub({ verdict: 'reject', note: 'no' }), doc), doc, 'signoff'), /^reject: /);
  assert.throws(() => parseSubmission(sub({ decisions: [{ id: '1', choice: 'other', note: '' }, { id: '2', choice: 'B', note: '' }] }), doc), /needs a note/);
  assert.throws(() => parseSubmission(sub({ decisions: [{ id: '1', choice: 'Z', note: '' }, { id: '2', choice: 'B', note: '' }] }), doc), /no option Z/);
  assert.throws(() => parseSubmission(sub({ decisions: [{ id: '1', choice: 'A', note: '' }] }), doc), /2 is not answered/);
  assert.throws(() => parseSubmission(sub({ verdict: 'maybe' }), doc), /verdict/);
});

// The server against a stand-in CLI that serves data.json and records the answer it is given.
const dir = mkdtempSync(path.join(tmpdir(), 'site-test-'));
const refs = path.join(dir, 'refs');
mkdirSync(path.join(refs, 'tf-x'), { recursive: true });
writeFileSync(path.join(refs, 'tf-x', 'ref.md'), MD);
writeFileSync(path.join(refs, 'tf-x', 'a.png'), 'png');
writeFileSync(path.join(dir, 'secret.txt'), 'secret');
writeFileSync(path.join(dir, 'data.json'), JSON.stringify({ paused: false, now: 'now', flight: [], ready: [], batch: null, merged: [], tools_waiting: [{ bead: 'tf-w', branch: 'f/tf-w', commits: 2, why: 'it changes <factory/>', age: '3 h', cmd: 'git -C /t merge --no-ff f/tf-w' }], repo: '/r', mainline: 'mainline', refs, areas: ['battle', 'ui'],
  items: [{ id: 'tf-d', title: 'the inn', kind: 'draft', ask: 'Draft task for your review: Fix <the> inn', gate: 'g9', asked_at: '', priority: 2, branch: '', summary: '', description: 'the inn overcharges', acceptance: '',
    draft: { title: 'Fix <the> inn', description: 'why', acceptance: 'npm run play passes', areas: ['ui'], priority: 1, signoff: false } }, { id: 'tf-x', title: 'Two <b>calls</b>', kind: 'signoff', ask: 'ok?', gate: 'g1', asked_at: '', priority: 2, branch: 'f/tf-x', summary: '', description: '', acceptance: '' }] }));
const cli = path.join(dir, 'factory');
writeFileSync(cli, `#!/bin/sh\ncase "$1" in data) cat "${dir}/data.json";; answer) cat > "${dir}/answer-$2.txt";; add) cat > "${dir}/add.json"; echo tf-new;; draft) cat > "${dir}/draft-$2.json"; echo ok;; tick) :;; esac\n`);
chmodSync(cli, 0o755);
process.env.FACTORY_CLI = cli;
process.env.FACTORY_SITE_PORT = '4999';
const { app } = await import('./server.ts');
const H = { host: '127.0.0.1:4999' };
const post = (body: unknown, headers: Record<string, string> = {}) => app.request('/api/answer/tf-x', { method: 'POST',
  headers: { ...H, origin: 'http://127.0.0.1:4999', 'content-type': 'application/json', ...headers }, body: JSON.stringify(body) });

test('pages render, escaped, for the local host only', async () => {
  const home = await app.request('/', { headers: H });
  assert.equal(home.status, 200);
  const html = await home.text();
  assert.match(html, /Two &#60;b&#62;calls/);
  assert.match(html, /Closed but not in force.*f\/tf-w.*2 commits, closed 3 h ago.*it changes &#60;factory\/&#62;.*merge --no-ff f\/tf-w/s);
  assert.equal((await app.request('/', { headers: { host: 'evil.example:4999' } })).status, 403);
  const review = await (await app.request('/review/tf-x', { headers: H })).text();
  assert.match(review, /name="d-1" value="A"/);
  assert.match(review, /recommended/);
  assert.equal((await app.request('/review/tf-none', { headers: H })).status, 404);
});

test('reference files are served from the bead folder and nowhere else', async () => {
  assert.equal((await app.request('/refs/tf-x/a.png', { headers: H })).status, 200);
  assert.equal((await app.request('/refs/tf-x/..%2F..%2Fsecret.txt', { headers: H })).status, 404);
  assert.equal((await app.request('/refs/tf-x/../../secret.txt', { headers: H })).status, 404);
  assert.equal((await app.request('/static/client.ts', { headers: H })).headers.get('content-type'), 'text/javascript; charset=utf-8');
});

test('an answer is refused from another origin, with a stale gate, or malformed; a good one reaches the factory', async () => {
  assert.equal((await post(sub({}), { origin: 'http://evil.example' })).status, 403);
  assert.equal((await post(sub({}), { 'content-type': 'text/plain' })).status, 415);
  assert.equal((await post(sub({ gate: 'old' }))).status, 409);
  assert.equal((await post(sub({ verdict: 'nope' }))).status, 400);
  const ok = await post(sub({ decisions: [{ id: '1', choice: 'A', note: '' }, { id: '2', choice: 'A', note: '' }], note: '**good**' }));
  assert.equal(ok.status, 200);
  const sent = readFileSync(path.join(dir, 'answer-tf-x.txt'), 'utf8');
  assert.match(sent, /^approve: 1A 2A/);
  assert.match(sent, /\*\*good\*\*/);
  assert.match(readFileSync(path.join(refs, 'tf-x', 'answer-g1.json'), 'utf8'), /"verdict": "approve"/);
});

test('a priority change is a whole number from 0 to 4, and the pages carry the boxes', () => {
  assert.equal(parsePriority({ priority: 3 }), 3);
  assert.throws(() => parsePriority({ priority: 5 }), /0 to 4/);
  assert.throws(() => parsePriority({}), /0 to 4/);
  assert.throws(() => parsePriority(null), /0 to 4/);
});

test('a new task needs a title, a known area and a priority from 0 to 4', () => {
  const t = parseNewTask({ title: ' Fix\nit ', desc: 'd', acceptance: 'a', areas: ['ui'], priority: 1, signoff: true }, ['battle', 'ui']);
  assert.deepEqual(t, { title: 'Fix it', desc: 'd', acceptance: 'a', areas: ['ui'], priority: 1, signoff: true });
  assert.equal(parseNewTask({ title: 'note' }, []).priority, 4);
  assert.throws(() => parseNewTask({ title: '' }, []), /needs a title/);
  assert.throws(() => parseNewTask({ title: 'x'.repeat(161) }, []), /160/);
  assert.throws(() => parseNewTask({ title: 't', areas: ['nope'] }, ['ui']), /unknown area nope/);
  assert.throws(() => parseNewTask({ title: 't', priority: 9 }, []), /0 to 4/);
  assert.throws(() => parseNewTask('t', []), /not an object/);
});

test('a task filed on the site reaches the factory; a bare note is marked for triage; another origin is refused', async () => {
  const add = (body: unknown, headers: Record<string, string> = {}) => app.request('/api/add', { method: 'POST',
    headers: { ...H, origin: 'http://127.0.0.1:4999', 'content-type': 'application/json', ...headers }, body: JSON.stringify(body) });
  assert.equal((await add({ title: 't' }, { origin: 'http://evil.example' })).status, 403);
  assert.equal((await add({ title: '' })).status, 400);
  const full = await add({ title: 'Fix it', acceptance: 'works', areas: ['ui'], priority: 1 });
  assert.deepEqual(await full.json(), { ok: true, id: 'tf-new', ready: true });
  assert.equal(JSON.parse(readFileSync(path.join(dir, 'add.json'), 'utf8')).title, 'Fix it');
  assert.equal((await (await add({ title: 'a note' })).json()).ready, false);
  assert.equal((await app.request('/new', { headers: H })).status, 200);
  assert.equal((await app.request('/new/manual', { headers: H })).status, 200);
  assert.deepEqual(await (await add({ note: 'The inn overcharges.\nCheck the others.' })).json(), { ok: true, id: 'tf-new', ready: false });
  assert.deepEqual(JSON.parse(readFileSync(path.join(dir, 'add.json'), 'utf8')), { title: 'The inn overcharges.', desc: 'The inn overcharges.\nCheck the others.', draft: true });
  assert.equal((await add({ note: '  ' })).status, 400);
});

test('the history lists the answers given, newest first', async () => {
  writeFileSync(path.join(refs, 'tf-x', 'answer-g0.json'), JSON.stringify({ at: '2026-01-01T00:00:00Z', text: 'older <i>answer</i>' }));
  writeFileSync(path.join(refs, 'tf-x', 'answer-bad.json'), '{');
  const html = await (await app.request('/history', { headers: H })).text();
  assert.match(html, /older &#60;i&#62;answer/);
  assert.ok(html.indexOf('approve: 1A 2A') < html.indexOf('older'), 'newest first');
});

test('a draft is shown filled in; approving sends the edited fields, revising needs a remark, a stale page is refused', async () => {
  const html = await (await app.request('/review/tf-d', { headers: H })).text();
  assert.match(html, /name="title" required maxlength="160" value="Fix &#60;the&#62; inn"/);
  assert.match(html, /value="ui" checked/);
  assert.match(html, /the inn overcharges/);
  const send = (body: unknown) => app.request('/api/draft/tf-d', { method: 'POST',
    headers: { ...H, origin: 'http://127.0.0.1:4999', 'content-type': 'application/json' }, body: JSON.stringify(body) });
  const ok = { action: 'approve', gate: 'g9', title: 'Fix every inn', desc: 'd', acceptance: 'a', areas: ['ui', 'battle'], priority: 3, signoff: true };
  assert.equal((await send({ ...ok, gate: 'old' })).status, 409);
  assert.equal((await send({ ...ok, areas: [] })).status, 400);
  assert.equal((await send({ action: 'revise', gate: 'g9', note: '' })).status, 400);
  assert.equal((await app.request('/api/draft/tf-x', { method: 'POST', headers: { ...H, origin: 'http://127.0.0.1:4999', 'content-type': 'application/json' }, body: '{}' })).status, 409);
  assert.equal((await send(ok)).status, 200);
  const sent = JSON.parse(readFileSync(path.join(dir, 'draft-tf-d.json'), 'utf8'));
  assert.deepEqual([sent.action, sent.title, sent.areas, sent.priority, sent.signoff], ['approve', 'Fix every inn', ['ui', 'battle'], 3, true]);
  assert.equal((await send({ action: 'revise', gate: 'g9', note: 'narrower' })).status, 200);
  assert.throws(() => parseDraft({ action: 'approve', title: 't', desc: 'd', acceptance: '', areas: ['ui'] }, ['ui']), /needs a title/);
  assert.equal(parseNote({ note: 'x'.repeat(150) }).title.length, 100);
});

test('the sign-in hold is shown as a banner on the home page, and only while it is set', async () => {
  const { home } = await import('./views.ts');
  const data = JSON.parse(readFileSync(path.join(dir, 'data.json'), 'utf8'));
  assert.doesNotMatch(home(data), /the sign-in expired/);
  const html = home({ ...data, held: { since: '18:36', line: 'Midway <session> expired' } });
  assert.match(html, /Held: the sign-in expired at 18:36/);
  assert.match(html, /Midway &#60;session&#62; expired/);
});

test('a markdown file of a reference folder is shown rendered, with its links kept inside the folder; ?raw gives the file', async () => {
  mkdirSync(path.join(refs, 'tf-x', 'sub'), { recursive: true });
  writeFileSync(path.join(refs, 'tf-x', 'sub', 'PLAN.md'), '# The plan\n\n| a | b |\n|---|---|\n| 1 | 2 |\n\n![p](p.png) [other](OTHER.md)\n');
  const res = await app.request('/refs/tf-x/sub/PLAN.md', { headers: H });
  assert.match(res.headers.get('content-type') ?? '', /text\/html/);
  const html = await res.text();
  assert.match(html, /<h1[^>]*>The plan<\/h1>/);
  assert.match(html, /<table>/);
  assert.match(html, /src="\/refs\/tf-x\/sub\/p.png"/);
  assert.match(html, /href="\/refs\/tf-x\/sub\/OTHER.md"/);
  assert.match(html, /href="\/review\/tf-x"/);
  const raw = await app.request('/refs/tf-x/sub/PLAN.md?raw', { headers: H });
  assert.match(await raw.text(), /^# The plan/);
  assert.equal((await app.request('/refs/tf-x/sub/PLAN.md', { headers: { host: 'evil.example:4999' } })).status, 403);
});
