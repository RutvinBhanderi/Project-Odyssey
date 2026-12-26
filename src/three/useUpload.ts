import { useThree } from "@react-three/fiber";
import { useEffect } from "react";
import { type Camera, type Object3D, type Scene, Texture, Vector2, type WebGLRenderer, WebGLRenderTarget } from "three";
import { rig } from "./rig";

/** About as much as can be sent between two frames without a visible pause. */
const STRIP_PIXELS = 1024 * 1024;

const nextFrame = () => new Promise(requestAnimationFrame);

/** Sends a large image to the graphics card a strip at a time. */
async function sendInStrips(gl: WebGLRenderer, texture: Texture, bitmap: ImageBitmap, left: () => boolean) {
  const { width, height } = bitmap;
  // Reserve the space first, without the picture.
  texture.source.dataReady = false;
  gl.initTexture(texture);
  texture.generateMipmaps = false;
  const rows = Math.max(1, Math.floor(STRIP_PIXELS / width));
  for (let y = 0; y < height; y += rows) {
    const strip = await createImageBitmap(bitmap, 0, y, width, Math.min(rows, height - y), {
      premultiplyAlpha: "none",
      colorSpaceConversion: "none",
    });
    await nextFrame();
    if (left()) return strip.close();
    // The smaller versions are made once the picture is complete.
    texture.generateMipmaps = y + rows >= height;
    gl.copyTextureToTexture(new Texture(strip), texture, null, new Vector2(0, y));
    strip.close();
  }
}

/** Prepares a hidden scene's shaders, then draws each part once off screen so that its shape is sent too. */
async function warmUp(gl: WebGLRenderer, scene: Scene, camera: Camera, name: string, left: () => boolean) {
  const group = scene.getObjectByName(name);
  if (!group) return;
  // Phones draw straight to the screen; elsewhere effects draw to a target first, which changes the shaders.
  const target = new WebGLRenderTarget(1, 1);
  const previous = gl.getRenderTarget();
  gl.setRenderTarget(rig.effects ? target : null);
  const compiled = gl.compileAsync(group, camera, scene);
  gl.setRenderTarget(previous);
  await compiled;

  const parts: Object3D[] = [];
  group.traverse((part) => {
    if ("geometry" in part) parts.push(part);
  });
  for (const part of parts) {
    await nextFrame();
    if (left()) break;
    const { frustumCulled } = part;
    const before = gl.getRenderTarget();
    part.frustumCulled = false;
    gl.setRenderTarget(target);
    gl.render(part, camera);
    gl.setRenderTarget(before);
    part.frustumCulled = frustumCulled;
  }
  target.dispose();
}

/**
 * Sends a scene to the graphics card before it is needed, spread over many frames
 * so that the journey stays smooth, then marks it ready. Frees the images again
 * when the scene is left behind.
 */
export function useUpload(textures: Texture[], name: keyof typeof rig.ready) {
  const { gl, scene, camera } = useThree();
  useEffect(() => {
    let left = false;
    const send = async () => {
      for (const texture of textures) {
        const image: unknown = texture.image;
        if (image instanceof ImageBitmap && image.width > 0) await sendInStrips(gl, texture, image, () => left);
        else gl.initTexture(texture);
        await nextFrame();
        if (left) return;
      }
      await warmUp(gl, scene, camera, name, () => left);
      if (left) return;
      rig.ready[name] = true;
      // The copies in main memory are no longer needed. Development mounts everything
      // twice, which sends them again.
      if (process.env.NODE_ENV === "production") {
        for (const { image } of textures as { image: unknown }[]) if (image instanceof ImageBitmap) image.close();
      }
    };
    void send();
    return () => {
      left = true;
      rig.ready[name] = false;
      textures.forEach((texture) => {
        texture.dispose();
        texture.generateMipmaps = true;
      });
    };
  }, [gl, scene, camera, textures, name]);
}
