"use client";

import { useSyncExternalStore } from "react";

export type Capabilities = {
  webgl: boolean;
  reducedMotion: boolean;
  quality: "high" | "low";
};

const MOTION_QUERY = "(prefers-reduced-motion: reduce)";
let cached: Capabilities | null = null;

function hasWebGL() {
  // ?scene=off forces the static view, for testing it on a capable machine.
  if (new URLSearchParams(window.location.search).get("scene") === "off") return false;
  try {
    const gl = document.createElement("canvas").getContext("webgl2");
    gl?.getExtension("WEBGL_lose_context")?.loseContext();
    return Boolean(gl);
  } catch {
    return false;
  }
}

function read(): Capabilities {
  const reducedMotion = window.matchMedia(MOTION_QUERY).matches;
  if (!cached) {
    const memory = (navigator as Navigator & { deviceMemory?: number }).deviceMemory ?? 8;
    const low =
      window.matchMedia("(max-width: 767px), (pointer: coarse)").matches ||
      memory <= 4 ||
      navigator.hardwareConcurrency <= 4;
    cached = { webgl: hasWebGL(), reducedMotion, quality: low ? "low" : "high" };
  } else if (cached.reducedMotion !== reducedMotion) {
    cached = { ...cached, reducedMotion };
  }
  return cached;
}

function subscribe(onChange: () => void) {
  const query = window.matchMedia(MOTION_QUERY);
  query.addEventListener("change", onChange);
  return () => query.removeEventListener("change", onChange);
}

/** Null during server rendering and hydration. */
export function useCapabilities() {
  return useSyncExternalStore<Capabilities | null>(subscribe, read, () => null);
}
