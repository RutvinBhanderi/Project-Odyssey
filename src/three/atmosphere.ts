import { AdditiveBlending, BackSide, Color, ShaderMaterial, type Vector3 } from "three";

/** Shared by every planet: passes the surface position and direction to the fragment shader. */
export const planetVertex = /* glsl */ `
  varying vec2 vUv;
  varying vec3 vNormalW;
  varying vec3 vPositionW;
  varying vec3 vLocal;
  void main() {
    vUv = uv;
    vLocal = normalize(position);
    vNormalW = normalize(mat3(modelMatrix) * normal);
    vec4 world = modelMatrix * vec4(position, 1.0);
    vPositionW = world.xyz;
    gl_Position = projectionMatrix * viewMatrix * world;
  }
`;

const fragment = /* glsl */ `
  uniform vec3 sun;
  uniform vec3 tint;
  uniform float edge;
  uniform float strength;
  varying vec3 vNormalW;
  varying vec3 vPositionW;
  void main() {
    vec3 n = normalize(vNormalW);
    vec3 view = normalize(cameraPosition - vPositionW);
    float depth = max(-dot(n, view), 0.0) / edge;
    float glow = pow(clamp(depth, 0.0, 1.0), 3.0) * 0.9 + pow(clamp(depth, 0.0, 1.0), 12.0) * 0.7;
    float day = smoothstep(-0.45, 0.45, dot(n, sun));
    gl_FragColor = vec4(tint * glow * day * strength, 1.0);
    #include <colorspace_fragment>
  }
`;

/** A glowing shell of air. Its brightness at the planet's edge depends on its size. */
export function haloMaterial(scale: number, strength: number, sun: Vector3, tint = new Color(0.16, 0.47, 1)) {
  return new ShaderMaterial({
    vertexShader: planetVertex,
    fragmentShader: fragment,
    uniforms: {
      sun: { value: sun },
      tint: { value: tint },
      edge: { value: Math.sqrt(1 - 1 / scale ** 2) },
      strength: { value: strength },
    },
    side: BackSide,
    blending: AdditiveBlending,
    transparent: true,
    depthWrite: false,
  });
}
