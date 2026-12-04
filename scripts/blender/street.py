"""The people of the street, each one mesh with its movement baked in as poses (src/game/three/morocco/street.ts):
an old man in a striped djellaba with a cane, a woman with her basket, a boy in the Atlas Lions' red, a Sahrawi in a blue
gandoura, the guerrab (water seller) ringing his bell, a Gnawa musician, two friends over mint tea, the cart driver
and the moped with its djellaba-clad rider.

  blender -b --python scripts/blender/street.py -- [--preview DIR] [--only NAME,NAME]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from people import *  # noqa: E402,F403

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
POSES = 8
COLORS = {
    'robe': '#E9DCC0', 'stripe': '#7A5638', 'trim': '#F6EBD2', 'inner': '#6B5140', 'skin': '#B57B50', 'hair': '#EDE7DC', 'pupil': '#1C1512', 'eyeWhite': '#F7F3EA', 'lip': '#7E4234',
    'shoe': '#E8B73A', 'sole': '#7A4E28', 'cap': '#F4EFE2', 'capTrim': '#2F7D5B', 'wood': '#7B4A26', 'scarf': '#D9577A', 'straw': '#D9B36A', 'mint': '#3F8F45', 'bread': '#D79A50',
    'shirt': '#C1272D', 'shorts': '#1F6B43', 'green': '#0E7A43', 'white': '#FFFFFF', 'brass': '#E5B53C', 'leather': '#5A3420', 'red': '#C8202F', 'tassel': '#F2B632', 'blue': '#2458B8',
    'silver': '#D9DEE2', 'tea': '#C88A2A', 'body': '#1F8A86', 'dark': '#22201F', 'lamp': '#FFF2B8', 'chrome': '#C4C9CE', 'black': '#17151A', 'robe2': '#4E6A57', 'stripe2': '#2D4034',
}


def walk(stride, bob=0.018, lift=0.11, arms=24, lean=3, stance=0.62):
    """stride: metres per cycle (the speeds in props.ts follow from it, so no foot slides)."""
    h = stride * stance / 2
    foot = [(0.0, h, 0.085, -16), (0.08, h - stride * 0.08, 0.08, 0), (0.34, h - stride * 0.34, 0.08, 0), (0.5, h - stride * 0.5, 0.095, 14), (stance, -h, 0.15, 42), (0.74, -h * 0.55, 0.08 + lift, 34), (0.87, h * 0.5, 0.08 + lift * 0.8, 2), (0.95, h * 1.02, 0.115, -14)]

    def f(p):
        s = {}
        for side, sx, off in (('L', -1, 0.0), ('R', 1, 0.5)):
            y, z, toe = spline(foot, (p - off) % 1)
            s['leg' + side] = {'to': (sx * 0.085, -y, z), 'foot': toe}
        a = TAU * p
        s['pel'] = (0.018 * math.sin(a), 0, -0.035 - bob * math.cos(2 * a))
        s['pelR'] = (lean, 7 * math.cos(a), 2.5 * math.sin(a))
        s['spine'] = (lean, -15 * math.cos(a), -3 * math.sin(a))
        s['head'] = (-lean * 1.4, 8 * math.cos(a), 0)
        for side, g in (('L', 1), ('R', -1)):
            sw = -g * math.cos(a - 0.15)
            s['arm' + side] = (3 + arms * sw, 13, 20 + 9 * sw, 0)
        return s
    return f


# ---------- Things people wear and carry ----------

def wrapped(role, zs, open_, r=0.165, n=18, back=lambda z: 0.0, trim=None):
    """Cloth round the head, open at the face: a hijab, a hood."""
    rings = []
    for z in zs:
        k = (z - 1.7) / 0.175
        q = r * math.sqrt(max(0.0, 1 - k * k)) if z > 1.7 else r * (1 - 0.22 * ss(1.7, 1.5, z))
        o = rad(open_(z))
        a = np.linspace(o, TAU - o, n)
        pts = ring((0, 0.004, z), max(q, 1e-3), max(q * 1.04, 1e-3), angles=a)
        pts[:, 1] += back(z) * np.clip(-np.cos(a), 0, 1)
        rings.append(pts)
    p = loft(rings, lambda i, j: trim if trim and j in (0, n - 2) else role, False, False, closed=False)
    f = p.f[n // 2]
    if np.dot(face_normal(p, f), p.v[list(f)].mean(0) - V(0, 0, 1.68)) < 0:
        p.flip()
    return p


def hijab(role='scarf'):
    neck = lambda q: (lambda t: {'head': t, 'neck': 1 - t})(ss(1.46, 1.58, q[2]))
    top = wrapped(role, [1.49, 1.55, 1.62, 1.7, 1.78, 1.835, 1.865, 1.8745], lambda z: 50 if z < 1.74 else 50 - 48 * ss(1.74, 1.8, z)).bind(neck)
    chin = loft([ring((0, -0.01, 1.43), 0.105, 0.105, 14), ring((0, -0.015, 1.5), 0.112, 0.128, 14), ring((0, -0.012, 1.545), 0.126, 0.15, 14)], role, False, False).bind(neck)
    cape = loft([ring((0, 0, z), rx, ry, 18) for z, rx, ry in ((1.27, 0.242, 0.185), (1.33, 0.24, 0.175), (1.4, 0.215, 0.15), (1.455, 0.14, 0.12), (1.5, 0.1, 0.1))], role, False, False)
    return [top, chin, cape.bind('chest')]


def hood_up(role='robe', trim='trim'):
    """The qob pulled over the head against the sun, its point standing up behind."""
    h = wrapped(role, [1.44, 1.52, 1.62, 1.72, 1.8, 1.86, 1.885], lambda z: 56 if z < 1.74 else 56 - 50 * ss(1.74, 1.87, z), 0.185, 18, lambda z: 0.05 * ss(1.55, 1.8, z), trim)
    tip = lathe([(0.1, 0), (0.07, 0.06), (0.03, 0.13), (0.002, 0.2)], 10, role).rot('x', -38).move(0, 0.075, 1.825)
    return [h.bind(lambda q: (lambda t: {'head': t, 'chest': 1 - t})(ss(1.45, 1.6, q[2]))), tip.bind('head')]


def taqiyah(role='cap', trim='capTrim'):
    return [lathe([(0.156, 0), (0.158, 0.05), (0.15, 0.085), (0.11, 0.118), (0.04, 0.13), (0.001, 0.131)], 16, lambda i, j: trim if i == 0 and j % 2 else role, cap0=False).move(0, 0.006, 1.752).bind('head')]


def chech(role='scarf', veil=True):
    """Metres of cotton wound round the head, the end over the shoulder."""
    out = []
    for z, r, t, tilt in ((1.755, 0.152, 0.036, 9), (1.8, 0.146, 0.04, -8), (1.84, 0.122, 0.04, 5)):
        rings = [ring((r * math.sin(a), -r * 1.04 * math.cos(a), 0), t * 0.85, t, 6, R=frame_along((math.cos(a), math.sin(a), 0))) for a in np.linspace(0, TAU, 12)]
        out.append(loft(rings, role, False, False).rot('x', tilt).rot('y', tilt * 0.8).move(0, 0.006, z).bind('head'))
    out.append(ball(0.12, (0, 0, 0), role, 12, 6, (1, 1, 0.5)).move(0, 0.006, 1.845).bind('head'))
    roll = [ring((0.115 * math.sin(a), -0.115 * math.cos(a), 1.475), 0.042, 0.045, 7, R=frame_along((math.cos(a), math.sin(a), 0))) for a in np.linspace(0, TAU, 13)]
    out.append(loft(roll, role, False, False).bind(lambda q: {'chest': 0.5, 'neck': 0.5}))
    if veil:
        out.append(loft([ring((0, 0, z), 0.13 * k, 0.163 * k, angles=np.linspace(rad(-88), rad(88), 9)) for z, k in ((1.48, 0.9), (1.56, 1.02), (1.635, 1.1))], role, False, False, closed=False).bind('head'))
    out.append(tube([(0.1, -0.1, 1.46), (0.14, -0.17, 1.36), (0.13, -0.185, 1.2), (0.135, -0.18, 1.08)], [0.03, 0.045, 0.05, 0.055], 7, role, flat=0.35, up=(0, -1, 0)).bind('chest'))
    return out


def grip(side):
    """Where a thing held in this hand sits at rest."""
    sh, d = arm_frame(-1 if side == 'L' else 1)
    return sh + d * (UPPER + FORE + 0.075)


def sash(sx, role, width, drop=0.5):
    """A strap from one shoulder across the chest."""
    pts = []
    for t in np.linspace(0, 1, 8):
        x, z = sx * (0.14 - 0.3 * t), 1.41 - drop * t
        rx, ry = robe_radius(z)
        pts.append(V(x, -ry * math.sqrt(max(0.05, 1 - (x / rx) ** 2)) - 0.012, z))
    return pts, tube(pts, width, 5, role, flat=0.45, up=(0, -1, 0))


def person(hem=0.12, role='robe', stripe='stripe', trim='trim', stripes=8, head='cap', hair='hair', beard=None, moustache=None, flare=1.0, width=1.0, cuff=0.115, sleeve=0.9, hood=True, tris=300, nose=1.0):
    segs = 4 if hem < 0.3 else 2
    parts = [make_head(tris=int(tris * 0.8), nose=nose)] + make_face(hair, beard=beard, moustache=moustache, fine=False)
    parts.append(make_robe(hem, segs, role, stripe, trim, n=stripes * 2, stripes=stripes, rows=[z for z in (hem, hem + 0.035, 0.3, 0.5, 0.72, 0.94, 1.1, 1.25, 1.36, 1.43, 1.475) if z in (hem, hem + 0.035) or z > hem + 0.07], placket=1.1, flare=flare, width=width))
    for s in 'LR':
        parts += [make_sleeve(s, role, trim, cuff=cuff, length=sleeve, n=8, stripe=stripe), make_hand(s, tris=50)]
        if sleeve < 0.85:
            parts.append(make_forearm(s))
        parts.append(make_leg(s, n=8)[1])
        parts += make_babouche(s, n=6, heel=(5, 3))
    if head == 'cap':
        parts += taqiyah() + [make_hair(hair, 1.66, 1.02)]
    elif head == 'hijab':
        parts += hijab()
    elif head == 'hood':
        parts += hood_up(role, trim)
    elif head == 'none':
        parts.append(make_hair(hair, 1.64, 1.04))
    elif head in ('chech', 'chechOpen'):
        parts += chech(veil=head == 'chech')
    if hood and head != 'hood':
        parts += make_hood(role, trim, tassel=stripe, n=10)
    return parts, segs


def bake(parts, segs, fn, wind=0.0, prop=None, place=None, size=1.0, after=None):
    """The parts in every pose. prop: (bone, point) that 'prop' hangs from, turned by after(p, R) in the world."""
    B = skeleton(segs)
    if prop:
        B['prop'] = prop
    out = []
    for k in range(POSES):
        p = k / POSES
        R, P = solve(fn(p), segs, wind)
        R['prop'] = np.eye(3)
        if after:
            after(p, R)
        vs = [v * size for v in skin(parts, R, P, B)]
        if place:
            x, y, turn = place
            vs = [v @ rotm('z', rad(turn)).T + V(x, y, 0) for v in vs]
        out.append(vs)
    return out


def posed(parts, vs):
    out = []
    for p, v in zip(parts, vs):
        c = p.copy()
        c.v, c.w = np.array(v), None
        out.append(c)
    return out


# ---------- The cast ----------

def elder():
    parts, segs = person(beard='long', head='cap', stripes=12)
    g = grip('R')
    cane = [tube([g + V(0, 0, 0.1), g + V(0, 0, -0.82)], [0.016, 0.012], 6, 'wood'), tube([g + V(0, 0.07, 0.1), g + V(0, 0.03, 0.135), g + V(0, -0.03, 0.12), g + V(0, -0.02, 0.06)], 0.017, 6, 'wood')]
    parts += [c.bind('prop') for c in cane]
    w = walk(1.04, 0.012, 0.07, 14, 7)

    def f(p):
        s = w(p)
        q = (p + 0.02) % 1  # the cane goes down with the L foot and is carried forward while that one is in the air
        y = np.interp(q, [0, 0.62, 0.82, 1], [0.34, -0.3, 0.1, 0.34])
        z = np.interp(q, [0, 0.62, 0.8, 1], [0.8, 0.8, 0.88, 0.8])
        s['armR'] = {'to': (0.27, -0.12 - y * 0.75, z), 'pole': (0.7, 0.6, -0.3), 'in': 'world'}
        return s

    def after(p, R):
        R['prop'] = rotm('x', rad(float(np.interp((p + 0.02) % 1, [0, 0.62, 0.82, 1], [-7, 12, 4, -7]))))
    return parts, bake(parts, segs, f, 0.05, ('handR', tuple(g)), after=after)


def woman():
    parts, segs = person(head='hijab', hair='pupil', stripes=8, flare=1.06, width=0.94, hood=False, nose=0.7)
    for k in range(5):
        z = 1.2 - k * 0.07
        parts.append(ball(0.012, (0, -robe_radius(z)[1] * 0.94 - 0.005, z), 'trim', 5, 4).bind(body_weights(segs)))
    g = grip('L')
    c = g + V(0, 0, -0.3)
    b = [lathe([(0.1, -0.12), (0.17, -0.02), (0.18, 0.09)], 10, lambda i, j: 'straw' if (i + j) % 2 else 'trim', c, cap1=False, smooth=False), lathe([(0.17, 0.05), (0.001, 0.06)], 10, 'inner', c, cap0=False, cap1=False)]
    b.append(tube([c + V(0, -0.16, 0.08), c + V(0, -0.11, 0.25), c + V(0, 0, 0.31), c + V(0, 0.11, 0.25), c + V(0, 0.16, 0.08)], 0.011, 5, 'leather'))
    for k, (x, y) in enumerate(((0.05, 0.05), (-0.06, 0.02), (0.0, -0.08))):
        b.append(ball(0.075, (0, 0, 0), 'mint', 7, 5, (1, 1, 1.3)).move(*(c + V(x, y, 0.1 + 0.02 * k))))
    b.append(lathe([(0.1, -0.02), (0.11, 0), (0.1, 0.022), (0.001, 0.035)], 10, 'bread').rot('x', 62).move(*(c + V(0.02, 0.09, 0.12))))
    parts += [q.bind('prop') for q in b]
    w = walk(1.17, 0.015, 0.08, 20, 2)

    def f(p):
        s = w(p)
        s['armL'] = (-8 - 7 * math.cos(TAU * p), 20, 8, 0)
        return s

    def after(p, R):
        R['prop'] = rotm('x', rad(6 * math.cos(TAU * p - 0.8)))
    return parts, bake(parts, segs, f, 0.05, ('handL', tuple(g)), after=after)


def boy():
    segs = 2
    parts = [make_head(tris=300, nose=0.7)] + make_face('hair', brow=0.7, fine=False)
    parts.append(make_hair('hair', 1.66, 1.05))
    parts.append(lathe([(0.158, 0), (0.152, 0.06), (0.11, 0.115), (0.001, 0.135)], 14, 'hair', cap0=False).move(0, 0.012, 1.755).bind('head'))
    parts.append(make_robe(0.84, segs, 'shirt', 'shirt', 'green', n=20, stripes=10, width=0.9, placket=9, folds=0))
    w = body_weights(segs)
    parts.append(decal(khatam(0.06), 'green', 1.22, False, 0.004, w, width=0.9))
    for x in (-0.05, 0.05):
        parts.append(decal([(x - 0.032, -0.09), (x + 0.032, -0.09), (x + 0.032, 0.09), (x - 0.032, 0.09)], 'white', 1.15, True, 0.004, w, width=0.9))
    for s, sx in (('L', -1), ('R', 1)):
        parts += [make_sleeve(s, 'shirt', 'green', 'inner', cuff=0.08, length=0.42, n=10, r0=0.075), make_forearm(s), make_hand(s, tris=80)]
        sh, d = arm_frame(sx)
        parts.append(tube([sh + d * 0.1, sh + d * (UPPER + 0.07)], [0.045, 0.043], 8, 'skin').bind('upperArm' + s))
        x = sx * 0.095
        leg = loft([ring((x, 0, z), r, r * 1.04, 10) for z, r in ((0.95, 0.07), (0.88, 0.092), (0.7, 0.1), (0.56, 0.102))], 'shorts', True, True)
        parts.append(leg.bind(lambda q, s=s: {'pelvis': 0.5 * ss(0.84, 0.94, q[2]), 'thigh' + s: 1 - 0.5 * ss(0.84, 0.94, q[2])}))
        parts.append(tube([(x, 0, 0.66), (x, -0.01, 0.5), (x, 0.012, 0.36), (x, 0, 0.1)], [0.062, 0.052, 0.054, 0.036], 8, lambda i, j: 'white' if i == 2 else 'skin').bind(lambda q, s=s: (lambda k: {'thigh' + s: 1 - k, 'shin' + s: k})(ss(0.58, 0.42, q[2]))))
        parts += make_babouche(s, 'shoe', 'white', 'shoe', 0.88, 8)
    for p in parts[1:]:  # a child's bigger head
        if all(x.get('head', 0) > 0.99 for x in p.w):
            p.v = (p.v - V(0, 0, 1.5)) * 1.16 + V(0, 0, 1.5)
    parts[0].v = np.array([(v - V(0, 0, 1.5)) * (1 + 0.16 * ss(1.5, 1.58, v[2])) + V(0, 0, 1.5) for v in parts[0].v])
    # A football tucked under one arm.
    g = grip('R') + V(-0.02, -0.02, 0.02)
    parts.append(ball(0.125, (0, 0, 0), 'white', 10, 7).move(*g).bind('prop'))
    for k in range(7):
        a = TAU * k / 7
        d = unit(V(math.cos(a), math.sin(a), 0.9 * math.cos(k * 2.4)))
        F = frame_along(d)
        parts.append(poly([g + d * 0.128 + F @ V(math.cos(TAU * q / 5) * 0.035, math.sin(TAU * q / 5) * 0.035, 0) for q in range(5)], 'black').bind('prop'))
    stride = walk(1.55, 0.025, 0.14, 34, 4)

    def f(p):
        s = stride(p)
        s['armR'] = (8, 24, 62, 0)
        return s
    return parts, bake(parts, segs, f, 0.0, ('forearmR', tuple(g)), size=0.74)


def sahrawi():
    parts, segs = person(role='blue', stripe='blue', trim='tassel', head='chech', hair='pupil', stripes=8, flare=1.16, width=1.1, cuff=0.2, sleeve=0.82, hood=False)
    return parts, bake(parts, segs, walk(1.3, 0.016, 0.09, 26, 1), 0.22)


def guerrab():
    """The water seller: scarlet coat, hat hung with tassels, brass cups on his chest, a goatskin and a bell."""
    parts, segs = person(0.5, 'red', 'red', 'tassel', head='none', hair='pupil', moustache=True, stripes=8, hood=False, sleeve=0.86)

    def hat_role(i, j):
        return ('tassel', 'capTrim')[j % 2] if i < 2 else ('red', 'straw')[i % 2]
    parts += [lathe([(0.3, -0.035), (0.29, -0.02), (0.15, 0.035), (0.135, 0.09), (0.07, 0.17), (0.001, 0.195)], 16, hat_role).move(0, 0, 1.8).bind('head'), ball(0.035, (0, 0, 2.0), 'tassel', 7, 5).bind('head')]
    for k in range(16):
        a = TAU * k / 16
        parts.append(lathe([(0.007, 0), (0.019, -0.05), (0.001, -0.055)], 5, ('tassel', 'capTrim', 'blue', 'red')[k % 4], (0.29 * math.sin(a), -0.29 * math.cos(a), 1.77)).bind('head'))
    w = body_weights(segs)
    for sx in (-1, 1):
        parts.append(sash(sx, 'leather', 0.021)[1].bind(w))
    for k in range(7):
        x, z = -0.12 + 0.24 * ((k * 3) % 7) / 6, 1.3 - 0.052 * k
        parts.append(lathe([(0.012, 0), (0.042, 0.012), (0.05, 0.05), (0.04, 0.05), (0.03, 0.02)], 9, 'brass').rot('x', 90).move(x, -robe_radius(z)[1] - 0.01, z).bind(w))
    bag = fuse([ball(0.15, (0, 0, 0), n=10, m=8, s=(0.75, 1.25, 1)), tube([(0, -0.14, 0.04), (0, -0.28, 0.12)], [0.06, 0.025], 8)], 0.02, 3, 150, 'leather')
    parts.append(bag.move(-0.33, 0.02, 0.98).bind('pelvis'))
    for s in 'LR':
        parts.append(make_leg(s, 'white', 'white', n=8, bottom=0.24)[0])
    g = grip('R')
    parts += [tube([g + V(0, 0, 0.03), g + V(0, 0, -0.06)], 0.013, 5, 'wood').bind('prop'), lathe([(0.018, -0.05), (0.04, -0.09), (0.048, -0.15), (0.068, -0.19), (0.001, -0.17)], 9, 'brass', tuple(g)).bind('prop')]
    g2 = grip('L')
    parts.append(lathe([(0.025, -0.02), (0.052, 0.0), (0.062, 0.05), (0.05, 0.05), (0.001, 0.01)], 10, 'brass', tuple(g2 + V(0, -0.02, 0.03))).bind('handL'))

    def f(p):
        a = TAU * p
        r = math.sin(a * 2)
        return {'pel': (0.02 * math.sin(a), 0, -0.02), 'pelR': (0, 8 * math.sin(a), 2 * math.sin(a)), 'spine': (2, 4 * math.sin(a), -3 * math.sin(a)), 'head': (0, 14 * math.sin(a), 0),
                'legL': {'to': (-0.13, -0.05, 0.08)}, 'legR': {'to': (0.13, 0.05, 0.08)},
                'armR': {'to': (0.34 + 0.03 * r, -0.28, 1.36 + 0.06 * r), 'pole': (0.7, 0.4, -0.7), 'in': 'chest'},
                'armL': {'to': (-0.24, -0.4, 1.08 + 0.015 * math.sin(a)), 'pole': (-0.6, 0.5, -0.6), 'in': 'chest'}}

    def after(p, R):
        R['prop'] = rotm('y', rad(34 * math.sin(TAU * p * 2 + 0.7)))
    return parts, bake(parts, segs, f, 0.0, ('handR', tuple(g)), after=after)


def gnawa():
    """A Gnawa dancer: cowrie-sewn coat, iron qraqeb in both hands, the long tassel of his cap whirling."""
    parts, segs = person(0.5, 'blue', 'red', 'tassel', head='none', hair='pupil', stripes=8, hood=False, sleeve=0.9, flare=1.2)
    w = body_weights(segs)
    cap = lathe([(0.157, 0), (0.16, 0.05), (0.13, 0.12), (0.06, 0.165), (0.001, 0.175)], 14, lambda i, j: 'white' if i == 1 and j % 2 else 'red' if i < 2 else 'black', cap0=False).move(0, 0.006, 1.76)
    parts += [cap.bind('head'), tube([(0, 0.045, 1.94), (0, 0.17, 1.97), (0, 0.36, 1.96)], [0.008, 0.008, 0.007], 5, 'black').bind('tassel'), tube([(0, 0.35, 1.96), (0, 0.5, 1.95)], [0.016, 0.036], 6, 'tassel').bind('tassel')]
    for s in (-1, 1):
        pts, strap = sash(s, 'red', 0.026)
        parts.append(strap.bind(w))
        for q in pts:
            parts.append(ball(0.016, (0, 0, 0), 'white', 5, 4, (1, 0.7, 1.2)).move(*(q + V(0, -0.012, 0))).bind(w))
    for s in 'LR':
        parts.append(make_leg(s, 'white', 'white', n=8, bottom=0.2)[0])
        g = grip(s)
        for k in (-1, 1):
            q = [ball(0.052, (0, 0, 0), 'silver', 8, 5, (0.3, 1, 1)).move(*(g + V(k * 0.028, -0.02, dz))) for dz in (-0.09, 0.07)]
            q.append(box(0.016, 0.03, 0.1, tuple(g + V(k * 0.028, -0.02, -0.01)), 'silver'))
            parts += [x.bind('hand' + s) for x in q]

    def f(p):
        a = TAU * p
        st = math.sin(a)
        d = {'pel': (0.07 * st, 0, -0.1 + 0.06 * abs(st)), 'pelR': (6, 14 * st, -5 * st), 'spine': (10, -16 * st, 8 * st), 'head': (-4, 0, 9 * math.sin(a + 0.5)),
             'legL': {'to': (-0.16, -0.06 - 0.08 * max(0, st), 0.08 + 0.2 * max(0, st)), 'foot': 18 * max(0, st), 'pole': (-0.4, -1, 0)},
             'legR': {'to': (0.16, -0.06 - 0.08 * max(0, -st), 0.08 + 0.2 * max(0, -st)), 'foot': 18 * max(0, -st), 'pole': (0.4, -1, 0)}}
        for s, sx in (('L', -1), ('R', 1)):
            d['arm' + s] = {'to': (sx * 0.3, -0.34, 1.26 + 0.09 * math.sin(a * 2 + sx * 0.6)), 'pole': (sx * 0.8, 0.3, -0.5), 'in': 'chest'}
        return d

    def after(p, R):
        R['tassel'] = rotm('z', TAU * p) @ rotm('x', rad(-4))
    return parts, bake(parts, segs, f, 0.0, after=after)


def stool(h=0.4):
    return [lathe([(0.17, 0), (0.19, 0.05), (0.15, h / 2), (0.19, h - 0.05), (0.18, h), (0.001, h + 0.01)], 10, lambda i, j: 'straw' if (i + j) % 3 else 'capTrim')]


def seat_pose(seat, reach, lean=4, look=0, feet=0.34, over=None):
    d = {'pel': (0, 0, seat + 0.09 - HIP), 'pelR': (-4 + lean, 0, 0), 'spine': (6, 0, 0), 'head': (2, look, 0)}
    for s, sx in (('L', -1), ('R', 1)):
        d['leg' + s] = {'to': (sx * 0.14, -feet, 0.08), 'pole': (sx * 0.25, -1, 0.6)}
        d['arm' + s] = {'to': (sx * 0.15, -reach, seat + 0.24), 'pole': (sx * 0.8, 0.3, -0.4), 'in': 'world'}
    d.update(over or {})
    return d


def tea():
    """Two friends at a brass tray on the pavement; one pours from as high as he can, the other drinks."""
    everything, poses = [], [[] for _ in range(POSES)]

    def add(parts, frames):
        everything.extend(posed(parts, frames[0]))
        for k in range(POSES):
            poses[k].extend(frames[k])

    parts, segs = person(beard='short', head='cap', stripes=12, tris=260)
    g = grip('R')
    pot = [lathe([(0.05, -0.1), (0.085, -0.07), (0.075, 0.0), (0.04, 0.04), (0.045, 0.05), (0.02, 0.085), (0.012, 0.11), (0.001, 0.12)], 10, 'silver', tuple(g + V(0, -0.1, 0))), tube([g + V(0, -0.17, -0.06), g + V(0, -0.23, -0.01), g + V(0, -0.27, 0.05)], [0.022, 0.014, 0.01], 6, 'silver'), tube([g + V(0, -0.03, 0.03), g + V(0, 0.03, 0.02), g + V(0, 0.02, -0.05), g + V(0, -0.04, -0.06)], 0.011, 5, 'silver')]
    parts += [q.bind('prop') for q in pot]
    up = lambda p: ss(0.05, 0.35, p) * ss(0.95, 0.65, p)

    def pour(p):
        k = up(p)
        return seat_pose(0.42, 0.28, 8, 8, over={'armR': {'to': (0.12, -0.5 + 0.06 * k, 0.86 + 0.42 * k), 'pole': (0.9, 0.2, -0.3), 'in': 'world'}, 'head': (6 - 12 * k, 0, 0)})

    def tilt(p, R):
        R['prop'] = rotm('x', rad(16 + 42 * up(p)))
    add(parts, bake(parts, segs, pour, 0, ('handR', tuple(g)), place=(-0.72, 0.0, 90), after=tilt))

    parts, segs = person(role='robe2', stripe='stripe2', head='hood', hair='pupil', moustache=True, stripes=10, tris=260)
    glass = lathe([(0.022, -0.045), (0.027, 0.045), (0.001, 0.03)], 7, lambda i, j: 'mint' if i == 1 else 'tea', tuple(g + V(0, -0.02, 0.02)))
    parts.append(glass.bind('prop'))

    def drink(p):
        k = ss(0.5, 0.66, p) * ss(1.0, 0.86, p)
        return seat_pose(0.42, 0.26, 3, -6, over={'armR': {'to': (0.18 - 0.12 * k, -0.36 + 0.1 * k, 0.8 + 0.31 * k), 'pole': (0.9, 0.2, -0.4), 'in': 'world'}, 'head': (4 - 14 * k, 0, 0)})
    add(parts, bake(parts, segs, drink, 0, ('handR', tuple(g)), place=(0.72, 0.05, -90)))

    still = [q.move(-0.72, 0, 0) for q in stool()] + [q.move(0.72, 0.05, 0) for q in stool()]
    still += [lathe([(0.2, 0.0), (0.16, 0.04), (0.05, 0.18), (0.06, 0.3), (0.2, 0.36), (0.21, 0.4)], 8, 'wood', smooth=False), lathe([(0.3, 0.4), (0.33, 0.43), (0.3, 0.42), (0.001, 0.42)], 16, 'brass')]
    for k in range(5):
        a = TAU * k / 5 + 0.4
        still.append(lathe([(0.02, 0.42), (0.026, 0.51), (0.001, 0.495)], 6, lambda i, j: 'mint' if i == 1 else 'tea', (0.19 * math.cos(a), 0.19 * math.sin(a), 0)))
    still.append(ball(0.07, (0, 0, 0), 'mint', 7, 5).move(0, 0.02, 0.48))
    add(still, [[p.v for p in still]] * POSES)
    return everything, poses


def driver():
    """On the cart's bench; the origin is where he sits."""
    parts, segs = person(beard='short', head='chechOpen', stripes=12, hood=False)

    def f(p):
        a = TAU * p
        return seat_pose(0.0, 0.42, 6, 0, 0.36, {'floor': -0.5, 'spine': (8 + 2 * math.sin(a), 0, 2.5 * math.sin(a)), 'legL': {'to': (-0.15, -0.38, -0.3), 'pole': (-0.2, -1, 0.7)}, 'legR': {'to': (0.15, -0.38, -0.3), 'pole': (0.2, -1, 0.7)}})
    # Up on the bench the street is far below, so the robe may hang under the seat.
    return parts, bake(parts, segs, f)


def scooter():
    """The medina's moped, its rider's djellaba tucked under him, bread and mint on the rack."""
    parts, segs = person(0.5, head='cap', hair='pupil', moustache=True, stripes=10)
    for s in 'LR':
        parts.append(make_leg(s, 'white', 'white', n=8)[0])
    spec = {'pel': (0, 0.28, 0.93 + 0.09 - HIP), 'pelR': (6, 0, 0), 'spine': (8, 0, 0), 'head': (-10, 0, 0), 'hood': -10}
    for s, sx in (('L', -1), ('R', 1)):
        spec['leg' + s] = {'to': (sx * 0.16, -0.14, 0.47), 'pole': (sx * 0.5, -1, 0.5)}
        spec['arm' + s] = {'to': (sx * 0.3, -0.29, 1.24), 'pole': (sx * 0.8, 0.3, -0.4), 'in': 'world'}
    R, P = solve(spec, segs, 0.35)
    out = posed(parts, skin(parts, R, P, skeleton(segs)))
    for y in (-0.62, 0.6):
        tyre = [ring((0.0, y - 0.21 * math.cos(a), 0.25 + 0.21 * math.sin(a)), 0.045, 0.045, 6, R=frame_along((0, math.sin(a), math.cos(a)), (1, 0, 0))) for a in np.linspace(0, TAU, 15)]
        out += [loft(tyre, 'dark', False, False), lathe([(0.17, -0.02), (0.17, 0.02)], 10, 'chrome', smooth=False).rot('y', 90).move(0, y, 0.25), lathe([(0.05, -0.05), (0.05, 0.05)], 8, 'dark').rot('y', 90).move(0, y, 0.25)]
    tail = [(0.7, 0.62), (0.66, 0.78), (0.3, 0.86), (0.02, 0.82), (0.0, 0.5), (0.2, 0.38), (0.55, 0.42)]
    mid = np.mean(tail, 0)
    out.append(loft([np.array([(x, mid[0] + (y - mid[0]) * k, mid[1] + (z - mid[1]) * k) for y, z in tail]) for x, k in ((-0.2, 0.8), (-0.16, 1), (0.16, 1), (0.2, 0.8))], 'body'))
    out += [
        box(0.3, 0.72, 0.07, (0, -0.16, 0.38), 'dark', 0.02),
        box(0.36, 0.07, 0.62, (0, 0, 0), 'body', 0.03).rot('x', 14).move(0, -0.47, 0.75),
        box(0.18, 0.36, 0.05, (0, -0.62, 0.53), 'body', 0.02),
        tube([(0, -0.62, 0.27), (0, -0.46, 0.98), (0, -0.42, 1.18)], 0.028, 6, 'chrome'),
        tube([(-0.34, -0.33, 1.2), (-0.12, -0.43, 1.2), (0.12, -0.43, 1.2), (0.34, -0.33, 1.2)], 0.02, 6, 'dark'),
        ball(0.085, (0, 0, 0), 'lamp', 10, 6, (1, 0.7, 1)).move(0, -0.53, 1.08),
        box(0.26, 0.6, 0.08, (0, 0.3, 0.89), 'dark', 0.03),
        box(0.34, 0.3, 0.26, (0, 0.72, 1.0), 'wood', 0.015),
        ball(0.09, (0, 0, 0), 'mint', 7, 5, (1, 1, 1.3)).move(0.1, 0.8, 1.18),
    ]
    for k in range(4):
        out.append(lathe([(0.1, -0.02), (0.112, 0.0), (0.1, 0.022), (0.001, 0.034)], 9, 'bread').rot('x', 70 + 8 * k).move(-0.06, 0.62 + 0.05 * k, 1.16))
    return out, None


CAST = {'ELDER': elder, 'WOMAN': woman, 'BOY': boy, 'SAHRAWI': sahrawi, 'GUERRAB': guerrab, 'GNAWA': gnawa, 'TEA': tea, 'DRIVER': driver, 'SCOOTER': scooter}


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    only = argv[argv.index('--only') + 1].split(',') if '--only' in argv else list(CAST)
    out = argv[argv.index('--preview') + 1] if '--preview' in argv else None
    items = {}
    for name in only:
        reset()
        parts, frames = CAST[name]()
        base = posed(parts, frames[0]) if frames else parts
        aos = bake_ao(base, dist=0.35, strength=0.8, ground=name != 'DRIVER')
        items[name] = pack(base, aos, poses=frames[1:] if frames else None)
        print(name, 'tris', items[name]['tris'], 'KB', len(str(items[name])) // 1024)
        if out:
            os.makedirs(out, exist_ok=True)
            for q, (k, ang) in enumerate(((0, 25), (2, 70), (4, 160), (6, 25))):
                ob = to_object('p', posed(parts, frames[k]) if frames else parts, COLORS, aos)
                ob.data.materials.append(vcol_material())
                studio((0, 0, 0.3 if name == 'DRIVER' else 0.9), 5.6, ang, 0.2, 62, (380, 480))
                render(os.path.join(out, f'{name}-{q}.png'))
                bpy.data.objects.remove(ob)
    if only == list(CAST):
        write_ts(os.path.join(ROOT, 'src/game/three/morocco/street.ts'), items, 'street.py')


main()
