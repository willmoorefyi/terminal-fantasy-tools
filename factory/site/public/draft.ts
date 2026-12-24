// The draft page: approve the task as the fields read now, send a remark back to the agent, or reject.
const form = document.querySelector<HTMLFormElement>('#draft')!;
const errorBox = document.querySelector<HTMLElement>('#error')!;

form.addEventListener('submit', async ev => {
  ev.preventDefault();
  const button = (ev as SubmitEvent).submitter as HTMLButtonElement | null;
  const action = button?.dataset.action ?? 'approve';
  const data = new FormData(form);
  errorBox.textContent = '';
  const buttons = [...form.querySelectorAll<HTMLButtonElement>('button[type=submit]')];
  buttons.forEach(b => { b.disabled = true; });
  try {
    const r = await fetch(`/api/draft/${form.dataset.bead}`, {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ action, gate: form.dataset.gate, note: data.get('note'), title: data.get('title'), desc: data.get('desc'),
        acceptance: data.get('acceptance'), areas: data.getAll('area'), priority: Number(data.get('priority')), signoff: data.get('signoff') === 'on' }),
    });
    const out = await r.json() as { ok?: boolean; text?: string; error?: string };
    if (!r.ok || !out.ok) throw new Error(out.error ?? `the server answered ${r.status}`);
    form.hidden = true;
    document.querySelector<HTMLElement>('#sent')!.textContent = action === 'approve' ? 'The task is in the queue.'
      : action === 'revise' ? 'The agent has your remark; a new draft will appear under Needs you.' : 'The draft is dropped.';
    document.querySelector<HTMLElement>('#done')!.hidden = false;
  } catch (err) {
    errorBox.textContent = err instanceof Error ? err.message : String(err);
    buttons.forEach(b => { b.disabled = false; });
  }
});
