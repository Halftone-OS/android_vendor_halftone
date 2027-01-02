#!/usr/bin/env python3
"""Draws the pictures of the recovery, in the style of the logo.

usage: recovery.py <Geist Mono.ttf> <bootable/recovery>    needs fontTools, rsvg-convert, ImageMagick
"""
import math, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
import generate as g

DENSITIES = {'mdpi': 1, 'hdpi': 1.5, 'xhdpi': 2, 'xxhdpi': 3, 'xxxhdpi': 4}
FRAMES = 30    # one second
RED = '#ff3b30'


class Font:
    def __init__(self, path, weight):
        self.f = instantiateVariableFont(TTFont(path), {'wght': weight})
        self.glyphs, self.names = self.f.getGlyphSet(), self.f.getBestCmap()
        self.advance = self.f['hmtx'][self.names[ord('0')]][0]
        self.cap = self.f['OS/2'].sCapHeight

    def text(self, text, x, base, k, step):
        """Each letter starts step after the one before."""
        d = ''
        for i, c in enumerate(text):
            pen = SVGPathPen(self.glyphs, g.n)
            self.glyphs[self.names[ord(c)]].draw(TransformPen(pen, (k, 0, 0, -k, x + i * step, base)))
            d += pen.getCommands()
        return f'<path d="{d}"/>'


def svg(w, h, body, color='#fff'):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {g.n(w)} {g.n(h)}">'
            f'<path d="M0 0h{g.n(w)}v{g.n(h)}H0z"/><g fill="{color}">{"".join(body)}</g></svg>')


def header(font, label):
    w, h, d = 256, 160, 52
    edge = (g.PAD + g.LINE) * d
    body, mw = g.mark(0, 0, d)
    x, y = (w - mw) / 2, 40
    body = g.mark(x, y, d)[0]
    body.append(g.frame(x - edge, y - edge, mw + 2 * edge, g.SQUARE * d + 2 * edge, g.LINE * d))
    k, step = 11 / font.cap, 11.5
    width = (len(label) - 1) * step + font.advance * k
    body.append(font.text(label, (w - width) / 2, 142, k, step))
    return svg(w, h, body)


def frame(i):
    """The dot slides out of its hole and back."""
    size, d = 200, 62
    out = (1 - math.cos(2 * math.pi * i / FRAMES)) / 2
    s, full = g.SQUARE * d, (1 + g.GAP + g.SQUARE) * d
    sx, cy = (size - full) / 2 + (1 + g.GAP) * d, size / 2
    hole = (f'M{g.n(sx)} {g.n(cy - s / 2)}h{g.n(s)}v{g.n(s)}h{g.n(-s)}z'
            + g.circle(sx + s / 2, cy, g.HOLE * d / 2))
    inside, outside = sx + s / 2, (size - full) / 2 + d / 2
    return svg(size, size, [f'<path fill-rule="evenodd" d="{hole}"/>',
                            f'<path d="{g.circle(inside + (outside - inside) * out, cy, d / 2)}"/>'])


def back(selected):
    arrow = '<path d="M17 8.5 8.5 17l8.5 8.5M8.5 17h17" fill="none" stroke="{}" stroke-width="2.4"/>'
    return svg(34, 34, ['<circle cx="17" cy="17" r="17"/>' if selected else '',
                        arrow.format('#000' if selected else '#fff')])


def error():
    return svg(254, 257, ['<path fill-rule="evenodd" d="M47 48.500h160v160H47z'
                          'M117 78.500h20v60h-20zM117 158.500h20v20h-20z"/>'], RED)


def letters(fonts, cw, ch):
    """All printable characters next to each other, regular above bold."""
    k = cw / fonts[0].advance
    base = (ch + fonts[0].cap * k) / 2
    text = ''.join(map(chr, range(32, 127)))
    return svg(96 * cw, 2 * ch, [f.text(text, 0, base + i * ch, k, cw) for i, f in enumerate(fonts)])


def save(path, source, size, gray):
    with tempfile.NamedTemporaryFile('w', suffix='.svg') as f:
        f.write(source)
        f.flush()
        png = subprocess.run(['rsvg-convert', '-w', str(size[0]), '-h', str(size[1]), f.name],
                             check=True, capture_output=True).stdout
    # The recovery reads gray only for the font, everything else has to be RGB without alpha
    kind = ['-colorspace', 'Gray', '-define', 'png:color-type=0'] if gray else \
           ['-define', 'png:color-type=2']
    subprocess.run(['magick', 'png:-', '-alpha', 'off', *kind, '-depth', '8', '-strip', path],
                   input=png, check=True)


if __name__ == '__main__':
    path, out = sys.argv[1:3]
    regular, bold = Font(path, 400), Font(path, 700)
    jobs = []
    for name, s in DENSITIES.items():
        def add(file, source, w, h, gray=False):
            jobs.append((f'{out}/res-{name}/images/{file}.png', source, (w, h), gray))
        r = lambda v: int(v * s + .5)
        for file, label in (('logo_image', 'RECOVERY'), ('logo_image_switch', 'RECOVERY'),
                            ('fastbootd', 'FASTBOOTD')):
            add(file, header(regular, label), r(256), r(160))
        add('ic_back', back(False), r(34), r(34))
        add('ic_back_sel', back(True), r(34), r(34))
        add('icon_error', error(), 254, 257)
        cw, ch = r(9), r(16)
        add('font_menu', letters((regular, bold), cw, ch), 96 * cw, 2 * ch, True)
        for i in range(FRAMES):
            add(f'loop{i:05d}', frame(i), r(200), r(200))
    with ThreadPoolExecutor(os.cpu_count() // 2) as ex:
        list(ex.map(lambda j: save(*j), jobs))
