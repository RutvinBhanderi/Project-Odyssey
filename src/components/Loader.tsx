"use client";

import type { CSSProperties } from "react";
import { useProgress } from "@/three/progress";

function status(progress: number) {
  if (progress < 0.15) return "Starting systems";
  if (progress < 0.85) return "Loading the spacecraft";
  return "Preparing for launch";
}

/**
 * Covers the page while the opening scene loads: dawn seen from orbit, spreading along
 * the planet as the real downloads arrive. It is part of the first HTML, so it shows
 * before any script has.
 */
export function Loader({ loading }: { loading: boolean }) {
  const loaded = useProgress();
  const progress = loading ? loaded : 1;
  const percent = Math.round(progress * 100);

  return (
    <div
      className="loader fixed inset-0 z-10 overflow-hidden"
      data-loading={loading}
      aria-hidden={!loading}
      style={{ "--load": progress } as CSSProperties}
    >
      <div aria-hidden="true" className="loader-stars absolute inset-0" />
      <div aria-hidden="true" className="loader-sun" />
      <div aria-hidden="true" className="loader-planet" />
      <div
        role="progressbar"
        aria-label="Loading Project Odyssey"
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={percent}
        className="absolute inset-x-0 top-[34%] flex -translate-y-1/2 flex-col items-center"
      >
        <p aria-hidden="true" className="loader-word font-display text-4xl font-medium md:text-7xl">
          ODYSSEY
        </p>
        <p className="mt-5 flex gap-3 text-sm text-starlight/80 md:mt-7">
          <span className="w-9 text-right tabular-nums text-starlight">{percent}%</span>
          <span>{status(progress)}</span>
        </p>
      </div>
    </div>
  );
}
