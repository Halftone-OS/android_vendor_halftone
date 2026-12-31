#!/usr/bin/env python3
# SPDX-FileCopyrightText: Halftone OS
# SPDX-License-Identifier: Apache-2.0
"""Writes fonts_customization.xml: the families of vendor/pixel plus the fonts to choose from.

The same weight number is not equally thick in every font. So each role has a thickness, the width
of a capital I in thousandths of the font size, and the weight is worked out from the font file.
Google Sans at 400 is 85. Run it again after a font or the file in vendor/pixel has changed.

usage: generate.py <vendor/pixel/gsans/common/proprietary/product>
"""
import sys
from pathlib import Path

from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).parent
PIXEL = Path(sys.argv[1])

# role: (optical size, {weight that is asked for: thickness})
ROLES = {
    'body': (14, {400: 95, 500: 116, 600: 134, 700: 150}),
    'title': (15, {500: 118, 600: 134, 700: 146, 800: 154}),
    'title-strong': (15, {600: 138, 700: 148, 900: 156}),
    'headline': (28, {400: 130, 500: 138, 600: 146, 700: 154}),
    'headline-strong': (28, {500: 148, 600: 152, 800: 160}),
}
FLEX = PIXEL / 'fonts/GoogleSansFlex-Regular.ttf'
FONTS = {
    'geist': (HERE / 'files/Geist.ttf', HERE / 'files/Geist-Italic.ttf'),
    'inter-tight': (HERE / 'files/InterTight.ttf', HERE / 'files/InterTight-Italic.ttf'),
    'oneplus-sans': (HERE / 'files/OnePlusSans.ttf', None),  # Android slants it by itself
    'google-sans-flex': (FLEX, FLEX),
}


def thickness(font, location):
    pen = BoundsPen(None)
    font.getGlyphSet(location=location)[font.getBestCmap()[ord('I')]].draw(pen)
    return (pen.bounds[2] - pen.bounds[0]) * 1000 / font['head'].unitsPerEm


def weight_for(font, location, wanted):
    axis = next(a for a in font['fvar'].axes if a.axisTag == 'wght')
    low, high = axis.minValue, axis.maxValue
    while high - low > 1:
        middle = (low + high) / 2
        if thickness(font, {**location, 'wght': middle}) < wanted:
            low = middle
        else:
            high = middle
    return round(high)


def families():
    for name, (upright, italic) in FONTS.items():
        for role, (size, weights) in ROLES.items():
            yield f'  <family customizationType="new-named-family" name="{name}-{role}" fallback="google-sans">'
            for style, path in (('normal', upright), ('italic', italic)):
                if path is None:
                    continue
                font = TTFont(path, lazy=True)
                fixed = {}
                if path == FLEX:
                    fixed = {'opsz': size, 'wdth': 100, 'GRAD': 0,
                             'ROND': 100 if role.endswith('strong') else 0,
                             'slnt': -10 if style == 'italic' else 0}
                for asked, wanted in weights.items():
                    axes = {'wght': weight_for(font, fixed, wanted), **fixed}
                    yield f'    <font weight="{asked}" style="{style}">{path.name}'
                    yield from (f'      <axis tag="{t}" stylevalue="{v}"/>' for t, v in axes.items())
                    yield '    </font>'
            yield '  </family>'


pixel = (PIXEL / 'etc/fonts_customization.xml').read_text()
end = pixel.rindex('</fonts-modification>')
ours = '\n'.join(families())
(HERE / 'fonts_customization.xml').write_text(
    f'{pixel[:end]}\n  <!-- Fonts to choose from, made by generate.py -->\n{ours}\n{pixel[end:]}')
