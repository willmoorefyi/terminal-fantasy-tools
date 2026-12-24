"""The plainest render check: the file opens as an image and is at least 512 px on its short side."""
import sys

from PIL import Image

im = Image.open(sys.argv[1])
im.load()
print(f"{sys.argv[1]}: {im.size[0]}x{im.size[1]} {im.mode}")
sys.exit(0 if min(im.size) >= 512 else 1)
