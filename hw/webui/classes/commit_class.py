"""commit_class.py <cls> sheet ...: copy out/<sheet>.png (+ -rod) into the hw worktree's user_art/<cls>/hwc/ and append its hwc_renders.yaml entry."""
import hashlib, os, shutil, sys
cls, sheets = sys.argv[1], sys.argv[2:]
W = os.path.expanduser("~/personal/terminal-fantasy-wip/packs/chatgpt-%s/" % cls)
G = os.path.expanduser("~/personal/terminal-fantasy/.claude/worktrees/hw/assets-src/gen/")
dst = G + "user_art/%s/hwc/" % cls; os.makedirs(dst + "pack", exist_ok=True)
for f in os.listdir(W):
    if f.endswith((".png", ".md", ".json")) and os.path.isfile(W + f): shutil.copy(W + f, dst + "pack/" + f)
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
out = ["  %s:" % cls]
for s in sheets:
    out += ["    %s:" % s, "      tool: ChatGPT web (chatgpt.com, GPT-6.2 medium), playwright; limb-traced (sprite-reviewer)"]
    for kind, name in (("drawing", s), ("rod", s + "-rod")):
        src = W + "out/%s.png" % name
        if not os.path.exists(src): continue
        shutil.copy(src, dst + name + ".png")
        out += ["      %s:" % kind, "        file: user_art/%s/hwc/%s.png" % (cls, name), "        sha256: %s" % sha(src), "        from: $TF_WIP_DIR/packs/chatgpt-%s/out/%s.png" % (cls, name)]
open(G + "hwc_renders.yaml", "a").write("\n".join(out) + "\n")
print("copied", len(sheets), "sheets for", cls)
