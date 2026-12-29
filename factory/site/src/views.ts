// Server-rendered pages. Every value from the queue or a form is escaped here (`e`); only a reference's own
// markdown is rendered as HTML, under a content policy that runs no inline script.
import type { Data, Draft, Item } from './factory.ts';
import { renderMd } from './refdoc.ts';
import type { RefDoc } from './refdoc.ts';

export const e = (s: unknown): string => String(s ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);

function page(title: string, body: string, script = ''): string {
  return `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>${e(title)}</title><link rel="stylesheet" href="/static/site.css">${script ? `<script type="module" src="${script}"></script>` : ''}</head>
<body><header class="top"><a href="/" class="brand">Factory</a><nav><a href="/">Review</a><a href="/queue">Queue</a><a href="/new">New task</a><a href="/history">Answers</a></nav></header>
<main>${body}</main></body></html>`;
}

/** A markdown file of a task's reference folder, rendered (the file itself is at `raw`). */
export function doc(name: string, html: string, back: string, raw: string): string {
  return page(name, `<p class="hint"><a href="${e(back)}">&larr; back to the task</a> &middot; ${e(name)} &middot; <a href="${e(raw)}">raw file</a></p><article class="md">${html}</article>`);
}

const PRIOS = ['0 broken play', '1 urgent', '2 high', '3 medium', '4 low (default)'];
const prioOptions = (now: number) => PRIOS.map((p, i) => `<option value="${i}"${i === now ? ' selected' : ''}>${p}</option>`).join('');
/** A box that changes a task's priority at once (public/prio.ts). */
const prioBox = (id: string, now: number) => `<select class="prio" data-id="${e(id)}" aria-label="Priority of ${e(id)}">${PRIOS.map((p, i) => `<option value="${i}"${i === now ? ' selected' : ''}>P${i}</option>`).join('')}</select>`;

const kindLabel = (k: string) => (k === 'signoff' ? 'Sign-off' : k === 'draft' ? 'Draft task' : 'Question');

export function home(d: Data): string {
  const cards = d.items.map(i => `<a class="card ${e(i.kind)}" href="/review/${e(i.id)}">
<span class="tag">${kindLabel(i.kind)}</span><span class="id">${e(i.id)} &middot; P${e(i.priority)}</span>
<h3>${e(i.title)}</h3><p>${e(i.ask.slice(0, 260))}</p><span class="go">Review and answer &rarr;</span></a>`).join('');
  const flight = d.flight.map(r => `<tr><td><span class="ph ph-${e(r.phase)}">${e(r.phase)}</span></td><td>${prioBox(r.id, r.priority)}</td><td class="id">${e(r.id)}</td><td>${e(r.title)}</td><td>${e(r.run)}</td></tr>`).join('');
  const merged = d.merged.map(m => `<tr><td>${e(m.merged_at)}</td><td>${e(m.beads.join(', '))}</td><td>${m.returned?.length ? 'returned: ' + e(m.returned.join(', ')) : ''}</td></tr>`).join('');
  // tools-repo branches of closed beads that are not in the tools mainline (a factory/ change is merged by hand):
  // shown until the merge, because the bead's change is not in force before it
  const waiting = (d.tools_waiting ?? []).map(w => `<tr><td class="id">${e(w.bead)}</td><td><code>${e(w.branch)}</code></td><td>${e(w.commits)} commit${w.commits > 1 ? 's' : ''}, closed ${e(w.age)} ago</td><td>${e(w.why)}<br><code>${e(w.cmd)}</code></td></tr>`).join('');
  return page('Factory review', `
<p class="status">${d.paused ? '<b class="warn">Paused</b>' : '<b class="ok">Running</b>'} &middot; ${e(d.now)} &middot; ${d.ready.length} ready${d.batch ? ` &middot; batch ${e(d.batch.id)}: ${e(d.batch.state)}` : ''}</p>
${d.held ? `<p class="held"><b>Held: the sign-in expired at ${e(d.held.since)}.</b> Run <code>mwinit</code>; the factory goes on by itself. <span class="hint">${e(d.held.line)}</span></p>` : ''}
${waiting ? `<div class="waiting"><h2>Closed but not in force <span class="count">${(d.tools_waiting ?? []).length}</span></h2>
<p>These beads are closed, but their tools-repo branch is not merged, so the change does not run yet. Merge each by hand.</p>
<table class="rows">${waiting}</table></div>` : ''}
<h2>Needs you <span class="count">${d.items.length}</span></h2>
${cards ? `<div class="cards">${cards}</div>` : '<p class="empty">Nothing is waiting on you.</p>'}
<h2>In flight</h2>${flight ? `<table class="rows">${flight}</table>` : '<p class="empty">Nothing in flight.</p>'}
<h2>Merged</h2>${merged ? `<table class="rows">${merged}</table>` : '<p class="empty">Nothing yet.</p>'}`, '/static/refresh.ts');
}

export function queue(d: Data): string {
  const rows = d.ready.map(r => `<tr><td>${prioBox(r.id, r.priority)}</td><td class="id">${e(r.id)}</td><td>${e(r.title)}</td><td>${e((r.lane ?? '').replace('lane:', ''))}</td></tr>`).join('');
  return page('Factory queue', `<h2>Ready and not started <span class="count">${d.ready.length}</span></h2>
<p class="hint">Only the <b>code</b> lane is taken by workers today; <b>art</b> waits for the art director, <b>tools</b> and <b>triage</b> for their lanes.</p>
<p class="hint">Every new task starts at P4. Raise the ones you want sooner: workers take the highest priority first, then the oldest. A change is saved as you pick it.</p>
<table class="rows">${rows}</table>`, '/static/prio.ts');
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
<form id="review" data-bead="${e(item.id)}" data-gate="${e(item.gate)}" data-kind="${e(item.kind)}" data-free="${e((item.free ?? []).join(' '))}">
<div class="head"><span class="tag ${e(item.kind)}">${kindLabel(item.kind)}</span><span class="id">${e(item.id)}</span> <label class="prio-label">Priority ${prioBox(item.id, item.priority)}</label>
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
<button type="submit" data-verdict="reject" class="reject">Reject the whole request</button></div>
<p class="hint">${item.kind === 'signoff'
    ? 'The button follows your choices. With every decision on its first option (the work as built) it reads <b>Approve</b> and merges the work. Any other option turns it into <b>Request changes</b> and sends the work back to a worker with what you chose and wrote. A note alone does not send it back: to ask for a change no option covers, pick "None of these" and say it in the note. Decisions that only pick follow-up tasks never change it. Reject closes the task and keeps its branch.'
    : 'Submit sends your choices and notes to the next worker run, whichever options you pick. Reject tells the worker to drop the request.'}</p>
</section></form>
<section id="done" hidden><h1>Sent</h1><p>The factory has your answer and is acting on it.</p><pre id="sent"></pre><p><a href="/">Back to review</a></p></section>`, '/static/client.ts');
}

export function newRequest(): string {
  return page('New task', `<form id="note"><div class="head"><h1>What do you want done?</h1>
<p class="hint">Say it in your own words. An agent reads the code, writes the task (description, acceptance, areas, priority) and puts the draft under <b>Needs you</b> in a few minutes. You approve it, edit it, or tell the agent what to change; only then does it enter the queue.</p></div>
<section class="overall"><textarea name="note" class="big" rows="8" required autofocus placeholder="The inn in Pravoka charges more than the sign says. Make them match, and check the other inns while you are there."></textarea>
<p id="error" class="error" role="alert"></p><div class="actions"><button type="submit" class="approve">Send to the agent</button></div>
<p class="hint">Know exactly what you want? <a href="/new/manual">Write the whole task yourself.</a></p></section></form>
<section id="done" hidden><h1>Sent</h1><p id="sent"></p><p><a href="/new">Another</a> &middot; <a href="/">Back to review</a></p></section>`, '/static/newtask.ts');
}

export function draft(item: Item, dr: Draft, d: Data): string {
  return page(`${item.id}: draft`, `<form id="draft" data-bead="${e(item.id)}" data-gate="${e(item.gate)}">
<div class="head"><span class="tag draft">Draft task</span><span class="id">${e(item.id)}</span><h1>Is this the task you meant?</h1>
<p class="hint">The agent wrote this from your request. Edit anything and approve it into the queue, or tell the agent what to change and it writes a new draft.</p></div>
<section class="decision"><h2>Your request</h2><pre class="said">${e(item.description)}</pre></section>
<section class="overall"><h2>The task</h2>
<label class="field">Title<input name="title" required maxlength="160" value="${e(dr.title)}"></label>
<label class="field">What and why<textarea name="desc" class="big" rows="12">${e(dr.description)}</textarea></label>
<label class="field">Acceptance <span class="hint">(how a worker and the reviewer tell it is done)</span><textarea name="acceptance" class="big" rows="6">${e(dr.acceptance)}</textarea></label>
<fieldset><legend>Areas</legend><div class="chips">${d.areas.map(a => `<label><input type="checkbox" name="area" value="${e(a)}"${dr.areas.includes(a) ? ' checked' : ''}>${e(a)}</label>`).join('')}</div></fieldset>
<div class="row"><label class="field">Priority <select name="priority">${prioOptions(dr.priority)}</select></label>
<label class="check"><input type="checkbox" name="signoff"${dr.signoff ? ' checked' : ''}> I must approve the result before it merges (art, a look, a design call)</label></div>
<h2>Or tell the agent</h2>
<textarea name="note" class="big" rows="4" placeholder="What to change in the draft: narrower, another approach, something it missed. Needed for Revise; optional for Reject."></textarea>
<p id="error" class="error" role="alert"></p>
<div class="actions"><button type="submit" data-action="approve" class="approve">Approve into the queue</button>
<button type="submit" data-action="revise" class="changes">Ask the agent to revise</button>
<button type="submit" data-action="reject" class="reject">Reject</button></div>
<p class="hint">Approve files the task exactly as the fields read now. Revise keeps your edits out and sends your remark to the agent, which writes a new draft.</p></section></form>
<section id="done" hidden><h1>Sent</h1><p id="sent"></p><p><a href="/">Back to review</a></p></section>`, '/static/draft.ts');
}

export function newTask(d: Data): string {
  return page('New task', `<form id="new"><div class="head"><h1>New task, written by hand</h1>
<p class="hint">Fill everything in and it is ready for a worker at once. <a href="/new">Or say it in a few words and let the agent write it.</a></p></div>
<section class="overall"><label class="field">Title<input name="title" required maxlength="160" placeholder="Imperative, short: Fix the inn's price in Pravoka"></label>
<label class="field">What and why</label>${editor('desc', 'What should change, where, and why. File paths and scenario ids help.')}
<label class="field">Acceptance <span class="hint">(optional: how to tell it is done)</span></label>${editor('acceptance', 'Commands and what they print, what the screen shows')}
<fieldset><legend>Areas <span class="hint">(optional)</span></legend><div class="chips">${d.areas.map(a => `<label><input type="checkbox" name="area" value="${e(a)}">${e(a)}</label>`).join('')}</div></fieldset>
<div class="row"><label class="field">Priority <select name="priority">${prioOptions(4)}</select></label>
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
