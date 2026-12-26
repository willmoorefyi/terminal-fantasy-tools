import './prio.ts';
// The review form: rich-text notes (kept as markdown), option choices, and the submit.
import { noteOf, wireEditors } from './editor.ts';

const form = document.querySelector<HTMLFormElement>('#review')!;
const errorBox = document.querySelector<HTMLElement>('#error')!;

wireEditors();

document.querySelector('#take-all')?.addEventListener('click', () => {
  for (const d of document.querySelectorAll<HTMLElement>('.decision')) {
    const rec = d.dataset.recommend;
    const input = rec && d.querySelector<HTMLInputElement>(`input[value="${rec}"]`);
    if (input) input.checked = true;
  }
  refresh();
});

/** On a sign-off, any choice but the first option is a change request: say so on the button before the click. */
function refresh(): void {
  const approve = form.querySelector<HTMLButtonElement>('button.approve')!;
  if (form.dataset.kind !== 'signoff') return;
  const changed = Array.from(document.querySelectorAll<HTMLElement>('.decision')).some(d => {
    const picked = d.querySelector<HTMLInputElement>('input:checked');
    return picked && picked.value !== d.dataset.first;
  });
  approve.textContent = changed ? 'Send back with these choices' : 'Approve';
  approve.classList.toggle('changes', changed);
}
form.addEventListener('change', refresh);

form.addEventListener('submit', async ev => {
  ev.preventDefault();
  const verdict = (ev.submitter as HTMLButtonElement | null)?.dataset.verdict ?? 'approve';
  const decisions = Array.from(document.querySelectorAll<HTMLElement>('.decision')).map(d => ({
    id: d.dataset.id!, choice: d.querySelector<HTMLInputElement>('input:checked')?.value ?? '', note: noteOf(`note-${d.dataset.id}`),
  }));
  if (verdict === 'reject' && !confirm('Reject the whole request?')) return;
  errorBox.textContent = '';
  const buttons = form.querySelectorAll<HTMLButtonElement>('button[type=submit]');
  buttons.forEach(b => { b.disabled = true; });
  try {
    const r = await fetch(`/api/answer/${form.dataset.bead}`, {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ gate: form.dataset.gate, verdict, note: noteOf('note'), decisions }),
    });
    const out = await r.json() as { ok?: boolean; text?: string; error?: string };
    if (!r.ok || !out.ok) throw new Error(out.error ?? `the server answered ${r.status}`);
    form.hidden = true;
    document.querySelector<HTMLElement>('#sent')!.textContent = out.text ?? '';
    document.querySelector<HTMLElement>('#done')!.hidden = false;
    scrollTo(0, 0);
  } catch (err) {
    errorBox.textContent = err instanceof Error ? err.message : String(err);
    buttons.forEach(b => { b.disabled = false; });
  }
});
