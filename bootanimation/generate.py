#!/usr/bin/env python3
"""Draws the Halftone OS boot animation: a circle slides out of a square and leaves its hole, a border
follows them, then the name appears.

usage: generate.py <font.ttf> <out dir> [screen width ...]    needs numpy and Pillow, the font is Geist Mono (OFL)

Every width is drawn at its own size, nothing is scaled. The canvas is only as big as the logo and Android
centres it, so one file fits every screen of that width whatever its height.
"""
import io, os, sys, zipfile
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FPS = 60
WIDTHS = (1080, 1260, 1440, 2160)
TEXT, WEIGHT = 'HALFTONE OS', 400
LOGO = 0.465                                 # logo width as a part of the screen width
# all sizes below are in circle diameters
SQUARE, HOLE, GAP, TEXT_GAP, CAP = 1.10, 1.01, 0.045, 0.38, 0.52
PAD, LINE = 0.17, 0.075                      # border: space inside it and its thickness
EDGE = PAD + LINE
INTRO, LOOP, OUTRO, REST = 108, 78, 24, 30   # frames, REST is a pause that needs no images
SS = 4                                       # letters are drawn this much larger, then reduced

clamp = lambda t: min(max(t, 0.0), 1.0)
out4 = lambda t: 1 - (1 - clamp(t)) ** 4
def io5(t): t = clamp(t); return t * t * t * (t * (6 * t - 15) + 10)

glide = lambda t: io5(clamp(t) ** 0.72)      # soft start, long settle


class Art:
    def __init__(self, width, font):
        probe = ImageFont.truetype(font, 1000); self.axes(probe)
        cap = -probe.getbbox('H', anchor='ls')[1]
        x0, _, x1, _ = probe.getbbox(TEXT, anchor='ls')
        rough = 1 + GAP + SQUARE + 2 * EDGE + TEXT_GAP + CAP * (x1 - x0) / cap
        self.d = d = round(width * LOGO / rough)                              # pixels per circle diameter
        # straight edges rest on whole pixels, so they stay sharp and every line is equally thick
        snap = lambda v: max(round(v * d), 1) / d
        self.sq, self.pad, self.line, self.gap = round(SQUARE * d / 2) * 2 / d, snap(PAD), snap(LINE), snap(GAP)
        self.edge = self.pad + self.line
        self.mark = 1 + self.gap + self.sq + 2 * self.edge
        tall = round(CAP * d / 2) * 2                                         # capital height in pixels
        self.font = ImageFont.truetype(font, 1000 * tall * SS / cap); self.axes(self.font)
        self.left, _, right, _ = self.font.getbbox(TEXT, anchor='ls')
        self.total = self.mark + TEXT_GAP + (right - self.left) / SS / d      # with the name as really drawn
        self.w = int(np.ceil((self.total + 0.16) * d / 2)) * 2
        self.h = round((self.sq + 2 * self.edge + 0.16) * d / 2) * 2
        self.base = (self.h + tall) // 2 * SS

    @staticmethod
    def axes(f):
        f.set_variation_by_axes([WEIGHT if a['name'] in (b'Weight', 'Weight') else a['default'] for a in f.get_variation_axes()])

    def draw(self, grow, border, slide, shift, fade):
        """grow: size of the first shape. border: 0 is hidden, 1 is in place. slide: 0 is the circle inside the square, 1 is outside.
        shift: 0 is the mark alone in the middle, 1 is the finished logo with its name. fade: brightness."""
        d = self.d
        x = (np.arange(self.w) + 0.5 - self.w / 2) / d
        y = (np.arange(self.h) + 0.5 - self.h / 2) / d
        x, y = np.meshgrid(x, y)
        cover = lambda dist: np.clip(0.5 - dist * d, 0, 1)
        # the square sits in the middle at first, the finished pair is centred, then the whole logo is
        alone = lambda s: (1 + self.gap) / 2 * s
        sx = alone(slide) * (1 - shift) + (-self.total / 2 + self.edge + 1 + self.gap + self.sq / 2) * shift
        whole = round((sx - self.sq / 2) * d) / d + self.sq / 2
        sx += (whole - sx) * max(shift ** 8, (1 - slide) ** 8)            # only near rest, movement stays smooth
        cx = sx - slide * (self.sq / 2 + self.gap + 0.5)
        sq = max(grow, 0.0)
        # the first dot is round and becomes the square
        r = (1 - io5((sq - 0.35) / 0.65)) * self.sq * sq / 2
        half = self.sq * sq / 2 - r
        qx, qy = np.abs(x - sx) - half, np.abs(y) - half
        square = cover(np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r) if sq > 0.002 else 0 * x
        open_ = clamp(slide / 0.02)
        hole = cover(np.hypot(x - sx, y) - HOLE / 2) * open_
        circle = cover(np.hypot(x - cx, y) - 0.5) if slide > 0 else 0 * x
        img = np.maximum(square * (1 - hole), circle)
        if border > 0:                       # comes out of the square, then keeps its distance from both shapes
            left, right = min(sx - self.sq / 2, cx - 0.5), sx + self.sq / 2
            box = lambda m: np.maximum(np.maximum(left - m - x, x - right - m), np.abs(y) - self.sq / 2 - m)
            pad = self.pad * border
            img = np.maximum(img, cover(box(pad + self.line * border)) * (1 - cover(box(pad))))
        if shift > 0:                        # the name glides out from behind the border and fades in
            big = Image.new('L', (self.w * SS, self.h * SS))
            start = round(self.w / 2 + (-self.total / 2 + self.mark + TEXT_GAP) * d) * SS - self.left
            away = (1 - shift) * (self.total - self.mark) * d * SS
            ImageDraw.Draw(big).text((start - away, self.base), TEXT, font=self.font, fill=255, anchor='ls')
            seen = np.clip((x - sx - self.sq / 2 - self.edge) / 0.12, 0, 1) * clamp(shift / 0.92) ** 1.5
            img = np.maximum(img, np.asarray(big.reduce(SS)) / 255 * seen)
        return Image.fromarray((img * fade * 255 + 0.5).astype(np.uint8), 'L')

    def state(self, part, n):
        t = n / FPS
        if part == 0:
            return (0.16 * out4(t / 0.22) + 0.84 * io5((t - 0.18) / 0.42), out4((t - 0.50) / 0.45), io5((t - 0.66) / 0.55),
                    glide((t - 1.10) / 0.40), 1)
        if part == 1:                        # the circle goes home and comes back
            t, a = (n + 1) / FPS, LOOP / FPS / 2
            return 1, 1, 1 - io5(t / a) if t < a else io5((t - a) / a), 1, 1
        return 1, 1, 1, 1, 1 - io5((n + 1) / OUTRO)


def png(job):
    width, font, part, n = job
    key = (width, font)
    if key not in CACHE: CACHE[key] = Art(*key)
    art = CACHE[key]; b = io.BytesIO()
    art.draw(*art.state(part, n)).save(b, 'PNG', optimize=True)
    return f'part{part}/{n:03d}.png', b.getvalue()
CACHE = {}


def build(font, out, width, pool):
    a = Art(width, font)
    jobs = [(width, font, p, n) for p, c in enumerate((INTRO, LOOP, OUTRO)) for n in range(c)]
    desc = f'{a.w} {a.h} {FPS}\nc 1 0 part0\nc 0 {REST} part1\nc 1 0 part2\n'
    path = os.path.join(out, f'bootanimation-{width}.zip')
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_STORED) as z:     # Android maps the frames, so no compression
        for name, data in [('desc.txt', desc.encode())] + pool.map(png, jobs, 4):
            z.writestr(zipfile.ZipInfo(name, (2009, 1, 1, 0, 0, 0)), data)
    print(f'{path}: {a.w}x{a.h}, {len(jobs)} frames, {os.path.getsize(path) / 1024:.0f} KB')


if __name__ == '__main__':
    os.makedirs(sys.argv[2], exist_ok=True)
    with Pool(6) as pool:
        for w in map(int, sys.argv[3:] or WIDTHS):
            build(sys.argv[1], sys.argv[2], w, pool)
