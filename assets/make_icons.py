"""Generate raster Plasma logo assets (PNG + Windows ICO) from the plasma-logo.svg geometry.

Usage: python assets/make_icons.py
Writes assets/plasma-logo.png (512), assets/plasma-logo-256.png and assets/plasma.ico.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.dirname(os.path.abspath(__file__))
S = 1024  # working canvas: 4x the 256-unit SVG viewBox
K = S / 256.0

MAGENTA = (255, 61, 166)
VIOLET = (177, 92, 255)
BLUE = (91, 140, 255)
CYAN = (34, 211, 238)
CORE = (255, 241, 250)


def sc(p):
    return (p[0] * K, p[1] * K)


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def plasma_color(y):
    """Color along the filament by SVG y (top magenta -> violet -> blue -> cyan)."""
    if y <= 52:
        return MAGENTA
    if y <= 128:
        return lerp(MAGENTA, VIOLET, (y - 52) / 76.0)
    if y <= 168:
        return lerp(VIOLET, BLUE, (y - 128) / 40.0)
    if y <= 208:
        return lerp(BLUE, CYAN, (y - 168) / 40.0)
    return CYAN


def p_points():
    pts = [(92, 208), (92, 124), (110, 112), (84, 98), (92, 84), (92, 52), (134, 52)]
    # cubic bezier: (134,52) c1 (178,52) c2 (178,128) -> (134,128)
    p0, c1, c2, p3 = (134, 52), (178, 52), (178, 128), (134, 128)
    for i in range(1, 49):
        t = i / 48.0
        mt = 1 - t
        x = mt**3 * p0[0] + 3 * mt**2 * t * c1[0] + 3 * mt * t**2 * c2[0] + t**3 * p3[0]
        y = mt**3 * p0[1] + 3 * mt**2 * t * c1[1] + 3 * mt * t**2 * c2[1] + t**3 * p3[1]
        pts.append((x, y))
    pts.append((92, 128))
    return pts


def stroke_gradient(layer, pts, width, alpha=255, blur=0.0):
    d = ImageDraw.Draw(layer)
    scaled = [sc(p) for p in pts]
    w = max(1, int(round(width * K)))
    for i in range(len(scaled) - 1):
        a, b = scaled[i], scaled[i + 1]
        c = plasma_color((pts[i][1] + pts[i + 1][1]) / 2.0)
        d.line([a, b], fill=(c[0], c[1], c[2], alpha), width=w)
        r = w / 2.0
        d.ellipse([b[0] - r, b[1] - r, b[0] + r, b[1] + r], fill=(c[0], c[1], c[2], alpha))
    a0 = scaled[0]
    r = w / 2.0
    c0 = plasma_color(pts[0][1])
    d.ellipse([a0[0] - r, a0[1] - r, a0[0] + r, a0[1] + r], fill=(c0[0], c0[1], c0[2], alpha))
    if blur > 0:
        layer = layer.filter(ImageFilter.GaussianBlur(blur * K))
    return layer


def star(cx, cy, r):
    k = 0.3
    return [sc(p) for p in [
        (cx, cy - r), (cx + r * k, cy - r * k), (cx + r, cy), (cx + r * k, cy + r * k),
        (cx, cy + r), (cx - r * k, cy + r * k), (cx - r, cy), (cx - r * k, cy - r * k),
    ]]


def main():
    # Background vertical gradient
    base = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(base)
    top, bot = (21, 12, 51), (6, 6, 15)
    for y in range(S):
        c = lerp(top, bot, y / (S - 1))
        d.line([(0, y), (S, y)], fill=(c[0], c[1], c[2], 255))

    # Radial plasma halo
    halo = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    cx, cy, rmax = 128 * K, 132 * K, 104 * K
    steps = 64
    for i in range(steps, 0, -1):
        t = i / steps
        r = rmax * t
        if t > 0.55:
            c = lerp((139, 92, 246), (34, 211, 238), (t - 0.55) / 0.45)
            a = int(70 * (1 - (t - 0.55) / 0.45))
        else:
            c = lerp((255, 46, 154), (139, 92, 246), t / 0.55)
            a = int(140 * (1 - t * 0.5))
        hd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(c[0], c[1], c[2], a))
    halo = halo.filter(ImageFilter.GaussianBlur(36))
    base.alpha_composite(halo)

    # Orbiting field rings
    for angle, color, alpha, dashed in ((-32, CYAN, 150, False), (32, VIOLET, 115, True)):
        ring = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        rd = ImageDraw.Draw(ring)
        rx, ry = 108 * K, 38 * K
        box = [128 * K - rx, 128 * K - ry, 128 * K + rx, 128 * K + ry]
        if dashed:
            segs = [(0, 200), (240, 300), (340, 360)]
            for a0, a1 in segs:
                rd.arc(box, a0, a1, fill=(color[0], color[1], color[2], alpha), width=int(3 * K))
        else:
            rd.ellipse(box, outline=(color[0], color[1], color[2], alpha), width=int(3 * K))
        ring = ring.rotate(angle, resample=Image.BICUBIC, center=(128 * K, 128 * K))
        ring = ring.filter(ImageFilter.GaussianBlur(1.5 * K))
        base.alpha_composite(ring)

    pts = p_points()

    # Filament glow
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    glow = stroke_gradient(glow, pts, 30, alpha=190, blur=9)
    base.alpha_composite(glow)

    # Filament body
    body = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    body = stroke_gradient(body, pts, 22, alpha=255, blur=0.6)
    base.alpha_composite(body)

    # White-hot core
    core = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    cd = ImageDraw.Draw(core)
    scaled = [sc(p) for p in pts]
    w = int(6 * K)
    for i in range(len(scaled) - 1):
        cd.line([scaled[i], scaled[i + 1]], fill=(CORE[0], CORE[1], CORE[2], 235), width=w)
        r = w / 2.0
        b = scaled[i + 1]
        cd.ellipse([b[0] - r, b[1] - r, b[0] + r, b[1] + r], fill=(CORE[0], CORE[1], CORE[2], 235))
    core = core.filter(ImageFilter.GaussianBlur(2.5 * K))
    base.alpha_composite(core)

    # Sparks
    for (sx, sy, sr, col) in ((204, 74, 12, (155, 243, 255)), (50, 185, 9, (255, 122, 198))):
        sp = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sp)
        sd.polygon(star(sx, sy, sr), fill=(col[0], col[1], col[2], 255))
        sd.ellipse([sc((sx - sr * 0.22, sy - sr * 0.22)), sc((sx + sr * 0.22, sy + sr * 0.22))], fill=(255, 255, 255, 255))
        gl = sp.filter(ImageFilter.GaussianBlur(3 * K))
        base.alpha_composite(gl)
        base.alpha_composite(sp)

    # Rounded tile mask + subtle border
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([4 * K, 4 * K, S - 4 * K, S - 4 * K], radius=56 * K, fill=255)
    tile = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    tile.paste(base, (0, 0), mask)
    border = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(border).rounded_rectangle(
        [4 * K, 4 * K, S - 4 * K, S - 4 * K], radius=56 * K,
        outline=(177, 92, 255, 90), width=int(2 * K))
    tile.alpha_composite(border)

    big = tile.resize((512, 512), Image.LANCZOS)
    big.save(os.path.join(OUT, "plasma-logo.png"))
    mid = tile.resize((256, 256), Image.LANCZOS)
    mid.save(os.path.join(OUT, "plasma-logo-256.png"))
    mid.save(os.path.join(OUT, "plasma.ico"), sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    print("wrote plasma-logo.png, plasma-logo-256.png, plasma.ico")


if __name__ == "__main__":
    main()
