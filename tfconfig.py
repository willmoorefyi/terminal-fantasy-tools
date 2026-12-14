"""The one place every Python tool of this repo takes its locations from (the shell tools use config.sh, same rules).

  TF_GAME_REPO   the game checkout the tools read and import into   (default ~/personal/ff-game)
  TF_WIP_DIR     transient packs, fetched renders, review sheets,   (default ~/personal/terminal-fantasy-wip)
                 logs and the nightly's state

FF_REPO is the older name of TF_GAME_REPO. It still works and, when set, wins: it is the per-run override the tools
have always documented (point one command at a worktree while TF_GAME_REPO stays on the main checkout).

Layout under TF_WIP_DIR (created on demand, nothing in it is a source of truth):
  packs/<pipeline>/<job>/      a job pack: prompt.txt, the reference images, layout.json
  renders/<pipeline>/<job>/    the renders fetched from the Drive, awaiting import
  review/<pipeline>/...        review sheets, comparison pages, lint strips
  hw/                          pass HW debug sheets and the class x profile matrix (hw/p1/profiles.json)
  logs/<run>/                  logs of the integration gate scripts
  tmp/                         short-lived files a tool writes and reads back in the same run
  verify/                      the nightly's reports, logs, lock and state

The tools run with `python3 -I`, which leaves the script's folder and this repo's root off sys.path, so each tool
starts with:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1])); import tfconfig
"""
from __future__ import annotations

import os
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
_HOME = Path.home()


def _first(*names: str) -> str | None:
    """The first of these environment variables that is set and not empty."""
    for n in names:
        v = os.environ.get(n)
        if v:
            return v
    return None


def game_repo(*overrides: str) -> Path:
    """The game checkout: a tool's own older variable(s) first (e.g. MSR_REPO), then FF_REPO, then TF_GAME_REPO."""
    v = _first(*overrides, "FF_REPO", "TF_GAME_REPO")
    return Path(v).expanduser() if v else _HOME / "personal" / "ff-game"


GAME_REPO = game_repo()
WIP_DIR = Path(_first("TF_WIP_DIR") or _HOME / "personal" / "terminal-fantasy-wip").expanduser()


def wip(*parts: str, mkdir: bool = False) -> Path:
    """A path under TF_WIP_DIR; mkdir=True creates it as a folder."""
    p = WIP_DIR.joinpath(*parts)
    if mkdir:
        p.mkdir(parents=True, exist_ok=True)
    return p


def packs(pipeline: str, mkdir: bool = False) -> Path:
    return wip("packs", pipeline, mkdir=mkdir)


def renders(pipeline: str, mkdir: bool = False) -> Path:
    return wip("renders", pipeline, mkdir=mkdir)


def review(pipeline: str, mkdir: bool = False) -> Path:
    return wip("review", pipeline, mkdir=mkdir)


def tmp(name: str) -> Path:
    """A file under TF_WIP_DIR/tmp (the folder is created): for a file one run writes and reads back."""
    return wip("tmp", mkdir=True) / name


def expand(path: str | os.PathLike) -> Path:
    """A path from a spec file: $TF_WIP_DIR, $TF_GAME_REPO and ~ expanded (unset variables take the values above)."""
    s = str(path).replace("${TF_WIP_DIR}", str(WIP_DIR)).replace("$TF_WIP_DIR", str(WIP_DIR))
    s = s.replace("${TF_GAME_REPO}", str(GAME_REPO)).replace("$TF_GAME_REPO", str(GAME_REPO))
    return Path(os.path.expandvars(s)).expanduser()


if __name__ == "__main__":   # python3 -I tfconfig.py: show what the tools will use
    print(f"TF_GAME_REPO={GAME_REPO}")
    print(f"TF_WIP_DIR={WIP_DIR}")
