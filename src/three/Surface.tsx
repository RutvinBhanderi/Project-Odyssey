import { useBaked } from "./useBaked";
import { useUpload } from "./useUpload";

const BAKED = ["terrain", "rocks", "ship", "explorer", "sky"] as const;

/** The Planet Origin landing site, made by blender/surface.py. */
export function Surface({ quality }: { quality: "high" | "low" }) {
  const { materials, meshes, textures } = useBaked("surface", "surface", BAKED, quality);
  useUpload(textures, "surface");

  return meshes
    .filter((mesh) => mesh.name in materials)
    .map((mesh) => (
      <mesh
        key={mesh.name}
        geometry={mesh.geometry}
        material={materials[mesh.name].material}
        renderOrder={mesh.name === "sky" ? -1 : 0}
        frustumCulled={false}
      />
    ));
}
