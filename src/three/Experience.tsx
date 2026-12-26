"use client";

import { PerformanceMonitor } from "@react-three/drei";
import { Canvas, useFrame } from "@react-three/fiber";
import { Bloom, EffectComposer, Noise, Vignette } from "@react-three/postprocessing";
import { type ReactNode, type RefObject, Suspense, useEffect, useRef, useState } from "react";
import { DefaultLoadingManager, type Group } from "three";
import { SceneBoundary } from "@/components/SceneBoundary";
import { Archive } from "./Archive";
import { CameraController } from "./CameraController";
import { Cockpit } from "./Cockpit";
import { Planet } from "./Planet";
import { reportProgress } from "./progress";
import { Ridge } from "./Ridge";
import { journey, rig, setEffects, wanted } from "./rig";
import { Stars } from "./Stars";
import { Station } from "./Station";
import { Surface } from "./Surface";
import { Zone } from "./Zone";

const SCENES = ["surface", "station", "zone", "archive", "ridge"] as const;

type Props = {
  quality: "high" | "low";
  reducedMotion: boolean;
  onReady: () => void;
  onContextLost: () => void;
};

/** The model, its three images, the planet and the two parts of the model decoder. */
const OPENING_FILES = 7;

/** Tells the loader about each file as it arrives. The last tenth is preparing the first frames. */
function followLoading() {
  reportProgress(0.15);
  DefaultLoadingManager.onProgress = (_, loaded, total) => reportProgress(0.15 + 0.75 * (loaded / Math.max(total, OPENING_FILES)));
  return () => {
    DefaultLoadingManager.onProgress = () => {};
  };
}

/** Reports once real frames have been drawn, so the opening never starts blank. */
function ReadySignal({ onReady }: { onReady: () => void }) {
  const frames = useRef(0);
  useFrame(() => {
    frames.current += 1;
    if (frames.current === 3) onReady();
  });
  return null;
}

type WorldsProps = {
  space: ReactNode;
  surface: ReactNode;
  station: ReactNode;
  zone: ReactNode;
  archive: ReactNode;
  ridge: ReactNode;
  cloudRef: RefObject<HTMLDivElement | null>;
  glareRef: RefObject<HTMLDivElement | null>;
  beamRef: RefObject<HTMLDivElement | null>;
  hatchRef: RefObject<HTMLDivElement | null>;
  starlightRef: RefObject<HTMLDivElement | null>;
};

/** Shows one world at a time and hides each change behind cloud, light or darkness. */
function Worlds({ space, surface, station, zone, archive, ridge, cloudRef, glareRef, beamRef, hatchRef, starlightRef }: WorldsProps) {
  const groups = useRef<Record<string, Group | null>>({});
  // Each scene is downloaded once the visitor sets off for it, and freed once it is far behind.
  const [started, setStarted] = useState({ surface: false, station: false, zone: false, archive: false, ridge: false });

  useFrame(() => {
    const next = { ...started };
    for (const name of SCENES) next[name] = wanted(name, started[name]);
    if (SCENES.some((name) => next[name] !== started[name])) setStarted(next);
    const world = journey.world();
    // A scene that is still loading stays hidden: drawing it early would send all its images at once.
    for (const [name, group] of Object.entries(groups.current)) {
      if (group) group.visible = name === world && (name === "space" || rig.ready[name as keyof typeof rig.ready]);
    }
    if (cloudRef.current) cloudRef.current.style.opacity = journey.cloud().toFixed(3);
    if (glareRef.current) glareRef.current.style.opacity = journey.glare().toFixed(3);
    if (beamRef.current) beamRef.current.style.opacity = journey.beam().toFixed(3);
    if (hatchRef.current) hatchRef.current.style.opacity = journey.hatch().toFixed(3);
    if (starlightRef.current) starlightRef.current.style.opacity = journey.starlight().toFixed(3);
  });

  const lazy = (load: boolean, scene: ReactNode) =>
    load && (
      <SceneBoundary>
        <Suspense fallback={null}>{scene}</Suspense>
      </SceneBoundary>
    );

  return (
    <>
      <group ref={(node) => void (groups.current.space = node)}>{space}</group>
      <group name="surface" ref={(node) => void (groups.current.surface = node)}>{lazy(started.surface, surface)}</group>
      <group name="station" ref={(node) => void (groups.current.station = node)}>{lazy(started.station, station)}</group>
      <group name="zone" ref={(node) => void (groups.current.zone = node)}>{lazy(started.zone, zone)}</group>
      <group name="archive" ref={(node) => void (groups.current.archive = node)}>{lazy(started.archive, archive)}</group>
      <group name="ridge" ref={(node) => void (groups.current.ridge = node)}>{lazy(started.ridge, ridge)}</group>
    </>
  );
}

/** The one persistent canvas, shared by every destination. */
export default function Experience({ quality, reducedMotion, onReady, onContextLost }: Props) {
  const high = quality === "high";
  const [dpr, setDpr] = useState(high ? 1.75 : 1.25);
  // Not a layout effect: those are undone while the canvas waits for its first files.
  useEffect(followLoading, []);
  useEffect(() => setEffects(high), [high]);
  const wrapper = useRef<HTMLDivElement>(null);
  const cloud = useRef<HTMLDivElement>(null);
  const glare = useRef<HTMLDivElement>(null);
  const beam = useRef<HTMLDivElement>(null);
  const hatch = useRef<HTMLDivElement>(null);
  const starlight = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const node = wrapper.current;
    if (!node) return;
    // Context loss does not bubble, so listen in the capture phase.
    node.addEventListener("webglcontextlost", onContextLost, true);
    return () => node.removeEventListener("webglcontextlost", onContextLost, true);
  }, [onContextLost]);

  return (
    <div ref={wrapper} className="h-full w-full">
      <Canvas
        dpr={[Math.min(1, dpr), dpr]}
        flat
        camera={{ fov: 50, near: 0.08, far: 600, position: [0.8, 2.35, 7] }}
        gl={{ antialias: true, powerPreference: "high-performance" }}
      >
        <color attach="background" args={["#040a14"]} />
        <PerformanceMonitor onDecline={() => setDpr((value) => Math.max(0.75, value - 0.35))} />
        <Worlds
          cloudRef={cloud}
          glareRef={glare}
          beamRef={beam}
          hatchRef={hatch}
          starlightRef={starlight}
          space={
            <>
              <Stars count={high ? 3200 : 1400} />
              <Planet quality={quality} animate={!reducedMotion} />
              <Cockpit quality={quality} animate={!reducedMotion} />
            </>
          }
          surface={<Surface quality={quality} />}
          station={<Station quality={quality} animate={!reducedMotion} />}
          zone={<Zone quality={quality} animate={!reducedMotion} />}
          archive={<Archive quality={quality} animate={!reducedMotion} />}
          ridge={<Ridge quality={quality} animate={!reducedMotion} />}
        />
        <CameraController reducedMotion={reducedMotion} />
        <ReadySignal onReady={onReady} />
        {high && (
          <EffectComposer multisampling={4}>
            <Bloom mipmapBlur luminanceThreshold={0.82} luminanceSmoothing={0.25} intensity={0.55} radius={0.7} />
            <Noise premultiply opacity={0.22} />
            <Vignette offset={0.28} darkness={0.55} />
          </EffectComposer>
        )}
      </Canvas>
      <div ref={cloud} className="veil absolute inset-0 opacity-0" />
      <div ref={glare} className="glare absolute inset-0 opacity-0" />
      <div ref={beam} className="beam absolute inset-0 opacity-0" />
      <div ref={hatch} className="hatch absolute inset-0 opacity-0" />
      <div ref={starlight} className="starwash absolute inset-0 opacity-0" />
    </div>
  );
}
