import { useCallback, useRef } from "react";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { rig } from "@/three/rig";

const SCENES: Record<string, keyof typeof rig.ready> = {
  "planet-origin": "surface",
  "technology-station": "station",
  "discovery-zone": "zone",
  "mission-archives": "archive",
  "next-destination": "ridge",
};

/** Show the destination after this long even if it is still loading; its own cover takes over. */
const WAIT_SECONDS = 4;

/** Moves the scene straight to where the page is, without gliding through what lies between. */
export function settleScene() {
  ScrollTrigger.update();
  ScrollTrigger.getAll().forEach((trigger) => {
    // With reduced motion there is no glide to finish, and this is 0 rather than undefined.
    const glide = trigger.getTween() as gsap.core.Tween | 0 | undefined;
    if (glide) glide.progress(1);
  });
}

/**
 * Goes to a distant destination behind a brief dark cover, so that the scenes in
 * between are neither shown nor downloaded.
 */
export function usePassage() {
  const cover = useRef<HTMLDivElement>(null);
  const running = useRef<gsap.core.Timeline | null>(null);

  const pass = useCallback((id: string, onArrive: () => void) => {
    running.current?.kill();
    const scene = SCENES[id];
    const timeline = gsap.timeline();
    running.current = timeline;
    timeline
      .to(cover.current, { autoAlpha: 1, duration: 0.35, ease: "power1.inOut" })
      .add(() => {
        document.getElementById(id)?.scrollIntoView({ behavior: "instant", block: "start" });
        settleScene();
        onArrive();
        const since = performance.now();
        const wait = () => {
          if (running.current !== timeline) return gsap.ticker.remove(wait);
          if (scene && !rig.ready[scene] && performance.now() - since < WAIT_SECONDS * 1000) return;
          gsap.ticker.remove(wait);
          gsap.to(cover.current, { autoAlpha: 0, duration: 0.7, delay: 0.1, ease: "power1.inOut", overwrite: true });
        };
        gsap.ticker.add(wait);
      });
  }, []);

  const isPassing = useCallback(() => running.current?.isActive() ?? false, []);

  return { cover, pass, isPassing };
}
