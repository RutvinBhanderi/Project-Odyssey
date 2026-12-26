"use client";

import { useEffect, useRef, useState } from "react";
import { destinations } from "@/data/destinations";

type Props = { current: number; onNavigate: (id: string) => void };

export function Navigation({ current, onNavigate }: Props) {
  const [open, setOpen] = useState(false);
  const root = useRef<HTMLElement>(null);
  const toggle = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    if (!open) return;
    const onKey = (event: KeyboardEvent) => {
      if (event.key !== "Escape") return;
      setOpen(false);
      toggle.current?.focus();
    };
    const onPointer = (event: PointerEvent) => {
      if (!root.current?.contains(event.target as Node)) setOpen(false);
    };
    window.addEventListener("keydown", onKey);
    window.addEventListener("pointerdown", onPointer);
    return () => {
      window.removeEventListener("keydown", onKey);
      window.removeEventListener("pointerdown", onPointer);
    };
  }, [open]);

  return (
    <nav ref={root} aria-label="Destinations" className="relative min-w-0">
      <button
        ref={toggle}
        type="button"
        aria-expanded={open}
        aria-controls="destination-list"
        onClick={() => setOpen(!open)}
        className="control flex min-h-11 max-w-full items-center gap-2 px-3 text-sm whitespace-nowrap md:gap-3 md:px-4"
      >
        <span className="tabular-nums text-cyan">
          {current + 1}/{destinations.length}
        </span>
        <span className="truncate">{destinations[current].name}</span>
        <svg aria-hidden="true" viewBox="0 0 12 8" className={`w-3 shrink-0 transition-transform ${open ? "rotate-180" : ""}`}>
          <path d="M1 1.5 6 6.5 11 1.5" fill="none" stroke="currentColor" strokeWidth="1.5" />
        </svg>
      </button>
      <ol
        id="destination-list"
        hidden={!open}
        className="route absolute right-0 mt-2 w-76 py-2.5"
      >
        {destinations.map((destination, index) => {
          const body = (
            <>
              <span className="flex-1 font-display text-[0.9375rem]">
                {destination.name}
                <span className="block font-sans text-xs text-starlight/75">
                  {destination.summary}
                  {destination.status !== "live" && ", in development"}
                </span>
              </span>
              {index === current && (
                <span aria-hidden="true" className="text-xs text-cyan">
                  You are here
                </span>
              )}
            </>
          );
          return (
            <li key={destination.id} className="stop" data-passed={index < current}>
              {destination.status === "planned" ? (
                <span className="flex min-h-13 items-center gap-3 py-1.5 pr-5 pl-12 text-sm text-starlight/75">{body}</span>
              ) : (
                <a
                  href={`#${destination.id}`}
                  aria-current={index === current ? "location" : undefined}
                  onClick={(event) => {
                    event.preventDefault();
                    setOpen(false);
                    onNavigate(destination.id);
                  }}
                  className="flex min-h-13 items-center gap-3 py-1.5 pr-5 pl-12 text-sm"
                >
                  {body}
                </a>
              )}
            </li>
          );
        })}
      </ol>
    </nav>
  );
}
