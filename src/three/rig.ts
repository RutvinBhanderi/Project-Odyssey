import { MathUtils } from "three";

/**
 * Values animated by GSAP and read each frame by the scene. Kept outside React
 * state so that scrolling never re-renders the page.
 */
export const rig = {
  /** 0 = opening shot, 1 = settled behind the pilot. */
  intro: 0,
  /** 0 = Mission Control, 1 = standing on Planet Origin. */
  scroll: 0,
  /** 0 = Planet Origin, 1 = inside Technology Station. */
  boarding: 0,
  /** 0 = Technology Station, 1 = above Discovery Zone. */
  diving: 0,
  /** 0 = above Discovery Zone, 1 = inside Mission Archives. */
  returning: 0,
  /** 0 = inside Mission Archives, 1 = on the ridge at Next Destination. */
  departing: 0,
  /** Each scene is loaded and on the graphics card. */
  ready: { surface: false, station: false, zone: false, archive: false, ridge: false },
  /** Glow and film effects are on, so the scene is drawn to a target first. */
  effects: false,
  /** The technology module brought forward in the projection. */
  module: 0,
};

/** Halfway through each journey the view is covered and one world is swapped for the next. */
export const SWAP = 0.5;

/** Brings a technology module to the front of the projection. */
export function showModule(index: number) {
  rig.module = index;
}

/** Tells the scene whether the film effects are on. */
export function setEffects(on: boolean) {
  rig.effects = on;
}

const part = (value: number, from: number, to: number) => MathUtils.clamp((value - from) / (to - from), 0, 1);

/** How covered the view is; it also hides a scene that is still loading. */
function cover(value: number, ready: boolean, clearBy: number) {
  if (value >= SWAP && !ready) return 1;
  return Math.min(MathUtils.smoothstep(value, 0.38, 0.475), 1 - MathUtils.smoothstep(value, 0.525, clearBy));
}

/** In the order visitors meet them, with the value that brings them there. */
const ROUTE = [
  ["surface", "scroll"],
  ["station", "boarding"],
  ["zone", "diving"],
  ["archive", "returning"],
  ["ridge", "departing"],
] as const;

/**
 * Whether a scene should be in memory: from when the visitor sets off for it until
 * they are more than one destination away.
 */
export function wanted(scene: keyof typeof rig.ready, loaded: boolean) {
  const index = ROUTE.findIndex(([name]) => name === scene);
  if (loaded) {
    const current = ROUTE.findLastIndex(([, value]) => rig[value] >= SWAP);
    return Math.abs(index - current) <= 1;
  }
  const next = ROUTE[index + 1];
  return rig[ROUTE[index][1]] > 0.004 && (!next || rig[next[1]] < 1);
}

export const journey = {
  world: (): "space" | "surface" | "station" | "zone" | "archive" | "ridge" =>
    rig.departing >= SWAP ? "ridge" : rig.returning >= SWAP ? "archive" : rig.diving >= SWAP ? "zone" : rig.boarding >= SWAP ? "station" : rig.scroll >= SWAP ? "surface" : "space",
  /** Out of the cockpit and down towards the planet. */
  flight: () => part(rig.scroll, 0, SWAP),
  /** From cloud level to the ground. */
  descent: () => part(rig.scroll, SWAP, 1),
  /** Past the astronaut and up the ship's ramp. */
  approach: () => part(rig.boarding, 0, SWAP),
  /** From the station's entrance to the platform. */
  arrival: () => part(rig.boarding, SWAP, 1),
  /** Into the projection. */
  dive: () => part(rig.diving, 0, SWAP),
  /** Out into open space above the planets. */
  emergence: () => part(rig.diving, SWAP, 1),
  /** Along the tether to the airlock. */
  homeward: () => part(rig.returning, 0, SWAP),
  /** From the inner door into the archive. */
  entry: () => part(rig.returning, SWAP, 1),
  /** Down the room and out through its window. */
  departure: () => part(rig.departing, 0, SWAP),
  /** Down to the ridge. */
  landfall: () => part(rig.departing, SWAP, 1),
  cloud: () => (rig.boarding >= SWAP ? 0 : cover(rig.scroll, rig.ready.surface, 0.68)),
  /** The bright doorway. */
  glare: () => (rig.diving >= SWAP ? 0 : cover(rig.boarding, rig.ready.station, 0.66)),
  /** The light of the projection. */
  beam: () => (rig.returning >= SWAP ? 0 : cover(rig.diving, rig.ready.zone, 0.68)),
  /** The dark airlock. */
  hatch: () => (rig.departing >= SWAP ? 0 : cover(rig.returning, rig.ready.archive, 0.68)),
  /** A wash of starlight. */
  starlight: () => cover(rig.departing, rig.ready.ridge, 0.7),
};
