import { Color, Vector3 } from "three";

/** From the left and slightly towards the visitor. Matches blender/drifter.py. */
export const ZONE_SUN = new Vector3(-0.78, 0.36, 0.42).normalize();

export type WorldPlan = {
  map: "ocean" | "giant" | "desert";
  position: Vector3;
  radius: number;
  /** Camera distance when selected, in planet radii. */
  distance: number;
  tilt: [number, number, number];
  /** Turns per second. */
  spin: number;
  relief: number;
  air: Color;
  airStrength: number;
  rings?: { inner: number; outer: number };
  moon?: { radius: number; orbit: number };
};

/** One planet per project, in the order used by content.ts. */
export const WORLDS: WorldPlan[] = [
  {
    map: "ocean",
    position: new Vector3(-3.3, -1.75, 1),
    radius: 1.6,
    distance: 3.7,
    tilt: [0.2, 0.4, -0.35],
    spin: 0.0045,
    relief: 5,
    air: new Color(0.18, 0.48, 1),
    airStrength: 1,
  },
  {
    map: "giant",
    position: new Vector3(4.6, 2.3, -6),
    radius: 2.9,
    distance: 5,
    tilt: [0.36, -0.5, 0.3],
    spin: 0.006,
    relief: 0.8,
    air: new Color(0.75, 0.55, 0.36),
    airStrength: 0.35,
    rings: { inner: 1.32, outer: 2.25 },
  },
  {
    map: "desert",
    position: new Vector3(4.2, -2.45, 4),
    radius: 1.02,
    distance: 3.7,
    tilt: [0.15, 0.2, 0.25],
    spin: 0.0035,
    relief: 6,
    air: new Color(0.9, 0.45, 0.25),
    airStrength: 0.4,
    moon: { radius: 0.13, orbit: 1.75 },
  },
];

const VIEW = new Vector3(0.12, 0.13, 1).normalize();

/** Where the camera stops to look at a planet. */
export function closeView(index: number, portrait: boolean, into: Vector3) {
  const { position, radius, distance } = WORLDS[index];
  return into.copy(VIEW).multiplyScalar(radius * distance * (portrait ? 1.55 : 1)).add(position);
}
