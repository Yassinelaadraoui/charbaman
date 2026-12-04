import * as THREE from 'three';
import { tajinePickup } from './props';
import type { Suit } from '../progression';
import { JUMP_V } from '../engine';
import { HERO } from './morocco/hero';
import { i16, moGeometry, paintGeometry, Palette } from './morocco/decode';
import { base64ToBytes } from './models/decode';

// Charbaman, modelled, rigged and animated in Blender (scripts/blender/hero.py, art/charbaman.blend): a striped
// djellaba with gold braid and its pointed hood on his back, a khatam star, serwal trousers, yellow babouches, a red
// fez with a swinging tassel, shades and a moustache. One skinned mesh, one draw call. The clips made in Blender are
// blended here; the hood and the tassel keep swinging on springs of their own.

export type HeroRig = {
  root: THREE.Group; // faces -z (away from the camera), feet at y=0
  body: THREE.Group;
  mesh: THREE.SkinnedMesh;
  bones: THREE.Bone[];
  head: THREE.Bone;
  tajine: THREE.Object3D;
  board: THREE.Object3D;
};

// ---------- Colours ----------

const BASE: Palette = {
  suit: 0xff7a00,
  stripe: 0xffb257,
  gold: 0xffc94a,
  trim: 0xfff4e6,
  skin: 0xc98b5e,
  hair: 0x2a1a12,
  fez: 0xc8102e,
  fezDark: 0x8e0b20,
  tassel: 0x17151a,
  lens: 0x1d2230,
  shine: 0xffb347,
  serwal: 0xfff1dc,
  shoe: 0xffd23f,
  sole: 0x8a5a2b,
  star: 0x1f8a4c,
  inner: 0xa84300,
};

// A suit dyes the cloth; its second colour goes into the weave, the braid and the babouches.
function palette(suit?: Suit): Palette {
  if (!suit || suit.id === 'classic') return BASE;
  const rgb = (c: [number, number, number]) => new THREE.Color().setRGB(c[0] / 255, c[1] / 255, c[2] / 255, THREE.SRGBColorSpace);
  const main = rgb(suit.main);
  const out: Palette = { ...BASE, suit: main, stripe: main.clone().lerp(new THREE.Color(0xffffff), 0.35), inner: main.clone().multiplyScalar(0.5) };
  if (suit.trim) {
    const trim = rgb(suit.trim);
    Object.assign(out, { stripe: trim, gold: trim, shine: trim, shoe: trim });
    // A star of the cloth's own colour on a star of the braid's would vanish without its pale ring.
    out.star = main;
  }
  return out;
}

// Cartoon shading: a few flat bands of light instead of a smooth falloff.
let toonRamp: THREE.DataTexture | undefined;
function ramp() {
  if (!toonRamp) {
    const v = [120, 175, 225, 255];
    const data = new Uint8Array(v.length * 4);
    v.forEach((x, i) => data.set([x, x, x, 255], i * 4));
    toonRamp = new THREE.DataTexture(data, v.length, 1, THREE.RGBAFormat);
    toonRamp.minFilter = THREE.LinearFilter;
    toonRamp.magFilter = THREE.LinearFilter;
    toonRamp.generateMipmaps = false;
    toonRamp.needsUpdate = true;
  }
  return toonRamp;
}

// ---------- The model ----------

let geometry: THREE.BufferGeometry | undefined;
function heroGeometry() {
  if (!geometry) {
    geometry = moGeometry(HERO, BASE);
    const w = base64ToBytes(HERO.weights);
    geometry.setAttribute('skinIndex', new THREE.BufferAttribute(new Uint16Array(base64ToBytes(HERO.joints)), 4));
    geometry.setAttribute('skinWeight', new THREE.BufferAttribute(Float32Array.from(w, (x) => x / 255), 4));
  }
  return geometry;
}

export function buildHero(): HeroRig {
  const root = new THREE.Group();
  const body = new THREE.Group();
  body.rotation.y = Math.PI; // model faces +z; we run toward -z
  root.add(body);
  const bones = HERO.bones.map(([, x, y, z], i) => {
    const b = new THREE.Bone();
    b.name = HERO.boneNames[i];
    b.position.set(x, y, z);
    return b;
  });
  const mesh = new THREE.SkinnedMesh(heroGeometry(), new THREE.MeshToonMaterial({ gradientMap: ramp(), vertexColors: true, side: THREE.DoubleSide }));
  mesh.frustumCulled = false;
  HERO.bones.forEach(([p], i) => (p >= 0 ? bones[p] : mesh).add(bones[i]));
  body.add(mesh);
  mesh.updateMatrixWorld(true);
  mesh.bind(new THREE.Skeleton(bones), mesh.matrixWorld);
  const tajine = makeTajine();
  root.add(tajine);
  const board = makeBoard();
  root.add(board);
  return { root, body, mesh, bones, head: bones[HERO.boneNames.indexOf('head')], tajine, board };
}

// Decoded with the rest of a run's models while the player is in the menus.
export const heroJobs: { key: string; run: () => void }[] = [{ key: 'hero', run: () => void (heroGeometry(), clip('run')) }];

export function dressHero(rig: HeroRig, suit: Suit) {
  paintGeometry(rig.mesh.geometry, HERO, palette(suit));
}

function makeTajine() {
  const tajine = tajinePickup(0.5);
  tajine.visible = false;
  return tajine;
}

function makeBoard() {
  const board = new THREE.Group();
  const deck = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.05, 1.0), new THREE.MeshLambertMaterial({ color: 0xff7a00 }));
  deck.position.y = 0.1;
  board.add(deck);
  for (const z of [-0.33, 0.33]) {
    const w = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.34, 8), new THREE.MeshLambertMaterial({ color: 0x2b1300 }));
    w.rotation.z = Math.PI / 2;
    w.position.set(0, 0.05, z);
    board.add(w);
  }
  board.visible = false;
  return board;
}

// ---------- Animation ----------

type Pose = {
  runPhase: number;
  airborne: boolean;
  vy: number;
  sliding: boolean;
  skating: boolean;
  tajine: boolean;
  stunned?: boolean; // just hit something
  waiting?: boolean; // before the start: he greets you
  won?: boolean; // the stage is cleared: he dances
  speed?: number; // m/s, streams the hood
  dt: number; // seconds since the last pose (game time)
};

type Track = { n: number; loop: boolean; rot: Float32Array; pos: Float32Array };
const tracks = new Map<string, Track>();
function clip(name: string): Track {
  let t = tracks.get(name);
  if (!t) {
    const c = HERO.clips[name];
    t = { n: c.n, loop: c.loop, rot: Float32Array.from(i16(c.rot), (x) => x / 32767), pos: Float32Array.from(i16(c.pos), (x) => x / 10000) };
    tracks.set(name, t);
  }
  return t;
}

// One whole pose: a quaternion per bone and the hips' offset, as plain numbers so poses blend cheaply.
const NB = HERO.bones.length;
const pose = { q: new Float32Array(NB * 4), p: new Float32Array(3) };

// Left and right swapped, for a jump that leads with the other leg.
const MIRROR = HERO.boneNames.map((n) => {
  const skirt = /^skirt(\d+)_(\d+)$/.exec(n);
  const other = skirt ? `skirt${(8 - Number(skirt[1])) % 8}_${skirt[2]}` : n.endsWith('L') ? n.slice(0, -1) + 'R' : n.endsWith('R') ? n.slice(0, -1) + 'L' : n;
  return HERO.boneNames.indexOf(other);
});

// Samples a clip at u (0..1) and mixes it into the pose by w (1 replaces it).
function blend(name: string, u: number, w: number, mirror = false) {
  if (w <= 0.001) return;
  const t = clip(name);
  const f = t.loop ? (((u % 1) + 1) % 1) * t.n : clamp01(u) * (t.n - 1);
  const a = Math.min(Math.floor(f), t.n - 1);
  const b = t.loop ? (a + 1) % t.n : Math.min(a + 1, t.n - 1);
  const k = f - a;
  const { q, p } = pose;
  for (let i = 0; i < NB; i++) {
    const s = (mirror ? MIRROR[i] : i) * 4;
    const ia = a * NB * 4 + s;
    const ib = b * NB * 4 + s;
    const r = t.rot;
    // Neighbouring samples are close, so a plain lerp does; keep both on the same side of the sphere.
    const sg = r[ia] * r[ib] + r[ia + 1] * r[ib + 1] + r[ia + 2] * r[ib + 2] + r[ia + 3] * r[ib + 3] < 0 ? -k : k;
    const x = r[ia] * (1 - k) + r[ib] * sg;
    let y = r[ia + 1] * (1 - k) + r[ib + 1] * sg;
    let z = r[ia + 2] * (1 - k) + r[ib + 2] * sg;
    const v = r[ia + 3] * (1 - k) + r[ib + 3] * sg;
    if (mirror) {
      y = -y;
      z = -z;
    }
    const o = i * 4;
    const side = q[o] * x + q[o + 1] * y + q[o + 2] * z + q[o + 3] * v < 0 ? -w : w;
    const nx = q[o] * (1 - w) + x * side;
    const ny = q[o + 1] * (1 - w) + y * side;
    const nz = q[o + 2] * (1 - w) + z * side;
    const nv = q[o + 3] * (1 - w) + v * side;
    const l = 1 / (Math.hypot(nx, ny, nz, nv) || 1);
    q[o] = nx * l;
    q[o + 1] = ny * l;
    q[o + 2] = nz * l;
    q[o + 3] = nv * l;
  }
  for (let i = 0; i < 3; i++) {
    const v = (t.pos[a * 3 + i] * (1 - k) + t.pos[b * 3 + i] * k) * (mirror && i === 0 ? -1 : 1);
    p[i] = p[i] * (1 - w) + v * w;
  }
}

const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
const smooth = (v: number) => v * v * (3 - 2 * v);
// Frame-rate independent ease toward a target: rate is roughly 1 / (time to get two thirds of the way).
const ease = (from: number, to: number, rate: number, dt: number) => from + (to - from) * (1 - Math.exp(-rate * dt));

type Anim = {
  air: number; // 0 running .. 1 jump pose
  slide: number;
  skate: number;
  stun: number;
  wait: number;
  won: number;
  land: number; // seconds since touching down (Infinity when not landing)
  landHard: number; // how hard that landing was, 0..1
  lead: number; // which leg leads the jump: 1 left, -1 right
  wasAir: boolean;
  lastVy: number;
  lastPhase: number;
  clock: number;
  hood: number; // the hood's and the tassel's swing on top of the clips (angle and speed)
  hoodV: number;
  swing: number;
  swingV: number;
};
const LAND_TIME = 0.24;
const tmpV = new THREE.Vector3();
const tmpQ = new THREE.Quaternion();
const X = new THREE.Vector3(1, 0, 0);
const HOOD1 = HERO.boneNames.indexOf('hood1');
const HOOD2 = HERO.boneNames.indexOf('hood2');
const TASSEL = HERO.boneNames.indexOf('tassel');

export function poseHero(rig: HeroRig, p: Pose) {
  const a: Anim = (rig.root.userData.anim ??= { air: 0, slide: 0, skate: 0, stun: 0, wait: p.waiting ? 1 : 0, won: 0, land: Infinity, landHard: 0, lead: 1, wasAir: false, lastVy: 0, lastPhase: p.runPhase, clock: 0, hood: 0, hoodV: 0, swing: 0, swingV: 0 });
  // Game time stands still before the start and after the finish, where the run phase ticks at 2 a second.
  const still = p.waiting || p.won;
  const dt = Math.max(0, Math.min(0.1, still ? (p.runPhase - a.lastPhase) / 2 : p.dt));
  a.lastPhase = p.runPhase;
  a.clock += dt;

  if (p.airborne && !a.wasAir) {
    // Take off from whichever leg was planted: the one swinging forward leads.
    a.lead = Math.sin(p.runPhase) >= 0 ? 1 : -1;
    a.land = Infinity;
  }
  if (!p.airborne && a.wasAir && !p.sliding) {
    a.land = 0;
    a.landHard = clamp01((-a.lastVy - 3) / 8);
  }
  a.wasAir = p.airborne;
  a.lastVy = p.vy;
  a.land += dt;

  a.air = ease(a.air, p.airborne ? 1 : 0, p.airborne ? 22 : 16, dt);
  a.slide = ease(a.slide, p.sliding ? 1 : 0, p.sliding ? 20 : 12, dt);
  a.skate = ease(a.skate, p.skating ? 1 : 0, 10, dt);
  a.stun = ease(a.stun, p.stunned ? 1 : 0, p.stunned ? 18 : 6, dt);
  a.wait = ease(a.wait, p.waiting ? 1 : 0, 9, dt);
  a.won = ease(a.won, p.won ? 1 : 0, 7, dt);
  const lt = a.land;
  const land = lt >= LAND_TIME ? 0 : lt < 0.05 ? smooth(lt / 0.05) : smooth(1 - (lt - 0.05) / (LAND_TIME - 0.05));

  const turn = p.runPhase / (Math.PI * 2);
  blend('run', turn, 1);
  blend('stumble', turn, a.stun);
  blend('skate', a.clock * 0.9, a.skate);
  blend('jump', 0.5 - p.vy / JUMP_V / 2, a.air, a.lead < 0);
  blend('land', a.landHard, land * 0.85);
  blend('slide', a.clock * 2.5, a.slide);
  blend('idle', a.clock / 4.2, a.wait);
  blend('cheer', a.clock * 0.95, a.won);

  const { q, p: hip } = pose;
  rig.bones.forEach((b, i) => b.quaternion.set(q[i * 4], q[i * 4 + 1], q[i * 4 + 2], q[i * 4 + 3]));
  const [, hx, hy, hz] = HERO.bones[0];
  rig.bones[0].position.set(hx + hip[0], hy + hip[1], hz + hip[2]);

  // The hood and the tassel swing on damped springs, kicked by jumps and lifted by the speed.
  const speed = still ? 0 : (p.speed ?? 10);
  const lift = 0.35 * clamp01((speed - 12) / 12) + (p.airborne ? -p.vy * 0.05 : 0);
  a.hoodV += ((lift - a.hood) * 90 - a.hoodV * 9) * dt;
  a.hood += a.hoodV * dt;
  a.swingV += ((lift * 1.4 - a.swing) * 70 - a.swingV * 5) * dt;
  a.swing += a.swingV * dt;
  const flap = Math.sin(a.clock * 13) * 0.09 * clamp01((speed - 10) / 10);
  rig.bones[HOOD1].quaternion.multiply(tmpQ.setFromAxisAngle(X, THREE.MathUtils.clamp(a.hood, -0.2, 1.2)));
  rig.bones[HOOD2].quaternion.multiply(tmpQ.setFromAxisAngle(X, THREE.MathUtils.clamp(a.hood * 0.7, -0.2, 0.9) + flap));
  rig.bones[TASSEL].quaternion.multiply(tmpQ.setFromAxisAngle(X, THREE.MathUtils.clamp(a.swing, -0.4, 1.4)));

  // A little squash on a hard landing.
  const squash = land * (0.04 + 0.08 * a.landHard);
  rig.body.scale.set(1 + squash * 0.6, 1 - squash, 1 + squash * 0.6);
  // He turns round to you for the greeting and the dance.
  rig.body.rotation.y = Math.PI * (1 - Math.max(smooth(a.wait), smooth(a.won)));

  rig.tajine.visible = p.tajine;
  rig.board.visible = p.skating;
  rig.body.position.y = 0.15 * a.skate;
  if (p.tajine) {
    // The tajine sits on the head wherever the head goes.
    rig.root.updateMatrixWorld(true);
    rig.head.getWorldPosition(tmpV);
    rig.root.worldToLocal(tmpV);
    rig.tajine.position.set(tmpV.x, tmpV.y + 0.24, tmpV.z);
  }
}
