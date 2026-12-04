"""The sights on the skyline, as src/game/three/morocco/landmarks.ts: the Koutoubia, the Hassan II mosque, the unfinished
Hassan tower, a town minaret, Bab Boujloud, a stretch of ramparts, the sea fortress and a domed saint's tomb. Seen from far
off, so the detail is in big panels. One unit is a metre; the game scales them.

  blender -b --python scripts/blender/landmarks.py -- [--preview DIR] [--only NAME,NAME]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *  # noqa: E402,F403

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
COLORS = {'wall': '#CF7F55', 'wall2': '#A85F3D', 'trim': '#F0DDBB', 'accent': '#2F8A5B', 'zellige': '#FFFFFF', 'stucco': '#E2A97E', 'brass': '#E5B53C', 'dark': '#3A2218', 'wood': '#7A4A28', 'door': '#7A4A28', 'iron': '#20262B'}


def sides(b, cx=0, cy=0, n=(0, 1, 3)):  # nobody sees the back
    for s in n:
        with b.turned(90 * s, cx, cy):
            yield s


def blind(b, x, z, w, h, y, kind='horseshoe', fill='dark', trim='trim', t=0.25, tile=None, n=6):
    """A window or a blind arch, as a flat shape and its moulding."""
    o = [(x + a, y - 0.06, z + c) for a, c in arch(kind, w, h, n)]
    c = (x, y - 0.06, z + h * 0.5)
    uv = None
    if tile:
        g = lambda p: tuv(tile, (p[0] - x) / w * 0.8 + 0.5, (p[2] - z) / h)
        uv = [[g(c), g(o[i + 1]), g(o[i])] for i in range(len(o) - 1)] + [[g(c), g(o[0]), g(o[-1])]]
    v = [c] + o
    b.add(Part(v, [(0, i + 2, i + 1) for i in range(len(o) - 1)] + [(0, 1, len(o))], fill, False, uv))
    b.add(tube(o, t, 3, trim, False, False, smooth=False))


def minaret(b, w, h, style='koutoubia', cx=0, cy=0):
    """A square Maghrebi minaret: shaft, frieze, battlements, lantern, ribbed dome and three copper globes."""
    q = w / 2
    for s in sides(b, cx, cy):
        b.wall(-q, q, 0, h, -q, 'plaster', 'wall', w / 2, cellz=w / 2)
        y = -q
        if style == 'hassan2':
            b.wall(-q * 0.82, q * 0.82, h * 0.1, h * 0.3, y - 0.1, 'sebka', 'trim', w * 0.41, cellz=w * 0.41)
            b.wall(-q * 0.82, q * 0.82, h * 0.36, h * 0.8, y - 0.1, 'sebka', 'accent', w * 0.41, cellz=w * 0.41)
            blind(b, 0, h * 0.5, w * 0.34, h * 0.16, y - 0.1, 'lobed', 'wall', 'trim', 0.2)
        elif style == 'tower':
            for i in (-1, 0, 1):
                blind(b, i * w * 0.27, h * 0.5, w * 0.2, h * 0.2, y, 'lobed', 'wall2', 'trim', 0.16)
            b.wall(-q * 0.84, q * 0.84, h * 0.74, h * 0.94, y - 0.08, 'sebka', 'stucco', w * 0.42, cellz=w * 0.42)
            blind(b, 0, h * 0.2, w * 0.4, h * 0.2, y, 'horseshoe', 'dark', 'trim', 0.2)
        else:
            blind(b, 0, h * 0.17, w * 0.28, h * 0.12, y, 'horseshoe', 'dark', 'trim', 0.14)
            for i in (-1, 1):
                blind(b, i * w * 0.2, h * 0.4, w * 0.24, h * 0.14, y, 'lobed', 'dark', 'trim', 0.14)
            b.wall(-q * 0.84, q * 0.84, h * 0.6, h * 0.8, y - 0.08, 'sebka', 'stucco', w * 0.42, cellz=w * 0.42)
            blind(b, 0, h * 0.62, w * 0.24, h * 0.13, y - 0.1, 'horseshoe', 'dark', 'trim', 0.14)
        if style != 'tower':
            b.wall(-q, q, h * 0.87, h * 0.95, y - 0.12, 'zellige', 'zellige', w / 2, cellz=w / 2)
            b.box(w * 1.04, 0.3, h * 0.012, 0, y, h * 0.86, 'trim')
            b.box(w * 1.04, 0.3, h * 0.012, 0, y, h * 0.95, 'trim')
            b.merlons(-q, q, h, y + 0.25, 0.5, w * 0.13, w * 0.15, gap=w * 0.05)
    b.add(Part([(cx - q, cy - q, h), (cx + q, cy - q, h), (cx + q, cy + q, h), (cx - q, cy + q, h)], [(0, 1, 2, 3)], 'wall2', False))
    if style == 'tower':
        return
    l, lh = w * 0.26, h * 0.19
    for s in sides(b, cx, cy):
        b.quad([(-l, -l, h), (l, -l, h), (l, -l, h + lh), (-l, -l, h + lh)], 'sebka', 'stucco' if style != 'hassan2' else 'accent')
        blind(b, 0, h + lh * 0.15, l * 0.9, lh * 0.5, -l, 'horseshoe', 'dark', 'trim', 0.1, n=6)
        b.box(l * 2.12, 0.2, lh * 0.07, 0, -l, h + lh * 0.86, 'accent')
        b.merlons(-l, l, h + lh, -l + 0.12, 0.25, l * 0.4, l * 0.36, gap=l * 0.12)
    z = h + lh
    b.add(lathe([(l * 0.92, 0), (l * 0.95, l * 0.45), (l * 0.72, l * 0.95), (l * 0.3, l * 1.3), (0.01, l * 1.4)], 12, lambda i, j: 'trim' if j % 2 else 'stucco', (cx, cy, z), cap0=False))
    z += l * 1.35
    for r in (0.3, 0.22, 0.14):
        b.add(ball(l * r, (cx, cy, z + l * r), 'brass', 7, 5))
        z += l * r * 1.9


def koutoubia():
    b = Build()
    minaret(b, 12.5, 56)
    for s in (-1, 1):  # the prayer hall's roofs round its foot
        b.box(26, 12, 8, s * 19, 4, 0, 'wall')
        b.canopy(s * 19, 8, 26, 6, 3, 4, corbels=0, cell=6)
        for i in range(4):
            blind(b, s * 19 + (i - 1.5) * 6, 0, 3.2, 5.4, -2, 'horseshoe', 'dark', 'trim', 0.2, n=6)
    return b


def hassan2():
    b = Build()
    minaret(b, 15, 88, 'hassan2', -16, 0)
    # The hall, its green roof and its colonnade, standing on its platform in the sea.
    b.box(78, 34, 3, 12, 8, 0, 'trim')
    b.wall(-10, 48, 3, 21, 0, 'plaster', 'wall', 9)
    b.wall(-10, 48, 16, 19.5, -0.2, 'zellige', 'zellige', 7, cellz=7)
    with b.turned(90, 48, 10):
        b.wall(-10, 10, 3, 21, 0, 'plaster', 'wall', 9)
        blind(b, 0, 3, 8, 12, 0, 'horseshoe', 'door', 'trim', 0.4, 'door')
    for i in range(6):
        blind(b, -4 + i * 9.4, 3, 5.6, 11.5, -0.1, 'horseshoe', 'accent' if i % 2 else 'door', 'trim', 0.4, 'sebka' if i % 2 else 'door')
    b.box(60, 22, 1, 19, 10, 21, 'trim')
    for i in range(6):
        a, c = -11 + i * 10, -1 + i * 10
        b.quad([(a, -1.5, 22), (c, -1.5, 22), (c, 10, 29), (a, 10, 29)], 'roof', 'accent')
    for s, x in ((1, 49), (-1, -11)):
        b.add(Part([(x, -1.5, 22), (x, 21.5, 22), (x, 10, 29)], [(0, 1, 2) if s > 0 else (0, 2, 1)], 'accent', False))
    b.box(22, 12, 4, 19, 10, 28, 'wall')
    b.canopy(19, 32, 24, 7, 3.5, 11, corbels=0, cell=6)
    return b


def hassan_tower():
    b = Build()
    minaret(b, 16, 42, 'tower')
    for r in range(3):  # the columns of the mosque that was never finished
        for i in range(9):
            x = (i - 4) * 6.5
            if abs(x) < 9 and r == 0:
                continue
            b.add(lathe([(1.0, 0), (0.85, 0.6), (0.85, 5.2 - (i * 3 + r) % 4), (1.05, 5.6 - (i * 3 + r) % 4), (0.01, 5.7 - (i * 3 + r) % 4)], 7, 'trim', (x, -12 - r * 5, 0), cap0=False))
    return b


def town_minaret():
    b = Build()
    minaret(b, 6.4, 30, 'town')
    b.box(15, 10, 8, 9, 3, 0, 'wall')
    b.canopy(9, 8, 15.6, 4.5, 2.4, 2.4, corbels=0, cell=4)
    b.add(lathe([(3.6, 0), (3.7, 1.6), (2.6, 3.6), (0.8, 4.8), (0.01, 5.0)], 12, 'accent', (10, 5, 9.5), cap0=False))
    for i in range(3):
        blind(b, 4.8 + i * 4.2, 0, 2.2, 4.6, -2, 'horseshoe', 'dark', 'trim', 0.16, n=6)
    return b


def boujloud():
    """The Blue Gate of Fes: one great horseshoe arch between two small ones, blue zellige all over."""
    b = Build()
    W, H = 34, 19
    holes = [b.opening(0, 0, 8.4, 12.6, 'horseshoe', 4, None, 0.9, ('trim', 'accent'), 0.3, 1.0, 'zellige', 'zellige', n=14)]
    for s in (-1, 1):
        holes.append(b.opening(s * 11.5, 0, 4.4, 7.4, 'horseshoe', 4, None, 0.6, ('trim', 'accent'), 0.3, 0.8, 'zellige', 'zellige'))
    b.wall(-W / 2, W / 2, 0, H, 0, 'plaster', 'wall', 5, holes)
    for s in (-1, 1):
        b.wall(s * 11.5 - 3.6, s * 11.5 + 3.6, holes[1][3], 13.4, -0.15, 'zellige', 'zellige', 3.6)
        b.box(1.1, 1.2, H, s * 6.4, 0, 0, 'wall')
        b.box(1.1, 1.2, H, s * (W / 2 - 0.5), 0, 0, 'wall')
        with b.turned(90 * s, s * W / 2, 2.5):
            b.wall(-2.5, 2.5, 0, H, 0, 'plaster', 'wall', 5)
    b.wall(-5.8, 5.8, holes[0][3], 16.4, -0.2, 'sebka', 'accent', 3.0)
    b.wall(-W / 2, W / 2, 16.8, 18.6, -0.25, 'zellige', 'zellige', 3.4, cellz=3.6)
    for z in (16.4, 18.6):
        b.box(W, 0.8, 0.4, 0, -0.1, z, 'trim')
    b.merlons(-W / 2, W / 2, H, 0.8, 1.2, 1.5, 2.0, gap=0.5)
    b.add(Part([(-W / 2, 0, H), (W / 2, 0, H), (W / 2, 5, H), (-W / 2, 5, H)], [(0, 1, 2, 3)], 'wall2', False))
    return b


def ramparts():
    b = Build()
    L, H = 84, 9
    b.wall(-L / 2, L / 2, 0, H, 0, 'pise', 'wall', 6)
    b.merlons(-L / 2, L / 2, H, 0.5, 1, 1.5, 1.6, gap=1.1, stepped=False)
    for k in range(5):
        x = (k - 2) * 19
        for s, w in ((0, 7), (1, 5), (3, 5)):
            with b.turned(90 * s, x, -1.6):
                b.wall(-3.5 if s == 0 else -3.5, 3.5, 0, H + 3.2, -3.5, 'pise', 'wall', 3.5)
                b.merlons(-3.5, 3.5, H + 3.2, -3.1, 0.8, 1.3, 1.5, gap=0.8, stepped=False)
        b.add(Part([(x - 3.5, -5.1, H + 3.2), (x + 3.5, -5.1, H + 3.2), (x + 3.5, 1.9, H + 3.2), (x - 3.5, 1.9, H + 3.2)], [(0, 1, 2, 3)], 'wall2', False))
    return b


def fortress():
    """Ksar el Bahr, the Portuguese sea castle at Safi, and any kasbah on its hill."""
    b = Build()
    b.wall(-22, 22, 0, 13, 0, 'pise', 'wall', 6, lean=0.04)
    b.box(44, 1.6, 0.6, 0, 0.3, 10.4, 'wall2')
    b.merlons(-21, 21, 13, 1.2, 1.2, 2, 2, gap=1.4, stepped=False)
    blind(b, 0, 0, 5, 7.5, 0.1, 'round', 'dark', 'trim', 0.35)
    for s in (-1, 1):
        b.add(lathe([(7.2, 0), (6.2, 14), (6.7, 14.4), (6.7, 16.5), (0.01, 16.5)], 14, lambda i, j: 'wall2' if i in (1, 3) else 'wall', (s * 24, 1, 0), smooth=False))
        for i in range(9):
            a = TAU * i / 9
            b.box(1.6, 1.6, 1.8, s * 24 + 5.7 * math.sin(a), 1 - 5.7 * math.cos(a), 16.5, 'wall')
        b.box(9, 8, 19, s * 9, 9, 0, 'wall')
        b.merlons(s * 9 - 4.5, s * 9 + 4.5, 19, 5.5, 1, 1.6, 1.8, gap=1.0, stepped=False)
    return b


def koubba():
    """A saint's white tomb, its dome ribbed, a green-roofed court beside it."""
    b = Build()
    for s in sides(b):
        b.wall(-6, 6, 0, 10, -6, 'plaster', 'trim', 6)
        blind(b, 0, 0, 4, 7, -6, 'horseshoe', 'door' if s == 0 else 'stucco', 'accent', 0.3, 'door' if s == 0 else 'sebka')
        b.merlons(-6, 6, 10, -5.6, 0.8, 1.2, 1.4, gap=0.6)
    b.add(lathe([(4.9, 0), (4.9, 1.6)], 8, 'accent', (0, 0, 10), smooth=False), lathe([(4.7, 0), (4.9, 2), (4.1, 4.3), (2.2, 6.2), (0.01, 7)], 16, lambda i, j: 'trim' if j % 2 else 'stucco', (0, 0, 11.6), cap0=False))
    for k, r in enumerate((0.6, 0.42, 0.28)):
        b.add(ball(r, (0, 0, 18.9 + (0, 0.95, 1.6)[k]), 'brass', 7, 5))
    b.box(20, 11, 6.5, 15, 1, 0, 'trim')
    b.canopy(15, 6.5, 21, 4.5, 2.2, 0, corbels=0, cell=4)
    for i in range(4):
        blind(b, 8.4 + i * 4.4, 0, 2.4, 4.8, -4.5, 'horseshoe', 'dark', 'accent', 0.16, n=6)
    return b


ALL = {'KOUTOUBIA': koutoubia, 'HASSAN2': hassan2, 'HASSAN_TOWER': hassan_tower, 'MINARET': town_minaret, 'BOUJLOUD': boujloud, 'RAMPARTS': ramparts, 'FORTRESS': fortress, 'KOUBBA': koubba}


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    only = argv[argv.index('--only') + 1].split(',') if '--only' in argv else list(ALL)
    out = argv[argv.index('--preview') + 1] if '--preview' in argv else None
    items = {}
    for name in only:
        reset()
        b = ALL[name]()
        items[name], aos = b.finish(name, dist=5, rays=32)
        if out:
            os.makedirs(out, exist_ok=True)
            ob = to_object('p', b.parts, COLORS, aos)
            ob.data.materials.append(vcol_material('atlas', os.path.join(ROOT, 'art/atlas.png')))
            v = np.concatenate([p.v for p in b.parts])
            lo, hi = v.min(0), v.max(0)
            size = max(hi[2] - lo[2], (hi[0] - lo[0]) * 0.9)
            studio(tuple((lo + hi) / 2), size * 1.7, 20, 0.04, 42, (560, 560), '#bfe0f5')
            bpy.context.scene.camera.data.clip_end = 2000
            render(os.path.join(out, f'{name}.png'))
    if only == list(ALL):
        write_ts(os.path.join(ROOT, 'src/game/three/morocco/landmarks.ts'), items, 'landmarks.py')


if __name__ == '__main__':
    main()
