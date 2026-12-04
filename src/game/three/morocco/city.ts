import * as THREE from 'three';
import type { City, Landmark } from '../../cities';
import { jpegTexture } from '../models/decode';
import { ATLAS_JPEG } from './atlas';
import * as BUILDINGS from './buildings';
import { moGeometry, Palette, u8 } from './decode';
import * as LANDMARKS from './landmarks';
import * as PROPS from './props';
import type { MoMesh } from './types';

// The Moroccan street: buildings, landmarks, stalls, trees and obstacles modelled in Blender (scripts/blender/), all
// sharing one texture atlas and one material, and painted per city from the palettes below. A model is one draw call.

const MODELS = { ...BUILDINGS, ...LANDMARKS, ...PROPS } as Record<string, MoMesh>;
export type Building = keyof typeof BUILDINGS;
export type Prop = keyof typeof PROPS;

// Where each tile sits in the atlas (column, row, width, height in quarters): TILES in scripts/blender/atlas.py. Only
// the ones the game swaps for one another.
const TILES = {
  plaster: [1, 0], pise: [2, 0], zellige: [3, 0], zelligeBlue: [0, 1], zelligeEarth: [1, 1],
} as const;
type Tile = keyof typeof TILES;

const BASE: Palette = {
  wall: '#D9835A', wall2: '#C06A45', trim: '#F3E3C8', accent: '#2F8A5B', wood: '#7A4A28', woodLight: '#B5824C', door: '#8A5530', stucco: '#F1E0C6',
  iron: '#20262B', brass: '#D9A441', lampGlow: '#FFD27A', canvas: '#C1272D', canvas2: '#F4E9D2', leaf: '#3F7F3A', leaf2: '#5C9A42', leaf3: '#2F6431', olive: '#7E9163',
  flower: '#D7267E', pot: '#2F6FD0', dish: '#E4E6E6', weave: '#C9A468', bark: '#7A5A40', bark2: '#94704E', orange: '#FF8A14', date: '#C9761E',
  spice0: '#D9541E', spice1: '#E8A91E', spice2: '#9C2F1B', spice3: '#7A8A3A', spice4: '#C98A4B',
  glaze0: '#1D4FA3', glaze1: '#1F8A5A', glaze2: '#D9822B', glaze3: '#F3EEE0', glazeBand: '#F6F3EA', robeA: '#2F8F83', robeB: '#8E3B63', robeC: '#E0A13A',
  flag: '#C1272D', star: '#0E6B3C', goat: '#EDE3D2', goat2: '#3A2B22', lit0: '#FF6A3C', lit1: '#3CC6F0', lit2: '#8BE05A', lit3: '#FF7BD0',
  melon: '#2D6A2F', mint: '#3F8F45', dark: '#1A120D', step: '#CDB89A', sign: '#1D4F9C',
};

type Street = {
  houses: Building[];
  looks: Palette[]; // washes the houses take in turn, over `all`
  all?: Palette; // everything in this city
  swap?: Partial<Record<string, Tile>>; // role: the tile it wears here
  decor: string[]; // what stands on the pavement, slot by slot
};

const PISE = { wall: 'pise', wall2: 'pise' } as const;
export const STREETS: Record<string, Street> = {
  // White art deco and Mauresque arcades, green shutters.
  casablanca: {
    houses: ['MAURESQUE', 'SOUK', 'MAURESQUE', 'RIAD', 'DAR'],
    looks: [{ wall: '#F8F4EA', wall2: '#DAD3C2' }, { wall: '#F1E4CB', wall2: '#D3C2A2' }, { wall: '#F6DEC9', wall2: '#D8B79C' }],
    all: { trim: '#FFFFFF', accent: '#2A9D8F', canvas: '#1F8A7D' },
    decor: ['palm', 'lamp', 'juice', 'flag', 'palm', 'orange', 'lamp'],
  },
  // The Oudayas: ochre walls, and lanes washed white over blue.
  rabat: {
    houses: ['RIAD', 'MAURESQUE', 'DAR', 'BLUE', 'SOUK'],
    looks: [{ wall: '#E9DCC2', wall2: '#C9B48E' }, { wall: '#F7F5EF', wall2: '#2F6FB5' }, { wall: '#DDBD90', wall2: '#B8915F' }],
    all: { trim: '#FFFFFF', accent: '#2A7F62' },
    decor: ['lamp', 'palm', 'lamp', 'lanterns', 'orange', 'flag', 'lamp'],
  },
  // The potters' town.
  safi: {
    houses: ['POTTER', 'DAR', 'POTTER', 'SOUK', 'MAURESQUE'],
    looks: [{ wall: '#F5EBD9', wall2: '#D8C09A' }, { wall: '#E9CFA4', wall2: '#C9A36E' }, { wall: '#F2D3B5', wall2: '#CF9F78' }],
    all: { trim: '#FFFFFF', accent: '#2E7D32', canvas: '#1D4FA3' },
    swap: { zellige: 'zelligeBlue' },
    decor: ['pottery', 'lamp', 'palm', 'pottery', 'flag', 'lamp'],
  },
  // Seafront white, and the earthen agadirs of the Souss behind.
  agadir: {
    houses: ['KASBAH', 'MAURESQUE', 'DAR', 'RUGS', 'SOUK'],
    looks: [{ wall: '#FAF5EA', wall2: '#E0CFAE' }, { wall: '#E5B27E', wall2: '#C58B58' }, { wall: '#F0D4A6', wall2: '#CFA874' }],
    all: { trim: '#FFF8EA', accent: '#D9822B', canvas: '#E87B1E' },
    swap: { zellige: 'zelligeEarth' },
    decor: ['palm', 'argan', 'lamp', 'juice', 'palm', 'flag', 'argan'],
  },
  // The red city.
  marrakech: {
    houses: ['KASBAH', 'SOUK', 'RUGS', 'RIAD', 'DAR'],
    looks: [{ wall: '#D47B58', wall2: '#B35B3C' }, { wall: '#E0966E', wall2: '#BC6C48' }, { wall: '#C96A4A', wall2: '#A34E35' }],
    all: { trim: '#F8E0BE', accent: '#2D7A55', stucco: '#F6D9B8' },
    swap: PISE,
    decor: ['palm', 'juice', 'lanterns', 'lamp', 'spice', 'flag', 'orange'],
  },
  // Old plaster, green roofs, blue zellige.
  fes: {
    houses: ['DAR', 'RIAD', 'SOUK', 'RUGS', 'RIAD'],
    looks: [{ wall: '#E6C9A2', wall2: '#C49E70' }, { wall: '#D6AF82', wall2: '#B08558' }, { wall: '#F0DDBF', wall2: '#CDAF86' }],
    all: { trim: '#FBF0DA', accent: '#1E7A55', canvas: '#1D5FB0' },
    swap: { zellige: 'zelligeBlue' },
    decor: ['orange', 'lanterns', 'lamp', 'spice', 'flag', 'pottery', 'lamp'],
  },
  // Every blue there is, under terracotta tiles.
  chefchaouen: {
    houses: ['BLUE', 'DAR', 'BLUE', 'RUGS', 'BLUE', 'SOUK'],
    looks: [{ wall: '#86BDF0', wall2: '#3D82D6' }, { wall: '#5E9EE6', wall2: '#2F6FC9' }, { wall: '#B9DAF8', wall2: '#5A9BE4' }, { wall: '#EAF3FC', wall2: '#4A8EDF' }],
    all: { trim: '#EAF4FF', accent: '#C0683C', door: '#2F6FC9', wood: '#3A6FB0', stucco: '#DCEBFA', step: '#9CC6F0', canvas: '#2F6FC9' },
    swap: { zellige: 'zelligeBlue' },
    decor: ['orange', 'lamp', 'spice', 'flag', 'lamp', 'pottery'],
  },
  // White, cream and blue shutters over the Strait.
  tangier: {
    houses: ['MAURESQUE', 'DAR', 'MAURESQUE', 'SOUK', 'RIAD'],
    looks: [{ wall: '#FFFFFF', wall2: '#D5DCE2' }, { wall: '#F9EBCB', wall2: '#DCC596' }, { wall: '#F5D9AE', wall2: '#D3AE78' }],
    all: { trim: '#FFFFFF', accent: '#1F6FC4', canvas: '#1565C0' },
    swap: { zellige: 'zelligeBlue' },
    decor: ['palm', 'lamp', 'orange', 'flag', 'lamp', 'juice'],
  },
};
const street = (c: City) => STREETS[c.id] ?? STREETS.casablanca;

let material: THREE.MeshLambertMaterial | undefined;
// Double-sided: awnings, rugs and palm leaves are single sheets.
export function atlasMaterial() {
  return (material ??= new THREE.MeshLambertMaterial({ map: jpegTexture(ATLAS_JPEG), vertexColors: true, side: THREE.DoubleSide }));
}

const geos = new Map<string, THREE.BufferGeometry>();
const shapes = new Map<string, THREE.BufferGeometry>();

type Paint = { palette: Palette; swap?: Street['swap']; night?: boolean; haze?: THREE.Color; light?: number };

// The decoded shape is shared by every palette a model is painted in.
function painted(key: string, name: string, paint: Paint) {
  let g = geos.get(key);
  if (g) return g;
  const m = MODELS[name];
  const palette = { ...BASE, ...paint.palette };
  g = moGeometry(m, palette, shapes.get(name));
  if (!shapes.has(name)) shapes.set(name, g);
  const role = u8(m.role);
  const of = (r: string) => m.roles.indexOf(r);
  if (paint.swap && m.uv) {
    const to = m.roles.map((r) => paint.swap![r]);
    if (to.some(Boolean)) {
      const uv = (g.attributes.uv as THREE.BufferAttribute).clone();
      for (let i = 0; i < role.length; i++) {
        const t = to[role[i]];
        const u = uv.getX(i) * 4;
        const v = uv.getY(i) * 4;
        // Plain vertices sit on the white tile and stay there.
        if (t && (u >= 1 || v >= 1)) uv.setXY(i, (TILES[t][0] + u - Math.floor(u)) / 4, (TILES[t][1] + v - Math.floor(v)) / 4);
      }
      g.setAttribute('uv', uv);
    }
  }
  const col = g.attributes.color as THREE.BufferAttribute;
  if (paint.night) {
    // Lamps burn, and most windows are lit: whole windows at a time.
    const pos = g.attributes.position;
    const glow: Record<number, [number, number, number]> = {};
    for (const r of m.roles) if (/^lit|lampGlow/.test(r)) glow[of(r)] = r === 'lampGlow' ? [6, 4.6, 2.2] : [3.5, 3.5, 3.5];
    const glass = [of('glass'), of('lattice')];
    const goods = [of('goods'), of('goods2'), of('rug')];
    for (let i = 0; i < role.length; i++) {
      const k = glow[role[i]];
      if (k) col.setXYZ(i, col.getX(i) * k[0], col.getY(i) * k[1], col.getZ(i) * k[2]);
      else if (glass.includes(role[i])) {
        const cell = Math.round(pos.getX(i) / 2.2) * 7 + Math.floor(pos.getY(i) / 3) * 3;
        if (((cell % 5) + 5) % 5 > 1) col.setXYZ(i, 13, 7.5, 2.6);
      } else if (goods.includes(role[i])) col.setXYZ(i, col.getX(i) * 2.6, col.getY(i) * 2, col.getZ(i) * 1.4);
    }
  }
  if (paint.haze || paint.light) {
    const h = paint.haze;
    const l = paint.light ?? 1;
    const k = h ? 0.3 : 0;
    for (let i = 0; i < role.length; i++)
      col.setXYZ(i, (col.getX(i) * (1 - k) + (h?.r ?? 0) * k) * l, (col.getY(i) * (1 - k) + (h?.g ?? 0) * k) * l, (col.getZ(i) * (1 - k) + (h?.b ?? 0) * k) * l);
  }
  geos.set(key, g);
  return g;
}

// The sun stands over the street, so fronts on either side only get sky light; `light` gives them back the glare.
function mesh(g: THREE.BufferGeometry) {
  const o = new THREE.Group();
  o.add(new THREE.Mesh(g, atlasMaterial()));
  return o;
}

// ---------- Houses ----------

const houseGeo = (c: City, variant: number) => {
  const s = street(c);
  const name = s.houses[variant % s.houses.length];
  const look = variant % s.looks.length;
  // Kasbahs are always rammed earth.
  const swap = name === 'KASBAH' ? { ...s.swap, ...PISE } : s.swap;
  return painted(`${c.id}|${name}|${look}`, name, { palette: { ...s.all, ...s.looks[look] }, swap, night: c.night, light: c.night ? 1 : 1.35 });
};
const houseVariants = (c: City) => street(c).houses.length * street(c).looks.length;

// Its front stands on z = 0 facing +z, 7 m wide. Every other one is a mirror image.
export function moroccanHouse(c: City, variant: number) {
  const o = mesh(houseGeo(c, variant % houseVariants(c)));
  o.scale.x = variant % 2 ? -1 : 1;
  return o;
}

// ---------- Street furniture ----------

const propGeo = (c: City, name: Prop) => {
  const s = street(c);
  const palette: Palette = { ...s.all, wall: s.looks[0].wall, wall2: s.looks[0].wall2 };
  // Wood stays wood on trees and carts, even where the houses paint theirs.
  delete palette.wood;
  if (name === 'JUICE' || name === 'CART') palette.canvas = '#E87B1E';
  return painted(`${c.id}|${name}`, name, { palette, swap: s.swap, night: c.night, light: c.night ? 1 : 1.15 });
};
export const prop = (c: City, name: Prop) => mesh(propGeo(c, name));

// ---------- The skyline ----------

const HAUTE: Record<string, { model: string; scale: number; palette: Palette; swap?: Street['swap'] }> = {
  mosque: { model: 'HASSAN2', scale: 0.6, palette: { wall: '#F0E4CC', wall2: '#D9C6A2', trim: '#FFFFFF', accent: '#2F9C84', stucco: '#F6EEDC' } },
  koutoubia: { model: 'KOUTOUBIA', scale: 0.62, palette: { wall: '#D08A5C', wall2: '#A9653F', trim: '#F0D3A8', accent: '#2F9C84' }, swap: PISE },
  hassanTower: { model: 'HASSAN_TOWER', scale: 0.82, palette: { wall: '#C9794A', wall2: '#A25C36', trim: '#E9B98A', stucco: '#D08A5C' } },
  bab: { model: 'BOUJLOUD', scale: 1.0, palette: { wall: '#D9A56C', wall2: '#B9824C', accent: '#1D5FB8', trim: '#F4E2C0', zellige: '#FFFFFF' }, swap: { zellige: 'zelligeBlue' } },
  ramparts: { model: 'RAMPARTS', scale: 1.0, palette: { wall: '#CF8A5E', wall2: '#A9683F' }, swap: PISE },
  fortress: { model: 'FORTRESS', scale: 1.0, palette: { wall: '#CDA873', wall2: '#A9834F', trim: '#E9D2A8' } },
  minaret: { model: 'MINARET', scale: 1.0, palette: { accent: '#2F8A5B' } },
  dome: { model: 'KOUBBA', scale: 1.0, palette: { wall: '#F6F1E6', wall2: '#D8CDB8', accent: '#2F8A5B' } },
};

export function moroccanLandmark(kind: Landmark, c: City) {
  const h = HAUTE[kind === 'koutoubia' && c.id === 'rabat' ? 'hassanTower' : kind];
  if (!h) return undefined;
  const s = street(c);
  const palette: Palette = { trim: s.all?.trim ?? '#F3E3C8', wall: s.looks[0].wall, wall2: s.looks[0].wall2, ...h.palette };
  if (c.id === 'chefchaouen') Object.assign(palette, { accent: '#C0683C' });
  // At night the monuments are floodlit.
  const haze = new THREE.Color(c.skyBottom);
  const o = mesh(painted(`${c.id}|${h.model}`, h.model, { palette, swap: h.swap ?? s.swap, night: c.night, haze: c.night ? undefined : haze, light: c.night ? (kind === 'koutoubia' ? 2 : 1.2) : 1 }));
  o.children[0].scale.setScalar(h.scale);
  return o;
}

// ---------- Loading ----------

const DECOR: Record<string, Prop> = { palm: 'PALM', orange: 'ORANGE', argan: 'ARGAN', lamp: 'LAMP', flag: 'FLAG', juice: 'JUICE', spice: 'SPICE', lanterns: 'LANTERNS', pottery: 'POTTERY' };
const ALWAYS: Prop[] = ['CART', 'BEAM', 'CHECKPOINT', 'FINISH', 'BOARD'];
export const decorProp = (kind: string) => DECOR[kind];
export const decorKinds = (c: City) => street(c).decor;

// Small steps a loader can take one at a time.
export function cityJobs(c: City): { key: string; run: () => void }[] {
  const jobs: { key: string; run: () => void }[] = [{ key: 'tex:atlas', run: () => void atlasMaterial() }];
  for (let v = 0; v < houseVariants(c); v++) jobs.push({ key: `house:${c.id}${v}`, run: () => void houseGeo(c, v) });
  for (const p of new Set([...decorKinds(c).map(decorProp), ...ALWAYS, c.id === 'safi' ? 'POTROW' : 'CRATES'] as Prop[])) jobs.push({ key: `prop:${c.id}${p}`, run: () => void propGeo(c, p) });
  for (const l of new Set(c.landmarks)) jobs.push({ key: `land:${c.id}${l}`, run: () => void moroccanLandmark(l, c) });
  return jobs;
}
