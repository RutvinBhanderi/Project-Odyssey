import { useGLTF } from "@react-three/drei";
import { useLoader } from "@react-three/fiber";
import { useEffect, useMemo } from "react";
import { Color, DoubleSide, ImageBitmapLoader, LinearMipmapLinearFilter, type Mesh, MeshBasicMaterial, SRGBColorSpace, Texture } from "three";

export type Lit = { material: MeshBasicMaterial; color: Color; off: number };

export function litMaterial(color: string, level: number, off: number, map?: Texture, extra = {}): Lit {
  const material = new MeshBasicMaterial({ ...(map && { map }), toneMapped: false, ...extra });
  return { material, color: new Color(color).multiplyScalar(level), off };
}

/** Loads large images, first row at the top. */
export function useImages(urls: string[]) {
  // Decoded away from the main thread, so large images do not freeze the page.
  const bitmaps = useLoader(
    ImageBitmapLoader,
    urls,
    (loader) => {
      loader.setOptions({ imageOrientation: "none", premultiplyAlpha: "none", colorSpaceConversion: "none" });
    },
  );
  // Forget the decoded images when the scene is left; the browser keeps the files.
  const key = urls.join();
  useEffect(() => () => useLoader.clear(ImageBitmapLoader, key.split(",")), [key]);

  return useMemo(
    () =>
      bitmaps.map((bitmap) => {
        const texture = new Texture(bitmap);
        texture.flipY = false;
        texture.colorSpace = SRGBColorSpace;
        texture.minFilter = LinearMipmapLinearFilter;
        texture.anisotropy = 8;
        texture.needsUpdate = true;
        return texture;
      }),
    [bitmaps],
  );
}

/** Loads a scene whose light is already painted into its textures. */
export function useBaked(folder: string, file: string, names: readonly string[], quality: "high" | "low") {
  const { nodes } = useGLTF(`/models/${folder}/${file}.glb`, "/draco/");
  const textures = useImages(names.map((name) => `/models/${folder}/${name}-${quality}.webp`));

  return useMemo(() => {
    const materials: Record<string, Lit> = {
      glow_warm: litMaterial("#ff9a52", 2.1, 0.05),
      glow_cool: litMaterial("#4fbcff", 1.7, 0.05),
      glow_white: litMaterial("#dcebff", 1.6, 0.05),
    };
    names.forEach((name, i) => {
      materials[name] = litMaterial("#ffffff", 1, 0.16, textures[i], name === "sky" ? { side: DoubleSide, depthWrite: false } : {});
    });
    for (const { material, color } of Object.values(materials)) material.color.copy(color);
    const meshes = Object.values(nodes).filter((node): node is Mesh => (node as Mesh).isMesh);
    return { materials, meshes, textures };
  }, [names, nodes, textures]);
}
