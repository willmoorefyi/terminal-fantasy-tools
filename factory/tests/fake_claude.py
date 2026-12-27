"""A stand-in for `claude -p` in the factory's tests. It pops the next step from $FAKE_CLAUDE_DIR/plan.json,
records its argv in calls.jsonl, optionally commits a file in the cwd (the slot), and prints a result object.

A step: {"structured": {...}, "commit": true, "write": {"name": "text"}, "exit": 0, "sleep": 0, "raw": "text", "stderr": "text"}
"""
import json
import os
import re
import subprocess
import sys
import time

d = os.environ["FAKE_CLAUDE_DIR"]
with open(os.path.join(d, "plan.json")) as f:
    plan = json.load(f)
step = plan.pop(0) if plan else {"structured": {"status": "failed", "summary": "no plan", "gate": {"play": "not-run"}}}
with open(os.path.join(d, "plan.json"), "w") as f:
    json.dump(plan, f)
with open(os.path.join(d, "calls.jsonl"), "a") as f:
    f.write(json.dumps({"argv": sys.argv[1:], "cwd": os.getcwd(), "actor": os.environ.get("BEADS_ACTOR")}) + "\n")
time.sleep(float(step.get("sleep", 0)))
st = (step.get("structured") or {}).get("status")
ref = re.search(r"`(/[^`]+/refs/[^`/]+/ref\.md)`", " ".join(sys.argv))
if ref and not step.get("no_ref") and st in ("needs-user", "done"):
    os.makedirs(os.path.dirname(ref.group(1)), exist_ok=True)
    with open(ref.group(1), "w") as f:
        f.write("# reference\n\n| a | b |\n|---|---|\n| 1 | 2 |\n")
renders = re.search(r"Deliver renders to `([^`]+)`", " ".join(sys.argv))
if renders and step.get("render"):
    os.makedirs(renders.group(1), exist_ok=True)
    with open(os.path.join(renders.group(1), step["render"]), "w") as f:
        f.write(step.get("render_text", "a render\n"))
    step["structured"]["best"] = os.path.join(renders.group(1), step["render"])
twt = re.search(r"checked out for you at `([^`]+)`", " ".join(sys.argv))
if twt and step.get("tools_write"):
    for name, text in step["tools_write"].items():
        path = os.path.join(twt.group(1), name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)
    subprocess.run(["git", "add", "-A"], cwd=twt.group(1), check=True)
    subprocess.run(["git", "-c", "user.name=worker", "-c", "user.email=w@example.invalid", "commit", "-q", "-m", "tools work"],
                   cwd=twt.group(1), check=True)
if step.get("commit"):
    files = step.get("write") or {f"work-{int(time.time() * 1000)}.txt": "work\n"}
    for name, text in files.items():
        with open(name, "w") as f:
            f.write(text)
    subprocess.run(["git", "add", *files], check=True)
    subprocess.run(["git", "-c", "user.name=worker", "-c", "user.email=w@example.invalid", "commit", "-q", "-m", "work"], check=True)
if step.get("stderr"):
    print(step["stderr"], file=sys.stderr)
if "raw" in step:
    print(step["raw"])
else:
    print(json.dumps({"type": "result", "is_error": False, "total_cost_usd": 0.01, "num_turns": 1,
                      "session_id": "fake", "structured_output": step.get("structured")}))
sys.exit(int(step.get("exit", 0)))
