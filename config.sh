# shellcheck shell=sh
# The one place every shell tool of this repo takes its locations from (the Python tools use tfconfig.py, same rules).
# Source it; it starts nothing and writes nothing:
#     . /path/to/terminal-fantasy-tools/config.sh
#
#   TF_GAME_REPO   the game checkout the tools read and import into   (default ~/personal/terminal-fantasy)
#   TF_WIP_DIR     transient packs, fetched renders, review sheets,   (default ~/personal/terminal-fantasy-wip)
#                  logs and the nightly's state (layout: tfconfig.py)
#
# To point one command at a worktree, set TF_GAME_REPO for that command: TF_GAME_REPO=<worktree> <tool>.
TF_GAME_REPO="${TF_GAME_REPO:-$HOME/personal/terminal-fantasy}"
TF_WIP_DIR="${TF_WIP_DIR:-$HOME/personal/terminal-fantasy-wip}"
export TF_GAME_REPO TF_WIP_DIR
