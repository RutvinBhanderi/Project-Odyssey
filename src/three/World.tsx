import { useFrame } from "@react-three/fiber";
import { useMemo, useRef } from "react";
import { DataTexture, DoubleSide, type Group, LinearFilter, type Mesh, RGBAFormat, ShaderMaterial, type Texture, Vector3 } from "three";
import { haloMaterial, planetVertex } from "./atmosphere";
import { seeded } from "./random";
import { type WorldPlan, ZONE_SUN } from "./worlds";

const surfaceFragment = /* glsl */ `
  uniform sampler2D surface;
  uniform sampler2D ringMap;
  uniform vec3 sun;
  uniform vec3 air;
  uniform vec3 centre;
  uniform vec3 ringAxis;
  uniform vec2 ringSize;
  uniform float radius;
  uniform float relief;
  uniform float glow;
  uniform float grey;
  uniform mat4 modelMatrix;
  varying vec2 vUv;
  varying vec3 vLocal;
  varying vec3 vPositionW;

  // The first row of the image is the north pole.
  vec4 at(vec2 uv) { return texture2D(surface, vec2(uv.x, 1.0 - uv.y)); }

  void main() {
    vec3 n = normalize(vLocal);
    vec3 east = normalize(vec3(n.z, 0.0, -n.x) + 1e-5);
    vec3 north = cross(n, east);
    vec4 here = at(vUv);
    vec2 pixel = vec2(1.0, 2.0) / 2048.0;
    float across = at(vUv + vec2(pixel.x, 0.0)).a - here.a;
    float up = at(vUv + vec2(0.0, pixel.y)).a - here.a;
    vec3 bumped = normalize(n - relief * (east * across + north * up));
    vec3 smoothW = normalize(mat3(modelMatrix) * n);
    vec3 normalW = normalize(mat3(modelMatrix) * bumped);
    vec3 view = normalize(cameraPosition - vPositionW);

    vec3 color = here.rgb; // converted to linear light when loaded
    color = mix(color, vec3(min(dot(color, vec3(0.3, 0.5, 0.2)), 0.3)) * vec3(0.95, 0.9, 0.86), grey);
    float light = dot(normalW, sun);
    float high = dot(smoothW, sun);
    float day = max(light, 0.0) * smoothstep(-0.05, 0.16, high);

    // Shadow of the rings
    if (ringSize.y > 0.0) {
      vec3 from = vPositionW - centre;
      float t = -dot(from, ringAxis) / dot(sun, ringAxis);
      float r = length(from + sun * t) / radius;
      if (t > 0.0 && r > ringSize.x && r < ringSize.y) {
        day *= 1.0 - 0.82 * texture2D(ringMap, vec2((r - ringSize.x) / (ringSize.y - ringSize.x), 0.5)).a;
      }
    }

    float rim = pow(1.0 - max(dot(smoothW, view), 0.0), 3.2);
    vec3 warm = mix(vec3(1.0, 0.62, 0.4), vec3(1.0, 0.96, 0.9), smoothstep(0.0, 0.45, high));
    vec3 result = color * warm * day * 2.5 + color * vec3(0.012, 0.018, 0.03);
    result += air * rim * smoothstep(-0.25, 0.5, high) * glow;
    result = 1.0 - exp(-result * 1.25);
    gl_FragColor = vec4(result, 1.0);
    #include <colorspace_fragment>
  }
`;

const ringFragment = /* glsl */ `
  uniform sampler2D ringMap;
  uniform vec3 sun;
  uniform vec3 centre;
  uniform vec2 ringSize;
  uniform float radius;
  varying vec3 vPositionW;
  void main() {
    vec3 from = (vPositionW - centre) / radius;
    float r = (length(from) - ringSize.x) / (ringSize.y - ringSize.x);
    vec4 band = texture2D(ringMap, vec2(r, 0.5));
    // Shadow of the planet
    float along = dot(from, sun);
    float miss = sqrt(max(dot(from, from) - along * along, 0.0));
    float lit = along > 0.0 ? 1.0 : smoothstep(0.96, 1.03, miss);
    gl_FragColor = vec4(band.rgb * band.rgb * (0.03 + lit * 1.05), band.a);
    #include <colorspace_fragment>
  }
`;

/** Fine bands of ice and dust, from the inner edge to the outer. */
function ringTexture() {
  const random = seeded(77);
  const size = 1024;
  const data = new Uint8Array(size * 4);
  const waves = Array.from({ length: 26 }, () => [4 + random() ** 2 * 240, random() * 6.28, 0.35 + random() * 0.65]);
  const total = waves.reduce((sum, [, , weight]) => sum + weight, 0);
  for (let i = 0; i < size; i++) {
    const r = i / size;
    const wave = waves.reduce((sum, [f, p, w]) => sum + w * Math.sin(r * f + p), 0) / total;
    const edge = Math.min(1, r / 0.03) * Math.min(1, (1 - r) / 0.02);
    const gap = 1 - Math.exp(-(((r - 0.66) / 0.022) ** 2)) * 0.96 - Math.exp(-(((r - 0.9) / 0.006) ** 2)) * 0.8;
    const inner = 0.25 + 0.75 * Math.min(1, r / 0.3);
    const density = Math.max(0, Math.min(1, (0.72 + wave * 1.9) * edge * gap * inner));
    const shade = Math.max(0, Math.min(1, 0.76 + wave * 0.9));
    data.set([232 * shade, 208 * shade, 178 * shade, density * 245], i * 4);
  }
  const texture = new DataTexture(data, size, 1, RGBAFormat);
  texture.magFilter = texture.minFilter = LinearFilter;
  texture.needsUpdate = true;
  return texture;
}

export function World({ plan, map, animate }: { plan: WorldPlan; map: Texture; animate: boolean }) {
  const { position, radius, tilt, spin, relief, rings, moon } = plan;
  const body = useRef<Mesh>(null);
  const tipped = useRef<Group>(null);
  const orbit = useRef<Group>(null);

  const art = useMemo(() => {
    const ringMap = ringTexture();
    const axis = new Vector3(0, 1, 0);
    const ringSize = { value: rings ? [rings.inner, rings.outer] : [0, 0] };
    const shared = { sun: { value: ZONE_SUN }, centre: { value: position }, radius: { value: radius }, ringMap: { value: ringMap }, ringSize };
    const surface = (bump: number, grey = 0) =>
      new ShaderMaterial({
        vertexShader: planetVertex,
        fragmentShader: surfaceFragment,
        uniforms: {
          ...shared,
          surface: { value: map },
          air: { value: plan.air },
          glow: { value: plan.airStrength },
          relief: { value: bump },
          grey: { value: grey },
          ringAxis: { value: axis },
        },
      });
    return {
      axis,
      surface: surface(relief),
      moon: surface(relief * 1.6, 1),
      ring: new ShaderMaterial({ vertexShader: planetVertex, fragmentShader: ringFragment, uniforms: shared, side: DoubleSide, transparent: true, depthWrite: false }),
      halos: [
        { scale: 1.04, material: haloMaterial(1.04, 0.95 * plan.airStrength, ZONE_SUN, plan.air) },
        { scale: 1.18, material: haloMaterial(1.18, 0.24 * plan.airStrength, ZONE_SUN, plan.air) },
      ],
    };
  }, [map, plan, position, radius, relief, rings]);

  useFrame(({ clock }) => {
    const time = animate ? clock.elapsedTime : 0;
    body.current?.rotation.set(0, time * spin * Math.PI * 2, 0);
    orbit.current?.rotation.set(0.35, 2.2 + time * 0.05, 0);
    if (tipped.current) art.axis.set(0, 1, 0).applyQuaternion(tipped.current.quaternion);
  });

  return (
    <group position={position}>
      <group ref={tipped} rotation={tilt}>
        <mesh ref={body} material={art.surface}>
          <sphereGeometry args={[radius, 128, 96]} />
        </mesh>
        {rings && (
          <mesh material={art.ring} rotation-x={-Math.PI / 2} renderOrder={2}>
            <ringGeometry args={[radius * rings.inner, radius * rings.outer, 220, 1]} />
          </mesh>
        )}
      </group>
      {art.halos.map(({ scale, material }) => (
        <mesh key={scale} material={material} scale={scale}>
          <sphereGeometry args={[radius, 96, 64]} />
        </mesh>
      ))}
      {moon && (
        <group ref={orbit}>
          <mesh material={art.moon} position-x={moon.orbit}>
            <sphereGeometry args={[moon.radius, 40, 28]} />
          </mesh>
        </group>
      )}
    </group>
  );
}
