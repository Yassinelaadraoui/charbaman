import * as THREE from 'three';
import { CITIES, type City, type Landmark } from '../cities';
import type { Entity } from '../engine';
import { TAXI_PARTS } from './taxiMesh';
import type { BakedModel } from './models/types';
import { bakedGeometry, bakedTexture } from './models/decode';
import { atlasMaterial, cityJobs, moroccanLandmark, prop } from './morocco/city';
import { CYCLES, peopleJobs, person } from './morocco/people';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { BANKNOTE } from './models/banknote';
import { BUS_STOP } from './models/busStop';
import { CHICKEN } from './models/chicken';
import { DONKEY } from './models/donkey';
import { MINE_SIGN } from './models/mineSign';
import { TAGINE } from './models/tagine';
import { JUICE_BOTTLE } from './models/juiceBottle';
import { DACIA } from './models/dacia';
import { POLICE_CAR } from './models/policeCar';

// Low-poly, flat-shaded props in the spirit of the PS1 original.
// Geometries and materials are shared and cached so pooled objects are cheap.

const geoCache = new Map<string, THREE.BufferGeometry>();
const matCache = new Map<string, THREE.Material>();

export function geo<T extends THREE.BufferGeometry>(key: string, make: () => T): T {
  let g = geoCache.get(key);
  if (!g) {
    g = make();
    geoCache.set(key, g);
  }
  return g as T;
}

export function mat(color: number | string, opts: { emissive?: boolean; transparent?: number } = {}) {
  const key = `${color}|${opts.emissive ? 1 : 0}|${opts.transparent ?? ''}`;
  let m = matCache.get(key);
  if (!m) {
    m = opts.emissive
      ? new THREE.MeshBasicMaterial({ color, transparent: opts.transparent !== undefined, opacity: opts.transparent ?? 1 })
      : new THREE.MeshLambertMaterial({ color, flatShading: true, transparent: opts.transparent !== undefined, opacity: opts.transparent ?? 1 });
    matCache.set(key, m);
  }
  return m;
}

const box = (w: number, h: number, d: number, color: number | string, x = 0, y = 0, z = 0) => {
  const m = new THREE.Mesh(geo(`box${w},${h},${d}`, () => new THREE.BoxGeometry(w, h, d)), mat(color));
  m.position.set(x, y, z);
  return m;
};
const cyl = (rt: number, rb: number, h: number, seg: number, color: number | string, x = 0, y = 0, z = 0) => {
  const m = new THREE.Mesh(geo(`cyl${rt},${rb},${h},${seg}`, () => new THREE.CylinderGeometry(rt, rb, h, seg)), mat(color));
  m.position.set(x, y, z);
  return m;
};
const sphere = (r: number, color: number | string, x = 0, y = 0, z = 0, seg = 8) => {
  const m = new THREE.Mesh(geo(`sph${r},${seg}`, () => new THREE.SphereGeometry(r, seg, Math.max(4, seg - 2))), mat(color));
  m.position.set(x, y, z);
  return m;
};

// Draw calls are what phones choke on, and a lamp built from nine boxes costs nine of them. flat() builds a
// prop once, merges its plain coloured parts into one vertex-coloured mesh per material kind, and hands out
// cheap clones that share it. Named parts (spinning stars, police lights) and textured models stay separate.
const flatCache = new Map<string, THREE.Object3D>();
const flatMats = new Map<string, THREE.Material>();

export function flat(key: string, build: () => THREE.Object3D): THREE.Object3D {
  let t = flatCache.get(key);
  if (!t) {
    t = flatten(build());
    flatCache.set(key, t);
  }
  return t.clone();
}

function flatMat(basic: boolean, side: THREE.Side) {
  const key = `${basic ? 'b' : 'l'}${side}`;
  let m = flatMats.get(key);
  if (!m) {
    m = basic ? new THREE.MeshBasicMaterial({ vertexColors: true, side }) : new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true, side });
    flatMats.set(key, m);
  }
  return m;
}

export function flatten(root: THREE.Object3D): THREE.Object3D {
  root.updateMatrixWorld(true);
  const inv = root.matrixWorld.clone().invert();
  const rel = new THREE.Matrix4();
  const out = new THREE.Group();
  out.name = root.name;
  out.userData = { ...root.userData };
  out.position.copy(root.position);
  out.quaternion.copy(root.quaternion);
  out.scale.copy(root.scale);
  const buckets = new Map<string, { basic: boolean; side: THREE.Side; geos: THREE.BufferGeometry[] }>();
  const walk = (o: THREE.Object3D) => {
    const m = o as THREE.Mesh;
    const material = m.isMesh ? (m.material as THREE.MeshLambertMaterial | THREE.MeshBasicMaterial) : null;
    const plain =
      !!material &&
      !Array.isArray(material) &&
      (material.type === 'MeshLambertMaterial' || material.type === 'MeshBasicMaterial') &&
      !material.map &&
      !material.vertexColors &&
      !material.transparent &&
      !m.morphTargetInfluences;
    if (o !== root && (o.name || o.userData.animate || (m.isMesh && !plain))) {
      // Keep it whole, placed where it sat inside the prop.
      const keep = o.clone();
      rel.multiplyMatrices(inv, o.matrixWorld).decompose(keep.position, keep.quaternion, keep.scale);
      out.add(keep);
      return;
    }
    if (plain) {
      const src = m.geometry;
      const g = new THREE.BufferGeometry();
      const pos = (src.index ? src.toNonIndexed() : src).attributes.position.clone();
      g.setAttribute('position', pos);
      g.applyMatrix4(rel.multiplyMatrices(inv, o.matrixWorld));
      g.computeVertexNormals();
      const c = material!.color;
      const col = new Float32Array(pos.count * 3);
      for (let i = 0; i < pos.count; i++) col.set([c.r, c.g, c.b], i * 3);
      g.setAttribute('color', new THREE.BufferAttribute(col, 3));
      const basic = material!.type === 'MeshBasicMaterial';
      const key = `${basic}${material!.side}`;
      const b = buckets.get(key) ?? { basic, side: material!.side, geos: [] };
      b.geos.push(g);
      buckets.set(key, b);
    }
    o.children.forEach(walk);
  };
  walk(root);
  for (const b of buckets.values()) {
    const merged = mergeGeometries(b.geos);
    if (merged) out.add(new THREE.Mesh(merged, flatMat(b.basic, b.side)));
  }
  return out;
}

// Models baked by scripts/bake-model.py (base at y=0, centred on x/z), each with its own texture atlas.
const bakedMats = new Map<string, THREE.Material>();

// People and animals get smooth normals; everything else keeps flat PS1 facets.
const SMOOTH = new Set(['chicken', 'donkey']);

// Decoding an atlas (pure-JS JPEG) is the slow part of building a model, so each atlas is decoded once and
// shared by every model key that uses it unpainted (the police car and the chaser van, the two bottles).
const bakedTextures = new Map<BakedModel, THREE.Texture>();
type Recolor = (px: Uint8Array, i: number) => void;

function bakedMaterial(key: string, data: BakedModel, recolor?: Recolor) {
  let material = bakedMats.get(key);
  if (!material) {
    let map = recolor ? undefined : bakedTextures.get(data);
    if (!map) {
      map = bakedTexture(data, recolor);
      if (!recolor) bakedTextures.set(data, map);
    }
    // Cut-out textures (palm fronds) use alpha testing: no sorting, cheap on phones.
    material = new THREE.MeshLambertMaterial({ map, side: THREE.DoubleSide, alphaTest: data.alpha ? 0.5 : 0 });
    bakedMats.set(key, material);
  }
  return material;
}

const bakedGeo = (key: string, data: BakedModel) => geo(`model-${key}`, () => bakedGeometry(data, SMOOTH.has(key)));

export function model(key: string, data: BakedModel, fit: { height?: number; length?: number; maxSide?: number }, recolor?: Recolor) {
  const m = new THREE.Mesh(bakedGeo(key, data), bakedMaterial(key, data, recolor));
  const [w, h, d] = data.size;
  let k = fit.length !== undefined ? fit.length / Math.max(w, d) : (fit.height ?? 1) / h;
  if (fit.maxSide !== undefined) k = Math.min(k, fit.maxSide / Math.max(w, d));
  m.scale.setScalar(k);
  return m;
}

// Models baked with poses (bake-model.py --frames) blend between them with morph targets.
// `phase` counts poses: 2.5 is halfway from the third pose to the fourth. Looping wraps the last pose
// back to the first; otherwise it plays forward and back (for motions that are not a cycle).
export function animate(o: THREE.Object3D, phase: number, loop = true) {
  o.traverse((c) => {
    // Models built in code move their own parts.
    const own = c.userData.animate as ((phase: number, loop: boolean) => void) | undefined;
    if (own) own(phase, loop);
    const infl = (c as THREE.Mesh).morphTargetInfluences;
    if (!infl) return;
    const n = infl.length + 1;
    let f: number;
    if (loop) f = ((phase % n) + n) % n;
    else {
      const p = ((phase % (2 * n - 2)) + 2 * n - 2) % (2 * n - 2);
      f = p <= n - 1 ? p : 2 * n - 2 - p;
    }
    const a = Math.floor(f);
    const w = f - a;
    const b = loop ? (a + 1) % n : Math.min(a + 1, n - 1);
    infl.fill(0);
    if (a > 0) infl[a - 1] += 1 - w;
    if (b > 0) infl[b - 1] += w;
  });
}

const ORANGE = 0xff7a00;
const GOLD = 0xffd23f;
const WHITE = 0xffffff;

export function charbaBottle(scale = 1) {
  const g = new THREE.Group();
  g.add(cyl(0.16, 0.16, 0.42, 10, ORANGE, 0, 0.21));
  g.add(cyl(0.165, 0.165, 0.12, 10, WHITE, 0, 0.22));
  g.add(cyl(0.06, 0.15, 0.14, 10, ORANGE, 0, 0.49));
  g.add(cyl(0.05, 0.05, 0.12, 8, ORANGE, 0, 0.62));
  g.add(cyl(0.065, 0.065, 0.05, 8, GOLD, 0, 0.7));
  g.scale.setScalar(scale);
  return g;
}

const TAXI_COLORS: Record<string, number> = {
  dark: 0x1a1a1a,
  tyre: 0x111111,
  glass: 0x22313f,
  chrome: 0xb8bcc2,
  rim: 0x8a8f96,
  headlight: 0xfff4d0,
  taillight: 0xff2e2e,
  sign: 0xffffff,
};

// Double-sided: the decimated shell has some thin panels whose back faces we can see.
const taxiMats = new Map<string, THREE.Material>();
function taxiMat(part: string, color: number | string) {
  const key = `${part}|${color}`;
  let m = taxiMats.get(key);
  if (!m) {
    m =
      part === 'headlight' || part === 'taillight'
        ? new THREE.MeshBasicMaterial({ color, side: THREE.DoubleSide })
        : new THREE.MeshLambertMaterial({ color, flatShading: true, side: THREE.DoubleSide });
    taxiMats.set(key, m);
  }
  return m;
}

// The Dacia is bright green; repaint it cream like a grand taxi.
const grandTaxiPaint = (px: Uint8Array, i: number) => {
  const r = px[i];
  const g = px[i + 1];
  const b = px[i + 2];
  if (g > r * 1.25 && g > b * 1.25) {
    const k = Math.min(1, 0.45 + (0.7 * g) / 255);
    px[i] = 242 * k;
    px[i + 1] = 232 * k;
    px[i + 2] = 204 * k;
  }
};

// Traffic mixes petit taxis, Dacia grand taxis and plenty of police vans. Oncoming cars (vz < 0) face you.
function car(e: Entity, c: City) {
  const r = ((Math.imul(e.id + 1, 2654435761) >>> 0) % 100) / 100;
  const g = new THREE.Group();
  if (r < 0.45) g.add(taxi(c));
  else if (r < 0.7) {
    const m = model('dacia', DACIA, { length: 4.0 }, grandTaxiPaint);
    m.rotation.y = Math.PI; // front is +z; drive away from the camera
    g.add(m);
  } else {
    const m = model('police', POLICE_CAR, { length: 4.0 });
    m.rotation.y = -Math.PI / 2; // modelled lengthwise along x, nose at -x
    g.add(m);
    // A light bar on the roof; the scene flashes it red and blue.
    const roof = POLICE_CAR.size[1] * m.scale.y;
    g.add(box(0.9, 0.12, 0.28, 0x222222, 0, roof + 0.02, 0.3));
    for (const [name, x, color] of [['sirenR', -0.24, 0xff2b2b], ['sirenB', 0.24, 0x2b6bff]] as const) {
      const light = new THREE.Mesh(geo('siren', () => new THREE.BoxGeometry(0.36, 0.14, 0.3)), mat(color, { emissive: true }));
      light.position.set(x, roof + 0.12, 0.3);
      light.name = name;
      g.add(light);
    }
  }
  if (e.vz < 0) g.rotation.y = Math.PI; // coming at you
  return g;
}

// Petit taxi built from the decimated taxi model; only the body takes the city colour.
function build_taxi(c: City) {
  const g = new THREE.Group();
  for (const [name, part] of Object.entries(TAXI_PARTS)) {
    const geom = geo(`taxi-${name}`, () => {
      const b = new THREE.BufferGeometry();
      b.setAttribute('position', new THREE.Float32BufferAttribute(part.p, 3));
      b.setIndex(part.i);
      b.computeVertexNormals();
      return b;
    });
    g.add(new THREE.Mesh(geom, taxiMat(name, name === 'body' ? c.taxi : TAXI_COLORS[name])));
  }
  g.rotation.y = Math.PI; // model faces +z; traffic drives away from the camera like the hero
  return g;
}

// The donkey's walk: 8 poses of a 1.07 s cycle.
export const DONKEY_CYCLE = { poses: 8, seconds: 1.0667 };

// A donkey pulling a fruit cart down the street toward you, its driver on the bench with the reins.
// Faces +z (toward the player); about 3.6 m from the donkey's nose to the tailboard.
function donkeyCart(c: City) {
  const g = new THREE.Group();
  const donkey = model('donkey', DONKEY, { length: 1.9 });
  donkey.rotation.y = -Math.PI / 2; // the model faces +x
  donkey.position.z = 0.95;
  donkey.name = 'donkey';
  const driver = person('driver');
  driver.position.set(0, 0.88, -0.43); // on the bench
  driver.name = 'driver';
  g.add(donkey, prop(c, 'CART'), driver);
  return g;
}
export const DRIVER_CYCLE = CYCLES.driver;

// Obstacles as wide as the road; modelled for the standard 6 m.
function across(e: Entity, c: City, name: 'CRATES' | 'POTROW' | 'BEAM' | 'CHECKPOINT' | 'FINISH') {
  const o = prop(c, name);
  o.scale.x = e.w / 3;
  return o;
}

// The checkpoint: a tiled arch with a gold khatam, the eight-pointed star, turning in it until you run through.
function checkpoint(e: Entity, c: City) {
  const g = new THREE.Group();
  g.add(across(e, c, 'CHECKPOINT'));
  const star = flat('khatam', () => {
    const k = new THREE.Group();
    for (const a of [0, Math.PI / 4]) {
      const b = box(0.46, 0.46, 0.1, GOLD);
      b.rotation.z = a;
      k.add(b);
    }
    k.add(box(0.2, 0.2, 0.14, ORANGE));
    return k;
  });
  star.name = 'spin';
  star.position.y = 3.3;
  g.add(star);
  return g;
}

export function tajinePickup(width = 0.6) {
  const g = new THREE.Group();
  g.add(model('tagine', TAGINE, { length: width }));
  return g;
}

export function skateboard(c: City = CITIES[0]) {
  return prop(c, 'BOARD');
}

// Power-up: a red horseshoe magnet with silver tips, standing up so it reads from behind.
function build_magnetPickup() {
  const g = new THREE.Group();
  const R = 0.26;
  for (let k = 0; k <= 6; k++) {
    const a = (k / 6) * Math.PI; // the bend, bottom half of a ring
    const seg = box(0.13, 0.13, 0.16, 0xd62828, Math.cos(a) * R, 0.55 - Math.sin(a) * R, 0);
    seg.rotation.z = a;
    g.add(seg);
  }
  for (const sx of [-1, 1]) {
    g.add(box(0.14, 0.22, 0.16, 0xd62828, sx * R, 0.66, 0));
    g.add(box(0.15, 0.12, 0.17, 0xdfe6ec, sx * R, 0.82, 0));
  }
  return g;
}

// Power-up: a round shield badge, green zellige star on a white rim.
function build_shieldPickup() {
  const g = new THREE.Group();
  const rim = cyl(0.36, 0.36, 0.08, 16, 0xf1faee, 0, 0.6, 0);
  rim.rotation.x = Math.PI / 2;
  const face = cyl(0.3, 0.3, 0.1, 16, 0x1d7a46, 0, 0.6, 0);
  face.rotation.x = Math.PI / 2;
  g.add(rim, face);
  for (const r of [0, Math.PI / 4]) {
    const star = box(0.28, 0.28, 0.12, GOLD, 0, 0.6, 0);
    star.rotation.z = r;
    g.add(star);
  }
  return g;
}

// The collectible Charba: an orange juice bottle.
function juice() {
  const g = new THREE.Group();
  g.add(model('juice', JUICE_BOTTLE, { height: 0.8 }));
  return g;
}

// A rare 200 dirham note bundle.
function cash() {
  const g = new THREE.Group();
  const m = model('cash', BANKNOTE, { length: 0.9 });
  m.rotation.x = -0.5; // tilted toward the camera so the note shows
  g.add(m);
  return g;
}

export function entityObject(e: Entity, c: City): THREE.Object3D {
  switch (e.kind) {
    case 'can':
      return juice();
    case 'cash':
      return cash();
    case 'crate':
      return across(e, c, c.id === 'safi' ? 'POTROW' : 'CRATES'); // potters' wares in Safi, the pottery capital
    case 'awning':
      return across(e, c, 'BEAM'); // rugs hung low across the street
    case 'taxi':
      return car(e, c);
    case 'scooter':
      return person('scooter', e.id);
    case 'donkey':
      return donkeyCart(c);
    case 'checkpoint':
      return checkpoint(e, c);
    case 'finish':
      return across(e, c, 'FINISH');
    case 'tajine':
      return tajinePickup();
    case 'skate':
      return skateboard(c);
    case 'magnet':
      return flat('magnet', build_magnetPickup);
    case 'shield':
      return flat('shield', build_shieldPickup);
    case 'melon':
      return melon();
    case 'hole':
      return e.w > 1 ? flat(`trench|${e.w}|${e.depth}`, () => build_trench(e)) : flat('manhole-open', build_openManhole);
    case 'ramp':
      return flat('ramp', build_ramp);
  }
}

// A watermelon, striped dark and light green, rolling: the stripes run round the long axis so the roll shows.
let melonGeo: THREE.BufferGeometry | undefined;
let melonMat: THREE.Material | undefined;
function melon() {
  if (!melonGeo) {
    const g = new THREE.SphereGeometry(0.3, 14, 10).toNonIndexed();
    g.scale(0.85, 0.92, 1.15);
    g.rotateZ(Math.PI / 2); // long axis across the street, so it rolls end over end toward you
    const pos = g.attributes.position;
    const col = new Float32Array(pos.count * 3);
    const dark = new THREE.Color(0x1e5a22);
    const light = new THREE.Color(0x5fa83a);
    for (let i = 0; i < pos.count; i += 3) {
      // One colour per triangle, from the angle of its centre around the long (x) axis.
      const y = (pos.getY(i) + pos.getY(i + 1) + pos.getY(i + 2)) / 3;
      const z = (pos.getZ(i) + pos.getZ(i + 1) + pos.getZ(i + 2)) / 3;
      const c = Math.sin(Math.atan2(z, y) * 7) > 0.2 ? dark : light;
      for (let k = 0; k < 3; k++) col.set([c.r, c.g, c.b], (i + k) * 3);
    }
    g.setAttribute('color', new THREE.BufferAttribute(col, 3));
    g.computeVertexNormals();
    melonGeo = g;
    melonMat = new THREE.MeshLambertMaterial({ vertexColors: true });
  }
  const o = new THREE.Group();
  const roll = new THREE.Mesh(melonGeo, melonMat);
  roll.name = 'roll';
  roll.position.y = 0.28;
  o.add(roll);
  return o;
}

// Roadworks right across the street: a dark trench with dirt heaped along both lips, red and white barriers on
// the kerbs and a couple of cones.
function build_trench(e: Entity) {
  const g = new THREE.Group();
  const w = e.w * 2;
  const d = e.depth;
  g.add(box(w, 0.02, d, 0x15100c, 0, 0.025, 0));
  g.add(box(w, 0.02, d * 0.55, 0x0a0806, 0, 0.03, 0));
  for (const sz of [-1, 1]) {
    for (let i = 0; i < 6; i++) {
      const lump = box(w / 6 + 0.1, 0.12 + (i % 3) * 0.04, 0.35, i % 2 ? 0x8b6a4a : 0x7a5a3c, -w / 2 + (i + 0.5) * (w / 6), 0.06, sz * (d / 2 + 0.12));
      lump.rotation.y = (i % 2 ? 0.05 : -0.05) * sz;
      g.add(lump);
    }
  }
  for (const sx of [-1, 1]) {
    // A striped barrier on each kerb.
    for (let k = 0; k < 4; k++) g.add(box(0.22, 0.22, 0.12, k % 2 ? 0xffffff : 0xd62828, sx * (e.w + 0.3), 0.85, -0.33 + k * 0.22));
    g.add(box(0.06, 0.85, 0.06, 0x444444, sx * (e.w + 0.3), 0.42, -0.4));
    g.add(box(0.06, 0.85, 0.06, 0x444444, sx * (e.w + 0.3), 0.42, 0.4));
    // A cone at the lip.
    g.add(cyl(0.02, 0.14, 0.42, 8, ORANGE, sx * (e.w - 0.25), 0.21, d / 2 + 0.45));
    g.add(cyl(0.075, 0.1, 0.07, 8, WHITE, sx * (e.w - 0.25), 0.24, d / 2 + 0.45));
  }
  return g;
}

// An open manhole: the dark hole and its cover lying askew beside it, with a cone to warn you.
function build_openManhole() {
  const g = new THREE.Group();
  g.add(cyl(0.52, 0.52, 0.02, 16, 0x0a0806, 0, 0.03, 0));
  g.add(cyl(0.58, 0.58, 0.02, 16, 0x5a5a5a, 0, 0.022, 0));
  const lid = cyl(0.5, 0.5, 0.05, 16, 0x3d3d3d, 0.55, 0.06, -0.55);
  lid.rotation.z = 0.12;
  g.add(lid);
  g.add(cyl(0.02, 0.14, 0.42, 8, ORANGE, -0.45, 0.21, 0.6));
  g.add(cyl(0.075, 0.1, 0.07, 8, WHITE, -0.45, 0.24, 0.6));
  return g;
}

// A plank ramp, low end toward you, with orange chevrons up the middle.
function build_ramp() {
  const g = new THREE.Group();
  const L = 2.45;
  const H = 0.5;
  const a = Math.atan2(H, L);
  const deck = box(1.4, 0.06, L, 0xb07a45, 0, H / 2, 0);
  deck.rotation.x = a;
  g.add(deck);
  for (let k = 0; k < 3; k++) {
    const z = 0.7 - k * 0.6;
    const ch = box(0.5, 0.02, 0.14, k % 2 ? WHITE : ORANGE, 0, H / 2 - Math.tan(a) * z + 0.045, z);
    ch.rotation.x = a;
    g.add(ch);
  }
  // Trestle under the high end and the side rails.
  g.add(box(1.3, H, 0.1, 0x6e4a2a, 0, H / 2, -L / 2 + 0.06));
  for (const sx of [-1, 1]) {
    const rail = box(0.06, 0.1, L, 0x6e4a2a, sx * 0.68, H / 2 + 0.06, 0);
    rail.rotation.x = a;
    g.add(rail);
  }
  return g;
}

const hashN = (i: number) => {
  let x = Math.imul(i ^ 0x2c1b3c6d, 0x297a2d39);
  x ^= x >>> 15;
  return ((Math.imul(x, 0x85ebca6b) ^ (x >>> 13)) >>> 0) / 4294967296;
};
// Every baked model a run can show, keyed as model() keys them, so they can be decoded ahead of time.
const STREET_MODELS: [string, BakedModel, Recolor?][] = [
  ['dacia', DACIA, grandTaxiPaint],
  ['police', POLICE_CAR],
  ['police-chaser', POLICE_CAR],
  ['juice', JUICE_BOTTLE],
  ['juice-giant', JUICE_BOTTLE],
  ['cash', BANKNOTE],
  ['tagine', TAGINE],
  ['donkey', DONKEY],
  ['chicken', CHICKEN],
  ['busstop', BUS_STOP],
  ['minesign', MINE_SIGN],
];
// One small piece of up-front work. Running a job twice is harmless: everything it builds is cached.
export type WarmJob = { key: string; run: () => void };

// The decoding a city needs before its first frame (no city: every city, for the endless run), split into
// small jobs so a loader can keep moving between them and the menus can do them in the background.
export function warmJobs(c?: City): WarmJob[] {
  const jobs: WarmJob[] = [];
  const add = (key: string, data: BakedModel, recolor?: Recolor) => {
    jobs.push({ key: `tex:${key}`, run: () => bakedMaterial(key, data, recolor) });
    jobs.push({ key: `geo:${key}`, run: () => bakedGeo(key, data) });
  };
  for (const [key, data, recolor] of STREET_MODELS) add(key, data, recolor);
  for (const city of c ? [c] : CITIES) jobs.push(...cityJobs(city));
  jobs.push(...peopleJobs);
  return jobs;
}

// Decode a city's models up front (at the start screen) so nothing stutters mid-run.
export function warmModels(c: City) {
  for (const j of warmJobs(c)) j.run();
}

// The decoded atlas of a model key, so the renderer can upload it to the GPU before the run, not mid-run.
export const bakedMap = (key: string) => (key === 'atlas' ? atlasMaterial() : bakedMats.get(key) as THREE.MeshLambertMaterial | undefined)?.map ?? undefined;

// A bus shelter on the pavement, open side to the street.
export function busStop(side: number) {
  const g = new THREE.Group();
  const m = model('busstop', BUS_STOP, { height: 2.6 });
  m.rotation.y = -side * (Math.PI / 2);
  g.add(m);
  return g;
}

// The little animals are built from simple shapes, PS1 style, and move their parts in code. Their phases
// follow the same pose counts as the baked models (animate()), so the scene drives them the same way.
const ellipsoid = (r: number, sx: number, sy: number, sz: number, color: number, x = 0, y = 0, z = 0, seg = 8) => {
  const m = sphere(r, color, x, y, z, seg);
  m.scale.set(sx, sy, sz);
  return m;
};

// A street cat padding along the foot of the houses toward you (faces +z). One walk cycle is 8 "poses".
export const CAT_CYCLE = { poses: 8, seconds: 0.767, speed: 0.8 };
const CAT_COATS = [0xd98a3a, 0x2a2a2a, 0xe6e1d6, 0x8c8378, 0xc9a27a];
export function cat(seed = 0) {
  const coat = CAT_COATS[Math.abs(Math.floor(seed)) % CAT_COATS.length];
  const g = new THREE.Group();
  const body = new THREE.Group();
  body.add(ellipsoid(0.1, 0.8, 0.72, 2.0, coat, 0, 0.2, 0));
  const head = new THREE.Group();
  head.position.set(0, 0.28, 0.24);
  head.add(sphere(0.075, coat, 0, 0, 0, 7));
  for (const sx of [-1, 1]) {
    const ear = cyl(0, 0.03, 0.06, 4, coat, sx * 0.04, 0.07, -0.01);
    ear.rotation.z = -sx * 0.25;
    head.add(ear, sphere(0.012, 0xc8d64a, sx * 0.028, 0.012, 0.065, 5));
  }
  head.add(sphere(0.01, 0xe58a8a, 0, -0.01, 0.075, 4));
  body.add(head);
  const legs: THREE.Group[] = [];
  for (const [x, z] of [[-0.05, 0.13], [0.05, 0.13], [-0.05, -0.13], [0.05, -0.13]]) {
    const hip = new THREE.Group();
    hip.position.set(x, 0.17, z);
    hip.add(cyl(0.018, 0.016, 0.17, 5, coat, 0, -0.085, 0));
    legs.push(hip);
    body.add(hip);
  }
  const tail = new THREE.Group();
  tail.position.set(0, 0.24, -0.19);
  const t1 = cyl(0.016, 0.014, 0.14, 5, coat, 0, 0.07, 0);
  tail.add(t1);
  tail.rotation.x = -0.9;
  body.add(tail);
  g.add(body);
  g.userData.animate = (phase: number) => {
    const a = (phase / CAT_CYCLE.poses) * Math.PI * 2;
    const sw = Math.sin(a) * 0.45;
    legs[0].rotation.x = legs[3].rotation.x = sw; // diagonal pairs move together
    legs[1].rotation.x = legs[2].rotation.x = -sw;
    body.position.y = Math.abs(Math.cos(a)) * 0.012;
    tail.rotation.z = Math.sin(a / 2) * 0.35;
    head.rotation.y = Math.sin(a / 4) * 0.15;
  };
  return g;
}

// Three pigeons bobbing their heads on the pavement. Each faces +x; the head thrusts forward and back.
// Built once, merged into a body and a head mesh, and cloned: three pigeons cost six draw calls, not forty.
function buildPigeon() {
  const g = new THREE.Group();
  g.add(ellipsoid(0.09, 1.5, 1, 1, 0x8f9bab, 0, 0.13, 0));
  g.add(ellipsoid(0.091, 1.2, 0.72, 1.03, 0x707c8a, -0.025, 0.14, 0)); // folded wings
  const tail = box(0.12, 0.02, 0.07, 0x4d5560, -0.15, 0.12, 0);
  tail.rotation.z = 0.25;
  g.add(tail);
  const head = new THREE.Group();
  head.position.set(0.1, 0.18, 0);
  head.add(sphere(0.045, 0x5f7f78, 0, 0, 0, 6)); // the green sheen of the neck
  head.add(sphere(0.04, 0x5c6878, 0.03, 0.045, 0, 6));
  const beak = cyl(0, 0.012, 0.035, 4, 0x3a3a3a, 0.08, 0.04, 0);
  beak.rotation.z = -Math.PI / 2;
  head.add(beak);
  for (const sz of [-1, 1]) head.add(sphere(0.008, 0xe8a03a, 0.055, 0.055, sz * 0.03, 4));
  head.name = 'head';
  g.add(flatten(head));
  for (const sz of [-1, 1]) g.add(cyl(0.006, 0.006, 0.08, 4, 0xd9726b, 0, 0.04, sz * 0.025));
  return g;
}

function pigeon() {
  const g = flat('pigeon', buildPigeon);
  const head = g.getObjectByName('head')!;
  g.userData.animate = (phase: number) => {
    const u = ((phase % 8) + 8) % 8;
    const f = u <= 4 ? u / 4 : (8 - u) / 4; // forward and back
    head.position.set(0.1 + f * 0.035, 0.18 - f * 0.012, 0);
  };
  return g;
}

export function pigeons(seed: number) {
  const g = new THREE.Group();
  for (let i = 0; i < 3; i++) {
    const holder = new THREE.Group();
    holder.position.set(Math.cos(seed + i * 2.1) * 0.45, 0, Math.sin(seed * 1.7 + i * 2.1) * 0.6);
    holder.rotation.y = seed * 1.9 + i * 2.4;
    holder.add(pigeon());
    g.add(holder);
  }
  return g;
}

// A seagull for the port cities, wings flapping with the tips trailing. Faces +z, body at the origin.
// Merged like the pigeons: a body, and an inner and outer mesh per wing.
export const GULL_CYCLE = { poses: 8, seconds: 1.2 };
function buildGull() {
  const g = new THREE.Group();
  g.add(ellipsoid(0.1, 0.9, 0.85, 2.2, 0xf2f2f0));
  g.add(sphere(0.07, 0xf2f2f0, 0, 0.05, 0.22, 7));
  const beak = cyl(0, 0.016, 0.07, 4, 0xf2c12e, 0, 0.04, 0.31);
  beak.rotation.x = Math.PI / 2;
  g.add(beak, box(0.14, 0.02, 0.14, 0xd0d4d8, 0, 0, -0.27));
  for (const side of [-1, 1]) {
    const outer = new THREE.Group();
    outer.position.x = side * 0.32;
    outer.add(box(0.26, 0.016, 0.15, 0xb9c3cc, side * 0.13, 0, -0.01));
    outer.add(box(0.09, 0.017, 0.12, 0x222222, side * 0.3, 0, -0.02)); // black wingtips
    outer.name = `outer${side}`;
    const inner = new THREE.Group();
    inner.position.set(side * 0.07, 0.03, 0.02);
    inner.add(box(0.32, 0.02, 0.2, 0xb9c3cc, side * 0.16, 0, 0));
    inner.add(flatten(outer));
    inner.name = `inner${side}`;
    g.add(flatten(inner));
  }
  return g;
}

export function seagull() {
  const g = flat('gull', buildGull);
  const joints = [-1, 1].map((side) => ({ inner: g.getObjectByName(`inner${side}`)!, outer: g.getObjectByName(`outer${side}`)!, side }));
  g.userData.animate = (phase: number) => {
    const a = Math.sin((phase / GULL_CYCLE.poses) * Math.PI * 2);
    const lag = Math.sin((phase / GULL_CYCLE.poses) * Math.PI * 2 - 0.8);
    for (const j of joints) {
      j.inner.rotation.z = j.side * a * 0.45;
      j.outer.rotation.z = j.side * lag * 0.35;
    }
  };
  return g;
}

// A red skull-and-crossbones danger sign on a post, turned toward the oncoming runner.
export function dangerSign(side: number) {
  const g = new THREE.Group();
  const m = model('minesign', MINE_SIGN, { height: 1.4 });
  m.rotation.y = -side * 0.5;
  g.add(m);
  return g;
}

// A couple of chickens pecking about on the pavement (5 poses, played forward and back).
export function chickens(seed: number) {
  const g = new THREE.Group();
  for (let i = 0; i < 2; i++) {
    const m = model('chicken', CHICKEN, { height: 0.42 });
    const holder = new THREE.Group();
    holder.position.set((i - 0.5) * 0.7, 0, i * 0.5);
    holder.rotation.y = seed * 2.3 + i * 2.1;
    holder.add(m);
    g.add(holder);
  }
  return g;
}

// Skyline landmarks far away, faded by fog.
export function landmark(kind: Landmark, c: City) {
  const made = moroccanLandmark(kind, c);
  if (made) return made;
  const g = new THREE.Group();
  const col = shadeHex(c.far, -14);
  switch (kind) {
    case 'gate':
      g.add(box(8, 18, 4, c.accent, -8, 9));
      g.add(box(8, 18, 4, c.accent, 8, 9));
      g.add(box(24, 6, 4, c.accent, 0, 21));
      g.add(box(26, 1.2, 4.4, col, 0, 24.5));
      break;
    case 'lighthouse':
      g.add(cyl(1.6, 2.4, 26, 10, WHITE, 0, 13));
      g.add(cyl(2.5, 2.5, 2, 10, 0xe63946, 0, 9));
      g.add(cyl(2.0, 2.0, 2, 10, 0xe63946, 0, 18));
      {
        const l = new THREE.Mesh(geo('lhlight', () => new THREE.CylinderGeometry(1.4, 1.4, 2.4, 8)), mat(0xffe066, { emissive: true }));
        l.position.y = 27.2;
        g.add(l);
      }
      break;
    case 'palm':
      g.add(cyl(0.6, 0.9, 18, 6, col, 0, 9));
      g.add(sphere(4.5, col, 0, 19, 0, 6));
      break;
    case 'kiln':
      // Pottery kilns on the potters' hill, beehive domes with a smoke stack.
      g.add(box(18, 6, 10, col, 0, 3));
      for (const x of [-5, 5]) {
        const k = new THREE.Mesh(geo('kiln', () => new THREE.SphereGeometry(4, 10, 6, 0, Math.PI * 2, 0, Math.PI / 2)), mat(0xb5562c));
        k.position.set(x, 6, 0);
        g.add(k);
      }
      g.add(cyl(0.8, 1, 8, 6, 0x7b3f1d, 0, 10));
      break;
    case 'mountain': {
      // A mountain range: a jagged ridge line with rocky facets falling toward the city, not lone cones.
      const geom = geo(`range${c.seed}`, () => {
        const N = 22;
        const rows = 4;
        const pts: number[][][] = [];
        for (let r = 0; r <= rows; r++) {
          const row: number[][] = [];
          const k = r / rows; // 0 at the foot, 1 on the ridge
          for (let i = 0; i <= N; i++) {
            const u = i / N;
            const peaks = 0.55 + 0.45 * Math.sin(u * 9.1 + c.seed) * Math.sin(u * 3.7 + 1.3) + (hashN(c.seed * 31 + i) - 0.5) * 0.35;
            const ridge = 22 + 58 * Math.max(0.15, peaks) * Math.sin(Math.PI * Math.min(1, u * 1.15 + 0.02)) ** 0.6;
            const jit = (hashN(c.seed * 97 + r * 41 + i) - 0.5) * (r && r < rows ? 9 : 0);
            row.push([-210 + u * 420 + jit, ridge * Math.pow(k, 1.25) + jit * 0.4 * k, 45 - k * 50]);
          }
          pts.push(row);
        }
        const pos: number[] = [];
        for (let r = 0; r < rows; r++)
          for (let i = 0; i < N; i++) {
            const [a, b, c2, d] = [pts[r][i], pts[r][i + 1], pts[r + 1][i + 1], pts[r + 1][i]];
            pos.push(...a, ...b, ...c2, ...a, ...c2, ...d);
          }
        const g2 = new THREE.BufferGeometry();
        g2.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
        g2.computeVertexNormals();
        return g2;
      });
      g.add(new THREE.Mesh(geom, mat(shadeHex(c.far, -4))));
      break;
    }
    case 'tower':
      g.add(box(12, 40, 12, col, 0, 20));
      g.add(box(12.4, 1.2, 12.4, c.accent, 0, 40));
      break;
  }
  return g;
}

export function shadeHex(hex: string, pct: number) {
  const n = parseInt(hex.slice(1), 16);
  const f = (v: number) => Math.max(0, Math.min(255, Math.round(v + (pct / 100) * 255)));
  return (f((n >> 16) & 255) << 16) | (f((n >> 8) & 255) << 8) | f(n & 255);
}

// The giant rolling Charba bottle from the end-of-city chase, lying on its side.
// Marrakech's chaser: a police van, big and close behind, lights going. Faces -z (it chases you).
export function policeChaser() {
  const g = new THREE.Group();
  const m = model('police-chaser', POLICE_CAR, { length: 4.3 });
  m.rotation.y = Math.PI / 2; // modelled nose at -x; nose toward -z, down the street after you
  g.add(m);
  const roof = POLICE_CAR.size[1] * m.scale.y;
  g.add(box(1.2, 0.12, 0.32, 0x222222, 0, roof + 0.02, 0));
  for (const [name, x, color] of [['sirenR', -0.3, 0xff2b2b], ['sirenB', 0.3, 0x2b6bff]] as const) {
    const light = new THREE.Mesh(geo('siren-big', () => new THREE.BoxGeometry(0.5, 0.16, 0.34)), mat(color, { emissive: true }));
    light.position.set(x, roof + 0.12, 0);
    light.name = name;
    g.add(light);
  }
  // Headlights glaring at you.
  for (const x of [-0.7, 0.7]) {
    const h = new THREE.Mesh(geo('headlight', () => new THREE.BoxGeometry(0.35, 0.2, 0.05)), mat(0xfff6c8, { emissive: true }));
    h.position.set(x, 0.6, -2.17);
    g.add(h);
  }
  return g;
}

export function giantBottle() {
  const g = new THREE.Group();
  const roll = new THREE.Group();
  roll.name = 'roll';
  const m = model('juice-giant', JUICE_BOTTLE, { height: 6.2 });
  const r = (JUICE_BOTTLE.size[0] * m.scale.x) / 2;
  m.position.y = -6.2 / 2; // centre the bottle on its axis
  roll.add(m);
  roll.rotation.z = Math.PI / 2; // bottle axis across the street
  const spin = new THREE.Group();
  spin.name = 'spin';
  spin.add(roll);
  g.add(spin);
  g.userData.radius = r;
  return g;
}

function taxi(c: City) {
  return flat(`taxi|${c.taxi}`, () => build_taxi(c));
}

// Pennants in red and green strung over the street, as on every feast day.
export function garland() {
  return flat('garland', () => {
    const g = new THREE.Group();
    const W = 6.9; // from wall to wall
    const y = (x: number) => 5.9 + ((x * x) / (W * W)) * 1.3;
    const cloth = [mat(0xc1272d).clone(), mat(0x0e7a43).clone(), mat(0xf4e9d2).clone()];
    for (const m of cloth) m.side = THREE.DoubleSide;
    const n = 16;
    for (let i = 0; i < n; i++) {
      const a = -W + (2 * W * i) / n;
      const b = a + (2 * W) / n;
      const cord = box(Math.hypot(b - a, y(b) - y(a)), 0.02, 0.02, 0x2a2420, (a + b) / 2, (y(a) + y(b)) / 2);
      cord.rotation.z = Math.atan2(y(b) - y(a), b - a);
      g.add(cord);
      const t = new THREE.BufferGeometry();
      t.setAttribute('position', new THREE.Float32BufferAttribute([a + 0.12, y(a + 0.12), 0, (a + b) / 2, y((a + b) / 2) - 0.62, 0.05, b - 0.12, y(b - 0.12), 0], 3));
      g.add(new THREE.Mesh(t, cloth[i % 3]));
    }
    return g;
  });
}

// A zebra crossing across the street, and a manhole cover: painted and cast details on the asphalt.
export function zebra(c: City) {
  return flat(`zebra|${c.line}`, () => {
    const g = new THREE.Group();
    for (let k = 0; k < 9; k++) g.add(box(0.42, 0.01, 2.6, c.line, -2.6 + k * 0.65, 0.025, 0));
    g.add(box(6, 0.01, 0.22, c.line, 0, 0.025, -1.75)); // stop line
    return g;
  });
}

export function manhole() {
  return flat('manhole', () => {
    const g = new THREE.Group();
    g.add(cyl(0.38, 0.38, 0.02, 12, 0x3a3a3a, 0, 0.022));
    g.add(cyl(0.3, 0.3, 0.025, 12, 0x4a4a4a, 0, 0.024));
    return g;
  });
}
