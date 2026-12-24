# shellcheck shell=sh
# The one place every shell tool of this repo takes its locations from (the Python tools use tfconfig.py, same rules).
# Source it; it starts nothing and writes nothing:
#     . /path/to/terminal-fantasy-tools/config.sh
#
#   TF_GAME_REPO   the game checkout the tools read and import into   (default ~/personal/ff-game)
#   TF_WIP_DIR     transient packs, fetched renders, review sheets,   (default ~/personal/terminal-fantasy-wip)
#                  logs and the nightly's state (layout: tfconfig.py)
#
# Setting TF_GAME_REPO for one command (TF_GAME_REPO=<worktree> <tool>) points that run at a worktree
# while the default stays on the main checkout.
TF_GAME_REPO="${TF_GAME_REPO:-$HOME/personal/ff-game}"
TF_WIP_DIR="${TF_WIP_DIR:-$HOME/personal/terminal-fantasy-wip}"
export TF_GAME_REPO TF_WIP_DIR
