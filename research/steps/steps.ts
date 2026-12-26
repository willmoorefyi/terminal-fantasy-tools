// The game's modelled curve as json. It imports the game's sources by a relative path: copy it into a folder one
// level below the game repo's root (e.g. <game>/scripts/) and run it from that root with vite-node.
import { mkdirSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { join, resolve } from 'node:path';
import { loadQuestWorld } from '../src/progression/questData.js';
import { createQuestContext } from '../src/progression/questProofs.js';
import { attachLate, loadLateData } from '../src/progression/questLateData.js';
import { curveOf } from '../src/progression/questCurve.js';

const root = resolve(process.cwd());
// the work folder of the step-measuring scripts (stepsenv.py: $TF_WIP_DIR/research/steps-orig; was a fixed folder under /tmp)
const work = join(process.env.TF_WIP_DIR || join(homedir(), 'personal', 'terminal-fantasy-wip'), 'research', 'steps-orig');
mkdirSync(work, { recursive: true });
const world = loadQuestWorld({ root });
const ctx = attachLate(createQuestContext(world, { strict: true }), loadLateData(root, {}));
const t0 = Date.now();
const curve = curveOf(ctx);
const segs = curve.segments.map((s) => ({
  stage: s.stage,
  battle: s.battle,
  fights: s.fights.reduce((a, f) => a + f.n, 0),
  extra: (s as unknown as { extra?: unknown }).extra,
}));
const points = [...curve.points.values()];
writeFileSync(join(work, 'curve.json'), JSON.stringify({ points, segs, fights: curve.fights, xp: curve.xp, gold: curve.gold,
  stages: world.quest.stages.map((s) => ({ id: s.id, grind: s.grind, band: s.band, boss: s.boss, maps: s.maps })) }, null, 1));
console.log('done', (Date.now() - t0) / 1000, 's', 'fights', curve.fights.toFixed(1), 'segs', segs.length);
