// Models made in Blender by scripts/blender/*.py. Every vertex has a colour role (the game picks the colour, so one
// model serves every city and suit) and baked ambient occlusion. All arrays are base64, little-endian.
export type MoMesh = {
  roles: string[];
  min: number[];
  span: number[];
  pos: string; // uint16 x3 within min/span
  nor: string; // int8 x3
  role: string; // uint8, an index into roles
  ao: string; // uint8
  index: string; // uint16
  uv?: string; // uint16 x2 into the shared atlas (atlas.ts)
  frames?: string[]; // more poses (like pos), blended as morph targets
  frameNor?: string[];
  tris: number;
};

export type MoClip = {
  n: number; // samples
  loop: boolean;
  rot: string; // int16 x4 per bone per sample: local quaternions
  pos: string; // int16 x3 per sample: hip offset in 1/10 mm
};

export type MoRig = MoMesh & {
  joints: string; // uint8 x4
  weights: string; // uint8 x4
  bones: number[][]; // [parent, x, y, z] offset from the parent; bones rest unrotated
  boneNames: string[];
  clips: Record<string, MoClip>;
};
