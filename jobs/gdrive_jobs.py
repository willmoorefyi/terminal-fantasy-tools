"""ChatGPT image jobs through the user's Google Drive exchange folder (rclone remote `gdrive:`, confined to the folder).

Layout on the Drive (the user's ChatGPT assistant follows it):
  <job>/              one folder per job, written here: prompt.txt and its reference images
  output/<job>/       the assistant's render(s) for that job (reserved folder); a flat output/<job>-<id>.png counts too
  processed/<job>/    the job's inputs once the assistant has handled them (reserved folder)

  python3 -I gdrive_jobs.py submit <job> <pack_dir>    # upload prompt.txt + the pack's images as <job>/
  python3 -I gdrive_jobs.py status [<job>]              # queued / processed / done, per job
  python3 -I gdrive_jobs.py fetch <job> <dest_dir>      # copy output/<job>/* into dest_dir
  python3 -I gdrive_jobs.py wait <job> [--every S] [--max S]   # poll until output/<job>/ has an image

Rules: only folders named by a job this tool submitted are touched; nothing on the Drive is ever deleted or moved
here (the assistant moves inputs to processed/); a job name is [a-z0-9][a-z0-9_-]* and never output / processed.
The local manifest of submitted jobs: jobs.json beside this tool (tracked in this repo: commit it after a submit);
$TF_JOBS_MANIFEST names another file.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

REMOTE = "gdrive:"
RESERVED = {"output", "processed"}
# the manifest sits beside this tool; TF_JOBS_MANIFEST overrides (LOCAL is its folder, created on the first save)
MANIFEST = Path(os.environ.get("TF_JOBS_MANIFEST") or Path(__file__).resolve().with_name("jobs.json")).expanduser()
LOCAL = MANIFEST.parent
IMAGES = (".png", ".jpg", ".jpeg", ".webp")


def rclone(*args: str, timeout: int = 300) -> str:
    r = subprocess.run(["rclone", *args], capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0:
        raise SystemExit(f"rclone {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout


def check_name(job: str) -> None:
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", job) or job in RESERVED:
        raise SystemExit(f"bad job name {job!r}: [a-z0-9][a-z0-9_-]*, not {sorted(RESERVED)}")


def manifest() -> dict:
    return json.loads(MANIFEST.read_text()) if MANIFEST.is_file() else {}


def save(m: dict) -> None:
    LOCAL.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(m, indent=1) + "\n")


def listing(path: str) -> list[str]:
    try:
        return [x for x in rclone("lsf", REMOTE + path, timeout=120).splitlines() if x]
    except SystemExit:
        return []


def submit(job: str, pack: Path) -> None:
    check_name(job)
    if job in manifest():
        raise SystemExit(f"{job}: already submitted (pick a new job name)")
    top = listing("")
    if f"{job}/" in top or listing(f"processed/{job}") or listing(f"output/{job}"):
        raise SystemExit(f"{job}: a folder of that name already exists on the Drive")
    prompt = pack / "prompt.txt"
    if not prompt.is_file():
        raise SystemExit(f"{pack}: no prompt.txt")
    files = [prompt] + sorted(p for p in pack.iterdir() if p.suffix.lower() in IMAGES and p.is_file())
    for f in files:
        rclone("copyto", str(f), f"{REMOTE}{job}/{f.name}")
    m = manifest()
    m[job] = {"pack": str(pack), "files": [f.name for f in files], "submitted": time.strftime("%Y-%m-%d %H:%M")}
    save(m)
    print(f"{job}: submitted {len(files)} files ({', '.join(f.name for f in files)})")


def outputs(job: str) -> list[str]:
    """The job's renders: output/<job>/<file>, or a flat output/<job>.<ext> / output/<job>-<suffix>.<ext> (the
    assistant's own naming); paths relative to output/."""
    nested = [f"{job}/{x}" for x in listing(f"output/{job}") if x.lower().endswith(IMAGES)]
    flat = [x for x in listing("output") if x.lower().endswith(IMAGES) and
            (x.rsplit(".", 1)[0] == job or re.fullmatch(rf"{re.escape(job)}-[A-Za-z0-9]+", x.rsplit(".", 1)[0]))]
    return nested + flat


def state(job: str) -> str:
    out = outputs(job)
    if out:
        return "done: " + ", ".join(out)
    if listing(f"processed/{job}"):
        return "processed, no output yet"
    if listing(job):
        return "queued"
    return "not on the Drive"


def status(job: str | None) -> None:
    jobs = [job] if job else list(manifest())
    for j in jobs:
        print(f"{j}: {state(j)}")
    if not jobs:
        print("no jobs submitted")


def fetch(job: str, dest: Path) -> None:
    check_name(job)
    dest.mkdir(parents=True, exist_ok=True)
    got = outputs(job)
    if not got:
        raise SystemExit(f"{job}: no output yet")
    for rel in got:
        rclone("copyto", f"{REMOTE}output/{rel}", str(dest / Path(rel).name))
    print(f"{job}: fetched {', '.join(got)} -> {dest}")


def wait(job: str, every: int, cap: int) -> None:
    t0 = time.time()
    while time.time() - t0 < cap:
        s = state(job)
        if s.startswith("done"):
            print(f"{job}: {s}")
            return
        time.sleep(every)
    raise SystemExit(f"{job}: no output after {cap} s ({state(job)})")


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 1
    cmd, rest = argv[0], argv[1:]
    if cmd == "submit" and len(rest) == 2:
        submit(rest[0], Path(rest[1]).expanduser())
    elif cmd == "status":
        status(rest[0] if rest else None)
    elif cmd == "fetch" and len(rest) == 2:
        fetch(rest[0], Path(rest[1]).expanduser())
    elif cmd == "wait" and rest:
        every = int(rest[rest.index("--every") + 1]) if "--every" in rest else 60
        cap = int(rest[rest.index("--max") + 1]) if "--max" in rest else 3600
        wait(rest[0], every, cap)
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
