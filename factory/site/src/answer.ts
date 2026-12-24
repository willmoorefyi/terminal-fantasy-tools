// The user's submitted form, checked and turned into the text that resolves the bead's gate. The dispatcher reads
// the first word of a sign-off answer: "approve..." merges, "reject..." closes, anything else goes back to a worker.
import type { RefDoc } from './refdoc.ts';

export type Verdict = 'approve' | 'changes' | 'reject';
export interface Choice { id: string; choice: string; note: string }
export interface Submission { gate: string; verdict: Verdict; note: string; decisions: Choice[] }

const MAX_NOTE = 8000;
const OTHER = 'other';

function text(v: unknown, what: string): string {
  if (typeof v !== 'string') throw new Error(`${what} must be text`);
  if (v.length > MAX_NOTE) throw new Error(`${what} is longer than ${MAX_NOTE} characters`);
  return v.replace(/\r/g, '').replace(/[\u0000-\u0008\u000b-\u001f]/g, '').trim();
}

export function parseSubmission(body: unknown, doc: RefDoc): Submission {
  if (typeof body !== 'object' || body === null) throw new Error('the form is not an object');
  const b = body as Record<string, unknown>;
  if (b.verdict !== 'approve' && b.verdict !== 'changes' && b.verdict !== 'reject') throw new Error('verdict must be approve, changes or reject');
  const raw = Array.isArray(b.decisions) ? b.decisions : [];
  const decisions: Choice[] = [];
  for (const d of doc.decisions) {
    const got = raw.find(r => typeof r === 'object' && r !== null && (r as Record<string, unknown>).id === d.id) as Record<string, unknown> | undefined;
    const choice = got ? text(got.choice ?? '', `decision ${d.id}'s choice`) : '';
    const note = got ? text(got.note ?? '', `decision ${d.id}'s note`) : '';
    if (choice && choice !== OTHER && !d.options.some(o => o.key === choice)) throw new Error(`decision ${d.id} has no option ${choice}`);
    if (choice === OTHER && !note) throw new Error(`decision ${d.id}: "other" needs a note that says what you want`);
    if (b.verdict !== 'reject' && !choice) throw new Error(`decision ${d.id} is not answered`);
    decisions.push({ id: d.id, choice, note });
  }
  const note = text(b.note ?? '', 'the note');
  if (b.verdict === 'reject' && !note) throw new Error('a rejection needs a note that says why');
  if (b.verdict === 'changes' && !note && !decisions.some(d => d.note || d.choice === OTHER)) throw new Error('say what to change, in a note');
  return { gate: text(b.gate ?? '', 'the gate'), verdict: b.verdict, note, decisions };
}

/** A sign-off is "as built" only when every decision took its first option; anything else is a change request. */
export function effectiveVerdict(s: Submission, doc: RefDoc, kind: string): Verdict {
  if (kind === 'signoff' && s.verdict === 'approve'
    && s.decisions.some(d => d.choice !== doc.decisions.find(x => x.id === d.id)!.options[0].key)) return 'changes';
  return s.verdict;
}

export function compose(s: Submission, doc: RefDoc, kind: string): string {
  const verdict = effectiveVerdict(s, doc, kind);
  const picks = s.decisions.filter(d => d.choice).map(d => (d.choice === OTHER ? `${d.id}: other` : `${d.id}${d.choice}`)).join(' ');
  const head = verdict === 'approve' ? (kind === 'signoff' ? 'approve' : 'answered')
    : verdict === 'reject' ? 'reject' : 'changes requested';
  const lines = [picks ? `${head}: ${picks}` : head];
  for (const d of s.decisions) {
    if (!d.choice && !d.note) continue;
    const dec = doc.decisions.find(x => x.id === d.id)!;
    const opt = dec.options.find(o => o.key === d.choice);
    lines.push(`- ${d.id}. ${dec.title}: ${opt ? `${opt.key} (${opt.text})` : d.choice === OTHER ? 'none of the options' : 'not answered'}`
      + (d.note ? `\n  The user's note: ${d.note.replace(/\n/g, '\n  ')}` : ''));
  }
  if (s.note) lines.push(`The user's note on the whole request: ${s.note}`);
  return lines.join('\n');
}

/** The new-task form, checked: a title, optional description and acceptance, areas from the factory's list. */
export function parseNewTask(body: unknown, known: string[]): { title: string; desc: string; acceptance: string; areas: string[]; priority: number; signoff: boolean } {
  if (typeof body !== 'object' || body === null) throw new Error('the form is not an object');
  const b = body as Record<string, unknown>;
  const title = text(b.title ?? '', 'the title').replace(/\n/g, ' ');
  if (!title) throw new Error('a task needs a title');
  if (title.length > 160) throw new Error('the title is longer than 160 characters');
  const areas = Array.isArray(b.areas) ? b.areas.map(a => String(a)) : [];
  const bad = areas.filter(a => !known.includes(a));
  if (bad.length) throw new Error(`unknown area ${bad.join(', ')}`);
  const priority = Number(b.priority ?? 2);
  if (!Number.isInteger(priority) || priority < 0 || priority > 4) throw new Error('priority is 0 to 4');
  return { title, desc: text(b.desc ?? '', 'the description'), acceptance: text(b.acceptance ?? '', 'the acceptance'), areas, priority, signoff: b.signoff === true };
}
