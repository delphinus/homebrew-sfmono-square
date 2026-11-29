# -*- coding:utf-8 -*-
from __future__ import annotations

from os import rename
from os.path import splitext
from tempfile import mkstemp

from fontTools.ttLib import TTFont

import sfmono

X_AVG_CHAR_WIDTH = 1024
# The glyphs are in the units of SF Mono, whose em is 2048 units, and sfmono.py
# scales its glyphs down to make a half-width cell of 1024 units. The em is made
# smaller by as much, so that SF Mono Square draws the glyphs of SF Mono as
# large as SF Mono does at the same size, and can take the place of SF Mono, or
# of another font, with the same size in the settings. The outlines and the
# metrics stay as they are: only the units are read as a larger part of the em.
SFMONO_EM = 2048
UNITS_PER_EM = round(SFMONO_EM * sfmono.SCALE_DOWN)
FS_SELECTION = {
    "Regular": 0b00000001_01000000,
    "RegularItalic": 0b00000001_00000001,
    "Bold": 0b00000001_00100000,
    "BoldItalic": 0b00000001_00100001,
}
MAC_STYLE = {
    "Regular": 0b00,
    "RegularItalic": 0b10,
    "Bold": 0b01,
    "BoldItalic": 0b11,
}
ITALIC = "Italic"


def _ribbi(style: str) -> str:
    """
    The style in its own family of the name IDs 1 & 2. Other weights than
    Regular and Bold are the Regular (or Italic) of a family such as "SF Mono
    Square Light", so they have the same bits as Regular.
    """
    if style in FS_SELECTION:
        return style
    return "RegularItalic" if style.endswith(ITALIC) else "Regular"


def update(fontname: str, style: str) -> int:
    font = TTFont(fontname)
    font["post"].isFixedPitch = 1
    font["CFF "].cff[0].isFixedPitch = 1
    font["OS/2"].xAvgCharWidth = X_AVG_CHAR_WIDTH
    font["OS/2"].fsSelection = FS_SELECTION[_ribbi(style)]
    font["head"].macStyle = MAC_STYLE[_ribbi(style)]
    _set_units_per_em(font)
    _save(font, fontname)
    return 0


def update_ext(fontname: str) -> int:
    font = TTFont(fontname)
    _set_units_per_em(font)
    _save(font, fontname)
    return 0


def _set_units_per_em(font: TTFont) -> None:
    head = font["head"]
    if head.unitsPerEm != SFMONO_EM:
        raise ValueError(f"the em is {head.unitsPerEm} units, not {SFMONO_EM}")
    head.unitsPerEm = UNITS_PER_EM
    # NOTE: CFF has the size of the em of its own in FontMatrix. It must agree
    # with the head table, or some programs read the glyphs in a wrong size.
    if "CFF " in font:
        scale = 1 / UNITS_PER_EM
        font["CFF "].cff[0].FontMatrix = [scale, 0, 0, scale, 0, 0]


def _save(font: TTFont, fontname: str) -> None:
    new_fontname = mkstemp(suffix=splitext(fontname)[1])[1]
    font.save(new_fontname)
    font.close()
    rename(new_fontname, fontname)
