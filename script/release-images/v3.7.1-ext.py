"""Draws v3.7.1-ext.png: the kanji of JIS X 0213 in Extension B, in SF Mono Square and in Ext P1.

    uv run --with pillow python3 v3.7.1-ext.py NEW_P1 OUT

NEW_P1 is SFMonoSquareExt-P1.ttf built with the fix of v3.7.1, and the Ext P1 installed with the
formula (v3.7.0 when the image was drawn) is the one before it.
"""

import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

FONTS = (
    subprocess.check_output(["brew", "--prefix", "sfmono-square"], text=True).strip()
    + "/share/fonts"
)
SQUARE = f"{FONTS}/SFMonoSquare-Regular.otf"
OLD_P1 = f"{FONTS}/SFMonoSquareExt-P1.ttf"  # v3.7.0, installed
NEW_P1 = sys.argv[1]  # built with the fix
OUT = sys.argv[2]

W, H = 2560, 1440
BG, LINE, CELLC = (13, 17, 23), (48, 54, 61), (30, 36, 44)
FG, DIM, GREEN, RED = (230, 237, 243), (125, 133, 144), (63, 185, 80), (248, 81, 73)
CHARS = "𠮟𩸽𠀋𠮷"
SIZE = 320

ui = lambda s, path=SQUARE: ImageFont.truetype(path, s)
img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)
x = 88
for text, colour in (
    ("SF Mono Square ", FG),
    ("v3.7.1", GREEN),
    (" — JIS X 0213 kanji in Ext P1", FG),
):
    d.text((x, 56), text, font=ui(72), fill=colour)
    x += d.textlength(text, font=ui(72))
d.text(
    (88, 168),
    "symbol_map takes these to SF Mono Square Ext P1 · v3.7.1 gives it the glyphs of Migu 1M",
    font=ui(40),
    fill=DIM,
)

left, top, right, bottom = 88, 262, W - 88, 1290
d.rounded_rectangle((left, top, right, bottom), radius=12, outline=LINE, width=2)
d.line((left + 12, top, right - 12, top), fill=GREEN, width=4)

columns = [
    ("SF MONO SQUARE", FG, SQUARE),
    ("EXT P1 v3.7.0", RED, OLD_P1),
    ("EXT P1 v3.7.1", GREEN, NEW_P1),
]
cw = (right - left) // 3
asc = round(SIZE * 1638 / 2048)
for i, (label, colour, path) in enumerate(columns):
    x0 = left + i * cw + 60
    d.text((x0, top + 50), label, font=ui(40), fill=colour)
    font = ImageFont.truetype(path, SIZE)
    for k, ch in enumerate(CHARS):
        gx = x0 + (k % 2) * (SIZE + 48)
        gy = top + 130 + (k // 2) * (SIZE + 76)
        d.rectangle((gx, gy, gx + SIZE - 1, gy + SIZE - 1), outline=CELLC, width=2)
        d.text((gx, gy + asc), ch, font=font, fill=FG, anchor="ls")
        d.text((gx, gy + SIZE + 14), f"U+{ord(ch):X}", font=ui(32), fill=DIM)

d.text(
    (88, 1336),
    "Only SF Mono Square Ext P1 changes · install it again",
    font=ui(36),
    fill=DIM,
)
bt = "brew upgrade sfmono-square"
bf = ImageFont.truetype(SQUARE.replace("Regular", "Bold"), 36)
d.text((W - 88 - d.textlength(bt, font=bf), 1336), bt, font=bf, fill=FG)
img.save(OUT)
print(OUT)
