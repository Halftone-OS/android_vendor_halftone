#!/usr/bin/env python3
"""Draws the Halftone OS logo as SVG, with the measures of the boot animation: a dot slides out of a
square and leaves its hole.

usage: generate.py <Geist Mono.ttf> <out dir>    needs fontTools, the font is under the OFL
"""
import os, sys
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

# In diameters of the dot, see ../bootanimation/generate.py
SQUARE, HOLE, GAP, PAD, LINE, TEXT_GAP, CAP = 1.10, 1.01, 0.045, 0.17, 0.075, 0.38, 0.52
TEXT, WEIGHT = 'HALFTONE OS', 400
n = lambda v: f'{v:.3f}'.rstrip('0').rstrip('.')


def circle(x, y, r):
    return f'M{n(x - r)} {n(y)}a{n(r)} {n(r)} 0 1 0 {n(2 * r)} 0a{n(r)} {n(r)} 0 1 0 {n(-2 * r)} 0z'


def mark(x, y, d):
    """Dot and square with the top left corner at x, y."""
    s, r, left = SQUARE * d, d / 2, (1 + GAP) * d
    sx, cy = x + left, y + s / 2
    hole = f'M{n(sx)} {n(y)}h{n(s)}v{n(s)}h{n(-s)}z' + circle(sx + s / 2, cy, HOLE * r)
    return [f'<path fill-rule="evenodd" d="{hole}"/>', f'<path d="{circle(x + r, cy, r)}"/>'], left + s


def frame(x, y, w, h, t):
    return (f'<path fill-rule="evenodd" d="M{n(x)} {n(y)}h{n(w)}v{n(h)}h{n(-w)}z'
            f'M{n(x + t)} {n(y + t)}h{n(w - 2 * t)}v{n(h - 2 * t)}h{n(2 * t - w)}z"/>')


def words(font, x, base, cap):
    f = TTFont(font)
    if 'fvar' in f:
        f = instantiateVariableFont(f, {'wght': WEIGHT})
    k, glyphs, names = cap / f['OS/2'].sCapHeight, f.getGlyphSet(), f.getBestCmap()
    d = ''
    for c in TEXT:
        pen = SVGPathPen(glyphs, n)
        glyphs[names[ord(c)]].draw(TransformPen(pen, (k, 0, 0, -k, x, base)))
        d += pen.getCommands()
        x += f['hmtx'][names[ord(c)]][0] * k
    return f'<path d="{d}"/>', x


def save(path, w, h, body, color, back=None):
    back = f'<path fill="{back}" d="M0 0h{n(w)}v{n(h)}H0z"/>' if back else ''
    with open(path, 'w') as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n(w)} {n(h)}" role="img" '
                f'aria-label="Halftone OS">{back}<g fill="{color}">{"".join(body)}</g></svg>\n')


def avatar(path, width, size=500):
    """Square, without the border that gets too thin in small sizes."""
    w = mark(0, 0, 1)[1]
    d = size * width / w
    save(path, size, size, mark((size - w * d) / 2, (size - SQUARE * d) / 2, d)[0], '#fff', '#000')


def banner(path, font, color):
    d, e = 100, (PAD + LINE) * 100
    body, w = mark(e, e, d)
    h = SQUARE * d + 2 * e
    body.append(frame(0, 0, w + 2 * e, h, LINE * d))
    text, end = words(font, w + 2 * e + TEXT_GAP * d, (h + CAP * d) / 2, CAP * d)
    save(path, end, h, body + [text], color)


if __name__ == '__main__':
    font, out = sys.argv[1:3]
    os.makedirs(out, exist_ok=True)
    avatar(f'{out}/avatar.svg', 0.78)
    banner(f'{out}/logo-light.svg', font, '#000')
    banner(f'{out}/logo-dark.svg', font, '#fff')
