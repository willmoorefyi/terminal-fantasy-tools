"""Shared by the item-art tools (pass IA): the game's item tables, the sheet geometry and the placeholder colour."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import tfconfig  # noqa: E402

import yaml  # noqa: E402

GAME = tfconfig.GAME_REPO
CANVAS = (1536, 1024)
MAGENTA = (255, 0, 255)
GREEN = (60, 176, 67)            # #3CB043: every placeholder; a render that still shows it has not replaced it
PACKS = tfconfig.wip("packs", "item-art")


def art() -> dict:
    return yaml.safe_load((GAME / "assets-src/gen/item_art.yaml").read_text())


def items() -> dict[str, dict]:
    """The classic items and, when the checkout has them, the Remix gear records (pass RG, assets/data/remix/items.yaml)."""
    rows = yaml.safe_load((GAME / "assets/data/items.yaml").read_text())
    remix = GAME / "assets/data/remix/items.yaml"
    rows += yaml.safe_load(remix.read_text()) if remix.exists() else []
    return {i["id"]: i for i in rows}


def sheet_ids(sheet: str, only: str | None) -> list[str]:
    """The item ids of a sheet in sheet order: `only` (a,b,c: a redo sheet), else the rows of item_art.yaml naming it."""
    rows = art()["items"]
    ids = only.split(",") if only else [k for k, v in rows.items() if v["sheet"] == sheet]
    bad = [k for k in ids if k not in rows]
    if bad or not ids:
        raise SystemExit(f"{sheet}: no items, or ids that item_art.yaml does not hold: {bad}")
    return ids


def kind_of(sheet: str, ids: list[str]) -> str:
    """`weapon` (rows) when every item is a weapon, else `item` (the 3 x 3 grid)."""
    table = items()
    kinds = {"weapon" if table[k]["type"] == "weapon" else "item" for k in ids}
    if len(kinds) != 1:
        raise SystemExit(f"{sheet}: weapons and other items on one sheet")
    return kinds.pop()


def label(item: dict) -> str:
    return item["name"].upper()


def pack_dir(sheet: str, out: str | None) -> Path:
    p = Path(out) if out else PACKS / sheet
    p.mkdir(parents=True, exist_ok=True)
    return p


def arg(argv: list[str], flag: str) -> str | None:
    """The value after `flag`, removed from argv; None when absent."""
    if flag not in argv:
        return None
    i = argv.index(flag)
    v = argv[i + 1]
    del argv[i:i + 2]
    return v
