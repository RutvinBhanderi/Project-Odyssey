import { Html, Line } from "@react-three/drei";
import { useFrame } from "@react-three/fiber";
import { useMemo, useRef, useState } from "react";
import { AdditiveBlending, BackSide, type Group, MathUtils, Sphere, Vector3 } from "three";
import { content } from "@/data/content";
import { Asteroids } from "./Asteroids";
import { journey } from "./rig";
import { projectSelection, useSelection } from "./selection";
import { Stars } from "./Stars";
import { litMaterial, useBaked, useImages } from "./useBaked";
import { usePicker } from "./usePicker";
import { useUpload } from "./useUpload";
import { World } from "./World";
import { WORLDS } from "./worlds";

const ASTRONAUT = ["explorer"] as const;
const AIRLOCK = ["lock"] as const;
const PLANETS = WORLDS.slice(0, content.projects.length).map(({ position, radius }) => new Sphere(position, radius * 1.12));
const IMAGES = ["ocean", "giant", "desert", "nebula", "galaxy"] as const;
const CIRCLE = Array.from({ length: 97 }, (_, i) => new Vector3(Math.cos((i / 96) * Math.PI * 2), Math.sin((i / 96) * Math.PI * 2), 0));

/** The project's name under its planet, with a ring round it while it is pointed at. */
function Marker({ index, animate }: { index: number; animate: boolean }) {
  const { hovered, selected } = useSelection(projectSelection);
  const ring = useRef<Group>(null);
  const { position, radius, rings } = WORLDS[index];
  const { name, summary } = content.projects[index];
  const active = hovered === index && selected < 0;
  const size = radius * (rings ? 1.2 : 1.28);

  useFrame(({ camera }, delta) => {
    if (!ring.current) return;
    ring.current.quaternion.copy(camera.quaternion);
    const ease = animate ? 1 - Math.exp(-10 * Math.min(delta, 0.1)) : 1;
    ring.current.scale.setScalar(MathUtils.lerp(ring.current.scale.x, active ? size : size * 0.9, ease));
  });

  return (
    <group position={position}>
      <group ref={ring} visible={active}>
        <Line points={CIRCLE} color="#8fdcff" lineWidth={1.6} transparent opacity={0.9} depthTest={false} toneMapped={false} />
      </group>
      {selected < 0 && (
        <Html position={[0, -radius * 1.42, 0]} center zIndexRange={[5, 0]} style={{ pointerEvents: "none" }}>
          <div className="planet-label" data-active={active}>
            <span>{name}</span>
            {active && <span className="planet-summary">{summary}</span>}
          </div>
        </Html>
      )}
    </group>
  );
}

/** Discovery Zone: one planet per project. */
export function Zone({ quality, animate }: { quality: "high" | "low"; animate: boolean }) {
  const { materials, meshes, textures: figure } = useBaked("zone", "drifter", ASTRONAUT, quality);
  const airlock = useBaked("zone", "airlock", AIRLOCK, quality);
  const images = useImages(IMAGES.map((name) => `/models/zone/${name}-${quality}.webp`));
  const [ocean, giant, desert, nebula, galaxy] = images;
  useUpload(useMemo(() => [...figure, ...airlock.textures, ...images], [figure, airlock.textures, images]), "zone");

  const sky = useMemo(
    () => ({
      nebula: litMaterial("#ffffff", 0.62, 0, nebula, { side: BackSide, depthWrite: false }),
      galaxy: litMaterial("#ffffff", 0.75, 0, galaxy, { transparent: true, blending: AdditiveBlending, depthWrite: false }),
    }),
    [nebula, galaxy],
  );
  const maps = { ocean, giant, desert };

  const [arrived, setArrived] = useState(false);
  useFrame(() => {
    const now = journey.world() === "zone" && ((journey.emergence() > 0.6 && journey.homeward() < 0.08) || !animate);
    if (now !== arrived) setArrived(now);
  });
  usePicker(arrived, PLANETS, projectSelection);

  const drifter = useRef<Group>(null);
  useFrame(({ clock }) => {
    if (animate && drifter.current) drifter.current.position.y = Math.sin(clock.elapsedTime * 0.35) * 0.05;
  });

  return (
    <>
      <mesh material={sky.nebula.material} rotation-y={2.5} renderOrder={-3} frustumCulled={false}>
        <sphereGeometry args={[520, 48, 32]} />
      </mesh>
      <Stars count={quality === "high" ? 3600 : 1500} />
      <mesh material={sky.galaxy.material} position={[-95, 74, -330]} rotation={[-0.95, 0.35, 0.5]} renderOrder={-2}>
        <planeGeometry args={[150, 150]} />
      </mesh>
      <Asteroids count={quality === "high" ? 620 : 260} detail={quality === "high" ? 5 : 3} animate={animate} />
      {content.projects.slice(0, WORLDS.length).map((project, i) => (
        <World key={project.id} plan={WORLDS[i]} map={maps[WORLDS[i].map]} animate={animate} />
      ))}
      {arrived && content.projects.slice(0, WORLDS.length).map((project, i) => <Marker key={project.id} index={i} animate={animate} />)}
      {airlock.meshes
        .filter((mesh) => mesh.name in airlock.materials)
        .map((mesh) => (
          <mesh key={mesh.name} geometry={mesh.geometry} material={airlock.materials[mesh.name].material} />
        ))}
      <group ref={drifter}>
        {meshes
          .filter((mesh) => mesh.name in materials)
          .map((mesh) => (
            <mesh key={mesh.name} geometry={mesh.geometry} material={materials[mesh.name].material} frustumCulled={false} />
          ))}
      </group>
    </>
  );
}
