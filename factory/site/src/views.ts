// Server-rendered pages. Every value from the queue or a form is escaped here (`e`); only a reference's own
// markdown is rendered as HTML, under a content policy that runs no inline script.
import type { Data, Item } from './factory.ts';
import { renderMd } from './refdoc.ts';
import type { RefDoc } from './refdoc.ts';

export const e = (s: unknown): string => String(s ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);

function page(title: string, body: string, script = ''): string {
  return `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>${e(title)}</title><link rel="stylesheet" href="/static/site.css">${script ? `<script type="module" src="${script}"></script>` : ''}</head>
<body><header class="top"><a href="/" class="brand">Factory</a><nav><a href="/">Review</a><a href="/queue">Queue</a><a href="/new">New task</a><a href="/history">Answers</a></nav></header>
<main>${body}</main></body></html>`;
}

const kindLabel = (k: string) => (k === 'signoff' ? 'Sign-off' : 'Question');

export function home(d: Data): string {
  const cards = d.items.map(i => `<a class="card ${e(i.kind)}" href="/review/${e(i.id)}">
<span class="tag">${kindLabel(i.kind)}</span><span class="id">${e(i.id)} &middot; P${e(i.priority)}</span>
<h3>${e(i.title)}</h3><p>${e(i.ask.slice(0, 260))}</p><span class="go">Review and answer &rarr;</span></a>`).join('');
  const flight = d.flight.map(r => `<tr><td><span class="ph ph-${e(r.phase)}">${e(r.phase)}</span></td><td class="id">${e(r.id)}</td><td>${e(r.title)}</td><td>${e(r.run)}</td></tr>`).join('');
  const merged = d.merged.map(m => `<tr><td>${e(m.merged_at)}</td><td>${e(m.beads.join(', '))}</td><td>${m.returned?.length ? 'returned: ' + e(m.returned.join(', ')) : ''}</td></tr>`).join('');
  return page('Factory review', `
<p class="status">${d.paused ? '<b class="warn">Paused</b>' : '<b class="ok">Running</b>'} &middot; ${e(d.now)} &middot; ${d.ready.length} ready${d.batch ? ` &middot; batch ${e(d.batch.id)}: ${e(d.batch.state)}` : ''}</p>
<h2>Needs you <span class="count">${d.items.length}</span></h2>
${cards ? `<div class="cards">${cards}</div>` : '<p class="empty">Nothing is waiting on you.</p>'}
<h2>In flight</h2>${flight ? `<table class="rows">${flight}</table>` : '<p class="empty">Nothing in flight.</p>'}
<h2>Merged</h2>${merged ? `<table class="rows">${merged}</table>` : '<p class="empty">Nothing yet.</p>'}`, '/static/refresh.ts');
}

export function queue(d: Data): string {
  const rows = d.ready.map(r => `<tr><td>P${e(r.priority)}</td><td class="id">${e(r.id)}</td><td>${e(r.title)}</td><td>${e((r.lane ?? '').replace('lane:', ''))}</td></tr>`).join('');
  return page('Factory queue', `<h2>Ready and not started <span class="count">${d.ready.length}</span></h2>
<p class="hint">Only the <b>code</b> lane is taken by workers today; <b>art</b> waits for the art director, <b>tools</b> and <b>triage</b> for their lanes.</p>
<table class="rows">${rows}</table>`);
}

function editor(name: string, placeholder: string): string {
  return `<div class="rt" data-name="${e(name)}"><div class="bar">
<button type="button" data-cmd="bold" title="Bold"><b>B</b></button><button type="button" data-cmd="italic" title="Italic"><i>I</i></button>
<button type="button" data-cmd="insertUnorderedList" title="List">&bull; List</button><button type="button" data-cmd="code" title="Code">&lt;/&gt;</button></div>
<div class="box" contenteditable="true" role="textbox" aria-multiline="true" data-placeholder="${e(placeholder)}"></div></div>`;
}

export function review(item: Item, doc: RefDoc, d: Data): string {
  const base = `/refs/${item.id}/`;
  const decisions = doc.decisions.map(dec => `<section class="decision" data-id="${e(dec.id)}" data-recommend="${e(dec.recommend)}" data-first="${e(dec.options[0].key)}">
<h2><span class="num">${e(dec.id)}</span>${e(dec.title)}</h2>
<div class="md">${renderMd(dec.bodyMd, base)}</div>
<fieldset><legend>Your choice</legend>
${dec.options.map(o => `<label class="opt${o.key === dec.recommend ? ' rec' : ''}"><input type="radio" name="d-${e(dec.id)}" value="${e(o.key)}">
<span class="key">${e(o.key)}</span><span class="txt">${renderMd(o.text, base).replace(/^<p>|<\/p>\s*$/g, '')}</span>${o.key === dec.recommend ? '<span class="badge">recommended</span>' : ''}</label>`).join('')}
<label class="opt other"><input type="radio" name="d-${e(dec.id)}" value="other"><span class="key">&times;</span><span class="txt">None of these: I will say what I want in the note</span></label>
</fieldset>
${dec.recommendMd ? `<div class="why md">${renderMd(dec.recommendMd, base)}</div>` : ''}
${editor(`note-${dec.id}`, 'Optional note on this decision')}</section>`).join('');
  const diff = item.branch ? `<p class="hint">Branch <code>${e(item.branch)}</code> &middot; <code>git -C ${e(d.repo)} diff ${e(d.mainline)}...${e(item.branch)}</code></p>` : '';
  return page(`${item.id}: ${item.title}`, `
<form id="review" data-bead="${e(item.id)}" data-gate="${e(item.gate)}" data-kind="${e(item.kind)}">
<div class="head"><span class="tag ${e(item.kind)}">${kindLabel(item.kind)}</span><span class="id">${e(item.id)}</span>
<h1>${e(doc.title || item.title)}</h1><p class="ask">${e(item.ask)}</p>${diff}</div>
${doc.introMd.trim() ? `<div class="md intro">${renderMd(doc.introMd, base)}</div>` : ''}
${doc.decisions.length > 1 ? '<p><button type="button" id="take-all" class="ghost">Select every recommendation</button></p>' : ''}
${decisions}
${doc.outroMd.trim() ? `<div class="md outro">${renderMd(doc.outroMd, base)}</div>` : ''}
<section class="overall"><h2>The whole request</h2>
${editor('note', item.kind === 'signoff' ? 'What to change, or why you reject it (optional when you approve)' : 'Anything else the worker should know (optional)')}
<p id="error" class="error" role="alert"></p>
<div class="actions">
<button type="submit" data-verdict="approve" class="approve">${item.kind === 'signoff' ? 'Approve' : 'Submit answers'}</button>
<button type="submit" data-verdict="changes" class="changes">Request changes</button>
<button type="submit" data-verdict="reject" class="reject">Reject the whole request</button></div>
<p class="hint">${item.kind === 'signoff'
    ? 'Approve merges the work as built. Choosing any option but the first, or Request changes, sends it back to a worker with your notes. Reject closes the task and keeps its branch.'
    : 'Submit sends your choices to the next worker run. Request changes sends it back with your notes; Reject tells the worker to drop the request.'}</p>
</section></form>
<section id="done" hidden><h1>Sent</h1><p>The factory has your answer and is acting on it.</p><pre id="sent"></pre><p><a href="/">Back to review</a></p></section>`, '/static/client.ts');
}

export function newTask(d: Data): string {
  return page('New task', `<form id="new"><div class="head"><h1>New task</h1>
<p class="hint">A title and a few words are enough: a task without an acceptance and an area waits for triage, which reads the code and writes the rest. Fill everything in and it is ready for a worker at once.</p></div>
<section class="overall"><label class="field">Title<input name="title" required maxlength="160" placeholder="Imperative, short: Fix the inn's price in Pravoka"></label>
<label class="field">What and why</label>${editor('desc', 'What should change, where, and why. File paths and scenario ids help.')}
<label class="field">Acceptance <span class="hint">(optional: how to tell it is done)</span></label>${editor('acceptance', 'Commands and what they print, what the screen shows')}
<fieldset><legend>Areas <span class="hint">(optional)</span></legend><div class="chips">${d.areas.map(a => `<label><input type="checkbox" name="area" value="${e(a)}">${e(a)}</label>`).join('')}</div></fieldset>
<div class="row"><label class="field">Priority <select name="priority"><option value="0">0 broken play</option><option value="1">1 playtest finding</option><option value="2" selected>2 default</option><option value="3">3 later</option><option value="4">4 someday</option></select></label>
<label class="check"><input type="checkbox" name="signoff"> I must approve it before it merges (art, a look, a design call)</label></div>
<p id="error" class="error" role="alert"></p><div class="actions"><button type="submit" class="approve">File the task</button></div></section></form>
<section id="done" hidden><h1>Filed</h1><p id="sent"></p><p><a href="/new">Another</a> &middot; <a href="/queue">The queue</a></p></section>`, '/static/newtask.ts');
}

export interface Past { bead: string; at: string; text: string }
export function history(rows: Past[]): string {
  const body = rows.map(r => `<section class="decision"><p><span class="id">${e(r.bead)}</span> &middot; ${e(r.at.replace('T', ' ').slice(0, 16))} &middot; <a href="/refs/${e(r.bead)}/index.html">reference</a></p><pre>${e(r.text)}</pre></section>`).join('');
  return page('Answers', `<h2>Your answers <span class="count">${rows.length}</span></h2>${body || '<p class="empty">No answer has been sent from the site yet.</p>'}`);
}

export function gone(id: string): string {
  return page('Not waiting', `<h1>${e(id)} is not waiting on you</h1><p>It was answered already, or the factory moved it on.</p><p><a href="/">Back to review</a></p>`);
}
