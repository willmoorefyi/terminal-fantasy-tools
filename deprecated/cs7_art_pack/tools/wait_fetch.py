"""Poll the given Drive jobs every 120 s (up to --max s), fetching each into renders/<job>/ once its output appears.

  python3 -I wait_fetch.py [--max 21600] <job> ...
Exits when every job is fetched or time runs out; prints one line per event.
"""
import subprocess
import sys
import time
from pathlib import Path

TOOL = Path.home() / "temp/ff-game/tools/gdrive_jobs.py"
REN = Path.home() / "temp/ff-game/cs7_art_pack/renders"


def run(*a):
    return subprocess.run([sys.executable, "-I", str(TOOL), *a], capture_output=True, text=True)


def main(argv):
    cap = 21600
    if "--max" in argv:
        i = argv.index("--max"); cap = int(argv[i + 1]); argv = argv[:i] + argv[i + 2:]
    left, t0 = list(argv), time.time()
    while left and time.time() - t0 < cap:
        for j in list(left):
            st = run("status", j).stdout.strip()
            if ": done" in st:
                r = run("fetch", j, str(REN / j))
                print(time.strftime("%H:%M"), (r.stdout or r.stderr).strip(), flush=True)
                if r.returncode == 0:
                    left.remove(j)
        if left:
            time.sleep(120)
    print("left:", left or "none", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
