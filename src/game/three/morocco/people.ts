import * as THREE from 'three';
import { moGeometry, Palette } from './decode';
import type { MoMesh } from './types';
import { BOY, DRIVER, ELDER, GNAWA, GUERRAB, SAHRAWI, SCOOTER, TEA, WOMAN } from './street';

// The people of the street (scripts/blender/street.py), each a single mesh with 8 poses of movement baked in, dyed
// from a few wardrobes so a crowd does not look like one family.

const SKIN = { skin: 0xb57b50, pupil: 0x1c1512, eyeWhite: 0xf7f3ea, lip: 0x7e4234 };
const BASE: Palette = {
  ...SKIN,
  trim: 0xf6ebd2, inner: 0x5f4636, hair: 0xede7dc, shoe: 0xe8b73a, sole: 0x7a4e28, cap: 0xf4efe2, capTrim: 0x2f7d5b, wood: 0x7b4a26,
  straw: 0xd9b36a, mint: 0x3f8f45, bread: 0xd79a50, green: 0x0e7a43, brass: 0xe5b53c, leather: 0x5a3420, silver: 0xd9dee2, tea: 0xc88a2a,
  dark: 0x22201f, lamp: 0xfff2b8, chrome: 0xc4c9ce, black: 0x17151a, tassel: 0xf2b632,
};

type Walk = { poses: number; seconds: number; speed: number };
type Who = { data: MoMesh; looks: Palette[]; cycle: Walk };
const cycle = (seconds: number, stride = 0): Walk => ({ poses: 8, seconds, speed: stride / seconds });

const CAST = {
  elder: {
    data: ELDER,
    cycle: cycle(1.2, 1.04),
    looks: [
      { robe: 0xe9dcc0, stripe: 0x7a5638 },
      { robe: 0x8a6a4a, stripe: 0xe3cfa6, trim: 0xe3cfa6, cap: 0xb23a2e, capTrim: 0xe9c46a },
      { robe: 0x6f7f8c, stripe: 0x3f4b57, trim: 0xd6dde2, capTrim: 0x1d6fb8 },
    ],
  },
  woman: {
    data: WOMAN,
    cycle: cycle(1.08, 1.17),
    looks: [
      { robe: 0x2f8f83, stripe: 0x1d6a62, scarf: 0xf3d9a4, trim: 0xf2c14e },
      { robe: 0x8e3b63, stripe: 0x6b2748, scarf: 0xf0c6cf, trim: 0xf2c14e },
      { robe: 0xe0a13a, stripe: 0xb9771f, scarf: 0x6a3d7c },
      { robe: 0x3a5fa8, stripe: 0x28437c, scarf: 0xf4efe4 },
    ],
  },
  boy: { data: BOY, cycle: cycle(0.82, 1.55 * 0.74), looks: [{ shirt: 0xc1272d, shorts: 0x1f6b43, hair: 0x1f1510, inner: 0x7a1419, shoe: 0x2b2b2b }, { shirt: 0xf4f1ea, shorts: 0xc1272d, hair: 0x2a1a12, inner: 0x9a9488, shoe: 0x1d6fb8 }] },
  sahrawi: { data: SAHRAWI, cycle: cycle(1.12, 1.3), looks: [{ blue: 0x2f6fd0, scarf: 0x20242e, hair: 0x1c1512 }, { blue: 0xf1ece0, scarf: 0x2456a8, tassel: 0xd9a441, hair: 0x1c1512 }] },
  guerrab: { data: GUERRAB, cycle: cycle(1.5), looks: [{ red: 0xc8202f, blue: 0x2458b8, hair: 0x1c1512 }] },
  gnawa: { data: GNAWA, cycle: cycle(1.0), looks: [{ blue: 0x2458b8, red: 0xc8202f, hair: 0x1c1512, skin: 0x7d4f31 }, { blue: 0xc8202f, red: 0x1f8a4c, hair: 0x1c1512, skin: 0x7d4f31 }] },
  tea: { data: TEA, cycle: cycle(4.8), looks: [{ robe: 0xe9dcc0, stripe: 0x7a5638, robe2: 0x4e6a57, stripe2: 0x2d4034 }, { robe: 0x9c5a3c, stripe: 0xe3cfa6, robe2: 0x3e5c8a, stripe2: 0xd6dde2 }] },
  driver: { data: DRIVER, cycle: cycle(2.1), looks: [{ robe: 0xd9c49c, stripe: 0x6e4a2e, scarf: 0xe38b1e }] },
  scooter: { data: SCOOTER, cycle: cycle(1), looks: [{ robe: 0xe9dcc0, stripe: 0x7a5638, body: 0x1f8a86, hair: 0x1c1512 }] },
} satisfies Record<string, Who>;

export type Person = keyof typeof CAST;
export const CYCLES = Object.fromEntries(Object.entries(CAST).map(([k, v]) => [k, v.cycle])) as Record<Person, Walk>;

const geos = new Map<string, THREE.BufferGeometry>();
function geometry(who: Person, look: number) {
  const key = `${who}${look}`;
  let g = geos.get(key);
  if (!g) {
    const w: Who = CAST[who];
    g = moGeometry(w.data, { ...BASE, ...w.looks[look] });
    // Every wardrobe of a person shares the decoded shape.
    const first = look ? geometry(who, 0) : undefined;
    if (first) {
      for (const a of ['position', 'normal'] as const) g.setAttribute(a, first.attributes[a]);
      g.setIndex(first.index);
      g.morphAttributes = first.morphAttributes;
    }
    geos.set(key, g);
  }
  return g;
}

let cloth: THREE.Material | undefined;
// Double-sided: robes and hoods are open at the bottom.
export const clothMaterial = () => (cloth ??= new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }));

// Faces +z, standing on the pavement; `animate()` in props.ts plays the movement.
export function person(who: Person, seed = 0): THREE.Object3D {
  const n = CAST[who].looks.length;
  const g = new THREE.Group();
  g.add(new THREE.Mesh(geometry(who, ((seed % n) + n) % n), clothMaterial()));
  return g;
}

export const peopleJobs = (Object.keys(CAST) as Person[]).flatMap((who) => CAST[who].looks.map((_, i) => ({ key: `who:${who}${i}`, run: () => void geometry(who, i) })));
