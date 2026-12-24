"""The factory's configuration: defaults, then factory/config.json, then the file named by FACTORY_CONFIG.

The two locations are the tools repo's own (config.sh, tfconfig.py): TF_GAME_REPO and TF_WIP_DIR.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.expanduser("~")

DEFAULTS = {
    "repo": os.environ.get("FF_REPO") or os.environ.get("TF_GAME_REPO") or HOME + "/personal/ff-game",
    "wip": os.environ.get("TF_WIP_DIR") or HOME + "/personal/terminal-fantasy-wip",
    "mainline": "mainline",
    "bd_version": "1.4",
    # ruling 8: runs start the way the user starts Claude
    "claude_cmd": ["claude", "--dangerously-skip-permissions", "--aws-profile", "wlmmoor"],
    "wrap": ["caffeinate", "-i"],
    "model": "us.anthropic.claude-fable-5-2",
    "fallback": "claude-opus-5-5",
    "user_settings": HOME + "/.claude/settings.json",
    "sandbox": True,
    "npm_ci": True,
    "code_slots": 1,
    "limits": {"worker": 5400, "reviewer": 1800, "batch": 7200, "art": 5400},   # seconds, about twice the usual
    "play_gate": ["npm", "run", "play"],          # the integrate step's gate, run in the f-int worktree
    "batch_min": 3,                   # a batch starts with this many approved beads waiting ...
    "batch_wait": 1800,               # ... or when the oldest has waited this long (seconds)
    "max_reviews": 2,                 # review rounds before the bead waits for the user
    "backup_dir": HOME + "/.local/share/tf-factory/beads-backup",
    "notify": True,
    "browser_mcp": os.path.expanduser("~/.config/tf-factory/playwright-chrome.json"),
    "tools_repo": os.path.dirname(HERE), "tools_mainline": "main",
    "verify_gate": ["npm", "run", "verify", "--", "--only"],
    "site_port": 4747, "max_fails": 2,                   # consecutive failed runs before the bead waits for the user
    "play_cmd": "timeout 900 npm run play",
}


def load(path=None):
    cfg = dict(DEFAULTS)
    for p in (os.path.join(HERE, "config.json"), path or os.environ.get("FACTORY_CONFIG")):
        if p and os.path.isfile(p):
            with open(p) as f:
                cfg.update(json.load(f))
    cfg["factory_dir"] = os.path.join(cfg["wip"], "factory")
    cfg["here"] = HERE
    return cfg


def areas():
    with open(os.path.join(HERE, "areas.json")) as f:
        return json.load(f)


def held_by(area_names):
    """The areas a bead with these area labels holds (an area may imply others)."""
    table = areas()["areas"]
    out = set()
    for a in area_names:
        out.add(a)
        out.update(table.get(a, {}).get("holds", []))
    return out
