# shellcheck shell=sh
# The one place every shell tool of this repo takes its locations from (the Python tools use tfconfig.py, same rules).
# Source it; it starts nothing and writes nothing:
#     . /path/to/terminal-fantasy-tools/config.sh
#
#   TF_GAME_REPO   the game checkout the tools read and import into   (default ~/personal/ff-game)
#   TF_WIP_DIR     transient packs, fetched renders, review sheets,   (default ~/personal/terminal-fantasy-wip)
#                  logs and the nightly's state (layout: tfconfig.py)
#
# FF_REPO is the older name of TF_GAME_REPO. It still works and, when set, wins: it is the per-run override the tools
# have always documented (point one command at a worktree while TF_GAME_REPO stays on the main checkout).
TF_GAME_REPO="${FF_REPO:-${TF_GAME_REPO:-$HOME/personal/ff-game}}"
TF_WIP_DIR="${TF_WIP_DIR:-$HOME/personal/terminal-fantasy-wip}"
export TF_GAME_REPO TF_WIP_DIR
