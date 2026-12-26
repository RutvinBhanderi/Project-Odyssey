"use client";

import { type CSSProperties, useEffect, useRef } from "react";
import { destinations } from "@/data/destinations";

type Props = { current: number; onNavigate: (id: string) => void };

const LAST = destinations.length - 1;

/** How far along the route the page is, from 0 at the first stop to 1 at the last. */
function travelled() {
  const sections = destinations.map(({ id }) => document.getElementById(id));
  for (let index = LAST; index >= 0; index -= 1) {
    const section = sections[index];
    if (!section) continue;
    const { top, bottom } = section.getBoundingClientRect();
    if (top > 1) continue;
    const next = sections[index + 1]?.getBoundingClientRect().top;
    // A tall section counts as one stop until its end is on screen.
    const left = bottom - window.innerHeight;
    if (next === undefined || left >= 0) return index / LAST;
    return (index + Math.min(1, left / (left - next))) / LAST;
  }
  return 0;
}

/** Stands in for the scrollbar on wide screens: one stop for each destination. */
export function JourneyTracker({ current, onNavigate }: Props) {
  const route = useRef<HTMLOListElement>(null);

  useEffect(() => {
    const update = () => route.current?.style.setProperty("--travelled", travelled().toFixed(4));
    update();
    window.addEventListener("scroll", update, { passive: true });
    window.addEventListener("resize", update);
    return () => {
      window.removeEventListener("scroll", update);
      window.removeEventListener("resize", update);
    };
  }, []);

  return (
    <nav aria-label="Journey progress" className="tracker fixed top-1/2 right-2 z-5 hidden -translate-y-1/2 md:block">
      <ol ref={route} className="tracker-route" style={{ "--stops": destinations.length } as CSSProperties}>
        {destinations.map(({ id, name }, index) => (
          <li key={id}>
            <a
              href={`#${id}`}
              aria-label={name}
              aria-current={index === current ? "location" : undefined}
              data-passed={index < current}
              onClick={(event) => {
                event.preventDefault();
                onNavigate(id);
              }}
              className="tracker-stop"
            >
              <span aria-hidden="true" className="tracker-name">
                {name}
              </span>
            </a>
          </li>
        ))}
      </ol>
    </nav>
  );
}
