import { useTexture } from "@react-three/drei";
import { useFrame } from "@react-three/fiber";
import { useMemo, useRef } from "react";
import { Euler, type Mesh, NoColorSpace, ShaderMaterial, type Texture, Vector3 } from "three";
import { haloMaterial, planetVertex } from "./atmosphere";

export const PLANET_POSITION = new Vector3(24, -52, -80);
export const SUN_DIRECTION = new Vector3(0.86, 0.36, 0.3).normalize();
const RADIUS = 62;
/** Only the side facing the ship is drawn, which doubles the surface detail. */
const ARC = { phi: Math.PI, thetaStart: Math.PI / 6, theta: (Math.PI * 2) / 3 };
const ORIENTATION = new Euler(-0.56, -0.26, 0);

const planetFragment = /* glsl */ `
  uniform sampler2D surface;
  uniform vec3 sun;
  varying vec2 vUv;
  varying vec3 vNormalW;
  varying vec3 vPositionW;
  void main() {
    vec3 n = normalize(vNormalW);
    vec3 view = normalize(cameraPosition - vPositionW);
    vec3 color = texture2D(surface, vUv).rgb;
    color *= color;
    float light = dot(n, sun);
    float day = smoothstep(-0.16, 0.75, light);
    float facing = max(dot(n, view), 0.0);
    float rim = pow(1.0 - facing, 3.0);
    // Warm where the sun is high, cool where it grazes the surface.
    vec3 tint = mix(vec3(0.5, 0.72, 1.0), vec3(1.0, 0.71, 0.48), smoothstep(0.15, 0.7, light));
    vec3 result = pow(color, vec3(1.25)) * tint * day * 2.7 + color * vec3(0.03, 0.05, 0.08);
    vec3 haze = mix(vec3(0.1, 0.32, 0.72), vec3(0.6, 0.62, 0.68), smoothstep(0.3, 0.9, light));
    result = mix(result, haze * (0.15 + day), clamp(pow(rim, 1.7) * 0.95 + 0.03, 0.0, 1.0) * smoothstep(-0.3, 0.3, light));
    result = 1.0 - exp(-result * 1.35);
    gl_FragColor = vec4(result, 1.0);
    #include <colorspace_fragment>
  }
`;

const HALO = [
  { scale: 1.035, strength: 1.15 },
  { scale: 1.17, strength: 0.34 },
];

/** Kept outside the component: a new function each time would send the image again. */
function prepare(texture: Texture) {
  // Painted by blender/planet.py; the shader decodes it.
  texture.colorSpace = NoColorSpace;
  texture.anisotropy = 8;
  texture.needsUpdate = true;
}

export function Planet({ quality, animate }: { quality: "high" | "low"; animate: boolean }) {
  const mesh = useRef<Mesh>(null);
  const map = useTexture(`/models/planet-${quality}.webp`, prepare);

  const { surface, halos } = useMemo(() => {
    const surface = new ShaderMaterial({
      vertexShader: planetVertex,
      fragmentShader: planetFragment,
      uniforms: { surface: { value: map }, sun: { value: SUN_DIRECTION } },
    });
    const halos = HALO.map(({ scale, strength }) => ({
      scale,
      material: haloMaterial(scale, strength, SUN_DIRECTION),
    }));
    return { surface, halos };
  }, [map]);

  useFrame((_, delta) => {
    // Slow enough that the undrawn far side never turns into view.
    if (animate && mesh.current && mesh.current.rotation.y < 0.35) mesh.current.rotation.y += Math.min(delta, 0.1) * 0.001;
  });

  return (
    <group position={PLANET_POSITION} rotation={ORIENTATION}>
      <mesh ref={mesh} material={surface}>
        <sphereGeometry args={[RADIUS, 160, 120, 0, ARC.phi, ARC.thetaStart, ARC.theta]} />
      </mesh>
      {halos.map(({ scale, material }) => (
        <mesh key={scale} material={material} scale={scale}>
          <sphereGeometry args={[RADIUS, 128, 96]} />
        </mesh>
      ))}
    </group>
  );
}
