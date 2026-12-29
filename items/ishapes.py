"""The item sheets' placeholder silhouettes (pass IA): one rough outline per kind of item, hatched in the placeholder
green. They only tell the image model how big the drawing is, where it sits and roughly what kind of thing it is."""
from PIL import Image, ImageChops, ImageDraw, ImageFilter

# each kind: (width / height, polygons and ellipses in a 100 x 100 box)
KINDS = {
    "bottle": (0.62, [("poly", [(38, 0), (62, 0), (62, 28), (92, 52), (92, 92), (80, 100), (20, 100), (8, 92), (8, 52), (38, 28)])]),
    "hut": (1.1, [("poly", [(50, 0), (100, 45), (90, 45), (90, 100), (10, 100), (10, 45), (0, 45)])]),
    "body": (0.9, [("poly", [(0, 8), (30, 0), (50, 12), (70, 0), (100, 8), (92, 38), (80, 34), (82, 100), (18, 100), (20, 34), (8, 38)])]),
    "robe": (0.8, [("poly", [(34, 0), (66, 0), (100, 40), (86, 52), (74, 40), (88, 100), (12, 100), (26, 40), (14, 52), (0, 40)])]),
    "ring": (1.0, [("ring", (0, 0, 100, 100), 24)]),
    "shield": (0.82, [("poly", [(0, 0), (100, 0), (100, 55), (50, 100), (0, 55)])]),
    "helmet": (0.95, [("poly", [(10, 100), (10, 42), (24, 14), (50, 0), (76, 14), (90, 42), (90, 100), (62, 100), (62, 60), (38, 60), (38, 100)])]),
    "glove": (0.72, [("poly", [(18, 100), (18, 52), (0, 34), (10, 24), (26, 36), (26, 6), (40, 6), (40, 0), (56, 0), (56, 4), (72, 4), (72, 12), (88, 12), (88, 56), (80, 100)])]),
    "thing": (1.0, [("ellipse", (0, 0, 100, 100))]),
}


# pass RG: a new weapon has no card picture to take a silhouette from. (width, height) of a rough shape per family,
# in the proportions the row allows (a row's box is 720 x 142 at most): "bar" a rounded bar, "round" an ellipse.
WEAPONS = {
    "spear": ("bar", 700, 90), "polearm": ("bar", 700, 110), "staff": ("bar", 700, 64), "musket": ("bar", 700, 100),
    "great_sword": ("bar", 700, 110), "sword": ("bar", 640, 96), "katana": ("bar", 640, 80), "rapier": ("bar", 640, 90),
    "axe": ("bar", 600, 140), "hammer": ("bar", 600, 140), "mace": ("bar", 560, 120), "flail": ("bar", 620, 140),
    "scythe": ("bar", 640, 140), "kusarigama": ("bar", 560, 140), "knife": ("bar", 400, 80), "pistol": ("bar", 380, 140),
    "bow": ("bar", 560, 140), "crossbow": ("bar", 520, 140), "whip": ("round", 360, 140), "claw": ("round", 300, 140),
    "chakram": ("round", 140, 140), "orb": ("round", 140, 140),
    "harpoon": ("bar", 700, 90), "flask": ("round", 150, 190),    # pass RW
    "arc_blade": ("bar", 640, 80),    # the arc blades (sheet rw22): a katana-length blade, the katana's placeholder
}
LINES = {"costume": "body", "longcoat": "body", "hide": "body", "garb": "robe", "cloak": "robe", "hat": "helmet",
         "hood": "helmet", "bracers": "glove", "ring": "ring"}     # pass RG: a Remix armour record names its line


def weapon(family: str) -> Image.Image:
    """The solid placeholder mask of a new weapon of `family` (ilayout scales it to the row)."""
    what, w, h = WEAPONS[family]
    m = Image.new("L", (w, h), 0)
    dr = ImageDraw.Draw(m)
    dr.ellipse((0, 0, w - 1, h - 1), fill=255) if what == "round" else dr.rounded_rectangle((0, 0, w - 1, h - 1), radius=h // 3, fill=255)
    return m


def kind(item: dict) -> str:
    """The placeholder kind of an item of items.yaml, from its type, slot and name."""
    name, slot = item["name"].lower(), item.get("slot")
    if "line" in item:
        return LINES.get(item["line"], "thing")
    if item["type"] == "consumable":
        return "hut" if name in ("tent", "cabin", "house") else "thing" if "down" in name else "bottle"
    if item["type"] == "armor":
        if any(w in name for w in ("armlet", "bracelet", "ring")):
            return "ring"
        if any(w in name for w in ("robe", "cloth", "cape")):
            return "robe"
        return {"shield": "shield", "helmet": "thing" if "ribbon" in name else "helmet", "hands": "glove"}.get(slot, "body")
    return "thing"


def mask(kind_name: str, height: int) -> Image.Image:
    ratio, parts = KINDS[kind_name]
    w, s = round(height * ratio), 4                   # drawn 4x and reduced: smooth edges before the threshold
    big = Image.new("L", (w * s, height * s), 0)
    dr = ImageDraw.Draw(big)
    fx, fy = w * s / 100, height * s / 100
    for what, pts, *more in parts:
        if what == "poly":
            dr.polygon([(x * fx, y * fy) for x, y in pts], fill=255)
        else:
            x0, y0, x1, y1 = pts
            dr.ellipse((x0 * fx, y0 * fy, x1 * fx - 1, y1 * fy - 1), fill=255)
            if what == "ring":
                t = more[0]
                dr.ellipse(((x0 + t) * fx, (y0 + t) * fy, (x1 - t) * fx - 1, (y1 - t) * fy - 1), fill=0)
    return big.resize((w, height), Image.LANCZOS).point(lambda v: 255 if v >= 128 else 0)


def hatched(kind_name: str, height: int, edge: int = 5, stripe: int = 7, gap: int = 9) -> Image.Image:
    """The silhouette as a paste mask: a solid `edge` px outline and diagonal stripes inside (the rest stays background)."""
    m = mask(kind_name, height)
    inner = m.filter(ImageFilter.MinFilter(2 * edge + 1))
    stripes = Image.new("L", m.size, 0)
    dr = ImageDraw.Draw(stripes)
    for x in range(-m.height, m.width, stripe + gap):
        dr.polygon([(x, 0), (x + stripe, 0), (x + stripe + m.height, m.height), (x + m.height, m.height)], fill=255)
    out = ImageChops.lighter(ImageChops.subtract(m, inner), ImageChops.multiply(inner, stripes))
    return out.point(lambda v: 255 if v >= 128 else 0)
