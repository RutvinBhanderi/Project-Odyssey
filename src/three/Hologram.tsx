import { useFrame } from "@react-three/fiber";
import { useMemo, useRef } from "react";
import {
  AdditiveBlending,
  BoxGeometry,
  BufferGeometry,
  CanvasTexture,
  Color,
  CylinderGeometry,
  DoubleSide,
  EdgesGeometry,
  Float32BufferAttribute,
  type Group,
  LineBasicMaterial,
  MathUtils,
  Matrix4,
  MeshBasicMaterial,
  PointsMaterial,
  Vector3,
} from "three";
import { LineMaterial } from "three/examples/jsm/lines/LineMaterial.js";
import { LineSegments2 } from "three/examples/jsm/lines/LineSegments2.js";
import { LineSegmentsGeometry } from "three/examples/jsm/lines/LineSegmentsGeometry.js";
import { seeded } from "./random";
import { rig } from "./rig";

const BLUE = new Color("#46b4ff");
const CENTER = 2.55;
/** The chosen module fills the column; the others wait around it, clear of the astronaut. */
const PLACES = [
  { at: new Vector3(0, 0, 0), size: 1.75, strength: 1 },
  { at: new Vector3(-1.85, -0.3, 0.4), size: 0.85, strength: 0.5 },
  { at: new Vector3(-1.8, 0.95, 0), size: 0.85, strength: 0.5 },
  { at: new Vector3(1.85, 0.95, 0), size: 0.85, strength: 0.5 },
];

const glow = { transparent: true, blending: AdditiveBlending, depthWrite: false, toneMapped: false } as const;

/** Collects line segments from edges, paths and circles into one geometry. */
function drawing() {
  const points: number[] = [];
  const api = {
    edges(shape: BufferGeometry, x = 0, y = 0, z = 0, turn = 0) {
      const edges = new EdgesGeometry(shape, 20).applyMatrix4(new Matrix4().makeRotationY(turn).setPosition(x, y, z));
      points.push(...(edges.getAttribute("position").array as Float32Array));
      return api;
    },
    path(line: [number, number, number][], closed = false) {
      line.forEach((point, i) => {
        const next = line[i + 1] ?? (closed ? line[0] : null);
        if (next) points.push(...point, ...next);
      });
      return api;
    },
    circle(at: (angle: number) => [number, number, number], steps = 72) {
      return api.path(Array.from({ length: steps }, (_, i) => at((i / steps) * Math.PI * 2)), true);
    },
    done: () => new BufferGeometry().setAttribute("position", new Float32BufferAttribute(points, 3)),
  };
  return api;
}

function globe() {
  const pen = drawing();
  for (let i = 1; i < 9; i++) {
    const a = (i / 9 - 0.5) * Math.PI;
    pen.circle((t) => [Math.cos(a) * Math.cos(t), Math.sin(a), Math.cos(a) * Math.sin(t)]);
  }
  for (let i = 0; i < 9; i++) {
    const a = (i / 9) * Math.PI;
    pen.circle((t) => [Math.cos(t) * Math.cos(a), Math.sin(t), Math.cos(t) * Math.sin(a)]);
  }
  return pen.done();
}

function speckles() {
  const random = seeded(41);
  const points: number[] = [];
  for (let i = 0; i < 520; i++) {
    const y = random() * 2 - 1;
    const a = random() * Math.PI * 2;
    const r = Math.sqrt(1 - y * y);
    points.push(Math.cos(a) * r, y, Math.sin(a) * r);
  }
  return new BufferGeometry().setAttribute("position", new Float32BufferAttribute(points, 3));
}

/** One recognisable shape per group, in the order used by content.ts. */
function modules() {
  const development = drawing()
    .edges(new BoxGeometry(0.62, 0.62, 0.62))
    .path([[-0.1, 0.15, 0], [-0.23, 0, 0], [-0.1, -0.15, 0]])
    .path([[0.1, 0.15, 0], [0.23, 0, 0], [0.1, -0.15, 0]])
    .path([[0.05, 0.19, 0], [-0.05, -0.19, 0]])
    .done();

  const phone = drawing().edges(new BoxGeometry(0.4, 0.76, 0.06)).edges(new BoxGeometry(0.34, 0.6, 0.0), 0, 0.01, 0.035);
  for (let i = 0; i < 4; i++) phone.path([[-0.12, 0.2 - i * 0.09, 0.036], [i % 2 ? 0.02 : 0.12, 0.2 - i * 0.09, 0.036]]);
  phone.edges(new BoxGeometry(0.24, 0.1, 0.0), 0, -0.2, 0.036).circle((t) => [Math.cos(t) * 0.02, -0.335 + Math.sin(t) * 0.02, 0.036], 16);

  const backend = drawing();
  for (const y of [-0.24, 0, 0.24]) {
    backend.edges(new CylinderGeometry(0.3, 0.3, 0.16, 40), 0, y).circle((t) => [Math.cos(t) * 0.2, y + 0.08, Math.sin(t) * 0.2], 40);
    backend.path([[-0.12, y, 0.29], [0.02, y, 0.3]]);
  }

  const random = seeded(7);
  const nodes: [number, number, number][] = [];
  while (nodes.length < 22) {
    const p = [random() * 2 - 1, random() * 2 - 1, random() * 2 - 1] as [number, number, number];
    const length = Math.hypot(...p);
    if (length > 0.35 && length < 1) nodes.push(p.map((v) => (v / length) * 0.4 * (0.6 + 0.4 * length)) as typeof p);
  }
  const network = drawing();
  nodes.forEach((a, i) => {
    network.edges(new BoxGeometry(0.035, 0.035, 0.035), ...a);
    nodes
      .map((b, k) => ({ b, k, d: Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]) }))
      .filter(({ k }) => k > i)
      .sort((p, q) => p.d - q.d)
      .slice(0, 3)
      .forEach(({ b }) => network.path([a, b]));
  });

  return [development, phone.done(), backend.done(), network.done()];
}

/** Brightest at the platform, fading upwards, with faint vertical streaks. */
function beamTexture() {
  const canvas = document.createElement("canvas");
  canvas.width = 512;
  canvas.height = 128;
  const c = canvas.getContext("2d")!;
  const random = seeded(19);
  const fade = c.createLinearGradient(0, 0, 0, 128);
  fade.addColorStop(0, "#1c4d78");
  fade.addColorStop(0.35, "#0a2036");
  fade.addColorStop(0.75, "#103354");
  fade.addColorStop(1, "#3c93d6");
  c.fillStyle = fade;
  c.fillRect(0, 0, 512, 128);
  for (let i = 0; i < 90; i++) {
    c.fillStyle = `rgb(90 180 255 / ${random() * 0.16})`;
    c.fillRect(random() * 512, 0, 1 + random() * 3, 128);
  }
  return new CanvasTexture(canvas);
}

export function Hologram({ animate }: { animate: boolean }) {
  const world = useRef<Group>(null);
  const items = useRef<(Group | null)[]>([]);

  const art = useMemo(() => {
    const line = (level: number, opacity: number) =>
      new LineBasicMaterial({ ...glow, color: BLUE.clone().multiplyScalar(level), opacity });
    return {
      globe: globe(),
      speckles: speckles(),
      orbits: drawing()
        .circle((t) => [Math.cos(t) * 1.12, 0, Math.sin(t) * 1.12], 120)
        .circle((t) => [Math.cos(t) * 1.16, 0, Math.sin(t) * 1.16], 120)
        .done(),
      modules: modules().map((shape) => {
        const geometry = new LineSegmentsGeometry().setPositions(shape.getAttribute("position").array as Float32Array);
        const material = new LineMaterial({ ...glow, linewidth: 2.2 });
        material.color.copy(BLUE).multiplyScalar(1.5);
        const object = new LineSegments2(geometry, material);
        object.frustumCulled = false;
        return { object, material };
      }),
      thin: line(1, 0.13),
      bright: line(1.2, 0.35),
      dots: new PointsMaterial({ ...glow, color: BLUE.clone().multiplyScalar(1.5), size: 0.015, opacity: 0.6 }),
      haze: new MeshBasicMaterial({ ...glow, color: BLUE.clone().multiplyScalar(0.07), side: DoubleSide }),
      beam: new MeshBasicMaterial({ ...glow, map: beamTexture(), side: DoubleSide, opacity: 0.42 }),
    };
  }, []);

  useFrame(({ clock }, delta) => {
    if (!world.current) return;
    const time = animate ? clock.elapsedTime : 0;
    world.current.rotation.y = time * 0.16;

    const ease = animate ? 1 - Math.exp(-4 * Math.min(delta, 0.1)) : 1;
    items.current.forEach((item, i) => {
      if (!item) return;
      const place = PLACES[MathUtils.euclideanModulo(i - rig.module, PLACES.length)];
      const { object, material } = art.modules[i];
      item.position.lerp(place.at, ease);
      item.scale.setScalar(MathUtils.lerp(item.scale.x, place.size, ease));
      // Mostly turned towards the visitor, so that each shape stays readable.
      object.position.setY(Math.sin(time * 0.7 + i * 1.7) * 0.03);
      object.rotation.set(0.12, 0.4 + Math.sin(time * 0.45 + i) * 0.35, 0);
      material.opacity = MathUtils.lerp(material.opacity, place.strength, ease);
    });
  });

  return (
    <group position-y={CENTER}>
      <mesh material={art.beam} position-y={0.02}>
        <cylinderGeometry args={[1.24, 1.24, 3.88, 72, 1, true]} />
      </mesh>
      <group ref={world} rotation-z={0.3}>
        <group scale={0.98}>
          <lineSegments geometry={art.globe} material={art.thin} />
          <points geometry={art.speckles} material={art.dots} />
          <lineSegments geometry={art.orbits} material={art.bright} rotation-x={0.12} />
          <mesh material={art.haze}>
            <sphereGeometry args={[0.98, 32, 20]} />
          </mesh>
        </group>
      </group>
      {art.modules.map(({ object }, i) => (
        <group key={i} ref={(node) => void (items.current[i] = node)}>
          <primitive object={object} />
        </group>
      ))}
    </group>
  );
}
