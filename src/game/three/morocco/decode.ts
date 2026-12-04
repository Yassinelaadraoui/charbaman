import * as THREE from 'three';
import { base64ToBytes } from '../models/decode';
import type { MoMesh } from './types';

export const u8 = base64ToBytes;
export const u16 = (s: string) => {
  const b = base64ToBytes(s);
  return new Uint16Array(b.buffer, b.byteOffset, b.length >> 1);
};
export const i16 = (s: string) => {
  const b = base64ToBytes(s);
  return new Int16Array(b.buffer, b.byteOffset, b.length >> 1);
};

export type Palette = Record<string, THREE.ColorRepresentation>;

function positions(m: MoMesh, s: string) {
  const q = u16(s);
  const out = new Float32Array(q.length);
  for (let i = 0; i < q.length; i++) out[i] = m.min[i % 3] + (q[i] / 65535) * m.span[i % 3];
  return out;
}

function normals(s: string) {
  const b = base64ToBytes(s);
  const out = new Float32Array(b.length);
  for (let i = 0; i < b.length; i++) out[i] = ((b[i] << 24) >> 24) / 127;
  return out;
}

// Colour role x ambient occlusion, per vertex. Roles missing from the palette stay white.
export function paintGeometry(g: THREE.BufferGeometry, m: MoMesh, palette: Palette) {
  const role = base64ToBytes(m.role);
  const ao = base64ToBytes(m.ao);
  const cols = m.roles.map((r) => new THREE.Color(palette[r] ?? 0xffffff));
  const col = (g.attributes.color as THREE.BufferAttribute | undefined) ?? new THREE.BufferAttribute(new Float32Array(role.length * 3), 3);
  for (let i = 0; i < role.length; i++) {
    const c = cols[role[i]];
    const a = ao[i] / 255;
    // Shade toward a warm brown rather than black: bounced light off ochre walls.
    col.setXYZ(i, c.r * a, c.g * a * (0.94 + 0.06 * a), c.b * a * (0.88 + 0.12 * a));
  }
  col.needsUpdate = true;
  g.setAttribute('color', col);
}

// `shape`: the same model decoded before, in other colours; everything but the colours is shared with it.
export function moGeometry(m: MoMesh, palette: Palette, shape?: THREE.BufferGeometry) {
  const g = new THREE.BufferGeometry();
  if (shape) {
    for (const a of ['position', 'normal', 'uv']) if (shape.attributes[a]) g.setAttribute(a, shape.attributes[a]);
    g.setIndex(shape.index);
    g.morphAttributes = shape.morphAttributes;
    g.boundingSphere = shape.boundingSphere!.clone();
    paintGeometry(g, m, palette);
    return g;
  }
  g.setAttribute('position', new THREE.BufferAttribute(positions(m, m.pos), 3));
  g.setAttribute('normal', new THREE.BufferAttribute(normals(m.nor), 3));
  if (m.uv) {
    const q = u16(m.uv);
    const uv = new Float32Array(q.length);
    for (let i = 0; i < q.length; i++) uv[i] = q[i] / 65535;
    g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  }
  g.setIndex(new THREE.BufferAttribute(u16(m.index), 1));
  paintGeometry(g, m, palette);
  if (m.frames && m.frameNor) {
    g.morphAttributes.position = m.frames.map((f) => new THREE.BufferAttribute(positions(m, f), 3));
    g.morphAttributes.normal = m.frameNor.map((f) => new THREE.BufferAttribute(normals(f), 3));
  }
  g.computeBoundingSphere();
  if (m.frames) g.boundingSphere!.radius *= 1.3; // poses reach a little outside the first one
  return g;
}
