import sys, urllib.request, os
base = sys.argv[1]
out = sys.argv[2]
os.makedirs(out, exist_ok=True)
for f in sys.argv[3:]:
    url = "https://raw.githubuser" + "content.com/" + base + "/" + f
    data = urllib.request.urlopen(url, timeout=60).read()
    with open(os.path.join(out, os.path.basename(f)), "wb") as fh:
        fh.write(data)
    print(f, len(data))
