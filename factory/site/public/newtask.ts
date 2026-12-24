// The new-task form: sends the fields to the factory and shows the bead it filed.
import { noteOf, wireEditors } from './editor.ts';

wireEditors();
const form = document.querySelector<HTMLFormElement>('#new, #note')!;
const isNote = form.id === 'note';
const errorBox = document.querySelector<HTMLElement>('#error')!;

form.addEventListener('submit', async ev => {
  ev.preventDefault();
  const data = new FormData(form);
  const button = form.querySelector<HTMLButtonElement>('button[type=submit]')!;
  errorBox.textContent = '';
  button.disabled = true;
  try {
    const r = await fetch('/api/add', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(isNote ? { note: data.get('note') } : { title: data.get('title'), desc: noteOf('desc'), acceptance: noteOf('acceptance'),
        areas: data.getAll('area'), priority: Number(data.get('priority')), signoff: data.get('signoff') === 'on' }),
    });
    const out = await r.json() as { ok?: boolean; id?: string; ready?: boolean; error?: string };
    if (!r.ok || !out.ok) throw new Error(out.error ?? `the server answered ${r.status}`);
    form.hidden = true;
    document.querySelector<HTMLElement>('#sent')!.textContent = isNote ? `${out.id}: the agent is writing it up. The draft appears under Needs you, usually within five minutes.`
      : `${out.id}: ${out.ready ? 'ready for a worker' : 'waiting for triage, which will write its acceptance and areas'}.`;
    document.querySelector<HTMLElement>('#done')!.hidden = false;
  } catch (err) {
    errorBox.textContent = err instanceof Error ? err.message : String(err);
    button.disabled = false;
  }
});
