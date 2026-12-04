"""Pieces of Moroccan buildings: walls cut round openings and covered with the atlas's tiles, horseshoe and lobed arches,
tiled canopies, moucharabieh bays, merlons, shop fronts, pots and lanterns. A Build collects them; buildings.py,
landmarks.py and props.py put them together. A building stands with its facade on y = 0, looking toward -y."""
from atlas import TILES
from meshkit import *  # noqa: F401,F403

rad = math.radians


def tuv(tile, s, t):
    """A point of a tile (s right, t up, 0..1) in the atlas, whose v runs down."""
    c, r, w, h = TILES[tile]
    e = 2.5 / 1024
    return (c / 4 + e + min(1, max(0, s)) * (w / 4 - 2 * e), r / 4 + e + (1 - min(1, max(0, t))) * (h / 4 - 2 * e))


def arch(kind, w, h, n=12):
    """Outline of an opening w wide and h high at its top, from the left jamb's foot over the arch to the right's."""
    r = w / 2
    if kind == 'square':
        return [(-r, 0), (-r, h), (r, h), (r, 0)]
    if kind == 'round':
        a = np.linspace(math.pi, 0, n + 1)
        return [(-r, 0)] + [(r * math.cos(t), h - r + r * math.sin(t)) for t in a] + [(r, 0)]
    if kind == 'horseshoe':  # the circle goes on past its middle, so the opening narrows again at the springing
        q = r * 1.1
        low = math.asin(0.42)
        a = np.linspace(math.pi + low, -low, n + 1)
        top = [(q * math.cos(t), h - q + q * math.sin(t) * (1 + 0.06 * max(0, math.sin(t)) ** 8)) for t in a]
        z = top[0][1]
        j = abs(top[0][0])
        return [(-r * 1.02, 0), (-r * 1.02, z - 0.04), (-j, z - 0.04)] + top + [(j, z - 0.04), (r * 1.02, z - 0.04), (r * 1.02, 0)]
    if kind == 'pointed':
        q = r * 1.32
        c = q - r
        e = math.acos(c / q)
        a = np.linspace(0, e, n // 2 + 1)
        right = [(-c + q * math.cos(t), q * math.sin(t)) for t in a]
        z = h - right[-1][1]
        return [(-r, 0)] + [(-x, z + y) for x, y in right] + [(x, z + y) for x, y in right[::-1][1:]] + [(r, 0)]
    if kind == 'lobed':
        k = 7
        out = [(-r, 0)]
        R, z = r * 0.97, h - r * 1.08
        for i in range(k):
            a0 = math.pi - math.pi * i / k
            a1 = math.pi - math.pi * (i + 1) / k
            p0, p1 = V(math.cos(a0), math.sin(a0)) * R, V(math.cos(a1), math.sin(a1)) * R
            m, d = (p0 + p1) / 2, unit((p0 + p1) / 2)
            s = np.linalg.norm(p1 - p0) / 2
            for t in np.linspace(0, math.pi, 5)[0 if i == 0 else 1:]:
                q = m + (p0 - m) * math.cos(t) + d * s * math.sin(t) * 0.75
                out.append((q[0], z + q[1]))
        return out + [(r, 0)]
    raise ValueError(kind)


class Build:
    def __init__(self):
        self.parts = []
        self.xf = None  # applied to everything added

    def add(self, *parts):
        for p in parts:
            if isinstance(p, (list, tuple)):
                self.add(*p)
            else:
                self.parts.append(self.xf(p) if self.xf else p)
        return self

    def turned(self, deg, x=0, y=0, z=0):
        """Add what follows turned about z, then moved. Use as `with b.turned(90, 3, 2):`."""
        b = self

        class T:
            def __enter__(s):
                s.old = b.xf
                b.xf = lambda p: (s.old or (lambda q: q))(p.rot('z', deg).move(x, y, z))

            def __exit__(s, *a):
                b.xf = s.old
        return T()

    # ---------- Surfaces ----------

    def quad(self, pts, tile='white', role='wall', st=(0, 1, 0, 1)):
        """Corners bottom left, bottom right, top right, top left as seen from the front."""
        s0, s1, t0, t1 = st
        return self.add(Part(pts, [(0, 1, 2, 3)], role, False, [[tuv(tile, *q) for q in ((s0, t0), (s1, t0), (s1, t1), (s0, t1))]]))

    def wall(self, x0, x1, z0, z1, y=0.0, tile='plaster', role='wall', cell=2.4, holes=(), lean=0.0, cellz=None):
        """A wall facing -y, in squares of `cell` metres to a tile, with rectangular holes left out. lean: metres it
        moves back per metre up."""
        cz = cellz or cell

        def cuts(a, b, c, hs):
            q = {a, b} | {h for h in hs if a < h < b} | {k * c for k in range(math.ceil(a / c - 1e-6), math.floor(b / c + 1e-6) + 1)}
            out = []
            for v in sorted(x for x in q if a - 1e-6 <= x <= b + 1e-6):
                if not out or v - out[-1] > 1e-4:
                    out.append(v)
            return out
        xs = cuts(x0, x1, cell, [h for r in holes for h in r[:2]])
        zs = cuts(z0, z1, cz, [h for r in holes for h in r[2:4]])
        v = [(x, y + lean * z, z) for z in zs for x in xs]
        n = len(xs)
        f, uv = [], []
        for j in range(len(zs) - 1):
            for i in range(n - 1):
                cx, cy = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
                if any(h[0] < cx < h[1] and h[2] < cy < h[3] for h in holes):
                    continue
                f.append((j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i))
                s, t = math.floor(cx / cell) * cell, math.floor(cy / cz) * cz
                uv.append([tuv(tile, (a - s) / cell, (b - t) / cz) for a, b in ((xs[i], zs[j]), (xs[i + 1], zs[j]), (xs[i + 1], zs[j + 1]), (xs[i], zs[j + 1]))])
        return self.add(Part(v, f, role, False, uv))

    def box(self, w, d, h, x, y, z, role='wall', bevel=0):
        """Standing on z, its middle at x, y."""
        return self.add(box(w, d, h, (x, y, z + h / 2), role, bevel))

    # ---------- Openings ----------

    def opening(self, cx, z0, w, h, kind='horseshoe', depth=0.3, back=('door', 'wood'), frame=0.12, roles=('trim', 'trim'), out=0.05, pad=0.16, tile='plaster', role='wall', y=0.0, st=(0, 1, 0, 1), n=12):
        """An arched opening sunk into the wall with something at the back of it. Returns the hole to leave in the
        wall: the piece of wall round the arch comes with it."""
        o = arch(kind, w, h, n)
        hw, top = w / 2 * 1.12 + pad, h + pad
        # Wall round the arch: each piece of the outline joined to the edge of the hole straight out from the middle.
        c = V(0, h * 0.62)

        def edge(p):
            d = V(*p) - c
            if p[1] <= 1e-6:
                return V(math.copysign(hw, p[0]), 0)
            k = min(hw / abs(d[0]) if abs(d[0]) > 1e-6 else 1e9, (top - c[1]) / d[1] if d[1] > 1e-6 else 1e9, c[1] / -d[1] if d[1] < -1e-6 else 1e9)
            return c + d * k
        e = [edge(p) for p in o]
        v, f, uv = [], [], []
        st_ = lambda q: tuv(tile, (q[0] + hw) / (2 * hw) * 0.9 + 0.05, q[1] / top * 0.95)
        for i in range(len(o) - 1):
            ring_ = [o[i], e[i], e[i + 1], o[i + 1]]
            if abs(e[i][0] - e[i + 1][0]) > 1e-6 and abs(e[i][1] - e[i + 1][1]) > 1e-6:  # round the hole's corner
                ring_.insert(2, (math.copysign(hw, e[i][0] + e[i + 1][0]), top))
            b = len(v)
            v += [(cx + q[0], y, z0 + q[1]) for q in ring_]
            f.append(tuple(range(b, b + len(ring_))))
            uv.append([st_(q) for q in ring_])
        p = Part(v, f, role, False, uv)
        for k, fc in enumerate(p.f):
            if face_normal(p, fc)[1] > 0:
                p.f[k] = fc[::-1]
                p.uv[k] = p.uv[k][::-1]
        self.add(p)
        # The reveal, and what is at the back.
        m = len(o)
        rv = [(cx + a, y, z0 + b) for a, b in o] + [(cx + a, y + depth, z0 + b) for a, b in o]
        self.add(Part(rv, [(i, i + 1, m + i + 1, m + i) for i in range(m - 1)], role, False))
        if back:
            x1 = max(abs(q[0]) for q in o)
            s0, s1, t0, t1 = st
            g = lambda q: tuv(back[0], s0 + (q[0] + x1) / (2 * x1) * (s1 - s0), t0 + q[1] / h * (t1 - t0))
            bv, bf, bu = [(cx, y + depth, z0 + h * 0.5)] + [(cx + a, y + depth, z0 + b) for a, b in o], [], []
            for i in range(m - 1):
                bf.append((0, i + 2, i + 1))
                bu.append([g((0, h * 0.5)), g(o[i + 1]), g(o[i])])
            bf.append((0, 1, m))
            bu.append([g((0, h * 0.5)), g(o[0]), g(o[-1])])
            self.add(Part(bv, bf, back[1], False, bu))
        if frame:  # voussoirs: a band following the arch, proud of the wall
            fr = []
            for i, (a, b) in enumerate(o):
                q0, q1 = V(*o[max(i - 1, 0)]), V(*o[min(i + 1, m - 1)])
                d = unit(q1 - q0)
                nrm = V(-d[1], d[0])
                q = V(a, b) + nrm * frame
                if b <= 1e-6:
                    q = V(a + math.copysign(frame, a), 0)
                fr.append(q)
            fv = [(cx + a, y - out, z0 + b) for a, b in o] + [(cx + a, y - out, z0 + b) for a, b in fr] + [(cx + a, y, z0 + b) for a, b in fr]
            ff, fr_ = [], []
            for i in range(m - 1):
                ff += [(i, m + i, m + i + 1, i + 1), (m + i, 2 * m + i, 2 * m + i + 1, m + i + 1)]
                fr_ += [roles[i % 2]] * 2
            fp = Part(fv, ff, fr_, False)
            for k, fc in enumerate(fp.f):
                if k % 2 == 0 and face_normal(fp, fc)[1] > 0:
                    fp.f[k] = fc[::-1]
            self.add(fp)
        return (cx - hw, cx + hw, z0, z0 + top)

    def panel(self, cx, z0, w, h, tile, role, y=0.0, out=0.03, st=(0, 1, 0, 1), border=None, b=0.06):
        """Something flat fixed to the wall."""
        self.quad([(cx - w / 2, y - out, z0), (cx + w / 2, y - out, z0), (cx + w / 2, y - out, z0 + h), (cx - w / 2, y - out, z0 + h)], tile, role, st)
        if border:
            for x in (-1, 1):
                self.box(b, out + 0.04, h + 2 * b, cx + x * (w / 2 + b / 2), y - out / 2, z0 - b, border)
            for z in (z0 - b, z0 + h):
                self.box(w, out + 0.04, b, cx, y - out / 2, z, border)
        return self

    def window(self, cx, z0, w, h, y=0.0, trim='trim', shutters=None, sill=True, head=None, role='glass', tile='grille'):
        """A window with its iron grille; head: a blind arch over it."""
        self.panel(cx, z0, w, h, tile, role, y, 0.025, (0, 1, 0, 1), trim, 0.07)
        if sill:
            self.box(w + 0.34, 0.18, 0.07, cx, y - 0.09, z0 - 0.13, trim)
        if shutters:
            for s in (-1, 1):
                x = cx + s * (w * 0.75 + 0.09)
                self.box(w * 0.5, 0.05, h, x, y - 0.04, z0, shutters)
                self.quad([(x - w / 4, y - 0.07, z0), (x + w / 4, y - 0.07, z0), (x + w / 4, y - 0.07, z0 + h), (x - w / 4, y - 0.07, z0 + h)], 'shutter', shutters, (0, 0.5, 0, 1))
        if head:
            o = arch('horseshoe', w * 0.96, w * 0.72, 8)[2:-2]
            pts = [(cx + a, y - 0.03, z0 + h + 0.08 + b - o[0][1]) for a, b in o]
            c = np.mean([pts[0], pts[-1]], 0)
            self.add(Part([c] + pts, [(0, i + 1, i) for i in range(1, len(pts))], head, False, [[tuv('zellige', 0.5, 0.2), tuv('zellige', 0.5 + (pts[i][0] - cx) / w, 0.2 + (pts[i][2] - c[2]) / w), tuv('zellige', 0.5 + (pts[i - 1][0] - cx) / w, 0.2 + (pts[i - 1][2] - c[2]) / w)] for i in range(1, len(pts))]))
            self.add(tube(pts, 0.035, 4, trim, smooth=False))
        return self

    # ---------- Trimmings ----------

    def canopy(self, cx, z, w, d, rise=0.45, y=0.0, role='accent', wood='wood', corbels=3, cell=1.2):
        """A little roof of glazed tiles on carved cedar corbels."""
        n = max(1, round(w / cell))
        for i in range(n):
            a, b = cx - w / 2 + w * i / n, cx - w / 2 + w * (i + 1) / n
            self.quad([(a, y - d, z), (b, y - d, z), (b, y, z + rise), (a, y, z + rise)], 'roof', role, (0, 1, 0, 0.75))
        self.quad([(cx + w / 2, y - d, z - 0.02), (cx - w / 2, y - d, z - 0.02), (cx - w / 2, y, z - 0.02), (cx + w / 2, y, z - 0.02)], 'planks', wood)
        self.box(w, 0.05, 0.12, cx, y - d + 0.02, z - 0.1, wood)
        for s in (-1, 1):
            x = cx + s * w / 2
            self.add(Part([(x, y - d, z), (x, y, z), (x, y, z + rise)], [(0, 1, 2) if s > 0 else (0, 2, 1)], role, False))
        for i in range(corbels):
            x = cx + (w - 0.3) * ((i / (corbels - 1) if corbels > 1 else 0.5) - 0.5)
            self.add(poly([(x - 0.05, y, z - 0.45), (x - 0.05, y, z - 0.02), (x - 0.05, y - d * 0.9, z - 0.02), (x - 0.05, y - d * 0.8, z - 0.14), (x - 0.05, y - d * 0.4, z - 0.2)], wood, 0.1, (1, 0, 0)))
        return self

    def merlons(self, x0, x1, z, y=0.15, d=0.3, w=0.55, h=0.7, role='wall', gap=0.45, stepped=True):
        """Stepped battlements."""
        n = max(1, int((x1 - x0 + gap) / (w + gap)))
        for i in range(n):
            x = x0 + (x1 - x0) * (i + 0.5) / n
            if stepped:
                q = [(-w / 2, 0), (w / 2, 0), (w / 2, h * 0.36), (w * 0.3, h * 0.36), (w * 0.3, h * 0.7), (w * 0.12, h * 0.7), (0, h), (-w * 0.12, h * 0.7), (-w * 0.3, h * 0.7), (-w * 0.3, h * 0.36), (-w / 2, h * 0.36)]
            else:
                q = [(-w / 2, 0), (w / 2, 0), (w / 2, h * 0.65), (0, h), (-w / 2, h * 0.65)]
            self.add(poly([(x + a, y + d / 2, z + b) for a, b in q], role, d, (0, -1, 0)))
        return self

    def bay(self, cx, z0, w, h, d, y=0.0, wood='wood', roof='accent', lit='lattice'):
        """A moucharabieh bay: turned-wood screens on three sides, so one can see out and not in."""
        k = max(1, round(w / 1.1))
        for i in range(k):
            a, b = cx - w / 2 + w * i / k, cx - w / 2 + w * (i + 1) / k
            self.quad([(a, y - d, z0), (b, y - d, z0), (b, y - d, z0 + h), (a, y - d, z0 + h)], 'lattice', lit, (0, 0.75, 0, 1))
        self.quad([(cx - w / 2, y, z0), (cx - w / 2, y - d, z0), (cx - w / 2, y - d, z0 + h), (cx - w / 2, y, z0 + h)], 'lattice', lit, (0, 0.5, 0, 1))
        self.quad([(cx + w / 2, y - d, z0), (cx + w / 2, y, z0), (cx + w / 2, y, z0 + h), (cx + w / 2, y - d, z0 + h)], 'lattice', lit, (0, 0.5, 0, 1))
        for i in range(k + 1):
            self.box(0.09, 0.09, h, cx - w / 2 + w * i / k, y - d, z0, wood)
        for z, hh in ((z0 - 0.16, 0.2), (z0 + h * 0.42, 0.08), (z0 + h, 0.16)):
            self.box(w + 0.16, d + 0.1, hh, cx, y - d / 2 + 0.01, z, wood)
        for i in range(3):
            x = cx + (w - 0.3) * (i / 2 - 0.5)
            self.add(poly([(x - 0.06, y, z0 - 0.75), (x - 0.06, y, z0 - 0.16), (x - 0.06, y - d, z0 - 0.16), (x - 0.06, y - d * 0.85, z0 - 0.32), (x - 0.06, y - d * 0.4, z0 - 0.42)], wood, 0.12, (1, 0, 0)))
        return self.canopy(cx, z0 + h + 0.16, w + 0.5, d + 0.3, 0.4, y, roof, wood, 0)

    def balcony(self, cx, z, w, d, y=0.0, slab='trim', iron='iron', bars=11, h=0.9):
        self.box(w, d, 0.12, cx, y - d / 2, z - 0.12, slab)
        for s in (-1, 1):
            self.add(poly([(cx + s * w * 0.36 - 0.07, y, z - 0.55), (cx + s * w * 0.36 - 0.07, y, z - 0.12), (cx + s * w * 0.36 - 0.07, y - d * 0.8, z - 0.12), (cx + s * w * 0.36 - 0.07, y - d * 0.35, z - 0.3)], slab, 0.14, (1, 0, 0)))
            self.box(0.04, d, 0.04, cx + s * w / 2, y - d / 2, z + h, iron)
            self.box(0.03, 0.03, h, cx + s * w / 2, y - d * 0.5, z, iron)
        self.box(w, 0.04, 0.05, cx, y - d, z + h, iron)
        self.box(w, 0.03, 0.03, cx, y - d, z + 0.1, iron)
        for i in range(bars):
            x = cx - w / 2 + w * i / (bars - 1)
            a, b = (x - 0.014, y - d, z), (x + 0.014, y - d, z)
            self.add(Part([a, b, (b[0], b[1], z + h), (a[0], a[1], z + h)], [(0, 1, 2, 3)], iron, False))
            if i < bars - 1:
                self.add(poly([(x + w / (bars - 1) / 2 + math.cos(t) * 0.06, y - d - 0.002, z + h * 0.55 + math.sin(t) * 0.1) for t in np.linspace(0, TAU, 5)[:-1]], iron))
        return self

    def lantern(self, x, y, z, s=1.0, metal='brass', glow='lampGlow'):
        """A pierced Moroccan lantern hanging from its point."""
        c = (x, y, z)
        return self.add(
            lathe([(0.006 * s, 0), (0.006 * s, -0.16 * s)], 4, metal, c, smooth=False),
            lathe([(0.01 * s, -0.14 * s), (0.05 * s, -0.2 * s), (0.12 * s, -0.27 * s)], 6, metal, c, cap1=False, smooth=False),
            lathe([(0.12 * s, -0.27 * s), (0.14 * s, -0.4 * s), (0.085 * s, -0.53 * s)], 6, glow, c, cap0=False, cap1=False, smooth=False),
            lathe([(0.087 * s, -0.53 * s), (0.04 * s, -0.58 * s), (0.005 * s, -0.66 * s)], 6, metal, c, cap0=False, smooth=False),
        )

    def bracket(self, x, z, y=0.0, d=0.45):
        self.add(tube([(x, y, z - 0.25), (x, y - d * 0.6, z - 0.05), (x, y - d, z)], 0.02, 4, 'iron', smooth=False), tube([(x, y, z), (x, y - d, z)], 0.018, 4, 'iron', smooth=False))
        return self.lantern(x, y - d, z)

    def pot(self, x, y, z, s=1.0, role='pot', plant='leaf', flower=None, seed=1):
        c = (x, y, z)
        self.add(lathe([(0.09 * s, 0), (0.14 * s, 0.2 * s), (0.16 * s, 0.21 * s), (0.16 * s, 0.25 * s), (0.001, 0.24 * s)], 8, role, c, smooth=False))
        return self.bush(x, y, z + 0.36 * s, 0.17 * s, plant, flower, seed)

    def bush(self, x, y, z, r, leaf='leaf', flower=None, seed=1, s=(1, 1, 1), n=None, m=None):
        """A clump of leaves, some of its facets in flower."""
        n, m = n or (11 if r > 0.28 else 7), m or (8 if r > 0.28 else 5)
        g = np.random.default_rng(seed)
        b = ball(r, (0, 0, 0), leaf, n, m, s)
        b.v = b.v * (0.86 + 0.32 * g.random((len(b.v), 1)))
        b.smooth = False
        if flower:
            b.role = [flower if g.random() < 0.42 else leaf for _ in b.f]
        return self.add(b.move(x, y, z))

    def rug(self, x, z1, w, h, tile='rugRed', y=0.0, out=0.06, st=None):
        """Hung over a rail, its foot swinging a little off the wall."""
        s = st or (0, 1, 0, 1)
        self.quad([(x - w / 2, y - out - 0.05, z1 - h), (x + w / 2, y - out - 0.05, z1 - h), (x + w / 2, y - out, z1), (x - w / 2, y - out, z1)], tile, 'rug', s)
        return self.add(tube([(x - w / 2 - 0.08, y - out + 0.02, z1), (x + w / 2 + 0.08, y - out + 0.02, z1)], 0.025, 4, 'wood', smooth=False))

    def shop(self, cx, z0, w, h, goods='babouches', y=0.0, depth=0.55, awning=True, counter='spice', role='goods', seed=0):
        """An open shop front: goods up the back wall and sides, a counter of heaped spices, an awning. Returns the
        hole it needs."""
        a, b, k = cx - w / 2, cx + w / 2, y + depth
        z1 = z0 + h
        self.quad([(a, k, z0), (b, k, z0), (b, k, z1), (a, k, z1)], goods, role)
        self.quad([(a, y, z0), (a, k, z0), (a, k, z1), (a, y, z1)], goods, role, (0, 0.28, 0, 1))
        self.quad([(b, k, z0), (b, y, z0), (b, y, z1), (b, k, z1)], goods, role, (0.7, 1, 0, 1))
        self.quad([(a, k, z1), (b, k, z1), (b, y, z1), (a, y, z1)], 'planks', 'wood')
        for s in (-1, 1):
            self.box(0.14, 0.14, h + 0.1, cx + s * (w / 2 + 0.05), y - 0.03, z0, 'wood')
        self.box(w + 0.34, 0.16, 0.2, cx, y - 0.04, z1, 'wood')
        if counter:
            self.box(w * 0.96, 0.5, 0.62, cx, y - 0.22, z0, 'wood')
            self.quad([(cx - w * 0.48, y - 0.475, z0), (cx + w * 0.48, y - 0.475, z0), (cx + w * 0.48, y - 0.475, z0 + 0.62), (cx - w * 0.48, y - 0.475, z0 + 0.62)], 'zellige', 'zellige', (0, 1, 0, 0.5))
        if counter == 'spice':
            n = 6
            for i in range(n):
                x = cx + w * 0.92 * ((i + 0.5) / n - 0.5)
                self.add(lathe([(0.1, 0), (0.15, 0.1), (0.15, 0.13)], 8, 'weave', (x, y - 0.24, z0 + 0.62), cap1=False, smooth=False), lathe([(0.145, 0.12), (0.05, 0.3), (0.001, 0.36)], 8, f'spice{(i + seed) % 5}', (x, y - 0.24, z0 + 0.62), cap0=False))
        elif counter == 'pots':
            for i in range(5):
                self.jar(cx + w * 0.9 * ((i + 0.5) / 5 - 0.5), y - 0.24, z0 + 0.62, 0.45 + 0.12 * (i % 2), i + seed)
        if awning:
            n = 8
            zz, dd = z1 + 0.3, 1.15
            for i in range(n):
                x0, x1 = cx + (w + 0.5) * (i / n - 0.5), cx + (w + 0.5) * ((i + 1) / n - 0.5)
                r = 'canvas' if i % 2 else 'canvas2'
                self.add(Part([(x0, y - dd, zz - 0.48), (x1, y - dd, zz - 0.48), (x1, y, zz), (x0, y, zz)], [(0, 1, 2, 3)], r, False), Part([(x0, y - dd, zz - 0.68), ((x0 + x1) / 2, y - dd, zz - 0.74), (x1, y - dd, zz - 0.68), (x1, y - dd, zz - 0.48), (x0, y - dd, zz - 0.48)], [(0, 1, 2, 3, 4)], r, False))
        return (a, b, z0, z1)

    def jar(self, x, y, z, h=0.6, seed=0, n=8):
        """Safi pottery."""
        k = seed % 4
        r = 'glaze%d' % (seed % 4)
        band = 'glazeBand'
        prof = [[(0.1, 0), (0.24, 0.35), (0.25, 0.5), (0.13, 0.78), (0.1, 0.86), (0.14, 1.0)], [(0.13, 0), (0.22, 0.2), (0.24, 0.45), (0.2, 0.62), (0.08, 0.8), (0.09, 1.0)], [(0.3, 0), (0.36, 0.14), (0.33, 0.2), (0.16, 0.62), (0.05, 0.86), (0.08, 1.0)], [(0.12, 0), (0.28, 0.5), (0.3, 0.62), (0.22, 0.8), (0.24, 1.0)]][k]
        return self.add(lathe([(a * h * 1.25, b * h) for a, b in prof], n, lambda i, j: band if i == 2 else r, (x, y, z)))

    def dish(self, x, y, z):
        """Every Moroccan roof has one."""
        self.add(tube([(x, y, z), (x, y, z + 0.6)], 0.025, 4, 'iron', smooth=False))
        return self.add(lathe([(0.38, 0.1), (0.25, 0.03), (0.001, 0)], 10, 'dish', cap0=False).rot('x', 60).move(x, y, z + 0.65))

    def laundry(self, x0, x1, y, z, seed=0):
        cols = ['canvas', 'robeA', 'robeB', 'trim', 'robeC']
        for x in (x0, x1):
            self.box(0.05, 0.05, 1.2, x, y, z, 'wood')
        self.box(x1 - x0, 0.012, 0.012, (x0 + x1) / 2, y, z + 1.12, 'trim')
        k = int((x1 - x0) / 0.55)
        for i in range(k):
            x = x0 + (x1 - x0) * (i + 0.5) / k
            h = 0.5 + 0.35 * ((i * 7 + seed) % 3) / 2
            self.add(Part([(x - 0.2, y - 0.04, z + 1.12 - h), (x + 0.2, y - 0.02, z + 1.12 - h), (x + 0.2, y, z + 1.12), (x - 0.2, y, z + 1.12)], [(0, 1, 2, 3)], cols[(i + seed) % 5], False))
        return self

    # ---------- Out ----------

    def finish(self, name, dist=1.1, strength=0.85, rays=40, ground=True, floor=0.3):
        aos = bake_ao(self.parts, dist, rays, strength, ground, floor)
        m = pack(self.parts, aos)
        print(name, 'tris', m['tris'], 'KB', len(str(m)) // 1024, flush=True)
        return m, aos
