"""The houses and shops along the street, as src/game/three/morocco/buildings.ts. Each fills a 7 m plot, 4 m deep, its
facade on y = 0. The game dyes them per city and may swap the tile of a role (plaster for rammed earth, green
zellige for blue, slippers for pots), so one set builds eight different cities.

  blender -b --python scripts/blender/buildings.py -- [--preview DIR] [--only NAME,NAME]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *  # noqa: E402,F403

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
X, D = 3.5, 4.0
COLORS = {
    'wall': '#D9835A', 'wall2': '#C06A45', 'trim': '#F3E3C8', 'accent': '#2F8A5B', 'wood': '#7A4A28', 'door': '#8A5530', 'zellige': '#FFFFFF', 'goods': '#FFFFFF', 'glass': '#FFFFFF', 'rug': '#FFFFFF', 'stucco': '#F1E0C6',
    'iron': '#20262B', 'brass': '#D9A441', 'lampGlow': '#FFD27A', 'canvas': '#C1272D', 'canvas2': '#F4E9D2', 'leaf': '#4F8A3C', 'flower': '#D7267E', 'pot': '#2F6FD0', 'dish': '#E4E6E6', 'weave': '#C9A468',
    'spice0': '#D9541E', 'spice1': '#E8A91E', 'spice2': '#9C2F1B', 'spice3': '#7A8A3A', 'spice4': '#C98A4B', 'glaze0': '#1D4FA3', 'glaze1': '#1F8A5A', 'glaze2': '#D9822B', 'glaze3': '#F3EEE0', 'glazeBand': '#F6F3EA',
    'robeA': '#2F8F83', 'robeB': '#8E3B63', 'robeC': '#E0A13A', 'dark': '#1A120D', 'step': '#CDB89A', 'sign': '#1D4F9C',
}


def body(b, H, holes=(), dado=1.2, sides=True, lean=0.0, dado_holes=None, tile='plaster', band='wall2'):
    """Front, flanks and flat roof; a dado of zellige or wash along the foot."""
    b.wall(-X, X, 0, H, 0, tile, 'wall', 2.4, holes, lean)
    if sides:
        for s in (-1, 1):
            with b.turned(90 * s, s * X, D / 2):
                b.wall(-D / 2, D / 2, 0, H, 0, tile, 'wall', 2.4)
    b.add(Part([(-X, lean * H, H), (X, lean * H, H), (X, D, H), (-X, D, H)], [(0, 1, 2, 3)], 'wall2', False))
    if dado:
        hs = [(h[0], h[1], -1, 99) for h in holes if h[2] < dado]
        if band == 'zellige':
            b.wall(-X, X, 0, dado, -0.035, 'zellige', 'zellige', 1.2, hs)
        else:
            b.wall(-X, X, 0, dado, -0.03, tile, band, 2.4, hs)
        x = -X
        for h in sorted(hs) + [(X, X)]:
            if h[0] - x > 0.05:
                b.box(h[0] - x, 0.09, 0.08, (x + h[0]) / 2, -0.03, dado, 'trim')
            x = h[1]


def parapet(b, H, tiled=True, h=0.45, y=0.0):
    b.wall(-X, X, H, H + h, y)
    b.add(Part([(X, y + 0.25, H), (-X, y + 0.25, H), (-X, y + 0.25, H + h), (X, y + 0.25, H + h)], [(0, 1, 2, 3)], 'wall', False))
    if tiled:
        b.canopy(0, H + h - 0.05, 2 * X, 0.42, 0.28, 0.05, corbels=0, cell=1.4)
    else:
        b.box(2 * X, 0.36, 0.1, 0, y + 0.11, H + h, 'trim')


def dar():
    """A medina house: a low studded door under a carved stucco panel and a tiled canopy; few windows, high up."""
    b = Build()
    H = 6.6
    door = b.opening(-0.9, 0.0, 1.5, 2.7, 'horseshoe', 0.35, ('door', 'door'), 0.2, ('trim', 'accent'), 0.06, 0.3)
    body(b, H, [door], 1.2, band='zellige')
    b.box(2.3, 0.45, 0.12, -0.9, -0.2, 0, 'step')
    b.panel(-0.9, 3.12, 2.5, 0.75, 'sebka', 'stucco', 0, 0.05, (0, 1, 0, 0.35), 'trim')
    b.canopy(-0.9, 4.15, 3.0, 0.75)
    b.window(2.1, 2.0, 0.75, 0.95, head='zellige')
    for x in (-2.2, 0.4, 2.1):
        b.window(x, 4.95, 0.7, 0.95, sill=False)
    parapet(b, H)
    b.bracket(0.55, 2.85)
    b.pot(0.35, -0.3, 0, 1.2, flower='flower', seed=3)
    b.dish(2.3, 1.6, H)
    return b


def souk():
    """Two shops under their awnings, rugs hanging from the windows above."""
    b = Build()
    H = 6.2
    h1 = b.shop(-1.72, 0.05, 2.7, 2.45, 'babouches', seed=0)
    h2 = b.shop(1.72, 0.05, 2.7, 2.45, 'lanterns', counter=None, seed=2, role='goods2')
    body(b, H, [h1, h2], 0)
    b.box(0.5, 0.06, 2.6, 0, -0.01, 0, 'wall2')
    for k, x in enumerate((0.65, 1.3, 2.1, 2.75)):
        b.lantern(x, -0.5 - 0.2 * (k % 2), 2.5, 1.0 + 0.25 * (k % 2))
    b.box(2 * X, 0.1, 0.14, 0, -0.04, 3.3, 'trim')
    b.window(0, 4.0, 0.95, 1.35, shutters='accent')
    b.rug(-2.05, 5.5, 1.35, 2.0, 'rugRed')
    b.rug(2.05, 5.5, 0.85, 1.95, 'rugCream')
    b.add(box(0.62, 0.1, 0.5, (3.0, -0.12, 0.3), 'weave'))
    for k in range(3):  # poufs and baskets out on the street
        b.add(lathe([(0.22, 0), (0.3, 0.1), (0.3, 0.2), (0.2, 0.3), (0.001, 0.32)], 8, lambda i, j, k=k: ('robeC', 'canvas')[j % 2] if k % 2 else ('weave', 'robeA')[j % 2], (0.85 + k * 0.72, -0.32, 0), smooth=False))
    parapet(b, H, False)
    b.laundry(-2.8, -0.4, 1.2, H + 0.2)
    return b


def riad():
    """A wealthy house: lobed arch in a frame of zellige and stucco, and a moucharabieh bay over the street."""
    b = Build()
    H = 8.2
    door = b.opening(1.35, 0.0, 1.9, 3.05, 'lobed', 0.4, ('door', 'door'), 0.16, ('trim', 'trim'), 0.07, 0.3, role='stucco', tile='sebka')
    body(b, H, [door], 1.2, band='zellige')
    b.box(2.9, 0.5, 0.14, 1.35, -0.22, 0, 'step')
    for s in (-1, 1):
        b.panel(1.35 + s * 1.62, 1.28, 0.42, 2.1, 'zellige', 'zellige', 0, 0.05, (0, 0.25, 0, 1), 'trim', 0.05)
    b.panel(1.35, 3.5, 3.7, 0.5, 'zellige', 'zellige', 0, 0.05, (0, 1, 0.12, 0.37), 'trim', 0.05)
    b.canopy(1.35, 4.25, 4.2, 0.8, 0.5, corbels=5)
    b.window(-2.0, 1.75, 1.1, 1.5, head='zellige')
    b.bay(-1.75, 4.3, 2.3, 1.75, 0.75)
    b.window(1.35, 5.4, 1.1, 1.4, head='zellige')
    b.window(2.85, 5.4, 0.6, 1.0, sill=False)
    b.wall(-X, X, 7.35, 7.95, -0.05, 'sebka', 'stucco', 1.75, cellz=0.65)
    b.box(2 * X, 0.14, 0.09, 0, -0.05, 7.27, 'trim')
    parapet(b, H)
    b.bracket(-0.35, 2.9)
    b.bush(3.0, 0.5, H + 0.5, 0.55, 'leaf', 'flower', 5, (1.2, 0.8, 0.8))
    b.bush(2.2, 0.0, H + 0.2, 0.35, 'leaf', 'flower', 6, (1.2, 0.8, 1.2))
    return b


def kasbah():
    """Rammed earth: a tapering corner tower with its blind arches and stepped merlons beside a lower wing."""
    b = Build()
    H, T, tw = 5.6, 9.0, 2.7
    door = b.opening(1.5, 0.0, 1.5, 2.6, 'horseshoe', 0.4, ('door', 'door'), 0.22, ('wall2', 'trim'), 0.05, 0.3)
    b.wall(-X + tw, X, 0, H, 0, 'plaster', 'wall', 2.4, [door])
    with b.turned(90, X, D / 2):
        b.wall(-D / 2, D / 2, 0, H)
    b.add(Part([(-X + tw, 0, H), (X, 0, H), (X, D, H), (-X + tw, D, H)], [(0, 1, 2, 3)], 'wall2', False))
    b.wall(-X + tw, X, 0, 0.9, -0.03, 'plaster', 'wall2', 2.4, [(door[0], door[1], -1, 9)])
    b.merlons(-X + tw + 0.1, X, H, 0.15)
    for x in (0.1, 1.5, 2.9):
        b.window(x, 3.75, 0.5, 0.8, trim='trim', sill=False)
    b.canopy(1.5, 3.0, 2.3, 0.55, 0.35, role='wood')
    # The tower.
    cx, cy = -X + tw / 2, tw / 2 - 0.25
    for s in range(4):
        with b.turned(90 * s, cx, cy):
            q = tw / 2
            lean = 0.028
            zs = [0, 1.8, 3.6, 5.4, 7.0, T]
            for i in range(len(zs) - 1):
                a, c = zs[i], zs[i + 1]
                b.quad([(-q + lean * a, -q + lean * a, a), (q - lean * a, -q + lean * a, a), (q - lean * c, -q + lean * c, c), (-q + lean * c, -q + lean * c, c)], 'plaster', 'wall', (0, 1, 0, (c - a) / 2.4))
            if s in (0, 1, 3):
                y = -q + lean * 7.2 - 0.02
                for i in range(3):  # blind arches, the hollows left by leaving out bricks
                    x = (i - 1) * 0.66
                    o = arch('pointed', 0.46, 1.15, 4)
                    b.add(poly([(x + u, y - 0.03, 6.55 + w) for u, w in o], 'wall2'), tube([(x + u, y - 0.03, 6.55 + w) for u, w in o], 0.04, 4, 'trim', smooth=False))
                for r in range(2):
                    for i in range(5):
                        x = (i - 2) * 0.42
                        b.add(poly([(x, y - 0.03, 5.65 + r * 0.42), (x + 0.15, y - 0.03, 5.84 + r * 0.42), (x, y - 0.03, 6.03 + r * 0.42), (x - 0.15, y - 0.03, 5.84 + r * 0.42)], 'trim' if (i + r) % 2 else 'wall2'))
                b.window(0, 3.3, 0.55, 1.0, -q + lean * 3.3, sill=False)
            q2 = q - lean * T
            b.merlons(-q2, q2, T, -q2 + 0.12, 0.24, 0.5, 0.75, gap=0.24)
    b.add(Part([(cx + a, cy + c, T) for a, c in ((-1.1, -1.1), (1.1, -1.1), (1.1, 1.1), (-1.1, 1.1))], [(0, 1, 2, 3)], 'wall2', False))
    for k in range(4):  # roof beams poking through
        b.add(tube([(0.0 + k * 0.95, 0.1, H - 0.45), (0.0 + k * 0.95, -0.35, H - 0.45)], 0.06, 5, 'wood', smooth=False))
    b.jar(0.1, -0.35, 0, 0.75, 0)
    b.jar(-0.35, -0.3, 0, 0.55, 2)
    return b


def mauresque():
    """Casablanca and Tangier: white French-era Moorish blocks, an arcade, iron balconies, friezes of zellige."""
    b = Build()
    H = 9.4
    holes = []
    for k, x in enumerate((-2.25, 0, 2.25)):
        holes.append(b.opening(x, 0.0, 1.75, 2.9, 'pointed' if k != 1 else 'horseshoe', 0.5, (('pottery', 'goods') if k == 0 else ('door', 'door') if k == 1 else ('babouches', 'goods')), 0.14, ('accent', 'trim'), 0.05, 0.12))
    body(b, H, holes, 0.6, band='wall2')
    b.wall(-X, X, 3.25, 3.6, -0.05, 'zellige', 'zellige', 1.4, cellz=1.4)
    for z in (3.17, 3.6, 6.35):
        b.box(2 * X, 0.16, 0.09, 0, -0.06, z, 'trim')
    for f, z in enumerate((3.95, 6.7)):
        for x in (-2.25, 0, 2.25):
            b.window(x, z + 0.1, 1.0, 1.85, shutters='accent' if x else None, sill=False, head='zellige' if f else None)
    b.balcony(0, 3.98, 2.2, 0.8)
    for x in (-2.25, 2.25):
        b.balcony(x, 6.75, 1.7, 0.6, bars=8)
    b.wall(-X, X, 8.75, 9.2, -0.05, 'zellige', 'zellige', 1.4, cellz=1.4)
    parapet(b, H, True)
    b.box(1.9, 0.3, 0.9, 0, 0.1, H + 0.4, 'wall')
    b.panel(0, H + 0.55, 1.5, 0.55, 'zellige', 'zellige', -0.05, 0.03, (0, 1, 0, 0.375), 'trim')
    b.pot(-0.7, -0.6, 4.0, 0.8, 'pot', flower='flower', seed=2)
    b.pot(0.75, -0.6, 4.0, 0.8, 'pot', flower='flower', seed=4)
    b.dish(-2.3, 1.5, H)
    return b


def blue():
    """Chefchaouen: limewash in two blues, steps up to a blue door, flowerpots all over the wall."""
    b = Build()
    H = 6.0
    z = 0.54
    door = b.opening(-1.5, z, 1.25, 2.2, 'horseshoe', 0.35, ('door', 'door'), 0.16, ('trim', 'trim'), 0.05, 0.25)
    arch2 = b.opening(1.9, 0.0, 1.9, 2.5, 'round', 0.6, ('plaster', 'wall2'), 0.12, ('trim', 'trim'), 0.04, 0.2)
    body(b, H, [door, arch2], 0)
    b.wall(-X, X, 0, 1.7, -0.025, 'plaster', 'wall2', 2.4, [(door[0], door[1], -1, 9), (arch2[0], arch2[1], -1, 9)])
    for k in range(3):
        b.box(2.2 - k * 0.2, 0.95 - k * 0.3, 0.18, -1.5, -(0.95 - k * 0.3) / 2, k * 0.18, 'step')
        b.box(2.2 - k * 0.2, 0.02, 0.18, -1.5, -(0.95 - k * 0.3) - 0.01, k * 0.18, 'wall2')
    b.canopy(-1.5, 3.2, 2.1, 0.65, 0.4)
    b.window(-2.5, 4.0, 0.75, 1.0, shutters=None, head='zellige')
    b.window(-0.5, 4.0, 0.75, 1.0)
    b.bay(1.9, 3.75, 1.9, 1.45, 0.6, wood='door')
    for k, (x, zz) in enumerate(((-0.35, 1.1), (0.15, 1.1), (-0.35, 1.75), (0.15, 1.75), (-0.1, 2.4), (-3.05, 1.3), (-3.05, 2.0), (3.25, 1.4), (3.25, 2.1), (-0.6, 3.75 - 0.45), (3.25, 2.8))):
        b.pot(x, -0.12, zz, 0.62, ('pot', 'glaze2', 'glaze0', 'canvas2')[k % 4], flower='flower' if k % 3 else 'robeC', seed=k)
    b.pot(-2.7, -0.4, 0, 1.3, 'glaze2', flower='flower', seed=20)
    b.pot(-0.3, -0.4, 0, 1.1, 'pot', flower='robeC', seed=21)
    b.rug(1.45, 2.1, 0.75, 1.5, 'rugBlue', 0.5, 0.05)
    b.rug(2.35, 2.1, 0.75, 1.5, 'rugCream', 0.5, 0.05)
    parapet(b, H)
    b.bush(-3.0, -0.1, 5.4, 0.5, 'leaf', 'flower', 9, (1, 0.6, 1.5))
    b.bush(-3.15, -0.1, 4.6, 0.35, 'leaf', 'flower', 10, (0.8, 0.5, 1.4))
    return b


def potter():
    """Safi: a potter's shop, the wares stacked out along the wall and hung all over it."""
    b = Build()
    H = 5.8
    h = b.shop(-0.9, 0.05, 3.4, 2.5, 'pottery', counter='pots', role='pottery')
    door = b.opening(2.4, 0.0, 1.1, 2.3, 'horseshoe', 0.3, ('door', 'door'), 0.16, ('accent', 'trim'), 0.05, 0.2)
    body(b, H, [h, door], 0.8, band='zellige')
    b.box(2 * X, 0.1, 0.12, 0, -0.04, 3.35, 'trim')
    for i in range(7):  # plates on the wall
        for r in range(2):
            if (i + r) % 2:
                continue
            x, z, c = -2.9 + i * 0.97, 3.95 + r * 0.95, (i * 3 + r) % 4
            b.add(lathe([(0.001, 0.0), (0.2, 0.0), (0.34, 0.06)], 10, lambda q, j, c=c: f'glaze{c}' if q else 'glazeBand', cap0=False, cap1=False).rot('x', 90).move(x, -0.04, z))
    for x, y, s, k in ((1.2, -0.35, 1.0, 1), (1.65, -0.5, 0.7, 2), (3.2, -0.35, 1.05, 0), (-3.1, -0.4, 1.1, 2), (-3.15, -0.95, 0.6, 3)):
        b.jar(x, y, 0, s, k)
    parapet(b, H, True)
    for x in (-2.6, -1.9, -1.2):
        b.jar(x, 0.6, H, 0.8, int(abs(x) * 3))
    return b


def rugs():
    """A carpet seller's house, the stock hung from every rail."""
    b = Build()
    H = 7.0
    h = b.opening(0, 0.0, 2.5, 3.1, 'horseshoe', 0.7, ('rugRed', 'rug'), 0.2, ('accent', 'trim'), 0.06, 0.3, 'sebka', 'stucco')
    body(b, H, [h], 1.2, band='zellige')
    b.rug(-2.5, 3.3, 1.5, 2.5, 'rugRed', 0, 0.1)
    b.rug(2.1, 3.3, 0.85, 2.4, 'rugBlue', 0, 0.1)
    b.rug(3.0, 3.3, 0.8, 2.2, 'rugCream', 0, 0.1)
    b.canopy(0, 3.65, 3.4, 0.8, 0.45, corbels=4)
    for x, t, w in ((-2.7, 'rugCream', 0.95), (-1.65, 'rugBlue', 0.85), (1.65, 'rugRed', 1.5)):
        b.rug(x, 6.5, w, 2.0, t, 0, 0.1)
    b.window(0, 4.7, 1.0, 1.35, head='zellige')
    b.window(2.95, 4.9, 0.6, 1.0, sill=False)
    for k in range(3):  # rolls standing by the door
        b.add(tube([(1.45 + k * 0.2, -0.3 - 0.06 * k, 0), (1.5 + k * 0.2, -0.14, 1.35 + 0.12 * k)], 0.11, 7, ('canvas', 'robeC', 'robeA')[k]))
    parapet(b, H, False)
    b.merlons(-X, X, H + 0.5, 0.12, 0.26, 0.6, 0.6, stepped=False, gap=0.3)
    b.bracket(-1.55, 3.05)
    return b


ALL = {'DAR': dar, 'SOUK': souk, 'RIAD': riad, 'KASBAH': kasbah, 'MAURESQUE': mauresque, 'BLUE': blue, 'POTTER': potter, 'RUGS': rugs}


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    only = argv[argv.index('--only') + 1].split(',') if '--only' in argv else list(ALL)
    out = argv[argv.index('--preview') + 1] if '--preview' in argv else None
    items = {}
    for name in only:
        reset()
        b = ALL[name]()
        items[name], aos = b.finish(name)
        if out:
            os.makedirs(out, exist_ok=True)
            ob = to_object('p', b.parts, COLORS, aos)
            ob.data.materials.append(vcol_material('atlas', os.path.join(ROOT, 'art/atlas.png')))
            for q, ang in enumerate((-28, 24)):
                studio((0, 0.6, 4.1), 15.5, ang, 0.06, 45, (560, 620), '#bfe0f5')
                render(os.path.join(out, f'{name}-{q}.png'))
    if only == list(ALL):
        write_ts(os.path.join(ROOT, 'src/game/three/morocco/buildings.ts'), items, 'buildings.py')


if __name__ == '__main__':
    main()
