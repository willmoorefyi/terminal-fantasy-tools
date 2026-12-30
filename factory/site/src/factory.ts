// The site never touches the queue: it reads through `factory data` and writes through `factory answer`.
import { execFile, spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const CLI = process.env.FACTORY_CLI ?? fileURLToPath(new URL('../../factory', import.meta.url));

export interface Draft { title: string; description: string; acceptance: string; areas: string[]; priority: number; signoff: boolean }
export interface Item { free?: string[]; draft?: Draft | null; id: string; title: string; kind: string; ask: string; gate: string; asked_at: string; priority: number; branch: string; summary: string; description: string; acceptance: string }
export interface Row { id: string; title: string; phase?: string; priority: number; run?: string; lane?: string }
export interface Merged { batch: string; beads: string[]; merged_at: string; seconds?: number; returned?: string[] }
export interface Waiting { bead: string; branch: string; commits: number; why: string; age: string; cmd: string }
export interface Data { held?: { since: string; line: string } | null; paused: boolean; now: string; items: Item[]; flight: Row[]; ready: Row[]; batch: { id: string; beads: string[]; state: string } | null; merged: Merged[]; tools_waiting?: Waiting[]; repo: string; mainline: string; refs: string; areas: string[] }
export interface NewTask { title: string; desc: string; acceptance: string; areas: string[]; priority: number; signoff: boolean }

function run(args: string[], input?: string): Promise<string> {
  return new Promise((resolve, reject) => {
    const child = execFile(CLI, args, { timeout: 120_000, maxBuffer: 16 * 1024 * 1024 }, (err, stdout, stderr) => {
      if (err) {
        // with nothing on stderr the cause is the exit itself: say whether it was the time limit, a signal or a code
        const how = err.killed ? `stopped after the ${120}s limit` : err.signal ? `ended by ${err.signal}` : `exit code ${String(err.code)}`;
        reject(new Error(`factory ${args[0]} failed (${how}): ${(stderr || err.message).trim().slice(-400)}`));
      }
      else resolve(stdout);
    });
    if (input !== undefined) child.stdin?.end(input);
  });
}

let good: { at: number; data: Data } | null = null;
let pending: Promise<Data> | null = null;

function refresh(): Promise<Data> {
  // One read at a time: under load a read takes seconds, and a second one started meanwhile only slows both.
  // a read that fails is tried once more: a failure under load (the tick, a batch and the workers all read the queue) passes
  pending ??= run(['data']).catch(() => run(['data'])).then(out => {
    const d = JSON.parse(out) as Data;
    good = { at: Date.now(), data: d };
    return d;
  }).finally(() => { pending = null; });
  return pending;
}

/** `factory data`. A page gets the last read at once and a new read starts behind it when that one is over five
 *  seconds old; `fresh` (a write's own check) waits for a read. A read older than five minutes is never shown. */
export function data(fresh = false): Promise<Data> {
  const age = good ? Date.now() - good.at : Infinity;
  if (fresh || !good || age > 300_000) return refresh();
  if (age > 5000) refresh().catch(err => console.error('background read failed', err));
  return Promise.resolve(good.data);
}

export async function answer(bead: string, text: string): Promise<void> {
  await run(['answer', bead, '-'], text);
  good = null;
  tick();
}

/** File a task; without an acceptance and an area it is a bare note that waits for triage. Returns the bead id. */
export async function add(task: NewTask | { title: string; desc: string; draft: true }): Promise<string> {
  const out = await run(['add', '-'], JSON.stringify(task));
  good = null;
  tick();
  return out.trim().split('\n').at(-1) ?? '';
}

/** The user's priority for a task (0 highest, 4 lowest). */
export async function prio(bead: string, n: number): Promise<void> {
  await run(['prio', bead, String(n)]);
  good = null;
}

/** The user's word on a drafted task (approve as edited, revise with a remark, reject). */
export async function draft(bead: string, form: object): Promise<string> {
  const out = await run(['draft', bead, '-'], JSON.stringify(form));
  good = null;
  tick();
  return out.trim();
}

// Let the dispatcher act now instead of at its next two-minute tick; its own lock makes this safe.
function tick(): void {
  spawn(CLI, ['tick'], { detached: true, stdio: 'ignore' }).unref();
}
