import sys; sys.path.insert(0, sys.argv[1])
from PIL import Image
from devices import DEVICES, Pen
sc = {"screen": "C:\\>DIR\nA:  FLOPPY\nB:  FLOPPY", "show": "1983"}
names = list(DEVICES); tiles = []
for n in names:
    im = Image.new("RGB", (500, 500), (5, 10, 9)); P = Pen(im, 500, 500, 0.5, 250, 250)
    DEVICES[n](P, 1.7, sc); tiles.append(im)
cols = 5; rows = (len(tiles) + cols - 1) // cols
g = Image.new("RGB", (cols * 500, rows * 500), (0, 0, 0))
for i, im in enumerate(tiles): g.paste(im, ((i % cols) * 500, (i // cols) * 500))
g.save(sys.argv[2])
