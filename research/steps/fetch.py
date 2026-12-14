import sys, urllib.request, os
base = "https://raw.githubuser" + "content.com/Entroper/FF1Disassembly/master/Final%20Fantasy%20Disassembly/"
out = sys.argv[1]
os.makedirs(out, exist_ok=True)
for f in sys.argv[2:]:
    data = urllib.request.urlopen(base + f, timeout=60).read()
    with open(os.path.join(out, os.path.basename(f)), "wb") as fh:
        fh.write(data)
    print(f, len(data))
