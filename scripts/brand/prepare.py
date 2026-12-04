"""Cuts store/logo/hero.png (from scripts/blender/hero.py -- --brand) to size, adds the cream rim, and makes the
one-colour version for Android's themed icons. Writes into the folder given. Needs pillow and numpy."""
import sys

import numpy as np
from PIL import Image, ImageChops, ImageFilter

out = sys.argv[1]
src = 'store/logo/hero.png'
im = Image.open(src).convert('RGBA')
im = im.crop(im.getchannel('A').getbbox())
im.save(src, optimize=True)

PAD = 60
big = Image.new('RGBA', (im.width + 2 * PAD, im.height + 2 * PAD))
big.paste(im, (PAD, PAD))
a = big.getchannel('A')


def grow(mask, r):
    """Dilates by about r pixels with a round brush and a soft edge."""
    return mask.filter(ImageFilter.GaussianBlur(r * 0.8)).point(lambda v: max(0, min(255, (v - 26) * 12)))


rim = Image.new('RGBA', big.size, (0xFF, 0xF4, 0xE6, 0))
rim.putalpha(grow(a, 26))
Image.alpha_composite(rim, big).save(f'{out}/hero-rim.png')

# One colour: the silhouette, with the shades, the moustache and the lines between fez, face, bottle and robe cut out.
dark = big.convert('L').point(lambda v: 255 if v < 74 else 0).filter(ImageFilter.MedianFilter(9))


def key(test):
    """A clean mask of the pixels whose colour passes the test."""
    px = np.asarray(big).astype(int)
    m = test(px[..., 0], px[..., 1], px[..., 2]) & (px[..., 3] > 128)
    return Image.fromarray((m * 255).astype('uint8')).filter(ImageFilter.MedianFilter(9))


def outline(m):
    return ImageChops.subtract(grow(m, 14), m)


fez = key(lambda r, g, b: (r > 110) & (g < r * 0.42) & (b > g * 0.9))
label = key(lambda r, g, b: (b > 150) & (r > 190))
gem = key(lambda r, g, b: (g > 60) & (g > r * 1.3))
lines = ImageChops.lighter(ImageChops.lighter(outline(fez), outline(label)), gem)
inside = a.filter(ImageFilter.MinFilter(9))
cut = ImageChops.multiply(ImageChops.lighter(dark, lines), inside)
mono = Image.new('RGBA', big.size, (255, 255, 255, 0))
mono.putalpha(ImageChops.subtract(a, cut).filter(ImageFilter.GaussianBlur(1.5)))
mono.save(f'{out}/hero-mono.png')
print(big.size)
