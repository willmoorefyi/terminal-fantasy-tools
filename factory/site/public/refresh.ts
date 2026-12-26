import './prio.ts';
// The review list reloads itself when what waits on the user changes.
let last: string | null = null;
async function poll(): Promise<void> {
  try {
    const r = await fetch('/api/count');
    const now = JSON.stringify(await r.json());
    if (last !== null && now !== last) location.reload();
    last = now;
  } catch (err) {
    console.warn('poll failed', err);
  }
}
setInterval(poll, 20000);
void poll();
