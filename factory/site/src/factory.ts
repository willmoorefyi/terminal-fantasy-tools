// The site never touches the queue: it reads through `factory data` and writes through `factory answer`.
import { execFile, spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const CLI = process.env.FACTORY_CLI ?? fileURLToPath(new URL('../../factory', import.meta.url));

export interface Item { id: string; title: string; kind: string; ask: string; gate: string; asked_at: string; priority: number; branch: string; summary: string; description: string; acceptance: string }
export interface Row { id: string; title: string; phase?: string; priority: number; run?: string; lane?: string }
export interface Merged { batch: string; beads: string[]; merged_at: string; seconds?: number; returned?: string[] }
export interface Data { paused: boolean; now: string; items: Item[]; flight: Row[]; ready: Row[]; batch: { id: string; beads: string[]; state: string } | null; merged: Merged[]; repo: string; mainline: string; refs: string; areas: string[] }
export interface NewTask { title: string; desc: string; acceptance: string; areas: string[]; priority: number; signoff: boolean }

function run(args: string[], input?: string): Promise<string> {
  return new Promise((resolve, reject) => {
    const child = execFile(CLI, args, { timeout: 120_000, maxBuffer: 16 * 1024 * 1024 }, (err, stdout, stderr) => {
      if (err) reject(new Error(`factory ${args[0]} failed: ${(stderr || err.message).trim().slice(-400)}`));
      else resolve(stdout);
    });
    if (input !== undefined) child.stdin?.end(input);
  });
}

let cache: { at: number; data: Promise<Data> } | null = null;

/** `factory data`, shared by requests that land within a few seconds of each other. */
export function data(fresh = false): Promise<Data> {
  if (fresh || !cache || Date.now() - cache.at > 5000) {
    const p = run(['data']).then(out => JSON.parse(out) as Data);
    cache = { at: Date.now(), data: p };
    p.catch(() => { cache = null; });
  }
  return cache.data;
}

export async function answer(bead: string, text: string): Promise<void> {
  await run(['answer', bead, '-'], text);
  cache = null;
  // Let the dispatcher act on it now instead of at its next two-minute tick; its own lock makes this safe.
  spawn(CLI, ['tick'], { detached: true, stdio: 'ignore' }).unref();
}

/** File a task; without an acceptance and an area it is a bare note that waits for triage. Returns the bead id. */
export async function add(task: NewTask): Promise<string> {
  const out = await run(['add', '-'], JSON.stringify(task));
  cache = null;
  return out.trim().split('\n').at(-1) ?? '';
}
