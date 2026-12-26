import { useGLTF } from "@react-three/drei";
import { useFrame } from "@react-three/fiber";
import { useMemo, useRef } from "react";
import { AdditiveBlending, DoubleSide, type Group } from "three";
import { rig } from "./rig";
import { screenTexture } from "./screens";
import { litMaterial, useBaked } from "./useBaked";

const BAKED = ["shell", "console", "pilot"] as const;

/** The cockpit and pilot, modelled by blender/cockpit.py. */
export function Cockpit({ quality, animate }: { quality: "high" | "low"; animate: boolean }) {
  const { materials, meshes } = useBaked("spaceship", "cockpit", BAKED, quality);
  const holograms = useRef<Group>(null);

  const { parts, projections, lit } = useMemo(() => {
    const screens = [0, 1, 2, 3].map(screenTexture);
    const all = { ...materials };
    screens.forEach((map, i) => (all[`screen_${i}`] = litMaterial("#ffffff", 1.25, 0.02, map)));
    const projections = [screens[1], screens[0]].map((map) =>
      litMaterial("#9fdcff", 0.5, 0, map, { transparent: true, blending: AdditiveBlending, depthWrite: false, side: DoubleSide }),
    );
    const parts = meshes
      .filter((mesh) => mesh.name in all)
      .map((mesh) => ({ name: mesh.name, geometry: mesh.geometry, material: all[mesh.name].material }));
    return { parts, projections, lit: [...Object.values(all), ...projections] };
  }, [materials, meshes]);

  // Instruments and cabin lights wake up during the opening.
  useFrame(({ clock }) => {
    const power = Math.min(1, Math.max(0, (rig.intro - 0.08) / 0.5));
    for (const { material, color, off } of lit) material.color.copy(color).multiplyScalar(off + (1 - off) * power);
    if (animate && holograms.current) holograms.current.position.y = Math.sin(clock.elapsedTime * 0.6) * 0.01;
  });

  return (
    <group>
      {parts.map((part) => (
        <mesh key={part.name} geometry={part.geometry} material={part.material} />
      ))}
      <group ref={holograms}>
        {[-1, 1].map((side, i) => (
          <mesh key={side} position={[side * 1.95, 1.47, -1.6]} rotation-y={-side * 0.62} material={projections[i].material}>
            <planeGeometry args={[0.72, 0.42]} />
          </mesh>
        ))}
      </group>
    </group>
  );
}

useGLTF.preload("/models/spaceship/cockpit.glb", "/draco/");
