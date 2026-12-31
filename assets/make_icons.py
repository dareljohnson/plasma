"""Generate the Plasma brand assets from the pixel PLASMA wordmark (issue #100).

The brand is a pixel-art "PLASMA" wordmark in plasma red (#E8605B) on dark ink
(#0F1216): block letters with two thin echo outlines trailing to the lower right.
The icon is the P of the wordmark (with its echoes) on a rounded dark tile. The
wordmark is traced as rectangles, so every output comes from the same geometry.

Usage: python assets/make_icons.py
Writes (into assets/):
  plasma-wordmark.svg   PLASMA wordmark + the words "written in Blood" (README header)
  plasma-logo.svg       square icon (rounded tile + pixel P)
  plasma-logo.png       512 px icon
  plasma-logo-256.png   256 px icon (shipped as plasma.png for Linux launchers)
  plasma.ico            Windows icon (16 .. 256)
  plasma.icns           macOS icon (icp4 .. ic14)
"""
import io
import os
import struct

from PIL import Image, ImageDraw

OUT = os.path.dirname(os.path.abspath(__file__))

BG = (15, 18, 22)     # #0F1216
FG = (232, 96, 91)    # #E8605B
BG_HEX = "#0F1216"
FG_HEX = "#E8605B"

WORDMARK_W = 468      # traced content: x 10..467, y 14..121
WORDMARK_H = 130
TAGLINE = "written in Blood"

# Pixel wordmark traced as rectangles (x, y, w, h) in the 468 x 130 wordmark space.
RECTS = [
    (10,14,54,7), (82,14,18,7), (163,14,45,7), (226,14,63,7), (298,14,27,7), (361,14,27,7),
    (406,14,45,7), (10,21,62,2), (82,21,26,2), (163,21,53,2), (226,21,71,2), (298,21,35,2),
    (361,21,35,2), (406,21,53,2), (10,23,54,2), (70,23,2,10), (82,23,18,2), (106,23,2,67),
    (163,23,45,2), (214,23,2,10), (226,23,63,2), (295,23,2,21), (298,23,27,2), (331,23,2,10),
    (361,23,27,2), (394,23,2,97), (406,23,45,2), (457,23,2,10), (10,25,58,2), (82,25,22,2),
    (163,25,49,2), (226,25,67,2), (298,25,31,2), (361,25,31,2), (406,25,49,2), (10,27,54,6),
    (66,27,2,6), (82,27,18,63), (102,27,2,63), (163,27,45,6), (210,27,2,6), (226,27,63,6),
    (291,27,2,13), (298,27,27,6), (327,27,2,6), (361,27,27,6), (390,27,2,89), (406,27,45,6),
    (453,27,2,6), (10,33,18,19), (55,33,18,7), (154,33,18,19), (199,33,18,7), (226,33,18,19),
    (298,33,36,7), (352,33,36,19), (397,33,18,19), (442,33,18,7), (30,40,51,2), (174,40,51,2),
    (246,40,47,2), (298,40,44,2), (417,40,51,2), (30,42,2,10), (55,42,18,2), (79,42,2,21),
    (174,42,2,10), (199,42,18,2), (223,42,2,78), (246,42,2,10), (298,42,36,2), (340,42,2,10),
    (417,42,2,10), (442,42,18,2), (466,42,2,78), (34,44,43,2), (178,44,43,2), (250,44,47,2),
    (298,44,40,2), (421,44,43,2), (34,46,2,6), (55,46,18,6), (75,46,2,13), (178,46,2,6),
    (199,46,18,6), (219,46,2,70), (250,46,2,6), (298,46,36,6), (336,46,2,6), (421,46,2,6),
    (442,46,18,6), (462,46,2,70), (10,52,54,19), (154,52,63,19), (226,52,63,7), (298,52,18,57),
    (325,52,36,7), (370,52,18,7), (397,52,63,19), (66,59,11,2), (226,59,71,2), (318,59,43,2),
    (363,59,25,2), (66,61,2,17), (226,61,63,2), (295,61,2,59), (318,61,2,55), (325,61,36,2),
    (363,61,2,17), (370,61,18,2), (70,63,11,2), (226,63,67,2), (322,63,39,2), (367,63,21,2),
    (70,65,2,17), (226,65,63,6), (291,65,2,51), (322,65,2,55), (325,65,36,6), (367,65,2,17),
    (370,65,18,44), (10,71,18,38), (154,71,18,38), (199,71,18,7), (228,71,2,11), (232,71,2,7),
    (271,71,18,7), (327,71,2,11), (331,71,2,7), (334,71,18,7), (397,71,18,38), (442,71,18,7),
    (30,78,38,2), (174,78,43,2), (232,78,57,2), (331,78,21,2), (354,78,11,2), (417,78,43,2),
    (30,80,2,36), (174,80,2,36), (199,80,18,2), (271,80,18,2), (334,80,18,2), (354,80,2,17),
    (417,80,2,36), (442,80,18,2), (34,82,38,2), (178,82,39,2), (228,82,61,2), (327,82,25,2),
    (358,82,11,2), (421,82,39,2), (34,84,2,36), (178,84,2,36), (199,84,18,25), (271,84,18,6),
    (334,84,18,6), (358,84,2,17), (421,84,2,36), (442,84,18,25), (82,90,63,7), (226,90,63,19),
    (336,90,2,11), (340,90,2,7), (82,97,71,2), (340,97,16,2), (82,99,63,2), (151,99,2,21),
    (82,101,67,2), (336,101,24,2), (82,103,63,6), (147,103,2,13), (12,109,2,11), (16,109,2,7),
    (84,109,2,11), (88,109,2,7), (156,109,2,11), (160,109,2,7), (201,109,2,11), (205,109,2,7),
    (228,109,2,11), (232,109,2,7), (300,109,2,11), (304,109,2,7), (372,109,2,11), (376,109,2,7),
    (399,109,2,11), (403,109,2,7), (444,109,2,11), (448,109,2,7), (16,116,16,2), (88,116,61,2),
    (160,116,16,2), (205,116,16,2), (232,116,61,2), (304,116,16,2), (376,116,16,2), (403,116,16,2),
    (448,116,16,2), (12,120,24,2), (84,120,69,2), (156,120,24,2), (201,120,24,2), (228,120,69,2),
    (300,120,24,2), (372,120,24,2), (399,120,24,2), (444,120,24,2),
]

# The P glyph with its echoes spans x 10..80 (the L starts at x 82).
ICON_X1 = 81
ICON_TILE = 128
ICON_DX, ICON_DY = 18, -4


def icon_rects():
    """The P of the wordmark, with its echo outlines, as icon-space rectangles."""
    return [r for r in RECTS if r[0] + r[2] <= ICON_X1]


def _rects_svg(rects):
    return "\n".join(
        '    <rect x="%d" y="%d" width="%d" height="%d"/>' % r for r in rects)


def wordmark_svg():
    """SVG for the README header: pixel wordmark + "written in Blood" beside it."""
    text_x = WORDMARK_W + 24
    width = text_x + 16 * 19 + 28
    return "\n".join([
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" role="img" '
        'aria-label="Plasma - written in Blood">' % (width, WORDMARK_H),
        '  <rect width="%d" height="%d" fill="%s"/>' % (width, WORDMARK_H, BG_HEX),
        '  <g fill="%s">' % FG_HEX,
        _rects_svg(RECTS),
        '  </g>',
        '  <text x="%d" y="79" fill="%s" font-family="ui-monospace, \'Cascadia Mono\', '
        'Consolas, Menlo, \'DejaVu Sans Mono\', monospace" font-size="30" '
        'letter-spacing="0.5">%s</text>' % (text_x, FG_HEX, TAGLINE),
        '</svg>',
    ]) + "\n"


def icon_svg():
    """SVG for the square icon: rounded dark tile with the pixel P and its echoes."""
    return "\n".join([
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" role="img" '
        'aria-label="Plasma logo">' % (ICON_TILE, ICON_TILE),
        '  <rect width="%d" height="%d" rx="28" fill="%s"/>' % (ICON_TILE, ICON_TILE, BG_HEX),
        '  <g fill="%s" transform="translate(%d %d)">' % (FG_HEX, ICON_DX, ICON_DY),
        _rects_svg(icon_rects()),
        '  </g>',
        '</svg>',
    ]) + "\n"


def icon_rgba(size):
    """Render the icon (rounded tile + pixel P) at size x size, RGBA."""
    k = size / float(ICON_TILE)
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, size - 1, size - 1], radius=28 * k, fill=BG + (255,))
    for (x, y, w, h) in icon_rects():
        x0 = (x + ICON_DX) * k
        y0 = (y + ICON_DY) * k
        d.rectangle([x0, y0, x0 + w * k - 1, y0 + h * k - 1], fill=FG + (255,))
    return im


def _png_bytes(im):
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return buf.getvalue()


# ICNS chunks: (type, pixel size). PNG payloads, the same set the old icon carried.
ICNS_CHUNKS = (("icp4", 16), ("icp5", 32), ("icp6", 64), ("ic07", 128),
               ("ic08", 256), ("ic09", 512), ("ic13", 256), ("ic14", 512))


def icns_bytes(sizes):
    chunks = []
    for kind, px in ICNS_CHUNKS:
        data = _png_bytes(sizes[px])
        chunks.append(kind.encode("ascii") + struct.pack(">I", len(data) + 8) + data)
    body = b"".join(chunks)
    return b"icns" + struct.pack(">I", len(body) + 8) + body


def main():
    with open(os.path.join(OUT, "plasma-wordmark.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(wordmark_svg())
    with open(os.path.join(OUT, "plasma-logo.svg"), "w", encoding="utf-8", newline="\n") as f:
        f.write(icon_svg())
    master = icon_rgba(1024)
    sizes = {px: master.resize((px, px), Image.LANCZOS)
             for px in (16, 24, 32, 48, 64, 128, 256, 512)}
    sizes[512].save(os.path.join(OUT, "plasma-logo.png"))
    sizes[256].save(os.path.join(OUT, "plasma-logo-256.png"))
    master.save(os.path.join(OUT, "plasma.ico"), format="ICO",
                sizes=[(px, px) for px in (16, 24, 32, 48, 64, 128, 256)])
    with open(os.path.join(OUT, "plasma.icns"), "wb") as f:
        f.write(icns_bytes(sizes))
    print("wrote plasma-wordmark.svg, plasma-logo.svg, plasma-logo.png, "
          "plasma-logo-256.png, plasma.ico, plasma.icns")


if __name__ == "__main__":
    main()