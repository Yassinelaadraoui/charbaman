"""Charbaman: an orange striped djellaba with gold braid, its pointed hood on his back, a khatam star, cream serwal
trousers, yellow babouches, a red fez, shades and a proper moustache. Writes src/game/three/morocco/hero.ts and
art/charbaman.blend.

  blender -b --python scripts/blender/hero.py -- [--preview DIR] [--only-preview]
  blender -b --python scripts/blender/hero.py -- --art        (the menu and shop pictures in assets/)
  blender -b --python scripts/blender/hero.py -- --brand      (store/logo/hero.png, the big one scripts/brand/ cuts the icons from)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from people import *  # noqa: E402,F403

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SEGS = 2
COLORS = {'suit': '#FF7A00', 'stripe': '#FFB257', 'gold': '#FFC94A', 'trim': '#FFF4E6', 'skin': '#C98B5E', 'hair': '#2A1A12', 'fez': '#C8102E', 'fezDark': '#8E0B20', 'tassel': '#17151A', 'lens': '#1D2230', 'shine': '#FFB347', 'serwal': '#FFF1DC', 'shoe': '#FFD23F', 'sole': '#8A5A2B', 'inner': '#A84300', 'star': '#1F8A4C', 'lip': '#8A4A3A'}


def build():
    parts = []
    w = body_weights(SEGS)
    parts.append(make_head())
    parts += make_face(eyes=False, moustache='handlebar', smile=False)
    parts.append(make_hair())
    # Wraparound shades with a gold brow line.
    a = np.linspace(rad(-72), rad(72), 13)
    lens = loft([ring((0, 0.0, 1.655), 0.15, 0.163, angles=a), ring((0, 0, 1.668), 0.158, 0.172, angles=a), ring((0, 0, 1.712), 0.16, 0.174, angles=a)], 'lens', False, False, closed=False)
    bar = loft([ring((0, 0, 1.71), 0.163, 0.178, angles=a), ring((0, 0, 1.726), 0.162, 0.176, angles=a)], 'shine', False, False, closed=False)
    for p in (lens, bar):
        if face_normal(p, p.f[6])[1] > 0:
            p.flip()
        parts.append(p.bind('head'))
    for sx in (-1, 1):
        parts.append(tube([(sx * 0.15, -0.055, 1.712), (sx * 0.162, 0.0, 1.71), (sx * 0.158, 0.035, 1.69)], 0.006, 5, 'lens').bind('head'))
    parts += make_fez()
    parts.append(make_robe(0.5, SEGS, n=30, stripes=10, placket=1.15))
    # Buttons down the placket and the star on the chest and on the back.
    for k in range(4):
        z = 1.4 - k * 0.055
        parts.append(ball(0.011, (0, -robe_radius(z)[1] - 0.004, z), 'gold', 6, 4).bind(w))
    for back, z, r in ((True, 0.86, 0.12), (False, 1.12, 0.065)):
        parts.append(decal([(x * 1.18, y * 1.18) for x, y in khatam(r)], 'gold', z, back, 0.016, w))
        parts.append(decal(khatam(r), 'trim', z, back, 0.021, w))
        parts.append(decal(khatam(r * 0.55), 'star', z, back, 0.026, w))
    parts += make_hood()
    for s in 'LR':
        parts.append(make_sleeve(s))
        parts.append(make_forearm(s))
        parts.append(make_hand(s))
        parts += make_leg(s)
        parts += make_babouche(s)
    return parts


# ---------- Animation ----------

# A foot over one run cycle, p = 0 as it strikes: metres in front of the hips, ankle height, toes down (degrees).
# On the ground (the first keys) it moves back at exactly the street's speed, 7.2 m a cycle, so it never slides.
FOOT = [(0.0, 0.43, 0.085, -14), (0.05, 0.07, 0.078, 0), (0.1, -0.29, 0.088, 16), (0.145, -0.6, 0.17, 52), (0.23, -0.74, 0.43, 88), (0.36, -0.52, 0.64, 92), (0.5, -0.02, 0.56, 52), (0.64, 0.43, 0.46, 12), (0.78, 0.69, 0.42, -4), (0.9, 0.67, 0.24, -18)]


def run(p):
    """p 0..1: the L foot strikes at 0.42 and the R half a cycle later (the step sounds play near 0.5 and 1)."""
    s = {}
    for side, sx, off in (('L', -1, 0.42), ('R', 1, 0.92)):
        q = (p - off) % 1
        f, z, toe = spline(FOOT, q)
        s['leg' + side] = {'to': (sx * (0.065 + 0.03 * math.sin(TAU * q) ** 2), -f, z), 'foot': toe, 'pole': (sx * 0.12, -1, 0.15)}
    a = TAU * (p - 0.42)  # 0 as the L foot strikes
    bob = 0.035 * math.cos(2 * a - 1.2 + math.pi)
    s['pel'] = (0.012 * math.cos(a - 0.5), 0, -0.03 + bob)
    s['pelR'] = (9, 13 * math.cos(a), 5 * math.sin(a + 0.3))
    s['spine'] = (9 + 2.5 * math.cos(2 * a), -31 * math.cos(a - 0.15), -5 * math.sin(a + 0.3))
    s['head'] = (-13 - 2 * math.cos(2 * a - 0.6), 16 * math.cos(a - 0.1), 0)
    for side, g in (('L', 1), ('R', -1)):
        sw = -g * math.cos(a - 0.12)  # the arm is back when its leg is forward
        s['arm' + side] = (6 + 52 * sw, 17 + 5 * sw, 92 + 20 * sw, 16 * max(0, sw))
    s['hood'] = -8 + 9 * math.cos(2 * a - 2.0)
    s['tassel'] = 12 + 14 * math.cos(2 * a - 2.4)
    return s


FEZ_HOLD = {'to': (0.1, -0.03, 1.86), 'pole': (0.9, -0.3, 0.1), 'in': 'chest'}


def jump(u):
    """u 1 at take-off, 0 at the top, -1 coming down. The L leg drives; one hand clamps the fez on."""
    up = max(0, u)
    dn = max(0, -u)
    tuck = 1 - up**1.2 - dn**1.5
    L = (-0.12, -0.46 - 0.04 * tuck + 0.2 * dn, 0.36 + 0.2 * tuck - 0.16 * dn)
    Rr = (0.13, 0.46 * up + 0.14 * tuck + 0.02 * dn, 0.2 + 0.28 * tuck + 0.06 * up - 0.06 * dn)
    return {
        'pel': (0, 0, 0.03 * tuck), 'pelR': (-4 * up + 12 * tuck + 5 * dn, 10 * up, 0), 'spine': (2 * up + 14 * tuck + 14 * dn, -16 * up, 0),
        'head': (-10 * up - 18 * tuck - 2 * dn, 0, 4),
        'legL': {'to': L, 'foot': 8 * up - 8 * tuck - 8 * dn}, 'legR': {'to': Rr, 'foot': 62 * up + 34 * tuck + 4 * dn},
        'armR': FEZ_HOLD, 'armL': (70 * up - 18 * tuck - 10 * dn, 34 + 46 * tuck + 34 * dn, 50 - 16 * tuck - 10 * dn, 0),
        'hood': -22 * up + 12 * tuck + 55 * dn, 'tassel': 5 + 60 * dn,
    }


def land(k):
    """k 0 soft, 1 hard: the knees take it, the hood and tassel come down after him."""
    return {
        'pel': (0, 0.02, -0.13 - 0.12 * k), 'pelR': (20 + 8 * k, 0, 0), 'spine': (12 + 10 * k, 0, 0), 'head': (-24 - 8 * k, 0, 0),
        'legL': {'to': (-0.14, -0.16, 0.08), 'foot': 0, 'pole': (-0.35, -1, 0)}, 'legR': {'to': (0.14, 0.17, 0.1), 'foot': 14, 'pole': (0.35, -1, 0)},
        'armL': (-24, 44, 46, 0), 'armR': (-24, 44, 46, 0), 'hood': 26, 'tassel': 20,
    }


def slide(p):
    """Down on one hip, the front leg out like a footballer, a hand on the street and the other on the fez."""
    b = math.sin(TAU * p)
    return {
        'pel': (0.0, 0.1, -0.72 + 0.008 * b), 'pelR': (-42, 14, 6), 'spine': (22, -4, 2 * b), 'head': (12, -8, 0),
        'legL': {'to': (-0.1, -0.72, 0.1 + 0.012 * b), 'foot': -34, 'pole': (-0.1, -0.2, 1)}, 'legR': {'to': (0.2, -0.26, 0.1), 'foot': -4, 'pole': (0.75, -0.4, 0.8)},
        'armR': FEZ_HOLD, 'armL': {'to': (-0.46, 0.4, 0.07 + 0.01 * b), 'pole': (-0.5, 0.8, 0.5), 'in': 'world'}, 'hood': 26 + 8 * b, 'tassel': 34 + 12 * b,
    }


def skate(p):
    """Side-on on the board, riding the bumps."""
    b, c = math.sin(TAU * p), math.cos(TAU * p)
    return {
        'pel': (0.015 * b, 0, -0.17 + 0.018 * math.cos(2 * TAU * p)), 'pelR': (10, 52, 2 * b), 'spine': (16, -18, 3 * b), 'head': (-18, -30, 0),
        'legL': {'to': (-0.02, -0.31, 0.08), 'foot': 0, 'pole': (-0.3, -1, 0.1)}, 'legR': {'to': (0.02, 0.3, 0.08), 'foot': 0, 'pole': (0.9, -0.4, 0.1)},
        'turnL': 62, 'turnR': 80,
        'armL': (22 + 6 * c, 62 + 7 * b, 24, 0), 'armR': (-12 - 6 * c, 66 - 7 * b, 30, 0), 'hood': 18 + 9 * c, 'tassel': 34 + 10 * c,
    }


def idle(p):
    """Before the run: salam, right hand to the heart and a little bow, then a bounce on the toes."""
    g = ss(0.04, 0.14, p) * ss(0.46, 0.36, p)
    bow = ss(0.14, 0.22, p) * ss(0.36, 0.27, p)
    b = math.sin(TAU * p * 4)
    t = V(0.3, -0.06, 0.95) + (V(-0.045, -0.185, 1.25) - V(0.3, -0.06, 0.95)) * g + V(0.02, -0.12, 0) * math.sin(math.pi * g)
    sw = math.sin(TAU * p)
    return {
        'pel': (0.02 * sw, 0, -0.018 + 0.01 * b), 'pelR': (5 * bow, 3 * sw, 1.5 * sw), 'spine': (2 + 16 * bow + 1.2 * b, 0, -1.5 * sw),
        'head': (4 + 16 * bow, 6 * sw * (1 - g), 0),
        'legL': {'to': (-0.13, -0.02, 0.08)}, 'legR': {'to': (0.13, 0.03, 0.08)}, 'turnL': -12, 'turnR': 14,
        'armR': {'to': tuple(t), 'pole': (0.8, 0.35, -0.5), 'in': 'chest'}, 'armL': (4 + 2 * b, 20, 24, 0), 'hood': 1.2 * b + 10 * bow, 'tassel': 2 + 4 * b - 16 * bow,
    }


def cheer(p):
    """He made it: a chaabi step with both arms up, hips and shoulders against each other."""
    a = TAU * p
    b = abs(math.sin(a * 2))
    sway = math.sin(a)
    d = {'pel': (0.06 * sway, 0, -0.05 + 0.07 * b), 'pelR': (2, 16 * sway, -7 * sway), 'spine': (-4, -22 * sway, 11 * sway), 'head': (-8, 10 * sway, -6 * sway),
         'legL': {'to': (-0.15 + 0.02 * sway, -0.02 - 0.16 * max(0, sway), 0.08 + 0.2 * max(0, sway) * b), 'foot': 25 * max(0, sway), 'pole': (-0.3, -1, 0)},
         'legR': {'to': (0.15 + 0.02 * sway, -0.02 - 0.16 * max(0, -sway), 0.08 + 0.2 * max(0, -sway) * b), 'foot': 25 * max(0, -sway), 'pole': (0.3, -1, 0)},
         'hood': 16 * b - 4, 'tassel': 20 * math.sin(a * 2)}
    for s, sx in (('L', -1), ('R', 1)):
        d['arm' + s] = {'to': (sx * (0.3 + 0.05 * sway * sx), -0.14, 1.86 + 0.08 * math.sin(a * 2 + sx)), 'pole': (sx, -0.1, -0.35), 'in': 'chest'}
    return d


def stumble(p):
    """Caught by a crate: thrown forward, arms windmilling, then back into his stride (blended out by the game)."""
    a = TAU * p
    s = run(p)
    s['pelR'] = (24, 6 * math.sin(a), 8 * math.sin(a))
    s['spine'] = (26, 14 * math.sin(a), 8 * math.cos(a))
    s['head'] = (-38, 0, 0)
    s['armL'] = (70 * math.sin(a) + 30, 70, 20, 0)
    s['armR'] = (70 * math.cos(a) + 30, 70, 20, 0)
    return s


CLIPS = {  # name: (function, samples, loops, wind on the robe)
    'run': (run, 24, True, 0.5), 'jump': (lambda p: jump(1 - 2 * p), 9, False, 0.35), 'land': (land, 2, False, 0.15), 'slide': (slide, 6, True, 0.1),
    'skate': (skate, 12, True, 0.7), 'idle': (idle, 32, True, 0.0), 'cheer': (cheer, 20, True, 0.05), 'stumble': (stumble, 12, True, 0.5),
}


def sample(name):
    fn, n, loop, wind = CLIPS[name]
    return [solve(fn(i / n if loop else i / (n - 1)), SEGS, wind) for i in range(n)]


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    reset()
    parts = build()
    aos = bake_ao(parts, dist=0.35, strength=0.8)
    B = skeleton(SEGS)
    print('HERO tris', sum(len(f) - 2 for p in parts for f in p.f), 'verts', sum(len(p.v) for p in parts))
    if '--preview' in argv:
        preview(parts, aos, B, argv[argv.index('--preview') + 1])
    if '--only-preview' in argv:
        return
    if '--brand' in argv:
        return art(parts, aos, B, big=True)
    if '--art' in argv:
        return art(parts, aos, B)
    names = list(B)
    mesh = pack(parts, aos, bones=names)
    mesh['bones'] = [[names.index(q) if q else -1, *[round(float(x), 4) for x in to_three((V(*h) - (V(*B[q][1]) if q else 0)).reshape(1, 3))[0]]] for q, h in B.values()]
    mesh['boneNames'] = names
    clips = {}
    for c, (fn, n, loop, wind) in CLIPS.items():
        rot, pos = [], []
        for R, P in sample(c):
            L = locals_(R, P, B)
            rot.append([quat(L[b]) for b in names])
            pos.append(to_three((P['pelvis'] - V(0, 0, HIP)).reshape(1, 3))[0])
        clips[c] = {'n': n, 'loop': loop, 'rot': b64(np.round(np.array(rot) * 32767).astype('<i2')), 'pos': b64(np.round(np.array(pos) * 10000).astype('<i2'))}
    mesh['clips'] = clips
    write_ts(os.path.join(ROOT, 'src/game/three/morocco/hero.ts'), {'HERO': mesh}, 'hero.py', 'MoRig')
    # The .blend: the rigged model with every clip as an action, to open and edit by hand.
    reset()
    ob = to_object('Charbaman', parts, COLORS, aos)
    ob.data.materials.append(vcol_material())
    rig = armature(B, 'CharbamanRig')
    ob.parent = rig
    ob.modifiers.new('Armature', 'ARMATURE').object = rig
    rig.animation_data_create()
    for c, (fn, n, loop, wind) in CLIPS.items():
        act = bpy.data.actions.new(c)
        act.use_fake_user = True
        rig.animation_data.action = act
        fr = sample(c)
        for i, (R, P) in enumerate(fr + ([fr[0]] if loop else [])):
            key_pose(rig, B, R, P, i + 1)
    rig.animation_data.action = bpy.data.actions['run']
    bpy.context.scene.frame_end = 24
    studio((0, 0, 0.95), 5, 25)
    os.makedirs(os.path.join(ROOT, 'art'), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'art/charbaman.blend'), compress=True)


def toast():
    """The poster: a fresh Charba held up to you, fist on the hip."""
    return {'pel': (-0.035, 0, -0.02), 'pelR': (0, -6, 5), 'spine': (-5, 8, -7), 'head': (-4, 4, 6),
            'legL': {'to': (-0.15, 0.02, 0.08)}, 'legR': {'to': (0.2, -0.1, 0.08)}, 'turnL': -16, 'turnR': 26,
            'armR': {'to': (0.37, -0.36, 1.5), 'pole': (0.9, 0.1, -0.6), 'in': 'chest'}, 'armL': {'to': (-0.21, -0.05, 0.94), 'pole': (-1, 0.35, 0.1), 'in': 'chest'}, 'hood': -4, 'tassel': 14}


# The outfits of src/game/progression.ts: cloth, then the braid (and babouches) if it changes.
SUITS = {'classic': None, 'mint': ('#2EC4B6', None), 'majorelle': ('#2D55E6', '#FFD23F'), 'sahara': ('#D6A05C', '#78421E'), 'zellige': ('#1D7A46', '#FFFFFF'), 'royal': ('#AA1428', '#FFD23F'), 'midnight': ('#1E2030', '#FF7A00')}


def dressed(suit):
    """The same rule as palette() in src/game/three/hero.ts."""
    c = dict(COLORS)
    if suit:
        main, trim = suit
        rgb = [int(main[i:i + 2], 16) for i in (1, 3, 5)]
        c.update(suit=main, stripe='#%02X%02X%02X' % tuple(int(x + (255 - x) * 0.4) for x in rgb), inner='#%02X%02X%02X' % tuple(int(x * 0.7) for x in rgb))
        if trim:
            c.update(stripe=trim, gold=trim, shine=trim, shoe=trim, star=main)
    return c


def sticker(path, rim):
    """Puts a cream rim round a render with a transparent ground, and crops it."""
    im = bpy.data.images.load(path)
    w, h = im.size
    px = np.array(im.pixels[:], np.float32).reshape(h, w, 4)
    a = px[..., 3]
    big = np.zeros_like(a)
    for dy in range(-rim - 1, rim + 2):
        for dx in range(-rim - 1, rim + 2):
            k = min(1.0, max(0.0, rim + 0.5 - math.hypot(dx, dy)))
            if k:
                big = np.maximum(big, np.roll(a, (dy, dx), (0, 1)) * k)
    rgb = px[..., :3] * a[..., None] + np.array([1.0, 0.955, 0.9], np.float32) * (1 - a[..., None])
    ys, xs = np.where(big > 0.01)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    out = np.dstack([rgb, big])[y0:y1, x0:x1]
    bpy.data.images.remove(im)
    n = bpy.data.images.new('out', int(x1 - x0), int(y1 - y0), alpha=True)
    n.pixels = out.ravel()
    n.filepath_raw, n.file_format = path, 'PNG'
    n.save()
    print(os.path.basename(path), n.size[:])


def art(parts, aos, B, big=False):
    """assets/charbaman.png for the menus, and assets/suits/*.png for the shop."""
    R, P = solve(toast(), SEGS, 0.0)
    posed = []
    for q, v in zip(parts, skin(parts, R, P, B)):
        c = q.copy()
        c.v, c.w = v, None
        posed.append(c)
    hand = P['handR'] + np.asarray(R['handR']) @ V(0, -0.02, -0.085)
    prof = [(0.001, -0.15), (0.062, -0.15), (0.066, -0.13), (0.066, -0.06), (0.067, -0.06), (0.067, 0.05), (0.066, 0.05), (0.062, 0.1), (0.026, 0.17), (0.026, 0.2), (0.034, 0.2), (0.034, 0.235), (0.001, 0.235)]
    bottle = lathe(prof, 20, lambda i, j: 'gold' if i >= 9 else 'label' if 3 <= i <= 5 else 'juice')
    bottle.rot('y', 10).move(*hand)
    posed.append(bottle)
    allao = list(aos) + [1.0] * len(bottle.v)
    sc = bpy.context.scene
    sc.render.film_transparent = True
    os.makedirs(os.path.join(ROOT, 'assets/suits'), exist_ok=True)
    if big:
        ob = to_object('p', posed, {**dressed(None), 'juice': '#FF8A14', 'label': '#FFF4E6'}, allao)
        ob.data.materials.append(vcol_material())
        studio((0.05, 0, 0.96), 5.4, 8, 0.06, 78, (2340, 2860), '#fff0dc')
        sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0.75
        bpy.data.objects['sun'].rotation_euler = (0.9, 0.1, 0.45)
        render(os.path.join(ROOT, 'store/logo/hero.png'))
        return
    for name, suit in SUITS.items():
        colors = {**dressed(suit), 'juice': '#FF8A14', 'label': '#FFF4E6'}
        for path, size, rim in ([('assets/charbaman.png', (900, 1100), 9)] if name == 'classic' else []) + [(f'assets/suits/{name}.png', (340, 420), 3)]:
            ob = to_object('p', posed, colors, allao)
            ob.data.materials.append(vcol_material())
            studio((0.05, 0, 0.96), 5.4, 8, 0.06, 78, size, '#fff0dc')
            sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0.75
            bpy.data.objects['sun'].rotation_euler = (0.9, 0.1, 0.45)
            p = os.path.join(ROOT, path)
            render(p)
            bpy.data.objects.remove(ob)
            sticker(p, rim)


def preview(parts, aos, B, out):
    os.makedirs(out, exist_ok=True)
    mat = vcol_material()
    shots = [('rest', 0, 0), ('rest', 0, 160), ('run', 0.0, 140), ('run', 0.12, 60), ('run', 0.25, 60), ('run', 0.37, 60), ('run', 0.5, 60), ('run', 0.65, 170), ('jump', 0.1, 60), ('jump', 0.5, 60), ('jump', 0.9, 150), ('slide', 0.0, 60), ('slide', 0.0, 170), ('skate', 0.0, 60), ('idle', 0.28, 10), ('cheer', 0.25, 10), ('land', 1, 60), ('cheer', 0.75, 30)]
    for k, (clip, p, ang) in enumerate(shots):
        if clip == 'rest':
            vs = [q.v for q in parts]
        else:
            vs = skin(parts, *solve(CLIPS[clip][0](p), SEGS, CLIPS[clip][3]), B)
        posed = []
        for q, v in zip(parts, vs):
            c = q.copy()
            c.v, c.w = v, None
            posed.append(c)
        ob = to_object('p', posed, COLORS, aos)
        ob.data.materials.append(mat)
        studio((0, 0, 0.98), 5.2, ang, 0.2, 62, (420, 540))
        render(os.path.join(out, f'{k:02d}.png'))
        bpy.data.objects.remove(ob)


main()
