import { useFrame } from "@react-three/fiber";
import { Stars } from "./Stars";
import { useBaked } from "./useBaked";
import { useUpload } from "./useUpload";

const BAKED = ["terrain", "rocks", "ship", "explorer", "sky"] as const;

/** Next Destination, made by blender/ridge.py. */
export function Ridge({ quality, animate }: { quality: "high" | "low"; animate: boolean }) {
  const { materials, meshes, textures } = useBaked("ridge", "ridge", BAKED, quality);
  useUpload(textures, "ridge");

  // The engines idle, warming up to leave.
  useFrame(({ clock }) => {
    if (!animate) return;
    const { material, color } = materials.glow_cool;
    const t = clock.elapsedTime;
    material.color.copy(color).multiplyScalar(0.95 + Math.sin(t * 0.9) * 0.22 + Math.sin(t * 7.3) * 0.03);
  });

  return (
    <>
      {/* Beyond the mountains, so that they hide the stars behind them. */}
      <group scale={11}>
        <Stars count={quality === "high" ? 1600 : 700} />
      </group>
      {meshes
        .filter((mesh) => mesh.name in materials)
        .map((mesh) => (
          <mesh
            key={mesh.name}
            geometry={mesh.geometry}
            material={materials[mesh.name].material}
            renderOrder={mesh.name === "sky" ? -1 : 0}
            frustumCulled={false}
          />
        ))}
    </>
  );
}
