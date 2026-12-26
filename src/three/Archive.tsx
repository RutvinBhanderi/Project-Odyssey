import { useFrame } from "@react-three/fiber";
import { useMemo, useRef, useState } from "react";
import { BackSide, Color, MathUtils, Vector3 } from "three";
import { content } from "@/data/content";
import { BAY_BOXES } from "./archivePlan";
import { jobScreen } from "./jobScreen";
import { journey } from "./rig";
import { jobSelection } from "./selection";
import { Stars } from "./Stars";
import { type Lit, litMaterial, useBaked, useImages } from "./useBaked";
import { usePicker } from "./usePicker";
import { useUpload } from "./useUpload";
import { World } from "./World";
import type { WorldPlan } from "./worlds";

const BAKED = ["room", "racks", "bay0", "bay1", "bay2"] as const;
/** Small versions are enough behind the window. */
const VIEW = ["/models/zone/giant-low.webp", "/models/zone/nebula-low.webp"];

const PLANET: WorldPlan = {
  map: "giant",
  position: new Vector3(5.2, 3.6, -62),
  radius: 5.2,
  distance: 1,
  tilt: [0.36, -0.5, 0.3],
  spin: 0.004,
  relief: 0.8,
  air: new Color(0.75, 0.55, 0.36),
  airStrength: 0.35,
  rings: { inner: 1.32, outer: 2.25 },
};

function setLevel({ material, color }: Lit, level: number) {
  material.color.copy(color).multiplyScalar(level);
}

/** Mission Archives, made by blender/archive.py: one bay per job. */
export function Archive({ quality, animate }: { quality: "high" | "low"; animate: boolean }) {
  const { materials, meshes, textures } = useBaked("archive", "archive", BAKED, quality);
  const [giant, nebula] = useImages(VIEW);

  const { parts, bays, screens, sky } = useMemo(() => {
    const screens = BAY_BOXES.map((_, i) => jobScreen(content.jobs[i]));
    const lit = screens.map((texture) => litMaterial("#ffffff", 1.15, 0, texture));
    const all: Record<string, Lit> = { ...materials };
    lit.forEach((screen, i) => (all[`screen_${i}`] = screen));
    return {
      screens,
      bays: lit.map((screen, i) => ({ alcove: materials[`bay${i}`], screen })),
      parts: meshes.filter((mesh) => mesh.name in all).map((mesh) => ({ name: mesh.name, geometry: mesh.geometry, material: all[mesh.name].material })),
      sky: litMaterial("#ffffff", 0.62, 0, nebula, { side: BackSide, depthWrite: false }),
    };
  }, [materials, meshes, nebula]);

  useUpload(useMemo(() => [...textures, ...screens, giant, nebula], [textures, screens, giant, nebula]), "archive");

  // Pointing at a bay lights it; opening one dims the others.
  const lights = useRef(bays.map(() => 1));
  useFrame((_, delta) => {
    const { selected, hovered } = jobSelection.get();
    const ease = animate ? 1 - Math.exp(-5 * Math.min(delta, 0.1)) : 1;
    bays.forEach((bay, i) => {
      const goal = selected === i ? 1.3 : selected >= 0 ? 0.4 : hovered === i ? 1.45 : 1;
      lights.current[i] = MathUtils.lerp(lights.current[i], goal, ease);
      setLevel(bay.alcove, lights.current[i]);
      // The other screens go almost dark, so their text does not compete with the open one.
      setLevel(bay.screen, lights.current[i] < 1 ? Math.max(0.04, lights.current[i] * 1.6 - 0.6) : lights.current[i]);
    });
  });

  const [arrived, setArrived] = useState(false);
  useFrame(() => {
    const now = journey.world() === "archive" && ((journey.entry() > 0.6 && journey.departure() < 0.08) || !animate);
    if (now !== arrived) setArrived(now);
  });
  usePicker(arrived, useMemo(() => BAY_BOXES.slice(0, content.jobs.length), []), jobSelection);

  return (
    <>
      <mesh material={sky.material} rotation-y={2.5} renderOrder={-3} frustumCulled={false}>
        <sphereGeometry args={[520, 48, 32]} />
      </mesh>
      <Stars count={900} />
      <World plan={PLANET} map={giant} animate={animate} />
      {parts.map((part) => (
        <mesh key={part.name} geometry={part.geometry} material={part.material} frustumCulled={false} />
      ))}
    </>
  );
}
