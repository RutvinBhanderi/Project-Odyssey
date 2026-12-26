import { useFrame } from "@react-three/fiber";
import { useMemo, useRef } from "react";
import { type BufferGeometry, Euler, type Group, IcosahedronGeometry, InstancedMesh, Matrix4, MeshLambertMaterial, Quaternion, Vector3 } from "three";
import { mergeVertices } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { seeded } from "./random";
import { WORLDS, ZONE_SUN } from "./worlds";

/** A ball cut by random planes, which leaves broken faces like the rocks on Planet Origin. */
function rock(seed: number, detail: number): BufferGeometry {
  const random = seeded(seed);
  const source = new IcosahedronGeometry(1, detail);
  source.deleteAttribute("uv");
  source.deleteAttribute("normal");
  const geometry = mergeVertices(source, 1e-3);
  const position = geometry.getAttribute("position");
  const cuts = Array.from({ length: 13 }, () => ({
    normal: new Vector3(random() * 2 - 1, random() * 2 - 1, random() * 2 - 1).normalize(),
    depth: 0.45 + random() * 0.4,
  }));
  const point = new Vector3();
  for (let i = 0; i < position.count; i++) {
    point.fromBufferAttribute(position, i);
    for (const { normal, depth } of cuts) point.addScaledVector(normal, -Math.max(0, point.dot(normal) - depth));
    point.multiplyScalar(0.95 + random() * 0.07);
    position.setXYZ(i, point.x * 1.25, point.y * 0.85, point.z);
  }
  geometry.computeVertexNormals();
  return geometry;
}

/** A belt sweeping below and behind the planets. */
export function Asteroids({ count, detail, animate }: { count: number; detail: number; animate: boolean }) {
  const belt = useRef<Group>(null);

  const meshes = useMemo(() => {
    const random = seeded(5);
    const material = new MeshLambertMaterial({ color: "#75685f" });
    const matrix = new Matrix4();
    const at = new Vector3();
    return Array.from({ length: 5 }, (_, kind) => {
      const mesh = new InstancedMesh(rock(kind * 31 + 9, detail), material, Math.round(count / 5));
      for (let i = 0; i < mesh.count; ) {
        const angle = random() * Math.PI * 2;
        const distance = 24 + (random() + random() - 1) * 6;
        at.set(Math.cos(angle) * distance, (random() + random() - 1) * 1.7, Math.sin(angle) * distance);
        const size = 0.035 + random() ** 5 * 0.5;
        const placed = at.clone().applyEuler(TILT).add(CENTRE);
        // Leave the planets and the camera's paths clear.
        if (placed.z > 5 || WORLDS.some((world) => world.position.distanceTo(placed) < world.radius * 1.9 + size)) continue;
        const turn = new Quaternion().setFromEuler(new Euler(random() * 6, random() * 6, random() * 6));
        mesh.setMatrixAt(i++, matrix.compose(at, turn, new Vector3(size, size, size)));
      }
      mesh.frustumCulled = false;
      return mesh;
    });
  }, [count, detail]);

  useFrame(({ clock }) => {
    if (animate && belt.current) belt.current.rotation.y = Math.sin(clock.elapsedTime * 0.02) * 0.03;
  });

  return (
    <>
      <directionalLight position={ZONE_SUN} intensity={5.5} color="#ffeedd" />
      <ambientLight intensity={0.09} color="#6f9be0" />
      <group position={CENTRE} rotation={TILT}>
        <group ref={belt}>
          {meshes.map((mesh, i) => (
            <primitive key={i} object={mesh} />
          ))}
        </group>
      </group>
    </>
  );
}

const CENTRE = new Vector3(2, -5.5, -21);
const TILT = new Euler(0.1, 0, 0.17);
