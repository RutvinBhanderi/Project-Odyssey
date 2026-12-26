import { useMemo } from "react";
import { Hologram } from "./Hologram";
import { screenTexture } from "./screens";
import { litMaterial, useBaked } from "./useBaked";
import { useUpload } from "./useUpload";

const BAKED = ["room", "deck", "explorer"] as const;

/** Technology Station, made by blender/station.py, with a live projection. */
export function Station({ quality, animate }: { quality: "high" | "low"; animate: boolean }) {
  const { materials, meshes, textures } = useBaked("station", "station", BAKED, quality);
  useUpload(textures, "station");

  const parts = useMemo(() => {
    const all = { ...materials };
    for (let kind = 0; kind < 4; kind++) {
      const screen = litMaterial("#ffffff", 1.2, 0, screenTexture(kind));
      screen.material.color.copy(screen.color);
      all[`screen_${kind}`] = screen;
    }
    return meshes
      .filter((mesh) => mesh.name in all)
      .map((mesh) => ({ name: mesh.name, geometry: mesh.geometry, material: all[mesh.name].material }));
  }, [materials, meshes]);

  return (
    <>
      {parts.map((part) => (
        <mesh key={part.name} geometry={part.geometry} material={part.material} frustumCulled={false} />
      ))}
      <Hologram animate={animate} />
    </>
  );
}
