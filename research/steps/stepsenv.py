"""Locations of the step-measuring scripts in this folder (pass S1, docs/STEPS_ORIG_PLAN.md in the game repo).

  WORK      $TF_WIP_DIR/research/steps-ff1/: the work folder every script reads and writes (the decoded FF1 data,
            the json results). FF1's disassembly files go to WORK + 'ff1src/' (fetch.py <that folder> <file> ...),
            FF1 Randomizer's default.json to WORK + 'ff1r/'.
  MAPS      the game repo's compiled maps, assets/maps/ai/
  ANCHORS   the game repo's assets/data/world-anchors.yaml
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # the tools repo root: python3 -I leaves it off sys.path
import tfconfig  # noqa: E402  (TF_GAME_REPO, TF_WIP_DIR)

WORK = str(tfconfig.wip("research", "steps-ff1", mkdir=True)) + "/"
MAPS = str(tfconfig.GAME_REPO / "assets" / "maps" / "ai") + "/"
ANCHORS = str(tfconfig.GAME_REPO / "assets" / "data" / "world-anchors.yaml")
