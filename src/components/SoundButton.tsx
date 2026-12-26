"use client";

import { useEffect } from "react";
import { resumeSoundChoice, setSound, setSoundScene, useSoundOn } from "@/audio/sound";

/** Turns the soundscape on and off. It is always off until the visitor asks for it. */
export function SoundButton({ current }: { current: number }) {
  const on = useSoundOn();
  useEffect(() => setSoundScene(current), [current]);
  useEffect(() => resumeSoundChoice(), []);

  return (
    <button
      type="button"
      data-sound
      onClick={() => setSound(!on)}
      className="control flex min-h-11 min-w-11 shrink-0 items-center justify-center gap-2 text-sm whitespace-nowrap md:px-4"
    >
      <svg aria-hidden="true" viewBox="0 0 20 16" className={`w-5 ${on ? "text-cyan" : ""}`} fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
        <path d="M2 5.5v5h3L9 14V2L5 5.5Z" fill="currentColor" />
        {on ? <path d="M12 5.2a4 4 0 0 1 0 5.6M14.6 2.6a7.6 7.6 0 0 1 0 10.8" /> : <path d="m13 5.5 5 5m0-5-5 5" />}
      </svg>
      <span className="sr-only md:not-sr-only">{on ? "Sound on" : "Sound off"}</span>
    </button>
  );
}
