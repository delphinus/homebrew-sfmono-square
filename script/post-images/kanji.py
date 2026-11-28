"""The image of the post on v3.7: simplified Chinese and a passage of 新唐書 in SF Mono Square,
coloured by the font each glyph comes from (.github/images/post-v3.7-kanji.png).

    uv run --with pillow --with fonttools python3 kanji.py OUT

The passage of 新唐書 lists the letters Empress Wu had made, eight of which only Plangothic has:
of the Twenty-Four Histories on zh.wikisource, it has the most of them in a sentence.
"""

import subprocess
import sys

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

FONTS = (
    subprocess.check_output(["brew", "--prefix", "sfmono-square"], text=True).strip()
    + "/share/fonts"
)
SQUARE = f"{FONTS}/SFMonoSquare-Regular.otf"
EXT = {"P1": f"{FONTS}/SFMonoSquareExt-P1.ttf", "P2": f"{FONTS}/SFMonoSquareExt-P2.ttf"}
MIGU = f"{FONTS}/src/migu-1m-regular.ttf"

BG, LINE, CELLC = (13, 17, 23), (48, 54, 61), (30, 36, 44)
FG, DIM, GREEN = (230, 237, 243), (125, 133, 144), (63, 185, 80)
ORANGE, PURPLE = (240, 136, 62), (188, 140, 255)

W, M, SIZE, COLS = 1080, 36, 60, 32
CELL = SIZE // 2

# Lu Xun, 故乡 (1921), the first two sentences, in simplified characters.  Lu Xun died in 1936.
LU_XUN = (
    "我冒了严寒，回到相隔二千余里，别了二十余年的故乡去。"
    "时候既然是深冬；渐近故乡时，天气又阴晦了，冷风吹进船舱中，呜呜的响，"
    "从篷隙向外一望，苍黄的天底下，远近横着几个萧索的荒村，没有一些活气。"
)
# 新唐書 卷076 后妃傳上 (zh.wikisource.org): the twelve letters Empress Wu had made, eight of them only
# Plangothic has.  Broken at the commas.
SHANHAI = [
    "作曌、𠀑、埊、𡆠、囝、〇、𠺞、",
    "𢘑、𡕀、𡔈、𠡦、𠙺十有二文。",
    "太后自名曌。",
]
NO_LINE_START = "，。；：、！？）」』"

cmap = lambda p: set(TTFont(p, lazy=True).getBestCmap())
migu, square = cmap(MIGU), cmap(SQUARE)
ext = {k: cmap(v) for k, v in EXT.items()}
ui = lambda s: ImageFont.truetype(SQUARE, s)
glyph_fonts = {
    "sq": ImageFont.truetype(SQUARE, SIZE),
    **{k: ImageFont.truetype(v, SIZE) for k, v in EXT.items()},
}


def colour(c):
    if c in migu:
        return FG
    # Source Han Sans fills in the BMP for what Migu 1M lacks; Plangothic, in SF Mono Square Ext,
    # Extension B and later, except the 306 kanji of JIS X 0213 there that Migu 1M has.
    return ORANGE if c in square else PURPLE


def wrap(text, cols):
    """Break text into lines of cols cells, without a punctuation mark at the start of a line."""
    per_line = cols // 2
    lines, line = [], ""
    for ch in text:
        if len(line) == per_line:
            if ch in NO_LINE_START:
                # Carry the last letter over with the mark.
                lines.append(line[:-1])
                line = line[-1]
            else:
                lines.append(line)
                line = ""
        line += ch
    return lines + [line] if line else lines


def draw_rows(d, x0, y, rows):
    for row in rows:
        x = x0
        for ch in row:
            c = ord(ch)
            w = CELL * 2
            d.rectangle((x, y, x + w - 1, y + SIZE - 1), outline=CELLC)
            f = glyph_fonts["sq"]
            if c not in square:
                f = (
                    glyph_fonts["P1"]
                    if c in ext["P1"] and c < 0x30000
                    else glyph_fonts["P2"]
                )
            assert c in square or any(c in e for e in ext.values()), hex(c)
            d.text(
                (x, y + round(SIZE * 1638 / 2048)),
                ch,
                font=f,
                fill=colour(c),
                anchor="ls",
            )
            x += w
        y += SIZE + 18
    return y


def main():
    lu_xun, shanhai = wrap(LU_XUN, COLS), SHANHAI
    heads = [
        ("SF Mono Square", 76, FG, 36),
        ("JIS X 0213 の外の漢字", 50, FG, 132),
        ("中国語の簡体字や古典の珍しい字も、", 44, DIM, 212),
        ("日本語と同じセルに並ぶ", 44, DIM, 266),
    ]
    top = 360
    legend = [
        (FG, "Migu 1M", "JIS X 0213 の漢字"),
        (ORANGE, "源ノ角ゴシック", "BMP のそのほかの漢字"),
        (PURPLE, "Plangothic", "拡張 B〜J の漢字"),
    ]
    body = (
        40 + 56 + len(lu_xun) * (SIZE + 18) + 40 + 56 + len(shanhai) * (SIZE + 18) + 30
    )
    H = top + body + len(legend) * 118 + 40 + 40
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    for text, size, c, y in heads:
        d.text((M, y), text, font=ui(size), fill=c)
    left, right, bottom = M, W - M, H - 40
    d.rounded_rectangle((left, top, right, bottom), radius=12, outline=LINE, width=2)
    d.line((left + 12, top, right - 12, top), fill=GREEN, width=4)

    x0, y = left + 24, top + 40
    d.text((x0, y), "簡体字・鲁迅《故乡》(1921)", font=ui(40), fill=DIM)
    y = draw_rows(d, x0, y + 56, lu_xun) + 40
    d.text((x0, y), "古典・《新唐書》后妃傳上・則天文字", font=ui(40), fill=DIM)
    y = draw_rows(d, x0, y + 56, shanhai) + 30

    for c, name, desc in legend:
        d.rectangle((x0, y + 10, x0 + 36, y + 46), fill=c)
        d.text((x0 + 56, y), name, font=ui(52), fill=c)
        d.text((x0 + 56, y + 62), desc, font=ui(44), fill=DIM)
        y += 118
    print(
        W, H, "lines", lu_xun, shanhai, "bottom of the legend", y, "box bottom", bottom
    )
    img.save(sys.argv[1])


if __name__ == "__main__":
    main()
