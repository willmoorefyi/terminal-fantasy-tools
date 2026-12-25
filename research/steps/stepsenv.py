"""Locations of the step-measuring scripts in this folder (pass S1, docs/STEPS_ORIG_PLAN.md in the game repo).

  WORK      $TF_WIP_DIR/research/steps-orig/: the work folder every script reads and writes (the original's decoded data,
            the json results). The original's disassembly files go to WORK + 'origsrc/' (fetch2.py <owner/repo/branch/folder> <that folder>
            <file> ...; the source is named in the game repo's bibliography, docs/orig-facts/facts.md),
            the randomizer's default.json to WORK + 'origr/'.
  MAPS      the game repo's compiled maps, assets/maps/ai/
  ANCHORS   the game repo's assets/data/world-anchors.yaml
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # the tools repo root: python3 -I leaves it off sys.path
import tfconfig  # noqa: E402  (TF_GAME_REPO, TF_WIP_DIR)

WORK = str(tfconfig.wip("research", "steps-orig", mkdir=True)) + "/"
MAPS = str(tfconfig.GAME_REPO / "assets" / "maps" / "ai") + "/"
ANCHORS = str(tfconfig.GAME_REPO / "assets" / "data" / "world-anchors.yaml")
