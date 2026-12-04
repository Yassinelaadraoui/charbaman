"""Trees, stalls, street furniture and obstacles, as src/game/three/morocco/props.ts. Everything faces -y (the street);
the obstacles span the 6 m road and keep the sizes the engine collides with.

  blender -b --python scripts/blender/props.py -- [--preview DIR] [--only NAME,NAME]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *  # noqa: E402,F403

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
COLORS = {
    'wall': '#D9835A', 'wall2': '#C06A45', 'trim': '#F3E3C8', 'accent': '#2F8A5B', 'wood': '#7A4A28', 'woodLight': '#B5824C', 'door': '#8A5530', 'zellige': '#FFFFFF', 'goods': '#FFFFFF', 'rug': '#FFFFFF', 'stucco': '#F1E0C6',
    'iron': '#20262B', 'brass': '#D9A441', 'lampGlow': '#FFD27A', 'canvas': '#E87B1E', 'canvas2': '#F4E9D2', 'leaf': '#3F7F3A', 'leaf2': '#5C9A42', 'leaf3': '#2F6431', 'olive': '#7E9163', 'bark': '#7A5A40', 'bark2': '#94704E',
    'orange': '#FF8A14', 'date': '#C9761E', 'pot': '#2F6FD0', 'weave': '#C9A468', 'spice0': '#D9541E', 'spice1': '#E8A91E', 'spice2': '#9C2F1B', 'spice3': '#7A8A3A', 'spice4': '#C98A4B', 'glaze0': '#1D4FA3', 'glaze1': '#1F8A5A', 'glaze2': '#D9822B',
    'glaze3': '#F3EEE0', 'glazeBand': '#F6F3EA', 'flag': '#C1272D', 'star': '#0E6B3C', 'goat': '#EDE3D2', 'goat2': '#3A2B22', 'dark': '#1A120D', 'lit0': '#FF6A3C', 'lit1': '#3CC6F0', 'lit2': '#8BE05A', 'lit3': '#FF7BD0', 'white': '#FFFFFF', 'melon': '#2D6A2F', 'mint': '#3F8F45', 'flower': '#D7267E', 'robeA': '#2F8F83', 'robeC': '#E0A13A',
}


def frond(base, a, length, droop, rise, role='leaf', w=0.5, n=5):
    """A palm leaf: a folded blade of leaflets arching out from the crown."""
    d = V(math.sin(a), -math.cos(a), 0)
    side = V(math.cos(a), math.sin(a), 0)
    v, f = [], []
    for i in range(n + 1):
        t = i / n
        p = V(*base) + d * length * (t - 0.12 * t * t) + V(0, 0, rise * math.sin(t * 1.9) - droop * t * t)
        ww = w * (0.35 + 1.0 * math.sin(math.pi * min(1, t * 0.86 + 0.1))) * 0.5 if i < n else 0.01
        v += [p - side * ww - V(0, 0, ww * 0.55), p, p + side * ww - V(0, 0, ww * 0.55)]
    for i in range(n):
        a0, b0 = i * 3, i * 3 + 3
        f += [(a0, a0 + 1, b0 + 1, b0), (a0 + 1, a0 + 2, b0 + 2, b0 + 1)]
    p = Part(v, f, role, False)
    return p


def palm():
    b = Build()
    prof = [(0.34, 0), (0.24, 0.35)]
    H = 5.6
    for i in range(9):
        z = 0.35 + (H - 0.35) * i / 9
        prof += [(0.19, z), (0.235, z + (H - 0.35) / 9 * 0.92)]
    t = lathe(prof, 8, lambda i, j: 'bark2' if i % 2 else 'bark', smooth=False)
    t.v[:, 0] += 0.45 * (t.v[:, 2] / H) ** 2
    b.add(t)
    top = (0.45, 0, H)
    b.add(ball(0.3, (0.45, 0, H + 0.05), 'bark', 7, 5))
    for i in range(9):
        b.add(frond(top, TAU * i / 9, 2.5, 2.1, 0.75, 'leaf' if i % 2 else 'leaf2', 0.62))
    for i in range(7):
        b.add(frond((0.45, 0, H + 0.15), TAU * (i + 0.5) / 7, 2.1, 0.75, 1.15, 'leaf2' if i % 2 else 'leaf', 0.56))
    for i in range(5):
        b.add(frond((0.45, 0, H - 0.1), TAU * (i + 0.2) / 5, 1.3, 2.0, 0.1, 'leaf3', 0.5, 3))
    for i in range(4):  # dates
        a = TAU * (i + 0.3) / 4
        b.add(lathe([(0.02, 0.3), (0.13, 0.05), (0.15, -0.2), (0.03, -0.5)], 6, 'date', (0.45 + 0.42 * math.sin(a), -0.42 * math.cos(a), H - 0.35), smooth=False))
    return b


def planter(b, r=0.55, tile='zellige'):
    """The tiled box street trees stand in."""
    for s in range(4):
        with b.turned(90 * s):
            b.quad([(-r, -r, 0), (r, -r, 0), (r, -r, 0.42), (-r, -r, 0.42)], tile, 'zellige', (0, 1, 0, 0.5))
            b.box(2 * r + 0.1, 0.12, 0.07, 0, -r + 0.02, 0.42, 'trim')
    b.add(Part([(-r, -r, 0.4), (r, -r, 0.4), (r, r, 0.4), (-r, r, 0.4)], [(0, 1, 2, 3)], 'bark', False))


def orange_tree():
    b = Build()
    planter(b)
    b.add(tube([(0, 0, 0.3), (0.04, 0.02, 1.2), (-0.02, 0, 2.2)], [0.12, 0.09, 0.08], 6, 'bark'))
    g = np.random.default_rng(5)
    for k, (x, y, z, r) in enumerate(((0, 0, 2.95, 0.95), (0.55, -0.2, 2.65, 0.6), (-0.55, 0.15, 2.6, 0.62), (0.1, 0.45, 2.6, 0.6), (-0.1, -0.5, 2.55, 0.55))):
        c = ball(r, (0, 0, 0), ('leaf', 'leaf2', 'leaf', 'leaf2', 'leaf3')[k], 9, 6)
        c.v = c.v * (0.88 + 0.22 * g.random((len(c.v), 1)))
        c.smooth = False
        b.add(c.move(x, y, z))
    for k in range(20):
        a, e = k * 2.4, -0.45 + 1.1 * ((k * 7) % 20) / 20
        r = 1.0
        b.add(ball(0.085, (r * math.cos(e) * math.sin(a) * 1.02, -r * math.cos(e) * math.cos(a), 2.8 + r * math.sin(e) * 0.9), 'orange', 6, 4))
    return b


def argan():
    """The argan of the Souss, with the goats that climb it."""
    b = Build()
    g = np.random.default_rng(11)
    limbs = [((-1.0, 0.1, 2.3), 0.1), ((0.95, -0.2, 2.5), 0.11), ((0.1, 0.3, 2.9), 0.09), ((-0.2, -0.7, 2.1), 0.08)]
    b.add(tube([(0, 0, 0), (0.1, 0, 0.6), (-0.05, 0.05, 1.2)], [0.3, 0.2, 0.17], 7, 'bark'))
    for (x, y, z), r in limbs:
        b.add(tube([(-0.05, 0.05, 1.05), (x * 0.5, y * 0.5, 1.6), (x, y, z)], [0.14, r, r * 0.7], 6, 'bark'))
    for k, (x, y, z, r) in enumerate(((-1.15, 0.1, 2.75, 0.7), (1.1, -0.2, 2.95, 0.75), (0.1, 0.35, 3.35, 0.85), (-0.2, -0.75, 2.55, 0.5), (0.55, 0.5, 2.8, 0.6), (-0.6, 0.5, 2.9, 0.6))):
        c = ball(r, (0, 0, 0), 'olive' if k % 2 else 'leaf', 8, 5, (1.15, 1.05, 0.6))
        c.v = c.v * (0.82 + 0.32 * g.random((len(c.v), 1)))
        c.smooth = False
        b.add(c.move(x, y, z))

    def goat(x, y, z, turn, role):
        with b.turned(turn, x, y, z):
            b.add(ball(0.2, (0, 0, 0), role, 8, 6, (0.75, 1.45, 0.85)).move(0, 0, 0.42), tube([(0, -0.22, 0.48), (0, -0.36, 0.68)], [0.09, 0.07], 6, role), ball(0.085, (0, 0, 0), role, 7, 5, (0.75, 1.5, 0.85)).move(0, -0.43, 0.7))
            for sx in (-1, 1):
                b.add(tube([(sx * 0.035, -0.36, 0.77), (sx * 0.06, -0.27, 0.88), (sx * 0.07, -0.17, 0.87)], [0.018, 0.013, 0.005], 4, 'goat2', smooth=False))
                for yy in (-0.17, 0.18):
                    b.add(tube([(sx * 0.08, yy, 0.36), (sx * 0.07, yy * 0.8, 0)], [0.04, 0.022], 5, role))
    goat(-1.1, -0.1, 3.05, 35, 'goat')
    goat(0.95, -0.35, 3.3, -50, 'goat2')
    goat(0.1, 0.3, 3.72, 100, 'goat')
    return b


def lamp():
    """A street lamp of the medinas: a fluted post and a big pierced lantern on a curled arm (toward -y)."""
    b = Build()
    b.add(lathe([(0.2, 0), (0.2, 0.12), (0.13, 0.2), (0.15, 0.5), (0.08, 0.62), (0.055, 2.4), (0.08, 2.46), (0.05, 2.52), (0.045, 4.2), (0.09, 4.28), (0.03, 4.4), (0.001, 4.6)], 8, lambda i, j: 'brass' if i in (3, 5, 8) else 'iron', smooth=False))
    b.add(tube([(0, 0, 3.5), (0, -0.35, 3.62), (0, -0.7, 4.0), (0, -1.05, 4.22), (0, -1.2, 4.1)], 0.03, 5, 'iron', smooth=False))
    b.add(tube([(0, -0.05, 4.1), (0, -0.4, 4.16), (0, -0.62, 4.0), (0, -0.5, 3.84), (0, -0.38, 3.94)], 0.02, 4, 'iron', smooth=False))
    return b.lantern(0, -1.2, 4.12, 1.45)


def flag():
    """The flag, waving: 8 poses. The pole stands at the origin, the cloth flies toward +x."""
    b = Build()
    b.add(lathe([(0.12, 0), (0.1, 0.25), (0.035, 0.3), (0.03, 4.4)], 6, 'iron', smooth=False), ball(0.07, (0, 0, 4.45), 'brass', 7, 5))
    W, H, nx, nz = 1.65, 1.1, 8, 4
    grid = lambda: [(x * W / nx, 0, 3.25 + z * H / nz) for z in range(nz + 1) for x in range(nx + 1)]
    cloth = Part(grid(), [(z * (nx + 1) + x, z * (nx + 1) + x + 1, (z + 1) * (nx + 1) + x + 1, (z + 1) * (nx + 1) + x) for z in range(nz) for x in range(nx)], 'flag')
    b.add(cloth)
    # The green five-pointed star, its lines crossing (the seal of Solomon), on both sides.
    stars = []
    R = 0.36
    pts = [V(math.sin(TAU * k / 5) * R, math.cos(TAU * k / 5) * R) for k in range(5)]
    for side in (-1, 1):
        v, f = [], []
        for k in range(5):
            p, q = pts[k], pts[(k + 2) % 5]
            d = unit(q - p)
            n = V(-d[1], d[0]) * 0.032
            for i in range(4):
                c0, c1 = p + (q - p) * i / 4, p + (q - p) * (i + 1) / 4
                o = len(v)
                v += [(W / 2 + c[0], side * 0.012, 3.25 + H / 2 + c[1]) for c in (c0 - n, c1 - n, c1 + n, c0 + n)]
                f.append((o, o + 1, o + 2, o + 3) if side < 0 else (o + 3, o + 2, o + 1, o))
        s = Part(v, f, 'star', False)
        stars.append(s)
        b.add(s)

    def wave(p, ph):
        v = p.v.copy()
        x = v[:, 0] / W
        a = TAU * (x * 1.15 - ph)
        v[:, 1] += 0.2 * np.sqrt(np.clip(x, 0, 1)) * np.sin(a)
        v[:, 2] += 0.035 * x * np.sin(a + 0.8) - 0.1 * x * x
        v[:, 0] *= 0.95
        return v
    moving = [cloth] + stars
    frames = [[wave(p, k / 8) if any(p is m for m in moving) else p.v for p in b.parts] for k in range(8)]
    for p, v in zip(b.parts, frames[0]):
        p.v = v
    return b, frames[1:]


def oranges(b, x0, x1, y, z, rows=3, r=0.085):
    """A pyramid of oranges."""
    for k in range(rows):
        n = max(1, int((x1 - x0) / (2 * r)) - k)
        for j in range(rows - k):
            for i in range(n):
                if 0 < i < n - 1 and 0 < j < rows - k - 1:
                    continue
                b.add(ball(r, ((x0 + x1) / 2 + (i - (n - 1) / 2) * 2 * r, y + (j + k * 0.5) * 2 * r, z + r * 0.8 + k * r * 1.5), 'orange', 5, 4))


def cart_wheel(b, x, y, r=0.45, role='woodLight', hub='canvas', n=12):
    with b.turned(90, x, y, r):
        rim = [ring((0.0 + (r - 0.04) * math.sin(a), 0, (r - 0.04) * math.cos(a)), 0.035, 0.045, 4, R=frame_along((math.cos(a), 0, -math.sin(a)), (0, 1, 0))) for a in np.linspace(0, TAU, n + 1)]
        b.add(loft(rim, role, False, False, smooth=False))
        for k in range(4):
            b.add(box(0.05, 0.04, 2 * r - 0.08, (0, 0, 0), role).rot('y', 45 * k))
        b.add(lathe([(0.09, -0.07), (0.09, 0.07)], 8, hub, smooth=False).rot('x', 90))


def juice_cart():
    """Jemaa el-Fna's orange juice cart: white and green, oranges piled high, a scalloped parasol roof."""
    b = Build()
    b.box(2.3, 1.1, 0.75, 0, 0.1, 0.35, 'white')
    b.quad([(-1.15, -0.46, 0.35), (0, -0.46, 0.35), (0, -0.46, 1.1), (-1.15, -0.46, 1.1)], 'zellige', 'zellige', (0, 1, 0, 0.65))
    b.quad([(0, -0.46, 0.35), (1.15, -0.46, 0.35), (1.15, -0.46, 1.1), (0, -0.46, 1.1)], 'zellige', 'zellige', (0, 1, 0, 0.65))
    b.box(2.5, 1.3, 0.07, 0, 0.1, 1.1, 'canvas')
    b.box(2.36, 0.16, 0.1, 0, 0.5, 1.6, 'wood')
    oranges(b, -1.1, 0.35, -0.42, 1.17, 4, 0.1)
    oranges(b, -1.15, 1.15, 0.44, 1.7, 2, 0.08)
    for k in range(4):
        b.add(lathe([(0.04, 0), (0.055, 0.17), (0.001, 0.15)], 7, 'orange', (0.55 + k * 0.14, -0.38, 1.17), smooth=False))
    b.add(lathe([(0.13, 0), (0.13, 0.05), (0.03, 0.08), (0.03, 0.35), (0.1, 0.4), (0.001, 0.5)], 8, 'brass', (0.8, 0.02, 1.17), smooth=False), tube([(0.8, 0.02, 1.55), (1.05, -0.1, 1.72)], 0.02, 5, 'iron'))
    for x in (-1.05, 1.05):
        for y in (-0.4, 0.6):
            b.box(0.06, 0.06, 1.35, x, y, 1.1, 'woodLight')
    n = 10
    for i in range(n):
        x0, x1 = -1.45 + 2.9 * i / n, -1.45 + 2.9 * (i + 1) / n
        r = 'canvas' if i % 2 else 'canvas2'
        for y, s in ((-0.85, -1), (1.05, 1)):
            b.add(Part([(x0, y, 2.4), (x1, y, 2.4), (x1, 0.1, 2.85), (x0, 0.1, 2.85)], [(0, 1, 2, 3)], r, False))
        b.add(Part([(x0, -0.85, 2.2), ((x0 + x1) / 2, -0.85, 2.13), (x1, -0.85, 2.2), (x1, -0.85, 2.4), (x0, -0.85, 2.4)], [(0, 1, 2, 3, 4)], r, False))
    for s in (-1, 1):
        cart_wheel(b, s * 1.2, 0.15, 0.4, 'accent', 'canvas')
    return b


def spice_stall():
    """Sacks of spice heaped into cones, baskets of mint, dates and olives behind, 4 m along the pavement."""
    b = Build()
    cols = ['spice0', 'spice1', 'spice2', 'spice3', 'spice4']
    for r in range(2):
        for i in range(6):
            x, y, z = -1.75 + i * 0.7 + 0.2 * r, -0.45 + r * 0.62, r * 0.3
            if r:
                b.box(0.68, 0.55, 0.3, x, y, 0, 'wood')
            b.add(lathe([(0.26, 0), (0.31, 0.18), (0.29, 0.38), (0.33, 0.42), (0.29, 0.44)], 9, 'weave', (x, y, z), cap1=False, smooth=False), lathe([(0.29, 0.41), (0.12, 0.72), (0.001, 0.86)], 9, cols[(i * 2 + r) % 5], (x, y, z), cap0=False))
    for s in (-1, 1):
        b.box(0.08, 0.08, 2.3, s * 2.05, 0.75, 0, 'wood')
        b.box(0.08, 0.08, 2.0, s * 2.05, -0.75, 0, 'wood')
    for i in range(8):
        x0, x1 = -2.2 + 4.4 * i / 8, -2.2 + 4.4 * (i + 1) / 8
        b.add(Part([(x0, -0.95, 1.95), (x1, -0.95, 1.95), (x1, 0.85, 2.35), (x0, 0.85, 2.35)], [(0, 1, 2, 3)], 'canvas' if i % 2 else 'canvas2', False))
    for k, x in enumerate((-1.6, -0.8, 0, 0.8, 1.6)):
        b.add(tube([(x, -0.7, 2.0), (x, -0.7, 1.75)], 0.008, 3, 'iron'), lathe([(0.02, 0.12), (0.09, 0), (0.06, -0.2), (0.005, -0.28)], 6, ('spice2', 'mint', 'spice1')[k % 3], (x, -0.7, 1.65), smooth=False))
    return b


def lantern_stall():
    """A rack of lit lanterns."""
    b = Build()
    b.box(2.4, 0.06, 0.1, 0, 0, 2.3, 'wood')
    b.box(2.4, 0.06, 0.08, 0, 0.35, 1.75, 'wood')
    for s in (-1, 1):
        b.add(tube([(s * 1.2, -0.4, 0), (s * 1.2, 0, 2.4)], 0.04, 4, 'wood', smooth=False), tube([(s * 1.2, 0.6, 0), (s * 1.2, 0, 2.4)], 0.04, 4, 'wood', smooth=False))
    for k in range(5):
        b.lantern(-0.95 + k * 0.48, 0, 2.3 - 0.12 * (k % 2), 1.1 + 0.35 * ((k * 3) % 4) / 3, glow=f'lit{k % 4}' if k != 2 else 'lampGlow')
    for k in range(4):
        b.lantern(-0.75 + k * 0.5, 0.35, 1.75, 0.95, glow=f'lit{(k + 2) % 4}')
    for k in range(3):
        c = (-0.75 + k * 0.75, -0.3, 0)
        b.add(lathe([(0.18, 0), (0.2, 0.05), (0.1, 0.1)], 6, 'brass', c, smooth=False), lathe([(0.1, 0.1), (0.21, 0.3), (0.1, 0.52)], 6, ('lampGlow', 'lit0', 'lit1')[k], c, smooth=False), lathe([(0.11, 0.52), (0.03, 0.68), (0.001, 0.75)], 6, 'brass', c, smooth=False))
    return b


def pottery():
    """Jars, tajines and bowls set out on the ground and on a stepped shelf."""
    b = Build()
    for r in range(3):
        b.box(2.6, 0.34, 0.32 * (r + 1) - 0.02, 0, 0.1 + r * 0.34, 0, 'wood')
        for i in range(5 - r % 2):
            b.jar(-1.05 + i * 0.52 + 0.26 * (r % 2), 0.1 + r * 0.34, 0.32 * (r + 1) - 0.02, 0.42, i * 3 + r, 7)
    for k, (x, y, h) in enumerate(((-1.05, -0.4, 0.95), (-0.35, -0.5, 0.62), (0.25, -0.42, 0.8), (0.95, -0.45, 1.0))):
        b.jar(x, y, 0, h, k + 1, 9)
    return b


def donkey_cart():
    """The cart alone: painted boards, oranges, melons and mint (the donkey and the driver are added in the game).
    The donkey goes in front, toward -y."""
    b = Build()
    Y = 1.05
    b.box(1.4, 1.55, 0.1, 0, Y, 0.67, 'wood')
    for s in (-1, 1):
        b.add(box(0.05, 1.55, 0.36, (s * 0.69, Y, 0.95), 'canvas'))
        for k in range(3):
            b.add(box(0.07, 0.07, 0.4, (s * 0.7, Y + (k - 1) * 0.68, 0.96), 'woodLight'), poly([(s * 0.725, Y - 0.34 + (k % 2) * 0.68 + a * 0.2, 0.95 + c * 0.13) for a, c in ((-1, 0), (0, -1), (1, 0), (0, 1))], 'robeC') if k < 2 else box(0.06, 1.5, 0.04, (s * 0.7, Y, 1.14), 'woodLight'))
        b.add(tube([(s * 0.34, 0.7, 0.78), (s * 0.34, -1.1, 0.95)], 0.035, 5, 'woodLight', smooth=False))
        cart_wheel(b, s * 0.84, Y, 0.46, 'woodLight', 'robeC')
    b.box(1.4, 0.05, 0.36, 0, Y + 0.77, 0.77, 'canvas')
    b.box(1.45, 0.34, 0.08, 0, Y - 0.62, 0.8, 'woodLight')
    b.add(tube([(-0.36, -0.95, 1.0), (0, -0.95, 1.08), (0.36, -0.95, 1.0)], 0.05, 5, 'canvas', smooth=False), tube([(-0.8, Y, 0.46), (0.8, Y, 0.46)], 0.035, 5, 'iron'))
    oranges(b, -0.62, 0.62, Y - 0.25, 0.77, 3, 0.1)
    for x, y, z in ((-0.4, 0.45, 0.92), (0.05, 0.5, 0.92), (0.45, 0.42, 0.92), (-0.15, 0.42, 1.18)):
        b.add(ball(0.2, (0, 0, 0), 'melon', 9, 6, (1.15, 0.95, 0.95)).move(x, Y + y, z))
    b.bush(0.42, Y + 0.42, 1.2, 0.17, 'mint', None, 3)
    return b


def beam():
    """The slide obstacle: a souk's reed roof beam hung with rugs and lanterns. Posts outside the road; everything
    from 1.15 m up to 2.55 m is in the way."""
    b = Build()
    for s in (-1, 1):
        b.box(0.18, 0.18, 2.9, s * 3.15, 0, 0, 'wood')
        b.box(0.34, 0.34, 0.2, s * 3.15, 0, 0, 'trim')
        b.add(poly([(s * 3.06, 0.05, 2.2), (s * 3.06, 0.05, 2.5), (s * 2.6, 0.05, 2.5)], 'wood', 0.1, (0, -1, 0)))
    b.box(6.9, 0.2, 0.2, 0, 0, 2.5, 'wood')
    b.canopy(0, 2.7, 6.9, 0.55, 0.28, 0.25, corbels=0, cell=1.4)
    for x, t, w in ((-2.4, 'rugRed', 1.15), (-1.35, 'rugBlue', 0.8), (0, 'rugRed', 1.7), (1.35, 'rugCream', 0.8), (2.4, 'rugRed', 1.15)):
        b.quad([(x - w / 2, -0.1, 1.24), (x + w / 2, -0.1, 1.24), (x + w / 2, -0.06, 2.5), (x - w / 2, -0.06, 2.5)], t, 'rug')
        b.quad([(x + w / 2, 0.02, 1.24), (x - w / 2, 0.02, 1.24), (x - w / 2, 0.04, 2.5), (x + w / 2, 0.04, 2.5)], t, 'rug')
        n = int(w / 0.1)
        for i in range(n):  # fringes
            a = x - w / 2 + (i + 0.5) * w / n
            b.add(Part([(a - 0.03, -0.1, 1.24), (a, -0.1, 1.13), (a + 0.03, -0.1, 1.24)], [(0, 1, 2)], 'trim', False))
    for x in (-1.87, -0.9, 0.9, 1.87):
        b.lantern(x, -0.22, 2.5, 1.0)
    return b


def gate(finish):
    """Checkpoint: a horseshoe arch of zellige over the road. Finish: the city's great bab, flags flying."""
    b = Build()
    W, H = (5.0, 6.3) if finish else (4.1, 5.0)
    half = 3.2
    h = b.opening(0, 0, 2 * half - 0.1, 4.6 if finish else 4.05, 'lobed' if finish else 'round', 0.7, None, 0.26, ('accent', 'trim'), 0.06, 0.12, 'zellige' if not finish else 'sebka', 'zellige' if not finish else 'stucco', n=16)
    b.wall(-W, W, 0, H, 0, 'plaster', 'wall', 2.4, [h])
    with b.turned(180, 0, 0.7):
        b.wall(-W, W, 0, H, 0, 'plaster', 'wall', 2.4, [(-h[1], -h[0], h[2], h[3])])
    b.add(Part([(-W, 0, H), (W, 0, H), (W, 0.7, H), (-W, 0.7, H)], [(0, 1, 2, 3)], 'wall2', False))
    for s in (-1, 1):
        with b.turned(90 * s, s * W, 0.35):
            b.wall(-0.35, 0.35, 0, H)
        x0, x1 = sorted((s * h[1], s * W))
        b.wall(x0, x1, 0, 1.2, -0.04, 'zellige', 'zellige', 1.2)
        b.box(x1 - x0, 0.1, 0.08, (x0 + x1) / 2, -0.03, 1.2, 'trim')
        b.panel((x0 + x1) / 2, 1.5, (x1 - x0) * 0.62, 1.7, 'sebka', 'stucco', 0, 0.04, (0, 0.5, 0, 1), 'accent', 0.05)
    b.wall(-W, W, h[3] + 0.12, H - 0.16, -0.05, 'zellige', 'zellige', 1.5, cellz=H - 0.28 - h[3])
    for z in (h[3] + 0.05, H - 0.16):
        b.box(2 * W, 0.16, 0.1, 0, -0.04, z, 'trim')
    b.merlons(-W, W, H, 0.35, 0.4, 0.62, 0.7, gap=0.3)
    if finish:
        for s in (-1, 1):
            b.add(tube([(s * 2.6, 0.3, H), (s * 2.6, 0.3, H + 2.4)], 0.035, 5, 'iron'))
            q = [(s * 2.6, 0.3, H + 1.35), (s * 2.6 + 1.5, 0.22, H + 1.25), (s * 2.6 + 1.5, 0.22, H + 2.25), (s * 2.6, 0.3, H + 2.35)]
            b.add(Part(q, [(0, 1, 2, 3)], 'flag', False))
            c = np.mean(q, 0) + V(0, -0.03, 0)
            st = [(c[0] + math.sin(TAU * k / 10) * (0.32 if k % 2 == 0 else 0.13), c[1], c[2] + math.cos(TAU * k / 10) * (0.32 if k % 2 == 0 else 0.13)) for k in range(10)]
            b.add(Part([tuple(c)] + st, [(0, (k + 1) % 10 + 1, k + 1) for k in range(10)], 'star', False))
    for x in (-1.5, 0, 1.5) if finish else (0,):
        b.lantern(x, 0.3, 4.55 - (0.35 if x else 0) if finish else 4.0, 1.3)
    return b


def board():
    """The skateboard: a deck painted with a zellige star, nose up at both ends. Rides along y."""
    b = Build()
    rings = []
    for y, w, z in ((-0.62, 0.06, 0.2), (-0.56, 0.14, 0.18), (-0.44, 0.17, 0.135), (0.44, 0.17, 0.135), (0.56, 0.14, 0.18), (0.62, 0.06, 0.2)):
        rings.append(np.array([(-w, y, z), (w, y, z), (w, y, z + 0.028), (-w, y, z + 0.028)]))
    b.add(loft(rings, lambda i, j: 'canvas' if j != 2 else 'woodLight', smooth=False))
    b.add(Part([(-0.145, -0.42, 0.168), (0.145, -0.42, 0.168), (0.145, 0.42, 0.168), (-0.145, 0.42, 0.168)], [(0, 1, 2, 3)], 'zellige', False, [[tuv('zelligeBlue', *q) for q in ((0, 0), (0.33, 0), (0.33, 1), (0, 1))]]))
    for y in (-0.36, 0.36):
        b.box(0.22, 0.05, 0.05, 0, y, 0.08, 'iron')
        for s in (-1, 1):
            b.add(lathe([(0.055, -0.03), (0.055, 0.03)], 9, 'robeC', smooth=False).rot('y', 90).move(s * 0.13, y, 0.055))
    return b


def crates():
    """The jump obstacle: a row of market crates right across the road, 0.9 m high."""
    b = Build()
    for k in range(4):
        x = -2.25 + 1.5 * k
        for z in (0, 0.36):
            w = 1.4 if z == 0 else 1.26
            for s in range(4):
                with b.turned(90 * s, x, 0, z):
                    a, c = (w / 2, 0.4) if s % 2 == 0 else (0.4, w / 2)
                    for q in range(3):
                        b.quad([(-a, -c, 0.02 + q * 0.11), (a, -c, 0.02 + q * 0.11), (a, -c, 0.11 + q * 0.11), (-a, -c, 0.11 + q * 0.11)], 'white', 'woodLight' if (q + k) % 2 else 'wood')
                    b.box(0.09, 0.05, 0.36, -a + 0.05, -c, 0, 'wood')
                    b.box(0.09, 0.05, 0.36, a - 0.05, -c, 0, 'wood')
            b.add(Part([(x - w / 2, -0.4, 0.05 + z), (x + w / 2, -0.4, 0.05 + z), (x + w / 2, 0.4, 0.05 + z), (x - w / 2, 0.4, 0.05 + z)], [(0, 1, 2, 3)], 'dark', False))
        role = ('orange', 'robeC', 'orange', 'spice0')[k]
        for j in range(3):
            for i in range(6):
                if k == 1 and (i + j) % 2:
                    continue
                r = 0.115 if k != 1 else 0.15
                b.add(ball(r, (x - 0.52 + i * 0.208, -0.26 + j * 0.26, 0.73 + 0.04 * ((i + j) % 2)), role, 5, 4))
        if k % 2:
            b.bush(x + 0.45, 0, 0.8, 0.16, 'mint', None, k)
    return b


def pot_row():
    """The same in Safi: the potters' wares, set out to dry."""
    b = Build()
    for i in range(11):
        b.jar(-2.75 + i * 0.55, 0.08 * (-1) ** i, 0, 0.9 - 0.1 * (i % 2), i * 3 + i // 4, 9)
    for i in range(10):
        b.jar(-2.48 + i * 0.55, -0.3, 0, 0.42, i + 1, 7)
    return b


ALL = {'CRATES': crates, 'POTROW': pot_row, 'PALM': palm, 'ORANGE': orange_tree, 'ARGAN': argan, 'LAMP': lamp, 'FLAG': flag, 'JUICE': juice_cart, 'SPICE': spice_stall, 'LANTERNS': lantern_stall, 'POTTERY': pottery, 'CART': donkey_cart, 'BEAM': beam, 'CHECKPOINT': lambda: gate(False), 'FINISH': lambda: gate(True), 'BOARD': board}


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    only = argv[argv.index('--only') + 1].split(',') if '--only' in argv else list(ALL)
    out = argv[argv.index('--preview') + 1] if '--preview' in argv else None
    items = {}
    for name in only:
        reset()
        b = ALL[name]()
        b, frames = b if isinstance(b, tuple) else (b, None)
        aos = bake_ao(b.parts, 0.9, 32, 0.8, True, 0.35)
        items[name] = pack(b.parts, aos, poses=frames)
        print(name, 'tris', items[name]['tris'], 'KB', len(str(items[name])) // 1024, flush=True)
        if out:
            os.makedirs(out, exist_ok=True)
            ob = to_object('p', b.parts, COLORS, aos)
            ob.data.materials.append(vcol_material('atlas', os.path.join(ROOT, 'art/atlas.png')))
            v = np.concatenate([p.v for p in b.parts])
            lo, hi = v.min(0), v.max(0)
            size = max(hi[2] - lo[2], (hi[0] - lo[0]) * 0.95, hi[1] - lo[1])
            studio(tuple((lo + hi) / 2), size * 1.9, 24, 0.14, 46, (480, 480), '#bfe0f5')
            render(os.path.join(out, f'{name}.png'))
    if only == list(ALL):
        write_ts(os.path.join(ROOT, 'src/game/three/morocco/props.ts'), items, 'props.py')


if __name__ == '__main__':
    main()
