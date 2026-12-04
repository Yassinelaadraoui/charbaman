"""Small modelling kit on top of Blender for the game's Moroccan art.

Models are built as Parts (vertices, faces, a colour role per face, optional UVs and bone weights), shaded with
baked ambient occlusion, and written as compact TypeScript modules (src/game/three/morocco/*.ts) read by
src/game/three/morocco/decode.ts. Blender's frame is used throughout: z up, the model faces -y. The export turns
that into three.js' frame (y up, facing +z).
"""
import base64
import json
import math

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

TAU = math.pi * 2
V = lambda *a: np.array(a, float)
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) or 1)


class Part:
    def __init__(self, verts, faces, role='white', smooth=True, uvs=None, weights=None, double=False):
        self.v = np.array(verts, float).reshape(-1, 3)
        self.f = [tuple(int(i) for i in f) for f in faces]
        self.role = [role] * len(self.f) if isinstance(role, str) else list(role)
        self.smooth = smooth
        self.uv = uvs  # per face: list of (u, v) per corner, or None
        self.w = weights  # per vertex: {bone: weight}
        assert len(self.role) == len(self.f)

    def copy(self):
        p = Part(self.v.copy(), list(self.f), list(self.role), self.smooth, None if self.uv is None else [list(u) for u in self.uv])
        p.w = None if self.w is None else [dict(w) for w in self.w]
        return p

    def outward(self):
        """Wind the faces so they look away from the inside."""
        c = self.v.mean(0)
        vol = 0
        for f in self.f:
            a = self.v[f[0]] - c
            for i in range(1, len(f) - 1):
                vol += np.dot(a, np.cross(self.v[f[i]] - c, self.v[f[i + 1]] - c))
        return self.flip() if vol < 0 else self

    def flip(self):
        self.f = [f[::-1] for f in self.f]
        if self.uv:
            self.uv = [u[::-1] for u in self.uv]
        return self

    def move(self, x=0, y=0, z=0):
        self.v = self.v + V(x, y, z)
        return self

    def scale(self, sx, sy=None, sz=None):
        self.v = self.v * V(sx, sx if sy is None else sy, sx if sz is None else sz)
        if sx * (sx if sy is None else sy) * (sx if sz is None else sz) < 0:
            self.flip()
        return self

    def rot(self, axis, deg, about=(0, 0, 0)):
        self.v = (self.v - V(*about)) @ rotm(axis, math.radians(deg)).T + V(*about)
        return self

    def bind(self, w):
        """w: a bone name, or f(point) -> {bone: weight}."""
        self.w = [{w: 1.0} if isinstance(w, str) else w(p) for p in self.v]
        return self


def rotm(axis, a):
    """Rotation matrix about x, y, z or any vector, by a radians."""
    if isinstance(axis, str):
        axis = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[axis]
    x, y, z = unit(axis)
    c, s = math.cos(a), math.sin(a)
    C = 1 - c
    return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s], [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])


# ---------- Shapes ----------

def ring(center, rx, ry, n=12, power=2.0, R=None, angles=None):
    """An (super)ellipse in the xy plane; angle 0 is the front (-y), 90 degrees is +x."""
    a = np.linspace(0, TAU, n, endpoint=False) if angles is None else np.asarray(angles)
    s, c = np.sin(a), np.cos(a)
    e = 2.0 / power
    pts = np.stack([rx * np.sign(s) * np.abs(s) ** e, -ry * np.sign(c) * np.abs(c) ** e, np.zeros(len(a))], 1)
    if R is not None:
        pts = pts @ np.asarray(R).T
    return pts + np.asarray(center, float)


def loft(rings, role='white', cap0=True, cap1=True, closed=True, smooth=True, skip=None):
    """Skin a list of rings. role: a name or f(i, j) -> name for the quad between rings i and i+1 at segment j."""
    n = len(rings[0])
    v = np.concatenate(rings)
    f, r = [], []
    for i in range(len(rings) - 1):
        for j in range(n if closed else n - 1):
            if skip and skip(i, j):
                continue
            k = (j + 1) % n
            f.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j))
            r.append(role if isinstance(role, str) else role(i, j))
    extra = []
    for flag, base, i in ((cap0, 0, 0), (cap1, (len(rings) - 1) * n, len(rings) - 2)):
        if flag:
            c = len(v) + len(extra)
            extra.append(rings[0].mean(0) if base == 0 else rings[-1].mean(0))
            for j in range(n if closed else n - 1):
                k = (j + 1) % n
                f.append((base + k, base + j, c) if base == 0 else (base + j, base + k, c))
                r.append(role if isinstance(role, str) else role(i, j))
    if extra:
        v = np.concatenate([v, np.array(extra)])
    p = Part(v, f, r, smooth)
    return p.outward()


def lathe(profile, n=12, role='white', center=(0, 0, 0), power=2, smooth=True, cap0=True, cap1=True, sy=1):
    """profile: [(radius, z), ...]; role may be f(i, j)."""
    c = V(*center)
    return loft([ring(c + V(0, 0, z), max(r, 1e-4), max(r, 1e-4) * sy, n, power) for r, z in profile], role, cap0, cap1, smooth=smooth)


def frame_along(d, up=(0, 0, 1)):
    """A matrix whose third column is d (so a ring in xy stands across d)."""
    z = unit(d)
    u = np.asarray(up, float)
    if abs(np.dot(z, u)) > 0.97:
        u = V(0, -1, 0)
    x = unit(np.cross(u, z))
    return np.stack([x, np.cross(z, x), z], 1)


def tube(path, radii, n=8, role='white', cap0=True, cap1=True, flat=1.0, up=(0, 0, 1), smooth=True):
    """A tube along a polyline; radii one number or one per point; flat squashes it across `up`."""
    path = [np.asarray(p, float) for p in path]
    radii = [radii] * len(path) if np.isscalar(radii) else radii
    rings = []
    for i, p in enumerate(path):
        d = unit(path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)])
        rings.append(ring(p, radii[i], radii[i] * flat, n, R=frame_along(d, up)))
    return loft(rings, role, cap0, cap1, smooth=smooth)


def box(w, d, h, center=(0, 0, 0), role='white', bevel=0):
    """w along x, d along y, h along z."""
    x, y, z = w / 2, d / 2, h / 2
    if bevel:
        b = min(bevel, x * 0.9, y * 0.9, z * 0.9)
        rings = []
        for zz, k in ((-z, b), (-z + b, 0), (z - b, 0), (z, b)):
            X, Y = x - k, y - k
            rings.append(np.array([[-X, -Y, zz], [X, -Y, zz], [X, Y, zz], [-X, Y, zz]]))
        p = loft(rings, role, smooth=False)
    else:
        v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
        p = Part(v, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], role, False)
    return p.move(*center)


def ball(r, center=(0, 0, 0), role='white', n=10, m=7, s=(1, 1, 1)):
    prof = [(math.sin(math.pi * i / m) * r, -math.cos(math.pi * i / m) * r) for i in range(m + 1)]
    return lathe(prof, n, role, cap0=False, cap1=False).scale(*s).move(*center)


def poly(points, role='white', depth=0, normal=None):
    """A flat polygon (3D points), optionally extruded by depth along its normal."""
    p = np.array(points, float)
    if not depth:
        return Part(p, [tuple(range(len(p)))], role, False)
    nrm = unit(normal) if normal is not None else unit(np.cross(p[1] - p[0], p[2] - p[1]))
    n = len(p)
    v = np.concatenate([p, p + nrm * depth])
    f = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return Part(v, f, role, False).outward()


def khatam(r, inner=0.765):
    """Outline of the eight-point star (two overlapping squares), 2D."""
    return [(math.sin(TAU * i / 16) * (r if i % 2 == 0 else r * inner), math.cos(TAU * i / 16) * (r if i % 2 == 0 else r * inner)) for i in range(16)]


def fuse(parts, voxel=0.012, smooth=3, tris=600, role='skin'):
    """Melts overlapping parts into one organic surface (voxel remesh, smooth, decimate)."""
    ob = to_object('fuse', parts, plain=True)
    ctx = {'object': ob, 'active_object': ob, 'selected_objects': [ob], 'selected_editable_objects': [ob]}
    m = ob.modifiers.new('r', 'REMESH')
    m.mode = 'VOXEL'
    m.voxel_size = voxel
    s = ob.modifiers.new('s', 'SMOOTH')
    s.iterations = smooth
    s.factor = 0.5
    dg = bpy.context.evaluated_depsgraph_get()
    count = sum(len(p.vertices) - 2 for p in ob.evaluated_get(dg).data.polygons)
    d = ob.modifiers.new('d', 'DECIMATE')
    d.ratio = min(1, tris / count)
    dg = bpy.context.evaluated_depsgraph_get()
    me = ob.evaluated_get(dg).to_mesh()
    out = Part([v.co[:] for v in me.vertices], [tuple(p.vertices) for p in me.polygons], role)
    ob.evaluated_get(dg).to_mesh_clear()
    bpy.data.objects.remove(ob)
    return out.outward()


# ---------- Into Blender (previews, .blend files) ----------

def to_object(name, parts, colors=None, aos=None, plain=False, collection=None):
    me = bpy.data.meshes.new(name)
    vs, fs, off = [], [], 0
    for p in parts:
        vs.extend(map(tuple, p.v))
        fs.extend(tuple(i + off for i in f) for f in p.f)
        off += len(p.v)
    me.from_pydata(vs, [], fs)
    me.update()
    ob = bpy.data.objects.new(name, me)
    (collection or bpy.context.scene.collection).objects.link(ob)
    if plain:
        return ob
    ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
    uvl = me.uv_layers.new(name='UVMap') if any(p.uv for p in parts) else None
    li, off = 0, 0
    for p in parts:
        for k, f in enumerate(p.f):
            c = hexlin((colors or {}).get(p.role[k], '#ffffff'))
            for q, i in enumerate(f):
                a = 1.0 if aos is None else aos[off + i]
                ca.data[li].color = (c[0] * a, c[1] * a, c[2] * a, 1)
                if uvl:
                    u = p.uv[k][q] if p.uv else (0.004, 0.004)
                    uvl.data[li].uv = (u[0], 1 - u[1])  # the atlas's v runs down
                li += 1
        off += len(p.v)
    flags, o = [], 0
    for p in parts:
        flags += [p.smooth] * len(p.f)
    me.polygons.foreach_set('use_smooth', flags)
    groups = {}
    off = 0
    for p in parts:
        if p.w:
            for i, w in enumerate(p.w):
                for b, x in w.items():
                    if b not in groups:
                        groups[b] = ob.vertex_groups.new(name=b)
                    groups[b].add([off + i], float(x), 'REPLACE')
        off += len(p.v)
    return ob


def hexlin(h):
    h = h.lstrip('#')
    return [(lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)]


def vcol_material(name='vcol', atlas=None, rough=0.75):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = rough
    a = nt.nodes.new('ShaderNodeVertexColor')
    a.layer_name = 'Col'
    if atlas:
        t = nt.nodes.new('ShaderNodeTexImage')
        t.image = bpy.data.images.load(atlas, check_existing=True)
        mx = nt.nodes.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        mx.blend_type = 'MULTIPLY'
        mx.inputs[0].default_value = 1
        nt.links.new(a.outputs['Color'], mx.inputs[6])
        nt.links.new(t.outputs['Color'], mx.inputs[7])
        nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    else:
        nt.links.new(a.outputs['Color'], b.inputs['Base Color'])
    return m


# ---------- Shading ----------

def fan(f):
    return [(f[0], f[i], f[i + 1]) for i in range(1, len(f) - 1)]


def bake_ao(parts, dist=0.6, rays=48, strength=0.75, ground=True, floor=0.35):
    """Ambient occlusion per vertex by casting rays at the whole model (and the ground)."""
    vs, fs, off = [], [], 0
    for p in parts:
        vs.extend(Vector(v) for v in p.v)
        fs.extend(tuple(i + off for i in t) for f in p.f for t in fan(f))
        off += len(p.v)
    if ground:
        b = len(vs)
        vs += [Vector(c) for c in ((-50, -50, -0.01), (50, -50, -0.01), (50, 50, -0.01), (-50, 50, -0.01))]
        fs += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
    tree = BVHTree.FromPolygons(vs, fs, all_triangles=True)
    g = (1 + 5 ** 0.5) / 2
    dirs = []
    for i in range(rays):  # cosine-weighted hemisphere
        u = (i + 0.5) / rays
        r, a = math.sqrt(u), TAU * i / g
        dirs.append((r * math.cos(a), r * math.sin(a), math.sqrt(1 - u)))
    D = np.array(dirs)
    out = []
    for p in parts:
        nrm = vertex_normals(p)
        for v, n in zip(p.v, nrm):
            if np.dot(n, n) < 1e-9:
                out.append(1.0)
                continue
            F = frame_along(n, (0.3, 0.2, 1))
            o = Vector(v + n * 0.012)
            occ = 0
            for d in D @ F.T:
                h = tree.ray_cast(o, Vector(d), dist)
                if h[0] is not None:
                    occ += 1 - (h[3] / dist) * 0.8
            out.append(max(floor, 1 - strength * occ / rays * 1.25))
    return np.array(out)


def face_normal(p, f):
    a = p.v[list(f)]
    n = np.zeros(3)
    for i in range(1, len(a) - 1):
        n += np.cross(a[i] - a[0], a[i + 1] - a[0])
    return n


def vertex_normals(p):
    n = np.zeros_like(p.v)
    for f in p.f:
        fn = face_normal(p, f)
        for i in f:
            n[i] += fn
    l = np.linalg.norm(n, axis=1, keepdims=True)
    return n / np.where(l == 0, 1, l)


# ---------- Export ----------

b64 = lambda a: base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
to_three = lambda v: np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)


def pack(parts, aos, bones=None, poses=None):
    """Indexed triangles with one vertex per distinct (position, normal, role, uv). poses: list of functions or
    arrays giving every part's vertices in other poses (morph targets)."""
    roles = []
    for p in parts:
        for r in p.role:
            if r not in roles:
                roles.append(r)
    key2i, idx = {}, []
    src, nor, rol, ao, uvs, soft, use = [], [], [], [], [], [], []
    off = 0
    use_uv = any(p.uv for p in parts)
    for pi, p in enumerate(parts):
        vn = vertex_normals(p)
        for k, f in enumerate(p.f):
            fn = unit(face_normal(p, f))
            corner = []
            for q, i in enumerate(f):
                sm = p.smooth and np.dot(vn[i], fn) > 0.35
                n = vn[i] if sm else fn
                uv = p.uv[k][q] if p.uv else (0.004, 0.004)
                key = (off + i, tuple(np.round(n * 24).astype(int)), p.role[k], round(uv[0], 4), round(uv[1], 4))
                if key not in key2i:
                    key2i[key] = len(src)
                    src.append(off + i)
                    nor.append(n)
                    soft.append(sm)
                    rol.append(roles.index(p.role[k]))
                    ao.append(aos[off + i])
                    uvs.append(uv)
                corner.append(key2i[key])
            use.append((pi, k, corner))
            for t in fan(corner):
                idx.extend(t)
        off += len(p.v)
    allv = np.concatenate([p.v for p in parts])
    src = np.array(src)
    sets = [to_three(allv[src])] + [to_three(np.concatenate(x)[src] if isinstance(x, list) else x[src]) for x in (poses or [])]
    lo = np.min([s.min(0) for s in sets], 0)
    span = np.maximum(np.max([s.max(0) for s in sets], 0) - lo, 1e-5)
    q = lambda s: b64(np.round((s - lo) / span * 65535).astype('<u2'))
    assert len(src) < 65536, len(src)
    out = {
        'roles': roles, 'min': [round(float(x), 5) for x in lo], 'span': [round(float(x), 5) for x in span],
        'pos': q(sets[0]), 'nor': b64(np.round(to_three(np.array(nor)) * 127).astype('i1')),
        'role': b64(np.array(rol, 'u1')), 'ao': b64(np.round(np.array(ao) * 255).astype('u1')), 'index': b64(np.array(idx, '<u2')),
    }
    if use_uv:
        out['uv'] = b64(np.round(np.clip(np.array(uvs), 0, 1) * 65535).astype('<u2'))
    if poses:
        out['frames'] = [q(s) for s in sets[1:]]
        out['frameNor'] = []
        for x in poses:
            ns = []
            for p, v in zip(parts, x):
                c = p.copy()
                c.v = np.asarray(v)
                ns.append((c, vertex_normals(c)))
            fn = np.zeros((len(src), 3))
            seen = set()
            for pi, fi, corner in use:
                c, vn = ns[pi]
                f = c.f[fi]
                n0 = unit(face_normal(c, f))
                for i, out_i in zip(f, corner):
                    if out_i not in seen:
                        seen.add(out_i)
                        fn[out_i] = vn[i] if soft[out_i] else n0
            out['frameNor'].append(b64(np.round(to_three(fn) * 127).astype('i1')))
    if bones:
        ws = []
        for p in parts:
            ws.extend(p.w)
        ji, jw = np.zeros((len(src), 4), 'u1'), np.zeros((len(src), 4))
        for k, i in enumerate(src):
            top = sorted(ws[i].items(), key=lambda t: -t[1])[:4]
            tot = sum(x for _, x in top)
            for s, (b, x) in enumerate(top):
                ji[k, s], jw[k, s] = bones.index(b), x / tot
        wq = np.round(jw * 255).astype(int)
        wq[:, 0] += 255 - wq.sum(1)
        out['joints'], out['weights'] = b64(ji), b64(wq.astype('u1'))
    out['tris'] = len(idx) // 3
    return out


def write_ts(path, items, note, kind='MoMesh'):
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(f"// Generated by scripts/blender/{note}. Do not edit by hand.\nimport type {{ {kind} }} from './types';\n")
        for name, d in items.items():
            f.write(f'\nexport const {name}: {kind} = {json.dumps(d, separators=(",", ":"))};\n')


# ---------- Studio ----------

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def studio(target, dist, angle=30, height=0.35, lens=60, size=(700, 900), bg='#f2b98a'):
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.view_settings.view_transform = 'Standard'
    w = sc.world or bpy.data.worlds.new('w')
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (*hexlin(bg), 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 0.8
    if 'sun' not in bpy.data.objects:
        l = bpy.data.lights.new('sun', 'SUN')
        l.energy = 3
        l.angle = 0.1
        o = bpy.data.objects.new('sun', l)
        o.rotation_euler = (0.8, 0.15, -0.5)
        sc.collection.objects.link(o)
    cam = bpy.data.objects.get('cam')
    if not cam:
        cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
        sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.lens = lens
    a = math.radians(angle)
    t = Vector(target)
    cam.location = t + Vector((math.sin(a) * dist, -math.cos(a) * dist, dist * height))
    cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()


def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
