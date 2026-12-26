#!/usr/bin/env python3
"""The rename guard of the tools repo (pass RN step 8; the game repo's docs/RENAME_PLAN.md section 6).

A copy of the patterns of the game repo's tests/helpers/renameScan.ts, run over the live tools: every file git
lists (tracked, plus untracked and not ignored) outside `deprecated/` (parked material, never edited) and the
worktrees. It prints each line, and each file or folder name, that still carries the game's old name, and exits 1
when there is one. There is no allowlist: the live tools are expected to be clean.

    python3 -I rename_guard.py                 every hit as path:line: text (line 0 is the path's own name)
    python3 -I rename_guard.py --count         the number of hits per path only
    python3 -I rename_guard.py --selftest      the patterns against known lines
    python3 -I rename_guard.py PREFIX ...      only the paths under these prefixes (e.g. nightly/ msr/)

Not read: `import-sources.sha256` (the checksums of the sources as they were named in the retired scratch folder, a
record of ruling 5A's kind), and inside a line any run of 200 or more base64 characters (the image payloads of the
browser paste scripts under hw/webui, where three letters of the token turn up by chance).

The rules (each pattern is built from parts, so that this file holds none of them):
  1. the two words of the old title, any case, with a space, a hyphen, an underscore or nothing between them;
  2. the token followed by a number or a roman numeral, also inside identifiers, but not in a colour or a hash;
  3. the token with a known suffix or prefix (the style words, two later games, the old variables, the old keys);
  4. the bare token as a word, in prose only (markdown, and the comments of code, shell and YAML);
  5. the old folder name and its joined form, except under the retired scratch folder `~/temp/` (ruling 5A).
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

T = "f" * 2                      # the two-letter token, lower case
TU = T.upper()
WORDS = ("fin" + "al", "fan" + "tasy")
RETIRED_PARENT = "temp/"         # the retired scratch folder's parent: `~/temp/<folder>...` is exempt everywhere

R_WORDS = re.compile(f"{WORDS[0]}[ _-]?{WORDS[1]}", re.I)
R_NUMBER = re.compile(f"(?=([{T[0]}{TU[0]}]{{2}}(?:\\d+|[IVX]+(?![A-Za-z0-9]))))")
R_AFFIX = re.compile("|".join([
    f"(?<![0-9A-Za-z#]){TU}[- ]?(?:style|like)",
    f"(?<![0-9A-Za-z#]){TU}R(?![0-9A-Za-z])",
    f"(?<![0-9A-Za-z]){TU}G?_[A-Z]",
    f"(?<![0-9A-Za-z_.#/-]){T}\\.[a-z]",
]))
R_BARE = re.compile(f"(?<![0-9A-Za-z_#-]){TU}(?![0-9A-Za-z_])")
R_FOLDER = re.compile(f"(?<![0-9A-Za-z])(?<!{RETIRED_PARENT}){T}[-_]?game", re.I)
R_TACTICS = re.compile(f"(?<![0-9A-Za-z#]){TU}T(?![0-9A-Za-z])")
GRID_ROW = re.compile(r"^\s*[^\sa-z]+\s*$")          # a map grid's row in a YAML file
R_ANY = re.compile(f"{T}|{WORDS[0]}", re.I)          # every rule's match passes this cheap test

HEX = "0123456789abcdefABCDEF"
SLASH_COMMENT = re.compile(r"\.(ts|tsx|mjs|js)$")
HASH_COMMENT = re.compile(r"\.(py|sh|ya?ml)$")
YAML = re.compile(r"\.ya?ml$")
BINARY = re.compile(r"\.(png|jpe?g|gif|webp|ico|ogg|wav|mp3|ttf|woff2?|zip|gz|pdf|tsbuildinfo)$", re.I)
SNIFF_BYTES = 8192

SKIP_NAMES = {"node_modules", ".git", "dist", "__pycache__", ".DS_Store", "package-lock.json"}
SKIP_PATHS = {"deprecated", ".claude/worktrees", "import-sources.sha256"}
PAYLOAD = re.compile(r"[A-Za-z0-9+/=]{200,}")       # a base64 payload inside a line


def token_number_at(line: str, at: int, length: int) -> bool:
    """Rule 2 on one candidate: it counts unless it sits in a colour or a hash (after `#` or `0x`, or inside a run
    of six or more hexadecimal digits of one case) or ends a longer word; a capital after a lower-case letter is
    an identifier's word boundary, so it counts."""
    lo, hi = at, at + length
    while lo > 0 and line[lo - 1] in HEX:
        lo -= 1
    while hi < len(line) and line[hi] in HEX:
        hi += 1
    run, before = line[lo:hi], line[max(0, lo - 2):lo]
    if before.endswith("#") or before.lower().endswith("0x"):
        return False
    if len(run) >= 6 and (run == run.lower() or run == run.upper()):
        return False
    prev = line[at - 1] if at > 0 else ""
    if not (prev.isascii() and prev.isalnum()):
        return True
    return "a" <= prev <= "z" and line[at] == TU[0]


def has_token_number(line: str) -> bool:
    return any(token_number_at(line, m.start(), len(m.group(1))) for m in R_NUMBER.finditer(line))


def prose_of(path: str, line: str) -> str:
    """The prose of a line, for rule 4: a markdown file's whole line, a code or data line's comment, else nothing."""
    if path.endswith(".md"):
        return line
    lead = line.lstrip()
    if SLASH_COMMENT.search(path):
        if lead.startswith(("//", "*", "/*")):
            return lead
        at = line.find(" // ")
        return "" if at < 0 else line[at:]
    if HASH_COMMENT.search(path):
        if lead.startswith("#"):
            return lead
        at = line.find(" # ")
        return "" if at < 0 else line[at:]
    return ""


def line_matches(path: str, line: str) -> bool:
    if not R_ANY.search(line):
        return False
    if len(line) >= 200:
        line = PAYLOAD.sub("", line)
    if YAML.search(path) and GRID_ROW.match(line):
        return False
    if R_TACTICS.search(line) or R_WORDS.search(line) or R_AFFIX.search(line) or R_FOLDER.search(line):
        return True
    if has_token_number(line):
        return True
    prose = prose_of(path, line)
    return prose != "" and R_BARE.search(prose) is not None


def name_matches(name: str) -> bool:
    return bool(R_ANY.search(name)) and bool(
        R_WORDS.search(name) or R_AFFIX.search(name) or R_TACTICS.search(name) or R_FOLDER.search(name)
        or has_token_number(name))


def skipped(path: str) -> bool:
    prefix = ""
    for part in path.split("/"):
        prefix = part if not prefix else f"{prefix}/{part}"
        if part in SKIP_NAMES or prefix in SKIP_PATHS:
            return True
    return False


def files() -> list[str]:
    """The files git lists; without git, a walk of the folder (links not followed)."""
    try:
        out = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                             cwd=ROOT, capture_output=True, check=True, timeout=60).stdout.decode()
        return sorted({p for p in out.split("\0") if p and not p.endswith("/")})
    except (OSError, subprocess.SubprocessError) as error:
        print(f"rename_guard: git ls-files failed, walking the folder instead: {error}", file=sys.stderr)
        return sorted(str(p.relative_to(ROOT)) for p in ROOT.rglob("*") if p.is_file() and not p.is_symlink())


def scan(prefixes: list[str]) -> dict[str, list[tuple[int, str]]]:
    """Every path with a hit, to its hits (line 0 is the name; a folder is keyed with a trailing slash)."""
    found: dict[str, list[tuple[int, str]]] = {}
    folders: set[str] = set()
    for path in files():
        if skipped(path) or (prefixes and not any(path.startswith(p) for p in prefixes)):
            continue
        file = ROOT / path
        if file.is_symlink() or not file.is_file():
            continue
        parts = path.split("/")
        for i in range(1, len(parts)):
            folder = "/".join(parts[:i])
            if folder not in folders:
                folders.add(folder)
                if name_matches(parts[i - 1]):
                    found[folder + "/"] = [(0, parts[i - 1])]
        hits = [(0, parts[-1])] if name_matches(parts[-1]) else []
        if not BINARY.search(path):
            data = file.read_bytes()
            if b"\0" not in data[:SNIFF_BYTES]:
                for n, line in enumerate(data.decode("utf-8", "replace").split("\n"), 1):
                    if line_matches(path, line):
                        hits.append((n, line.strip()[:160]))
        if hits:
            found[path] = hits
    return dict(sorted(found.items()))


def selftest() -> int:
    """The patterns against known lines (built from parts, like the patterns)."""
    g = T + "-game"
    yes = [
        ("a.md", f"like {WORDS[0].title()} {WORDS[1].title()} VI"), ("a.py", f"x = '{WORDS[0]}_{WORDS[1]}'"),
        ("a.py", f"import {T}1_measure"), ("a.md", f"{TU}6 and {TU}IV"), ("a.ts", f"steps{TU}1Base"),
        ("a.sh", f"{TU}_REPO=x"), ("a.sh", f"{TU}G_WORLD_LOCK_HELD=1"), ("a.md", f"an {TU}-style menu"),
        ("a.ts", f"key = '{T}.settings'"), ("a.md", f"the {TU} games"), ("a.py", f"x = 1  # as {TU} did"),
        ("a.sh", f"cd ~/personal/{g}"), ("a.sh", f"LABEL=dev.{T}game.verify"), ("a.md", f"{TU}T and {TU}R"),
    ]
    no = [
        ("a.py", "colour = 0xffffff"), ("a.css", "color: #ff1234;"), ("a.py", "h = 'a0ff12bc'"),
        ("a.py", "x = diff1 + BUFF2"), ("a.py", f'x = "{TU}"'), ("a.yaml", f"    {TU}{TU}..##"),
        ("a.md", f"the retired ~/temp/{g}/tools"), ("a.js", 'b64 = "' + f"iVBOR{TU}1x" * 30 + '"'), ("a.md", "office staff, off-game"), ("a.py", "buffer.offset"),
    ]
    bad = [f"missed: {p}: {s}" for p, s in yes if not line_matches(p, s)]
    bad += [f"false hit: {p}: {s}" for p, s in no if line_matches(p, s)]
    bad += [f"missed name: {n}" for n in (f"{T}1_ow.py", f"{T}game-assets") if not name_matches(n)]
    bad += [f"false name: {n}" for n in ("stuff.py", "offgrid.png") if name_matches(n)]
    for line in bad:
        print(line, file=sys.stderr)
    print(f"rename_guard selftest: {len(yes) + len(no) + 4} cases, {len(bad)} failed")
    return 1 if bad else 0


def main(argv: list[str]) -> int:
    if "--selftest" in argv:
        return selftest()
    found = scan([a for a in argv if not a.startswith("--")])
    total = sum(len(h) for h in found.values())
    for path, hits in found.items():
        if "--count" in argv:
            print(f"{path}: {len(hits)}")
        else:
            for n, text in hits:
                print(f"{path}:{n}: {text}")
    print(f"rename_guard: {total} occurrence(s) of the old name in {len(found)} path(s)")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
