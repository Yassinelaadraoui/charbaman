"""Draws the atlas every Moroccan building and prop shares: 4 x 4 tiles of 256 px, as src/game/three/morocco/atlas.ts
(a JPEG) and art/atlas.png (for Blender's previews). Grey tiles are tinted by the game's vertex colours.

  python scripts/blender/atlas.py        (needs numpy and Pillow; no Blender)

Tile names and places are in TILES; kit.py reads them from here.
"""
import base64
import io
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# name: (column, row, width, height) in quarters of the atlas
TILES = {
    'white': (0, 0, 0.5, 0.5), 'planks': (0.5, 0, 0.5, 0.5), 'shutter': (0, 0.5, 0.5, 0.5), 'weave': (0.5, 0.5, 0.5, 0.5),
    'plaster': (1, 0, 1, 1), 'pise': (2, 0, 1, 1), 'zellige': (3, 0, 1, 1),
    'zelligeBlue': (0, 1, 1, 1), 'zelligeEarth': (1, 1, 1, 1), 'sebka': (2, 1, 1, 1), 'door': (3, 1, 1, 1),
    'lattice': (0, 2, 1, 1), 'grille': (1, 2, 1, 1), 'roof': (2, 2, 1, 1), 'babouches': (3, 2, 1, 1),
    'lanterns': (0, 3, 1, 1), 'pottery': (1, 3, 1, 1), 'rugRed': (2, 3, 1, 1), 'rugCream': (3, 3, 0.5, 1), 'rugBlue': (3.5, 3, 0.5, 1),
}

if __name__ == '__main__':
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter

    T = 256
    SS = 3  # drawn this much bigger, then shrunk
    rng = np.random.default_rng(7)

    def noise(size, cells, seed):
        """Tileable smooth noise, 0..1."""
        g = np.random.default_rng(seed).random((cells, cells))
        t = np.arange(size) * cells / size
        i, f = t.astype(int), t - t.astype(int)
        f = f * f * (3 - 2 * f)
        a, b = g[i % cells], g[(i + 1) % cells]
        rows = a * (1 - f)[:, None] + b * f[:, None]
        return rows[:, i % cells] * (1 - f) + rows[:, (i + 1) % cells] * f

    def relief(h, k=1.0, light=(-0.5, -0.7)):
        """Light on a height map (wrapping round), about 1 on the flat."""
        gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2
        gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2
        return np.clip(1 - k * (-(gx * light[0] + gy * light[1])), 0.35, 1.25)

    def blur(a, r):
        n = a.shape[0]
        k = np.fft.fftfreq(n) * n
        g = np.exp(-2 * (math.pi * r / n) ** 2 * (k[:, None] ** 2 + np.fft.fftfreq(a.shape[1])[None] ** 2 * n * n))
        return np.real(np.fft.ifft2(np.fft.fft2(a) * g))

    grey = lambda v: np.repeat(np.clip(v, 0, 1)[..., None], 3, 2)

    def canvas(bg='#ffffff', w=T, h=T):
        im = Image.new('RGB', (w * SS, h * SS), bg)
        return im, ImageDraw.Draw(im)

    down = lambda im: np.asarray(im.resize((im.width // SS, im.height // SS), Image.LANCZOS)).astype(float) / 255
    P = lambda pts: [(x * SS, y * SS) for x, y in pts]

    def shade(img, h, k=1.0):
        return np.clip(img * relief(h, k)[..., None], 0, 1)

    def plaster():
        h = noise(T, 5, 1) * 10 + noise(T, 14, 2) * 5 + noise(T, 48, 3) * 1.6
        v = 0.93 * relief(h, 0.28) + (noise(T, 4, 4) - 0.5) * 0.1 + (rng.random((T, T)) - 0.5) * 0.03
        im, d = canvas('#000000')
        for s in range(3):  # hairline cracks
            x, y, a = rng.random() * T, rng.random() * T, rng.random() * 6
            for _ in range(22):
                nx, ny = x + math.cos(a) * 5, y + math.sin(a) * 5
                d.line(P([(x, y), (nx, ny)]), '#ffffff', SS)
                x, y, a = nx, ny, a + (rng.random() - 0.5) * 1.1
        return grey(v - down(im)[..., 0] * 0.16)

    def pise():
        """Rammed earth: lifts, straw, and the rows of holes the scaffold poles left."""
        h = noise(T, 10, 11) * 7 + noise(T, 40, 12) * 3.5
        y, x = np.mgrid[0:T, 0:T]
        for k in (0, 128):
            h -= 5 * np.exp(-((y - k + noise(T, 8, 13) * 5 - 2) / 2.2) ** 2)
        v = 0.9 * relief(h, 0.4) + (noise(T, 3, 14) - 0.5) * 0.14 + (rng.random((T, T)) - 0.5) * 0.07
        im, d = canvas('#000000')
        for r in range(2):
            for c in range(2):
                cx, cy = 64 + 128 * c + (r * 64) % 128 - 32, 64 + 128 * r
                d.ellipse(P([(cx - 6, cy - 6), (cx + 6, cy + 6)]), '#ffffff')
        for _ in range(160):
            a, px, py = rng.random() * 6, rng.random() * T, rng.random() * T
            d.line(P([(px, py), (px + math.cos(a) * 6, py + math.sin(a) * 6)]), '#202020', SS)
        m = down(im)[..., 0]
        return grey(v - m * 0.55)

    def zellige(stars, crosses, inner, grout, seed):
        """Star and cross, every star with a smaller one set in it, glazed unevenly like the hand-cut original."""
        im, d = canvas(grout)
        n = 4
        s = T / n
        r = s / 2 * 1.0
        star = lambda cx, cy, q, k=0.7654: [(cx + math.sin(math.pi * i / 8) * q * (1 if i % 2 == 0 else k), cy - math.cos(math.pi * i / 8) * q * (1 if i % 2 == 0 else k)) for i in range(16)]
        # The gaps between touching stars are four-armed crosses.
        for i in range(-1, n + 1):
            for j in range(-1, n + 1):
                d.rectangle(P([(i * s + s / 2 + 1, j * s + s / 2 + 1), (i * s + s * 1.5 - 1, j * s + s * 1.5 - 1)]), crosses[(i + j) % len(crosses)])
        for i in range(n + 1):
            for j in range(n + 1):
                cx, cy = i * s, j * s
                i2, j2 = i % n, j % n
                d.polygon(P(star(cx, cy, r + 1.4)), grout)
                d.polygon(P(star(cx, cy, r - 1.2)), stars[(i2 * 2 + j2) % len(stars)])
                d.polygon(P(star(cx, cy, r * 0.62 + 1.3)), grout)
                d.polygon(P(star(cx, cy, r * 0.62)), inner[(i2 + j2 * 3) % len(inner)])
                d.polygon(P(star(cx, cy, r * 0.3 + 0.8)), grout)
                d.polygon(P(star(cx, cy, r * 0.3)), stars[(i2 * 2 + j2 + 1) % len(stars)])
        for i in range(n):
            for j in range(n):
                cx, cy = (i + 0.5) * s, (j + 0.5) * s
                q = s * 0.15
                d.polygon(P([(cx, cy - q - 1), (cx + q + 1, cy), (cx, cy + q + 1), (cx - q - 1, cy)]), grout)
                d.polygon(P([(cx, cy - q), (cx + q, cy), (cx, cy + q), (cx - q, cy)]), inner[0])
        img = down(im)
        lum = img.mean(2)
        g = blur(lum, 1.2)
        img = img * (0.9 + 0.16 * noise(T, 32, seed))[..., None] + 0.05 * (noise(T, 64, seed + 1) > 0.8)[..., None]
        return np.clip(img * (1 + 0.25 * (lum - g))[..., None], 0, 1)

    def sebka():
        """Carved stucco: a net of lobed lozenges with a palmette in each."""
        y, x = np.mgrid[0:T, 0:T].astype(float)
        u, v = x / T * 3, y / T * 2
        lobe = 0.07 * np.sin(2 * math.pi * 4 * u) * np.sin(2 * math.pi * 4 * v)
        a = np.abs(np.sin(math.pi * (u + v + lobe)))
        b = np.abs(np.sin(math.pi * (u - v + lobe)))
        net = np.clip((0.32 - np.minimum(a, b)) / 0.2, 0, 1)
        leaf = np.clip((np.minimum(a, b) - 0.55) / 0.15, 0, 1) * (0.5 + 0.5 * np.cos(2 * math.pi * 4 * u) * np.cos(2 * math.pi * 3 * v))
        h = blur(net * 9 + leaf * 5, 0.8)
        cav = blur(h, 5) - h
        return grey(0.88 * relief(h, 0.3) - np.clip(cav, 0, 9) * 0.075 + net * 0.06)

    def door():
        """A double cedar door: panels of interlaced stars, rows of iron studs, two knockers."""
        im, d = canvas('#c9c9c9')
        for k in range(8):
            d.rectangle(P([(k * 32, 0), (k * 32 + 31, T)]), ('#cfcfcf', '#bdbdbd', '#c8c8c8', '#b6b6b6')[k % 4])
        d.rectangle(P([(0, 0), (6, T)]), '#8a8a8a')
        d.rectangle(P([(249, 0), (T, T)]), '#8a8a8a')
        d.rectangle(P([(124, 0), (132, T)]), '#4a4a4a')
        for x0 in (14, 138):
            for y0, hh in ((12, 60), (84, 78), (174, 70)):
                d.rectangle(P([(x0, y0), (x0 + 104, y0 + hh)]), '#8d8d8d')
                d.rectangle(P([(x0 + 4, y0 + 4), (x0 + 100, y0 + hh - 4)]), '#d8d8d8')
                cx, cy = x0 + 52, y0 + hh / 2
                for q, c in ((hh * 0.4, '#858585'), (hh * 0.34, '#efefef'), (hh * 0.2, '#8a8a8a'), (hh * 0.14, '#dcdcdc')):
                    d.polygon(P([(cx + math.sin(math.pi * i / 8) * q * (1 if i % 2 == 0 else 0.765), cy - math.cos(math.pi * i / 8) * q * (1 if i % 2 == 0 else 0.765)) for i in range(16)]), c)
            for yy in (78, 168, 249):
                for k in range(7):
                    cx = x0 + 6 + k * 15.3
                    d.ellipse(P([(cx - 4, yy - 4), (cx + 4, yy + 4)]), '#3a3a3a')
                    d.ellipse(P([(cx - 2.5, yy - 3), (cx + 0.5, yy)]), '#b8b8b8')
        for cx in (112, 144):
            d.ellipse(P([(cx - 8, 116), (cx + 8, 134)]), None, '#2b2b2b', 3 * SS)
            d.ellipse(P([(cx - 4, 110), (cx + 4, 118)]), '#2b2b2b')
        img = down(im)
        grain = 0.94 + 0.1 * np.repeat(noise(T, 64, 21)[:1], T, 0) * (0.7 + 0.5 * noise(T, 6, 22))
        return shade(img * grain[..., None], blur(img.mean(2) * 5, 0.7), 0.5)

    def lattice():
        """Moucharabieh: turned beads and bars over a dark room."""
        im, d = canvas('#2c2c2c')
        n = 12
        s = T / n
        for i in range(n + 1):
            d.line(P([(i * s, 0), (i * s, T)]), '#b5b5b5', int(4 * SS))
            d.line(P([(0, i * s), (T, i * s)]), '#b5b5b5', int(4 * SS))
        for i in range(n + 1):
            for j in range(n + 1):
                d.ellipse(P([(i * s - 6, j * s - 6), (i * s + 6, j * s + 6)]), '#f2f2f2')
                d.ellipse(P([((i + 0.5) * s - 3, (j + 0.5) * s - 3), ((i + 0.5) * s + 3, (j + 0.5) * s + 3)]), '#9a9a9a')
        img = down(im)
        return shade(img, blur(img.mean(2) * 6, 0.9), 0.5)

    def grille():
        """A window: dark glass behind the curls of a wrought-iron grille, in a white painted frame."""
        im, d = canvas('#f4f1ea')
        d.rectangle(P([(16, 16), (240, 240)]), '#1b2733')
        d.polygon(P([(16, 16), (130, 16), (16, 150)]), '#33485a')
        for x in (124, 132):
            d.line(P([(x, 16), (x, 240)]), '#e9e4d8', 5 * SS)
        d.line(P([(16, 92), (240, 92)]), '#e9e4d8', 5 * SS)
        iron = '#101418'
        for k in range(8):
            x = 16 + 224 * k / 7
            d.line(P([(x, 10), (x, 246)]), iron, int(3.5 * SS))
        for y in (14, 70, 128, 186, 242):
            d.line(P([(10, y), (246, y)]), iron, int(4 * SS))
        for k in range(7):
            x = 32 + 32 * k
            for y, a0 in ((100, 0), (156, 180)):
                for sx in (-1, 1):
                    d.arc(P([(x - 8 + sx * 7, y - 14), (x + 8 + sx * 7, y + 2)]), a0, a0 + 290, iron, int(2.6 * SS))
                    d.arc(P([(x - 8 - sx * 7, y - 2), (x + 8 - sx * 7, y + 14)]), a0 + 180, a0 + 470, iron, int(2.6 * SS))
        return down(im)

    def roof():
        """Qermoud: overlapping half-round glazed tiles, running down the slope."""
        y, x = np.mgrid[0:T, 0:T].astype(float)
        c = (x % 32) / 32
        bump = np.sqrt(np.clip(1 - (np.abs(c - 0.5) / 0.36) ** 2, 0, 1))
        row = (y % 64) / 64
        h = bump * 13 + row * 4
        v = 0.5 + 0.42 * bump + 0.1 * (relief(h, 0.12) - 1)
        v *= 1 - 0.45 * np.exp(-(((row) * 64) / 4.5) ** 2)
        v += 0.3 * np.exp(-((c - 0.4) / 0.06) ** 2) * bump * (0.4 + 0.6 * row)  # glaze shine
        idx = (np.floor(x / 32) * 5 + np.floor(y / 64) * 3).astype(int)
        return grey(v * (0.9 + 0.2 * rng.random(64)[idx % 64]))

    def rows(bg, shelf):
        im, d = canvas(bg)
        for y in (62, 126, 190, 254):
            d.rectangle(P([(0, y - 5), (T, y)]), shelf)
            d.rectangle(P([(0, y), (T, y + 5)]), '#140c08')
        return im, d

    def babouches():
        """A slipper seller's wall."""
        im, d = rows('#3a2418', '#8a5a34')
        cols = ['#f2b632', '#d7263d', '#f4efe2', '#2a9d8f', '#e56b1f', '#f28ab2', '#3a6ec4', '#7a4a2a', '#8bbf3f', '#6a3d7c']
        for r, y in enumerate((57, 121, 185, 249)):
            for k in range(9):
                x = 2 + k * 28.4
                c = cols[(k * 3 + r * 4 + (k * k) % 5) % len(cols)]
                d.polygon(P([(x + 3, y), (x + 1, y - 26), (x + 4, y - 40), (x + 12, y - 54), (x + 20, y - 40), (x + 23, y - 26), (x + 21, y)]), c)
                d.ellipse(P([(x + 6, y - 22), (x + 18, y - 2)]), '#2a1710')
                d.line(P([(x + 12, y - 48), (x + 12, y - 26)]), '#fff2c8', SS)
        return down(im)

    def lanterns():
        """A lamp seller's cave: pierced brass and coloured glass, all lit."""
        im, d = canvas('#24120c')
        glow = Image.new('RGB', im.size, '#000000')
        g = ImageDraw.Draw(glow)
        cols = ['#ffb52e', '#ff5a36', '#36c6ff', '#7bea5a', '#ff7bd0', '#ffd98a', '#b07bff']
        for k in range(26):
            x = 14 + (k * 61) % 236
            y = 30 + (k * 37) % 196
            r = 9 + (k * 7) % 12
            c = cols[(k * 5) % len(cols)]
            g.ellipse(P([(x - r * 2.2, y - r * 2.2), (x + r * 2.2, y + r * 2.2)]), c)
            d.line(P([(x, 0), (x, y - r * 1.3)]), '#8a6424', SS)
            d.polygon(P([(x, y - r * 1.7), (x + r, y - r * 0.6), (x + r * 0.95, y + r * 0.7), (x, y + r * 1.6), (x - r * 0.95, y + r * 0.7), (x - r, y - r * 0.6)]), '#c48a2a')
            d.polygon(P([(x, y - r * 1.0), (x + r * 0.7, y - r * 0.4), (x + r * 0.66, y + r * 0.5), (x, y + r * 1.1), (x - r * 0.66, y + r * 0.5), (x - r * 0.7, y - r * 0.4)]), c)
            d.line(P([(x, y - r), (x, y + r)]), '#7a4e16', SS)
            d.line(P([(x - r * 0.7, y), (x + r * 0.7, y)]), '#7a4e16', SS)
        return np.clip(down(im) + 0.42 * down(glow.filter(ImageFilter.GaussianBlur(11 * SS))), 0, 1)

    def pottery():
        """Plates on the wall, tajines and jars on the shelves."""
        im, d = rows('#e9dcc2', '#8a5a34')
        cols = [('#1d4fa3', '#f6f3ea'), ('#1f8a5a', '#f6e7b8'), ('#d9822b', '#fff0d0'), ('#f6f3ea', '#1d4fa3'), ('#b23a2e', '#f2d08a')]
        for r, y in enumerate((57, 121, 185, 249)):
            for k in range(5):
                x = 26 + k * 51
                a, b = cols[(k + r * 2) % 5]
                if (k + r) % 2 == 0:
                    d.ellipse(P([(x - 24, y - 49), (x + 24, y - 1)]), a)
                    d.ellipse(P([(x - 19, y - 44), (x + 19, y - 6)]), b)
                    for q in range(8):
                        t = q * math.pi / 4
                        px, py = x + math.cos(t) * 12, y - 25 + math.sin(t) * 12
                        d.ellipse(P([(px - 4, py - 4), (px + 4, py + 4)]), a)
                    d.ellipse(P([(x - 5, y - 30), (x + 5, y - 20)]), a)
                elif r % 2:
                    d.polygon(P([(x - 22, y - 11), (x - 4, y - 46), (x + 4, y - 46), (x + 22, y - 11)]), a)
                    d.polygon(P([(x - 14, y - 27), (x - 11, y - 33), (x + 11, y - 33), (x + 14, y - 27)]), b)
                    d.polygon(P([(x - 24, y - 11), (x + 24, y - 11), (x + 17, y), (x - 17, y)]), a)
                else:
                    d.polygon(P([(x - 8, y - 50), (x + 8, y - 50), (x + 6, y - 42), (x + 19, y - 24), (x + 11, y), (x - 11, y), (x - 19, y - 24), (x - 6, y - 42)]), a)
                    d.line(P([(x - 17, y - 25), (x + 17, y - 25)]), b, 5 * SS)
        return down(im)

    def rug(kind, w):
        im, d = canvas({'red': '#a3202a', 'cream': '#efe6d2', 'blue': '#1f4f8f'}[kind], w, T)
        if kind == 'red':
            for q, c in ((6, '#f0b23a'), (12, '#1c1a2a'), (22, '#e4572e'), (28, '#a3202a')):
                d.rectangle(P([(q, q), (w - q, T - q)]), c)
            for y in range(36, T - 30, 46):
                for x in range(46, w - 20, 55):
                    for q, c in ((24, '#f0b23a'), (18, '#1c5c4a'), (11, '#f4e6c8'), (5, '#a3202a')):
                        d.polygon(P([(x, y + 12 - q), (x + q, y + 12), (x, y + 12 + q), (x - q, y + 12)]), c)
        elif kind == 'cream':
            for k in range(-4, 9):
                for s in (-1, 1):
                    pts = [(x, k * 42 + (x if s > 0 else w - x) * 1.0) for x in range(0, w + 1, 8)]
                    d.line(P([(x, y + (i % 2) * 3) for i, (x, y) in enumerate(pts)]), '#3a2a22', int(3.5 * SS))
        else:
            for k in range(16):
                c = ['#f2c14e', '#1f4f8f', '#f4efe2', '#d1495b', '#1f4f8f', '#2a9d8f', '#16355f'][k % 7]
                d.rectangle(P([(0, k * 16), (w, k * 16 + 15)]), c)
                for x in range(0, w, 16):
                    d.polygon(P([(x, k * 16 + 15), (x + 8, k * 16 + 3), (x + 16, k * 16 + 15)]), ['#16355f', '#f2c14e', '#d1495b'][k % 3])
        img = down(im)
        y, x = np.mgrid[0:T, 0:w]
        return np.clip(img * (0.93 + 0.07 * ((x + y) % 2) + 0.05 * (rng.random((T, w)) - 0.5) - 0.05 * (y % 4 == 0))[..., None], 0, 1)

    def planks():
        n = 128
        y, x = np.mgrid[0:n, 0:n]
        v = np.array([0.95, 0.82, 0.9, 0.78])[(x // 32) % 4] * (0.86 + 0.2 * np.repeat(noise(n, 64, 31)[:1], n, 0))
        return grey(np.where(x % 32 < 2, 0.4, v))

    def shutter():
        n = 128
        y, x = np.mgrid[0:n, 0:n]
        v = 0.65 + 0.35 * ((y % 12) / 12)
        fr = (x % 64 < 7) | (x % 64 > 56) | (y < 8) | (y > 119)
        return grey(np.where(fr, np.where((x % 64 < 2) | (x % 64 > 61), 0.5, 0.97), v))

    def weave():
        n = 128
        y, x = np.mgrid[0:n, 0:n]
        c = ((x // 8) + (y // 8)) % 2
        return grey(0.72 + 0.28 * np.where(c, np.sin((x % 8 + 0.5) / 8 * math.pi), np.sin((y % 8 + 0.5) / 8 * math.pi)))

    art = {
        'white': np.ones((128, 128, 3)), 'planks': planks(), 'shutter': shutter(), 'weave': weave(), 'plaster': plaster(), 'pise': pise(),
        'zellige': zellige(['#12724a', '#1d4f9c', '#12724a', '#c98a1b'], ['#f3eee0', '#f3eee0'], ['#f3eee0', '#e0a526', '#f3eee0'], '#e6dcc6', 41),
        'zelligeBlue': zellige(['#1d4f9c', '#2f7fc9', '#14356e', '#2f7fc9'], ['#f5f3ec', '#f5f3ec'], ['#f5f3ec', '#f5f3ec', '#58b0c9'], '#dfe3e2', 43),
        'zelligeEarth': zellige(['#a8442a', '#1c1a1a', '#12724a', '#a8442a'], ['#f1e3c4', '#f1e3c4'], ['#f1e3c4', '#d9962a'], '#dcc7a0', 47),
        'sebka': sebka(), 'door': door(), 'lattice': lattice(), 'grille': grille(), 'roof': roof(), 'babouches': babouches(), 'lanterns': lanterns(),
        'pottery': pottery(), 'rugRed': rug('red', T), 'rugCream': rug('cream', T // 2), 'rugBlue': rug('blue', T // 2),
    }
    out = np.zeros((T * 4, T * 4, 3))
    for k, (c, r, w, h) in TILES.items():
        a = art[k]
        assert a.shape[:2] == (round(h * T), round(w * T)), (k, a.shape)
        out[round(r * T):round((r + h) * T), round(c * T):round((c + w) * T)] = a
    im = Image.fromarray((np.clip(out, 0, 1) * 255).round().astype('u1'))
    os.makedirs(os.path.join(ROOT, 'art'), exist_ok=True)
    im.save(os.path.join(ROOT, 'art/atlas.png'))
    buf = io.BytesIO()
    im.save(buf, 'JPEG', quality=84, optimize=True)  # baseline: the game decodes it in JavaScript
    with open(os.path.join(ROOT, 'src/game/three/morocco/atlas.ts'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('// Generated by scripts/blender/atlas.py. Do not edit by hand.\nexport const ATLAS_JPEG =\n  ' + repr(base64.b64encode(buf.getvalue()).decode()) + ';\n')
    print('atlas', len(buf.getvalue()) // 1024, 'KB')
