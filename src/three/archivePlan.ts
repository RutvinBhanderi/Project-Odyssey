import { Box3, Vector3 } from "three";

/** Where each bay is along the room. Matches BAYS in blender/archive.py. */
const BAYS = [-1.2, -5.7, -10.2];

export const BAY_BOXES = BAYS.map((z) => new Box3(new Vector3(3.2, 0, z - 1.45), new Vector3(4.5, 2.9, z + 1.45)));
export const BAY_TARGETS = BAYS.map((z) => new Vector3(3.6, 1.5, z));

/** Where the camera stands to look into a bay. */
export function bayView(index: number, portrait: boolean, into: Vector3) {
  return into.set(portrait ? -1.7 : -0.1, 1.62, BAYS[index] + 0.35);
}
