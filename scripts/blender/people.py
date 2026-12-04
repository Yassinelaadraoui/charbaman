"""People for the game: one rig, one body builder with Moroccan wardrobes, and the pose solver (IK legs and arms,
a robe that is pushed out by the legs under it) that the animations are written with. See hero.py and street.py."""
import math

import numpy as np

from meshkit import *

rad = math.radians
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))

# ---------- The rig ----------
# Every bone rests unrotated (its axes are the world's), so a pose is just a rotation per bone. L is on -x.
HIP, THIGH, SHIN, UPPER, FORE = 0.92, 0.43, 0.41, 0.27, 0.25
ARM_REST = rad(42)  # arms are modelled this far out from hanging straight down
SHOULDER = (0.2, 0.0, 1.375)
CHAINS = 8  # robe: chains of bones round the hips, front first
SEG_Z = [0.94, 0.72, 0.5, 0.31, 0.12]


def skeleton(segs=2, extras=True):
    b = {'pelvis': (None, (0, 0, HIP)), 'torso': ('pelvis', (0, 0, 1.0)), 'chest': ('torso', (0, 0, 1.17)), 'neck': ('chest', (0, 0.005, 1.44)), 'head': ('neck', (0, 0, 1.53))}
    for s, sx in (('L', -1), ('R', 1)):
        sh = V(sx * SHOULDER[0], SHOULDER[1], SHOULDER[2])
        d = V(sx * math.sin(ARM_REST), 0, -math.cos(ARM_REST))
        b['upperArm' + s] = ('chest', tuple(sh))
        b['forearm' + s] = ('upperArm' + s, tuple(sh + d * UPPER))
        b['hand' + s] = ('forearm' + s, tuple(sh + d * (UPPER + FORE)))
        b['thigh' + s] = ('pelvis', (sx * 0.095, 0, HIP - 0.03))
        b['shin' + s] = ('thigh' + s, (sx * 0.095, 0, HIP - 0.03 - THIGH))
        b['foot' + s] = ('shin' + s, (sx * 0.095, 0, HIP - 0.03 - THIGH - SHIN))
    for i in range(CHAINS):
        a = TAU * i / CHAINS
        for k in range(segs):
            rx, ry = robe_radius(SEG_Z[k])
            b[f'skirt{i}_{k}'] = (f'skirt{i}_{k - 1}' if k else 'pelvis', (rx * math.sin(a), -ry * math.cos(a), SEG_Z[k]))
    if extras:
        b['hood1'] = ('chest', (0, 0.11, 1.45))
        b['hood2'] = ('hood1', (0, 0.205, 1.24))
        b['tassel'] = ('head', (0, 0.045, 1.965))
    return b


def robe_radius(z, flare=1.0):
    zs = [0.1, 0.3, 0.5, 0.72, 0.94, 1.1, 1.25, 1.34, 1.4, 1.445, 1.475]
    rx = [0.31, 0.295, 0.28, 0.25, 0.205, 0.2, 0.215, 0.222, 0.2, 0.135, 0.085]
    ry = [0.27, 0.25, 0.23, 0.2, 0.165, 0.15, 0.155, 0.145, 0.13, 0.105, 0.085]
    k = 1 + (flare - 1) * ss(0.94, 0.2, z)
    return float(np.interp(z, zs, rx)) * k, float(np.interp(z, zs, ry)) * k


# ---------- Poses ----------

F_ = lambda h, d: np.stack([h, d, np.cross(h, d)], 1)


def two_bone(a, t, l1, l2, pole):
    """Directions of both bones of a limb from a reaching for t, its joint bending toward pole."""
    d = t - a
    L = min(max(np.linalg.norm(d), abs(l1 - l2) + 0.02), (l1 + l2) * 0.9995)
    d = unit(d)
    pole = unit(pole - d * np.dot(pole, d))
    c = (l1 * l1 + L * L - l2 * l2) / (2 * l1 * L)
    u = d * c + pole * math.sqrt(max(0, 1 - c * c))
    return u, unit(a + d * L - (a + u * l1))


def solve(spec, segs=2, wind=0.0, flutter=None):
    """Turns a pose description into world rotations per bone and a pelvis position.

    pel: hip offset (x, y, z); pelR / spine / head: (pitch forward, yaw, roll) degrees, spine and head on top of
    the part below; armL/armR: (swing forward, out to the side, elbow, twist) degrees, or
    {'to': point, 'pole': dir, 'in': 'chest'|'world'}; legL/legR: {'to': ankle point in the world, 'foot': toes down
    degrees, 'pole': dir}."""
    e = lambda p, y=0, r=0: rotm('z', rad(y)) @ rotm('x', rad(p)) @ rotm('y', rad(r))
    R, P = {}, {}
    P['pelvis'] = V(0, 0, HIP) + V(*spec.get('pel', (0, 0, 0)))
    R['pelvis'] = e(*spec.get('pelR', (0, 0, 0)))
    sp = spec.get('spine', (0, 0, 0))
    R['torso'] = R['pelvis'] @ e(sp[0] * 0.45, sp[1] * 0.4, sp[2] * 0.5)
    R['chest'] = R['torso'] @ e(sp[0] * 0.55, sp[1] * 0.6, sp[2] * 0.5)
    hd = spec.get('head', (0, 0, 0))
    R['neck'] = R['chest'] @ e(hd[0] * 0.4, hd[1] * 0.4, hd[2] * 0.4)
    R['head'] = R['neck'] @ e(hd[0] * 0.6, hd[1] * 0.6, hd[2] * 0.6)
    B = skeleton(segs)
    off = lambda b: V(*B[b][1]) - V(*B[B[b][0]][1])
    for b in ('torso', 'chest', 'neck', 'head'):
        q = B[b][0]
        P[b] = P[q] + R[q] @ off(b)
    for s, sx in (('L', -1), ('R', 1)):
        P['upperArm' + s] = P['chest'] + R['chest'] @ off('upperArm' + s)
        a = spec.get('arm' + s, (0, 12, 10, 0))
        C = R['chest']
        if isinstance(a, dict):
            t = V(*a['to'])
            if a.get('in', 'chest') == 'chest':
                t = P['chest'] + C @ (t - V(*B['chest'][1]))
            u, f = two_bone(P['upperArm' + s], t, UPPER, FORE, C @ V(*a.get('pole', (sx * 0.6, 0.5, -0.6))))
            h = np.cross(f, u)
            h = unit(h) if np.linalg.norm(h) > 0.02 else C @ V(1, 0, 0)
        else:
            sw, ab, el, tw = (*a, 0)[:4]
            A = C @ rotm('x', -rad(sw)) @ rotm('y', -sx * rad(ab)) @ rotm('z', rad(tw) * -sx)
            u, h = A @ V(0, 0, -1), A @ V(1, 0, 0)
            f = rotm(h, -rad(el)) @ u
        d0 = V(sx * math.sin(ARM_REST), 0, -math.cos(ARM_REST))
        h0 = rotm('y', -sx * ARM_REST) @ V(1, 0, 0)
        F0 = F_(h0, d0)
        R['upperArm' + s] = F_(h, u) @ F0.T
        R['forearm' + s] = F_(h, f) @ F0.T
        R['hand' + s] = R['forearm' + s] @ rotm(d0, rad(spec.get('wrist' + s, 0)))
        P['forearm' + s] = P['upperArm' + s] + u * UPPER
        P['hand' + s] = P['forearm' + s] + f * FORE
        hip = P['pelvis'] + R['pelvis'] @ off('thigh' + s)
        l = spec.get('leg' + s, {'to': (sx * 0.1, 0, 0.08)})
        u, f = two_bone(hip, V(*l['to']), THIGH, SHIN, V(*l.get('pole', R['pelvis'] @ V(sx * 0.08, -1, 0))))
        h = np.cross(u, f)
        px = R['pelvis'] @ V(1, 0, 0)
        h = unit(h) if np.linalg.norm(h) > 0.05 else unit(px - u * np.dot(px, u))
        R['thigh' + s] = F_(h, u) @ F_(V(1, 0, 0), V(0, 0, -1)).T
        R['shin' + s] = F_(h, f) @ F_(V(1, 0, 0), V(0, 0, -1)).T
        R['foot' + s] = rotm('z', rad(spec.get('turn' + s, sx * 4) + spec.get('pelR', (0, 0, 0))[1] * 0.4)) @ rotm('x', rad(l.get('foot', 0)))
        P['thigh' + s], P['shin' + s] = hip, hip + u * THIGH
        P['foot' + s] = P['shin' + s] + f * SHIN
    robe(R, P, B, segs, wind, flutter, spec.get('floor', 0.03))
    R['hood1'] = R['chest'] @ rotm('x', rad(spec.get('hood', 0)))
    R['hood2'] = R['hood1'] @ rotm('x', rad(spec.get('hood', 0) * 0.8))
    R['tassel'] = R['head'] @ rotm('x', rad(spec.get('tassel', 0)))
    return R, P


def robe(R, P, B, segs, wind, flutter, floor):
    """Hangs the robe round the legs. The front of the cloth rides on whichever thigh is forward, the back on the one
    behind, the sides go halfway; otherwise it hangs, streaming back with the wind of the run, and it never sinks
    into the street."""
    inv = R['pelvis'].T
    down = inv @ V(0, 0, -1)
    sag = lambda d: math.atan2(-d[1], -d[2])  # forward swing of a hanging thing
    fl = {}
    for s, sx in (('L', -1), ('R', 1)):
        for n, (a, b) in (('thigh', ('thigh', 'shin')), ('shin', ('shin', 'foot'))):
            d = inv @ (P[b + s] - P[a + s])
            fl[n, sx] = (sag(d), max(0.0, math.atan2(d[0] * sx, abs(d[2]) + 0.25 * abs(d[1]))))
    for i in range(CHAINS):
        a = TAU * i / CHAINS
        c, x = math.cos(a), math.sin(a)
        fr, bk = ss(-0.25, 0.6, c), ss(-0.25, 0.6, -c)
        sd = max(0.0, 1 - fr - bk)
        J = P['pelvis'] + R['pelvis'] @ (V(*B[f'skirt{i}_0'][1]) - V(0, 0, HIP))
        for k in range(segs):
            limb = 'thigh' if (SEG_Z[k] + SEG_Z[k + 1]) / 2 > 0.47 else 'shin'
            w = {sx: ss(-0.65, 0.3, x * sx) for sx in (-1, 1)}
            fwd = max(fl[limb, sx][0] * w[sx] for sx in w)
            rear = min(fl[limb, sx][0] * w[sx] for sx in w)
            own = 1 if x > 0 else -1
            hang = sag(down) * 0.85 - wind * (0.2 + 0.28 * k) * (0.35 + 0.65 * bk)
            if flutter:
                hang += flutter * math.sin(a * 2 + k)
            ang = fr * max(hang, fwd + 0.55 * ss(0.55, 1.5, fwd) if k == 0 else fwd * 0.95) + bk * min(hang, rear) + sd * (0.5 * hang + 0.5 * fl[limb, own][0])
            lat = fl[limb, own][1] * abs(x)
            M = R['pelvis'] @ rotm('x', -ang) @ rotm('y', -own * lat)
            rest = (V(*B[f'skirt{i}_{k + 1}'][1]) if k + 1 < segs else V(robe_radius(SEG_Z[segs])[0] * x, -robe_radius(SEG_Z[segs])[1] * c, SEG_Z[segs])) - V(*B[f'skirt{i}_{k}'][1])
            out = R['pelvis'] @ V(x, -c, 0)
            out = unit(V(out[0], out[1], 0.0))
            axis = unit(np.cross(out, V(0, 0, 1)))
            for _ in range(40):  # spread over the street instead of through it
                if (J + M @ rest)[2] >= min(floor, J[2] + 0.01):
                    break
                M = rotm(axis, 0.06) @ M
            R[f'skirt{i}_{k}'] = M
            J = J + M @ rest


def locals_(R, P, B):
    return {b: R[b] if q is None else R[q].T @ R[b] for b, (q, _) in B.items()}


def quat(R):
    """Rotation matrix -> (x, y, z, w) in three.js' frame."""
    from mathutils import Matrix
    q = Matrix([list(r) for r in R]).to_quaternion()
    return np.array([q.x, q.z, -q.y, q.w])


def skin(parts, R, P, B):
    """Poses the parts (linear blend skinning); returns one array of vertices per part."""
    J = {}
    for b, (q, head) in B.items():
        J[b] = P['pelvis'] if q is None else J[q] + R[q] @ (V(*head) - V(*B[q][1]))
    out = []
    for p in parts:
        v = np.zeros_like(p.v)
        for b in {b for w in p.w for b in w}:
            w = np.array([x.get(b, 0) for x in p.w])[:, None]
            v += w * ((p.v - V(*B[b][1])) @ R[b].T + J[b])
        out.append(v)
    return out


def spline(keys, p):
    """Periodic Hermite spline through (phase, value...) keys, phase in 0..1."""
    ks = sorted(keys)
    n = len(ks)
    p %= 1
    i = max((k for k in range(n) if ks[k][0] <= p), default=n - 1)

    def at(j):
        return ks[j % n][0] + j // n, np.array(ks[j % n][1:], float)
    if p < ks[0][0]:
        p += 1
    (t0, a), (t1, b), (t2, c), (t3, d) = at(i - 1), at(i), at(i + 1), at(i + 2)
    u = (p - t1) / (t2 - t1)
    m1 = (c - a) / (t2 - t0) * (t2 - t1)
    m2 = (d - b) / (t3 - t1) * (t2 - t1)
    return (2 * u**3 - 3 * u**2 + 1) * b + (u**3 - 2 * u**2 + u) * m1 + (-2 * u**3 + 3 * u**2) * c + (u**3 - u**2) * m2


# ---------- Bodies and clothes ----------

def arm_frame(sx):
    d = V(sx * math.sin(ARM_REST), 0, -math.cos(ARM_REST))
    return V(sx * SHOULDER[0], SHOULDER[1], SHOULDER[2]), d


def make_head(skin_role='skin', tris=520, nose=1.0, chin=1.0):
    parts = [
        ball(0.152, (0, 0.0, 1.7), n=20, m=14, s=(0.97, 1.02, 1.02)),
        ball(0.105, (0, -0.045, 1.615), n=16, m=12, s=(1.02, 0.95, 0.85)),
        ball(0.05, (0, -0.105, 1.568), n=12, m=8, s=(1.05 * chin, 0.8, 0.7)),
        ball(0.042, (0.07, -0.1, 1.645), n=12, m=8),
        ball(0.042, (-0.07, -0.1, 1.645), n=12, m=8),
        tube([(0, -0.14, 1.71), (0, -0.165, 1.67), (0, -0.172 - 0.012 * nose, 1.645)], [0.016, 0.02, 0.029 * nose], 10),
        ball(0.018, (0.022, -0.155, 1.64), n=8, m=6),
        ball(0.018, (-0.022, -0.155, 1.64), n=8, m=6),
        ball(0.06, (0, -0.1, 1.735), n=12, m=8, s=(1.7, 0.75, 0.42)),
        tube([(0, 0.005, 1.4), (0, 0.0, 1.6)], [0.064, 0.06], 12),
    ]
    for sx in (-1, 1):
        parts.append(ball(0.036, (sx * 0.152, 0.012, 1.665), n=10, m=8, s=(0.45, 0.8, 1.15)))
    h = fuse(parts, 0.011, 4, tris, skin_role)

    def w(p):
        t = ss(1.45, 1.55, p[2])
        return {k: v for k, v in {'head': t, 'neck': 1 - t}.items() if v > 0}
    return h.bind(w)


def make_hand(side, role='skin', tris=170, open_=False):
    """A hand at the end of the arm (fist, or flat), modelled hanging down then turned onto the arm."""
    sx = -1 if side == 'L' else 1
    if open_:
        ps = [box(0.045, 0.085, 0.09, (0, 0, -0.05), bevel=0.015)]
        for k in range(4):
            ps.append(tube([(0, -0.032 + k * 0.021, -0.085), (0, -0.034 + k * 0.022, -0.165 + abs(k - 1.4) * 0.01)], 0.0135, 8))
        ps.append(tube([(0, -0.03, -0.03), (0.01 * -sx, -0.07, -0.075), (0.012 * -sx, -0.078, -0.1)], 0.015, 8))
    else:
        ps = [box(0.06, 0.09, 0.08, (0, 0, -0.05), bevel=0.02)]
        for k in range(4):
            y = -0.035 + k * 0.0235
            ps.append(tube([(sx * 0.02, y, -0.075), (sx * 0.005, y, -0.102), (-sx * 0.03, y, -0.092), (-sx * 0.035, y, -0.06)], 0.0165, 8))
        ps.append(tube([(0, -0.035, -0.03), (-sx * 0.025, -0.062, -0.055), (-sx * 0.042, -0.045, -0.078)], 0.0165, 8))
    ps.append(tube([(0, 0, 0.04), (0, 0, -0.03)], [0.034, 0.036], 10))
    h = fuse(ps, 0.009, 2, tris, role)
    sh, d = arm_frame(sx)
    h.v = h.v @ rotm('y', -sx * ARM_REST).T + sh + d * (UPPER + FORE)
    return h.bind('hand' + side)


def skirt_weights(segs):
    """Cloth below the hips: shared between the two nearest chains, and along them."""
    def w(p):
        z = p[2]
        if z > SEG_Z[0] + 0.05:
            return None
        rx, ry = robe_radius(z)
        a = math.atan2(p[0] / rx, -p[1] / ry) % TAU * CHAINS / TAU
        i, t = int(a) % CHAINS, ss(0, 1, a - int(a))
        out = {}
        for c, wc in ((i, 1 - t), ((i + 1) % CHAINS, t)):
            for k in range(segs):
                top, bot = SEG_Z[k], SEG_Z[k + 1]
                a0 = ss(top + 0.05, top - 0.05, z)
                b0 = 1 - ss(bot + 0.05, bot - 0.05, z) if k + 1 < segs else 1
                x = wc * min(a0, b0)
                if x > 0.001:
                    out[f'skirt{c}_{k}'] = out.get(f'skirt{c}_{k}', 0) + x
        s = sum(out.values())
        if s < 0.999:
            out['pelvis'] = 1 - s
        return out
    return w


def body_weights(segs, arms=True):
    sk = skirt_weights(segs)

    def w(p):
        low = sk(p)
        if low:
            return low
        z = p[2]
        if z < 1.0:
            t = ss(0.94, 1.05, z)
            out = {'pelvis': 1 - t, 'torso': t}
        elif z < 1.2:
            t = ss(1.05, 1.2, z)
            out = {'torso': 1 - t, 'chest': t}
        else:
            t = ss(1.43, 1.49, z) * 0.6
            out = {'chest': 1 - t, 'neck': t}
        if arms and z > 1.2:
            t = 0.5 * ss(0.13, 0.22, abs(p[0])) * ss(1.2, 1.32, z)
            if t > 0:
                out = {k: x * (1 - t) for k, x in out.items()}
                out['upperArm' + ('L' if p[0] < 0 else 'R')] = t
        return {k: x for k, x in out.items() if x > 0.001}
    return w


def make_robe(hem=0.5, segs=2, role='suit', stripe='stripe', trim='gold', n=30, stripes=10, rows=None, flare=1.0, slit=0.0, placket=0.5, folds=0.012, neck_z=1.475, width=1.0):
    """The body of a djellaba: wide, unbelted, with woven stripes, a braided placket and hem (sfifa)."""
    ang, kind = [], []  # wide panels with thin stripes between them
    per = TAU / stripes
    sub = max(1, round(n / stripes) - 1)
    thin = 0.14 * per
    for s in range(stripes):
        c = s * per
        ang.append(c - thin / 2)
        kind.append('s')
        for q in range(sub):
            ang.append(c + thin / 2 + (per - thin) * q / sub)
            kind.append('w')
    zs = rows or [z for z in sorted({hem, hem + 0.035, 0.22, 0.36, 0.5, 0.62, 0.74, 0.86, 0.96, 1.07, 1.17, 1.26, 1.335, 1.395, 1.44, neck_z}) if z in (hem, hem + 0.035) or z > hem + 0.07]
    rings = []
    for z in zs:
        rx, ry = robe_radius(z, flare)
        k = 1 + folds / 0.2 * ss(1.0, hem, z) * np.cos(np.array(ang) * stripes + 0.9)
        pts = ring((0, 0, z), 1, 1, angles=ang)
        pts[:, 0] *= rx * k * width
        pts[:, 1] *= ry * k * width
        rings.append(pts)

    def r(i, j):
        if i == 0 and trim:
            return trim
        if kind[j] == 's':
            return trim if j == 0 and trim and zs[i] > placket else stripe
        return role

    sk = None
    if slit:
        side = [min(range(len(ang)), key=lambda j: abs((ang[j] % TAU) - a) + (0 if kind[j] == 'w' else 1)) for a in (TAU / 4, TAU * 3 / 4)]
        sk = lambda i, j: j in side and zs[i + 1] <= slit + 1e-6
    return loft(rings, r, False, False, skip=sk).bind(body_weights(segs))


def make_sleeve(side, role='suit', trim='gold', inner='inner', cuff=0.115, length=0.86, n=12, r0=0.085, stripe=None):
    sx = -1 if side == 'L' else 1
    sh, d = arm_frame(sx)
    L = (UPPER + FORE) * length
    F = np.stack([unit(np.cross(V(0, -1, 0), d)), V(0, -1, 0), d], 1)
    ts = [-0.05, 0.02, 0.1, UPPER - 0.06, UPPER, UPPER + 0.06, L - 0.03, L]
    rs = [r0 * 0.6, r0, r0 * 1.02, r0 * 0.98, r0 * 1.0, r0 * 1.05, cuff * 0.98, cuff]
    rings = [ring(sh + d * t + V(0, 0, -0.35 * max(0, r - r0)), r * 0.92, r, n, R=F) for t, r in zip(ts, rs)]
    rings.append(ring(sh + d * (L - 0.005) + V(0, 0, -0.35 * max(0, cuff - r0)), cuff * 0.8, cuff * 0.86, n, R=F))
    rings.append(ring(sh + d * (L - 0.08), 0.05, 0.05, n, R=F))
    p = loft(rings, lambda i, j: trim if i in (6, 7) and trim else inner if i > 7 else (stripe if stripe and j % 4 == 0 else role), True, True)

    def w(q):
        t = np.dot(q - sh, d)
        a = ss(UPPER - 0.08, UPPER + 0.08, t)
        c = 0.45 * ss(0.09, -0.04, t)
        return {k: x for k, x in {'chest': c, 'upperArm' + side: (1 - a) * (1 - c), 'forearm' + side: a * (1 - c)}.items() if x > 0.001}
    return p.bind(w)


def make_forearm(side, role='skin'):
    sx = -1 if side == 'L' else 1
    sh, d = arm_frame(sx)
    return tube([sh + d * (UPPER + 0.05), sh + d * (UPPER + FORE + 0.02)], [0.044, 0.034], 8, role).bind('forearm' + side)


def make_leg(side, role='serwal', band='trim', bare='skin', bottom=0.22, r=1.0, n=12, baggy=1.0):
    """Baggy serwal trousers gathered below the knee, and the bare shin under them."""
    sx = -1 if side == 'L' else 1
    x = sx * 0.095
    zs = [0.93, 0.86, 0.72, 0.58, 0.5, 0.42, 0.33, bottom + 0.05, bottom + 0.012, bottom]
    b = baggy
    rs = [0.06, 0.082, 0.1, 0.1, 0.098, 0.1 * b, 0.095 * b, 0.075 * b, 0.062, 0.056]
    rings = [ring((x, 0.0, z), q * r, q * r * 1.02, n) for z, q in zip(zs, rs)]
    p = loft(rings, lambda i, j: band if i == 8 else role, True, True)

    def w(q):
        k = ss(0.56, 0.4, q[2])
        h = 0.5 * ss(0.84, 0.94, q[2])
        return {a: v for a, v in {'pelvis': h, 'thigh' + side: (1 - k) * (1 - h), 'shin' + side: k * (1 - h)}.items() if v > 0.001}
    p.bind(w)
    shin = tube([(x, 0, bottom + 0.06), (x, 0.004, 0.16), (x, 0.0, 0.05)], [0.046, 0.036, 0.04], 8, bare).bind(lambda q: {'shin' + side: 1.0} if q[2] > 0.1 else {'foot' + side: 1.0})
    return [p, shin]


def make_babouche(side, role='shoe', sole='sole', bare='skin', point=1.0, n=10, heel=(8, 6)):
    """Backless leather slippers with the pointed, slightly raised toe, trodden down at the heel."""
    sx = -1 if side == 'L' else 1
    x = sx * 0.095
    # (y along the foot, half width, height, bottom)
    prof = [(0.088, 0.03, 0.03, 0.006), (0.075, 0.047, 0.04, 0.0), (0.02, 0.05, 0.045, 0.0), (-0.035, 0.053, 0.085, 0.0), (-0.09, 0.058, 0.078, 0.0), (-0.14, 0.05, 0.06, 0.0), (-0.18, 0.033, 0.045, 0.004), (-0.212, 0.014, 0.034, 0.014), (-0.235 * point, 0.004, 0.032, 0.026)]
    rings = []
    for y, w, h, b in prof:
        pts = []
        for t in np.linspace(0, TAU, n, endpoint=False):
            c, s = math.cos(t), math.sin(t)
            pts.append((x + w * math.copysign(abs(s) ** 0.8, s), y, b + (h - b) * (0.5 + 0.5 * math.copysign(abs(c) ** 0.7, c))))
        rings.append(np.array(pts))
    up = loft(rings, lambda i, j: sole if j in (n // 2 - 1, n // 2) else role).bind('foot' + side)
    foot = ball(0.045, (0, 0, 0), bare, *heel, (1, 1.5, 0.95)).move(x, 0.02, 0.055).bind('foot' + side)
    return [up, foot]


def make_hood(role='suit', trim='gold', inner='inner', tassel='gold', size=1.0, n=14):
    """The djellaba's pointed hood (qob) lying on the back, with a tassel at its tip, and the rolled collar."""
    c = [((0, 0.075, 1.5), 0.125, 0.045), ((0, 0.13, 1.47), 0.15, 0.06), ((0, 0.175, 1.4), 0.15, 0.06), ((0, 0.2, 1.31), 0.128, 0.052), ((0, 0.21, 1.22), 0.095, 0.042), ((0, 0.208, 1.13), 0.055, 0.03), ((0, 0.2, 1.065), 0.018, 0.016)]
    hood_a = np.array([0.12, -0.12 + math.pi, 0.12 + math.pi, -0.12 + TAU] + [0.12 + (math.pi - 0.24) * q / (n // 2 - 1) for q in range(1, n // 2 - 1)] + [0.12 + math.pi + (math.pi - 0.24) * q / (n // 2 - 1) for q in range(1, n // 2 - 1)])
    hood_a.sort()
    rings = []
    for i, (p, rx, ry) in enumerate(c):
        d = unit(V(*c[min(i + 1, len(c) - 1)][0]) - V(*c[max(i - 1, 0)][0]))
        F = np.stack([V(1, 0, 0), np.cross(d, V(1, 0, 0)), d], 1)
        rings.append(ring(p, rx * size, ry * size, n, R=F, angles=hood_a))
    # The braid runs down the seam on the side that faces out (found by where the ring points away from the back).
    n = len(hood_a)
    far = max(range(n), key=lambda j: rings[3][j][1] + rings[3][(j + 1) % n][1])
    p = loft(rings, lambda i, j: trim if j == far and i > 0 else role, True, True)

    def w(q):
        a = ss(1.46, 1.34, q[2])
        b = ss(1.3, 1.16, q[2])
        return {k: v for k, v in {'chest': 1 - a, 'hood1': a * (1 - b), 'hood2': a * b}.items() if v > 0.001}
    p.bind(w)
    roll = []
    for k in range(17):
        a = TAU * k / 16
        roll.append(ring((0.1 * math.sin(a), -0.092 * math.cos(a) + 0.012, 1.468 - 0.022 * math.cos(a)), 0.027, 0.03, 6, R=frame_along((math.cos(a), math.sin(a), 0))))
    collar = loft(roll, role, False, False).bind(lambda q: {'chest': 0.7, 'neck': 0.3})
    t = lathe([(0.008, 0), (0.02, -0.02), (0.018, -0.05), (0.028, -0.12), (0.001, -0.125)], 7, tassel, (0, 0.2, 1.07)).bind('hood2')
    return [p, collar, t]


def decal(points2d, role, center_z, back=True, lift=0.008, weights=None, flare=1.0, width=1.0):
    """Embroidery: a flat outline (x, z) laid on the robe's surface."""
    v = []
    for x, z in points2d:
        rx, ry = robe_radius(center_z + z, flare)
        s = max(-0.95, min(0.95, x / (rx * width)))
        y = ry * width * math.sqrt(1 - s * s) + lift
        v.append((x, y if back else -y, center_z + z))
    v.append(tuple(np.mean(v, 0) + V(0, 0.006 if back else -0.006, 0)))
    n = len(points2d)
    p = Part(v, [(i, (i + 1) % n, n) for i in range(n)], role, False)
    if np.dot(face_normal(p, p.f[0]), V(0, 1 if back else -1, 0)) < 0:
        p.flip()
    return p.bind(weights)


def make_fez(role='fez', band='fezDark', tassel='tassel', tilt=-9, r=1.0):
    prof = [(0.137, 0.0), (0.139, 0.014), (0.135, 0.03), (0.106, 0.145), (0.1, 0.153), (0.001, 0.155)]
    f = lathe([(a * r, z) for a, z in prof], 18, lambda i, j: band if i == 0 else role, cap0=False).rot('x', tilt).move(0, 0.008, 1.79)
    top = V(0, 0.008, 1.79) + rotm('x', rad(tilt)) @ V(0, 0, 0.158)
    knob = ball(0.012, top, tassel, 6, 4)
    cord = tube([top, top + V(0.0, 0.07, 0.0), top + V(0, 0.115, -0.03)], 0.0055, 5, tassel)
    tuft = lathe([(0.009, 0), (0.017, -0.02), (0.014, -0.035), (0.028, -0.15), (0.001, -0.155)], 8, tassel, top + V(0, 0.115, -0.025))
    return [f.bind('head'), knob.bind('head'), cord.bind('tassel'), tuft.bind('tassel')]


def make_face(hair='hair', eyes=True, brow=1.0, beard=None, moustache=None, white='eyeWhite', smile=True, fine=True):
    out = []
    add = lambda p: out.append(p.bind('head'))
    for sx in (-1, 1):
        add(tube([(sx * 0.088, -0.134, 1.724), (sx * 0.055, -0.152, 1.738), (sx * 0.022, -0.154, 1.731)], [0.007, 0.012 * brow, 0.009], 6, hair))
        if eyes:
            add(ball(0.025, (0, 0, 0), white, *((10, 6) if fine else (7, 4)), (1.05, 0.65, 0.9)).move(sx * 0.052, -0.135, 1.695))
            add(ball(0.0125, (0, 0, 0), 'pupil', *((8, 5) if fine else (5, 4)), (1, 0.55, 1.15)).move(sx * 0.05, -0.149, 1.694))
    if moustache == 'handlebar':
        for sx in (-1, 1):
            add(tube([(0, -0.178, 1.618), (sx * 0.03, -0.176, 1.609), (sx * 0.066, -0.158, 1.602), (sx * 0.093, -0.138, 1.617), (sx * 0.1, -0.132, 1.642)], [0.012, 0.019, 0.016, 0.009, 0.003], 7, hair))
    elif moustache:
        for sx in (-1, 1):
            add(tube([(0, -0.176, 1.618), (sx * 0.035, -0.168, 1.607), (sx * 0.062, -0.15, 1.594)], [0.011, 0.015, 0.004], 6, hair))
    if beard:
        add(fuse([ball(0.1, (0, 0, 0), n=14, m=10, s=(1.08, 0.95, 0.75)).move(0, -0.055, 1.6), ball(0.06, (0, 0, 0), n=12, m=8, s=(1, 0.8, 1.1 if beard == 'long' else 0.7)).move(0, -0.1, 1.54)], 0.013, 3, 160, hair))
    elif smile:
        add(tube([(-0.032, -0.147, 1.588), (0, -0.157, 1.58), (0.032, -0.147, 1.588)], [0.003, 0.0055, 0.003], 5, 'lip'))
    return out


def make_hair(role='hair', low=1.64, scale=1.04):
    """Short hair round the back and sides of the head."""
    n, m = 16, 6
    rings = []
    for i in range(m + 1):
        z = low + (1.86 - low) * i / m
        k = (z - 1.7) / 0.155
        r = 0.152 * math.sqrt(max(0.0, 1 - k * k)) * scale + 0.002
        rings.append(ring((0, 0.003, z), max(r * 0.97, 1e-3), max(r * 1.02, 1e-3), angles=np.linspace(rad(62), rad(298), n)))
    p = loft(rings, role, False, False, closed=False)
    f = p.f[n // 2]
    return (p if np.dot(face_normal(p, f), p.v[list(f)].mean(0) - V(0, 0, 1.7)) > 0 else p.flip()).bind('head')


# ---------- Previews ----------

def armature(B, name='rig'):
    arm = bpy.data.armatures.new(name)
    ob = bpy.data.objects.new(name, arm)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode='EDIT')
    for b, (q, h) in B.items():
        e = arm.edit_bones.new(b)
        e.head = h
        e.tail = (h[0], h[1], h[2] + 0.06)
        e.roll = 0
        if q:
            e.parent = arm.edit_bones[q]
    bpy.ops.object.mode_set(mode='OBJECT')
    arm.display_type = 'STICK'
    return ob


def key_pose(rig, B, R, P, frame):
    from mathutils import Matrix
    L = locals_(R, P, B)
    for b, (q, h) in B.items():
        pb = rig.pose.bones[b]
        rest = pb.bone.matrix_local.to_3x3()
        pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = (rest.inverted() @ Matrix([list(r) for r in L[b]]) @ rest).to_quaternion()
        pb.keyframe_insert('rotation_quaternion', frame=frame)
        if q is None:
            pb.location = rest.inverted() @ Vector(P['pelvis'] - V(*h))
            pb.keyframe_insert('location', frame=frame)
