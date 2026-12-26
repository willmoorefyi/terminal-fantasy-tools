// The priority boxes (queue rows, in-flight rows, a review page): a change is sent at once.
export function wirePriority(): void {
  for (const box of document.querySelectorAll<HTMLSelectElement>('select.prio')) {
    let was = box.value;
    box.addEventListener('change', async () => {
      box.disabled = true;
      try {
        const r = await fetch(`/api/prio/${box.dataset.id}`, { method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ priority: Number(box.value) }) });
        const out = await r.json() as { ok?: boolean; error?: string };
        if (!r.ok || !out.ok) throw new Error(out.error ?? `the server answered ${r.status}`);
        was = box.value;
        box.title = 'saved';
      } catch (err) {
        box.value = was;
        box.title = err instanceof Error ? err.message : String(err);
        alert(`The priority was not changed: ${box.title}`);
      } finally {
        box.disabled = false;
      }
    });
  }
}
wirePriority();
