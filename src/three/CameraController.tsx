import { useFrame } from "@react-three/fiber";
import { useEffect, useRef } from "react";
import { CatmullRomCurve3, MathUtils, type PerspectiveCamera, Vector3 } from "three";
import { BAY_TARGETS, bayView } from "./archivePlan";
import { journey, rig } from "./rig";
import { jobSelection, projectSelection, type SelectionStore } from "./selection";
import { closeView, WORLDS } from "./worlds";

const curve = (...points: [number, number, number][]) => new CatmullRomCurve3(points.map((p) => new Vector3(...p)));

const OPENING = { position: new Vector3(0.8, 2.35, 7), target: new Vector3(-0.5, 1.9, -6) };

/** From behind the pilot, over their head, out through the windshield and down. */
const FLIGHT = {
  position: curve([0, 2.02, 3.3], [0, 2.3, 1.1], [0, 2.3, -2.2], [0.6, 2, -6], [2, 1.5, -11], [8, -4, -24]),
  target: curve([0, 1.68, -6], [0, 1.75, -8], [1.5, 0.6, -14], [5, -3, -34], [12, -10, -60], [20, -30, -70]),
};

/** Through the cloud to the landing site. The end point matches blender/surface.py. */
const DESCENT = {
  position: curve([-5, 72, 60], [-3.2, 40, 36], [-1.5, 17, 16], [-0.4, 5, 5], [0, 1.32, 0]),
  target: curve([3, 38, -60], [2.4, 21, -50], [1.5, 9, -40], [0.5, 4, -20], [0, 2.07, -10]),
};

/** Past the astronaut and up the ramp. The stops match BOARDING in blender/surface.py. */
const BOARDING = {
  position: curve([0, 1.32, 0], [1.7, 2, -4.5], [5, 4, -14], [10, 5.2, -25], [14.3, 4.9, -34], [14.9, 4.1, -40], [14.2, 3.9, -42.2]),
  target: curve([0, 2.07, -10], [3, 2.6, -14], [10, 3.4, -30], [13.5, 3.8, -42], [13.7, 3.85, -43.5], [13.7, 3.85, -44], [13.3, 3.8, -45]),
};

/** From the entrance to the platform. The stops match blender/station.py. */
const STATION = {
  position: curve([0.4, 1.75, 11.6], [-0.7, 2.5, 10], [0, 1.95, 8.3]),
  target: curve([0, 2, 0], [0, 2.1, 0], [0, 2.2, 0]),
};

/** Past the astronaut and into the projection. */
const DIVE = {
  position: curve([0, 1.95, 8.3], [-0.35, 2.2, 5.2], [0, 2.5, 1.9]),
  target: curve([0, 2.2, 0], [0, 2.45, 0], [0, 2.55, -2]),
};

/** Out into open space. The end point matches blender/drifter.py. */
const ZONE = {
  position: curve([0, 6, 38], [-1.5, 3, 24], [0, 1.5, 16]),
  target: curve([0, 1, 0], [0, 0.5, 0], [0, 0, 0]),
};

/** Along the tether and into the airlock. The stops match blender/airlock.py. */
const HOMEWARD = {
  position: curve([0, 1.5, 16], [3, -1, 11], [9.5, -8, 13], [16, -15.5, 18.3], [20.1, -19.5, 20.7]),
  target: curve([0, 0, 0], [10, -7.5, 11], [19.3, -18.7, 20.3], [20.65, -20, 21], [22.6, -21.9, 22.2]),
};

/** From the inner door into the room. The end point matches blender/archive.py. */
const ARCHIVE = {
  position: curve([0, 1.7, 5.6], [-0.7, 1.74, 5.2], [-1.3, 1.72, 4.5]),
  target: curve([0, 1.6, -6], [1, 1.55, -6], [2, 1.5, -6]),
};

/** Down the room and out through the window. */
const DEPARTURE = {
  position: curve([-1.3, 1.72, 4.5], [-0.4, 1.8, 0], [0, 1.9, -8], [0, 2, -16], [1.5, 2.8, -34]),
  target: curve([2, 1.5, -6], [0.8, 1.7, -14], [0.6, 2, -30], [3, 3, -50], [6, 6, -90]),
};

/** Down to the ridge. The end point matches blender/ridge.py. */
const RIDGE = {
  position: curve([-3.6, 10.33, 17], [-1.4, 4.53, 7.5], [0, 1.33, 0]),
  target: curve([1.6, 8.33, -30], [1, 3.33, -14], [1.2, 2.28, -10]),
};

const LENS = { space: [0.08, 600], surface: [0.4, 9000], station: [0.1, 60], zone: [0.1, 900], archive: [0.1, 600], ridge: [0.4, 9000] } as const;

/** Where the camera is, and how far the frame is slid aside for the copy. */
function plan(reducedMotion: boolean) {
  const world = journey.world();
  const smooth = MathUtils.smoothstep;
  if (world === "ridge") {
    const t = reducedMotion ? 1 : 1 - (1 - journey.landfall()) ** 2;
    return { world, path: RIDGE, progress: t, shift: smooth(t, 0.5, 1), settled: t };
  }
  if (world === "archive") {
    const leaving = reducedMotion ? 0 : journey.departure();
    if (leaving > 0) {
      const t = leaving * leaving * (2 - leaving);
      return { world, path: DEPARTURE, progress: t, shift: 1 - smooth(t, 0, 0.4), settled: 0 };
    }
    const t = reducedMotion ? 1 : 1 - (1 - journey.entry()) ** 2;
    return { world, path: ARCHIVE, progress: t, shift: smooth(t, 0.3, 1), settled: t };
  }
  if (world === "zone") {
    const leaving = reducedMotion ? 0 : journey.homeward();
    if (leaving > 0) {
      const t = leaving * leaving * (2 - leaving);
      return { world, path: HOMEWARD, progress: t, shift: 1 - smooth(t, 0, 0.4), settled: 1 - smooth(t, 0, 0.4) };
    }
    const t = reducedMotion ? 1 : 1 - (1 - journey.emergence()) ** 2;
    return { world, path: ZONE, progress: t, shift: smooth(t, 0.4, 1), settled: 1 };
  }
  if (world === "station") {
    const leaving = reducedMotion ? 0 : journey.dive();
    if (leaving > 0) {
      const t = leaving * leaving * (2 - leaving);
      return { world, path: DIVE, progress: t, shift: 1 - smooth(t, 0, 0.6), settled: 1 - t };
    }
    const t = reducedMotion ? 1 : 1 - (1 - journey.arrival()) ** 2;
    return { world, path: STATION, progress: t, shift: smooth(t, 0.3, 1), settled: t };
  }
  if (world === "surface") {
    // Reduced motion: one still view per scene, with no travel between them.
    const leaving = reducedMotion ? 0 : journey.approach();
    if (leaving > 0) {
      const t = leaving * leaving * (2 - leaving);
      return { world, path: BOARDING, progress: t, shift: 1 - smooth(t, 0, 0.45), settled: 0 };
    }
    const t = reducedMotion ? 1 : 1 - (1 - journey.descent()) ** 2;
    return { world, path: DESCENT, progress: t, shift: smooth(t, 0.6, 1), settled: 0 };
  }
  const t = reducedMotion ? 0 : journey.flight() ** 2 * (2 - journey.flight());
  return { world, path: FLIGHT, progress: t, shift: 1 - smooth(t, 0, 0.75), settled: 0 };
}

const TALL_ZONE = new Vector3(1, 0, 10);

type Stop = {
  store: SelectionStore;
  view: (index: number, portrait: boolean, into: Vector3) => Vector3;
  targets: Vector3[];
  present: () => number;
};

const STOPS: Partial<Record<string, Stop>> = {
  zone: {
    store: projectSelection,
    view: closeView,
    targets: WORLDS.map((world) => world.position),
    present: () => MathUtils.smoothstep(journey.emergence(), 0.4, 0.95) * (1 - MathUtils.smoothstep(journey.homeward(), 0, 0.3)),
  },
  archive: {
    store: jobSelection,
    view: bayView,
    targets: BAY_TARGETS,
    present: () => MathUtils.smoothstep(journey.entry(), 0.4, 0.95) * (1 - MathUtils.smoothstep(journey.departure(), 0, 0.3)),
  },
};

type Visit = { world: string; weight: number; position: Vector3; target: Vector3; goal: Vector3 };

/** Blends from the overview to the chosen planet or bay, or from one to the next. */
function visitStop(visit: Visit, stop: Stop, world: string, position: Vector3, target: Vector3, portrait: boolean, present: number, ease: number) {
  if (visit.world !== world) {
    visit.world = world;
    visit.weight = 0;
  }
  const { selected } = stop.store.get();
  const chosen = selected >= 0 && selected < stop.targets.length;
  if (chosen) {
    stop.view(selected, portrait, visit.goal);
    // Coming from the overview there is nothing to glide away from.
    const glide = visit.weight < 0.02 ? 1 : ease;
    visit.position.lerp(visit.goal, glide);
    visit.target.lerp(stop.targets[selected], glide);
  }
  visit.weight += ((chosen ? 1 : 0) - visit.weight) * ease;
  const amount = MathUtils.smoothstep(visit.weight, 0, 0.995) * present;
  position.lerp(visit.position, amount);
  target.lerp(visit.target, amount);
}

export function CameraController({ reducedMotion }: { reducedMotion: boolean }) {
  const work = useRef({ position: new Vector3(), target: new Vector3() });
  const visit = useRef<Visit>({ world: "", weight: 0, position: new Vector3(), target: new Vector3(), goal: new Vector3() });
  const pointer = useRef({ x: 0, y: 0 });
  const input = useRef({ x: 0, y: 0 });

  // The page sits above the canvas, so the pointer is read from the window.
  useEffect(() => {
    const onMove = (event: PointerEvent) => {
      if (event.pointerType !== "mouse") return;
      input.current.x = (event.clientX / window.innerWidth) * 2 - 1;
      input.current.y = 1 - (event.clientY / window.innerHeight) * 2;
    };
    window.addEventListener("pointermove", onMove, { passive: true });
    return () => window.removeEventListener("pointermove", onMove);
  }, []);

  useFrame(({ camera, clock, size }, delta) => {
    const lens = camera as PerspectiveCamera;
    const { position, target } = work.current;
    const { world, path, progress, shift: aside, settled } = plan(reducedMotion);
    const intro = reducedMotion ? 1 : rig.intro;

    path.position.getPoint(progress, position);
    path.target.getPoint(progress, target);
    if (world === "space") {
      position.lerp(OPENING.position, 1 - intro);
      target.lerp(OPENING.target, 1 - intro);
    }

    const portrait = size.width < 768;
    // Tall screens need more distance to fit the projection and the modules around it.
    if (portrait && world === "station") position.z += 2.6 * settled;
    // Narrow screens keep the astronaut in the frame rather than the whole ship.
    if (portrait && world === "ridge") target.x -= 1.1 * settled;
    if (portrait && world === "zone") {
      // Far enough back to fit every planet side by side.
      position.addScaledVector(TALL_ZONE, settled);
      target.x += TALL_ZONE.x * settled;
    }
    const stop = STOPS[world];
    if (stop) {
      // Stopping at a planet or a bay only applies once the visitor has arrived, and ends as they leave.
      const present = reducedMotion ? 1 : stop.present();
      visitStop(visit.current, stop, world, position, target, portrait, present, reducedMotion ? 1 : 1 - Math.exp(-2.4 * Math.min(delta, 0.1)));
    }

    if (!reducedMotion) {
      const ease = 1 - Math.exp(-3 * Math.min(delta, 0.1));
      pointer.current.x += (input.current.x - pointer.current.x) * ease;
      pointer.current.y += (input.current.y - pointer.current.y) * ease;
      position.x += pointer.current.x * 0.07 + Math.sin(clock.elapsedTime * 0.31) * 0.012;
      position.y += pointer.current.y * 0.04 + Math.sin(clock.elapsedTime * 0.43) * 0.01;
    }

    lens.position.copy(position);
    lens.lookAt(target);

    // Slide the frame aside so the copy and the figure do not overlap.
    const shift = world === "space" ? aside * intro : aside;
    lens.fov = portrait ? 62 : 50;
    [lens.near, lens.far] = LENS[world];
    lens.setViewOffset(
      size.width,
      size.height,
      portrait ? 0 : -size.width * 0.17 * shift,
      portrait ? size.height * { space: 0.2, surface: 0.3, station: 0.24, zone: 0.25, archive: 0.24, ridge: 0.28 }[world] * shift : 0,
      size.width,
      size.height,
    );
  });

  return null;
}
