"use client";

import { type ReactNode, useEffect, useRef } from "react";
import { isPlaceholder } from "@/data/content";
import { type SelectionStore, useSelection } from "@/three/selection";

/** Placeholders keep their orange colour here, without the outline used elsewhere. */
export const Copy = ({ value }: { value: string }) => (isPlaceholder(value) ? <span className="text-solar">{value}</span> : value);

/** Labels on the left, details beside them. */
export function Details({ rows }: { rows: [string, ReactNode][] }) {
  return (
    <dl className="mt-5 space-y-3 text-[0.9375rem] leading-relaxed">
      {rows.map(([label, value]) => (
        <div key={label} className="grid gap-x-4 gap-y-1 sm:grid-cols-[7rem_1fr]">
          <dt className="text-starlight/70">{label}</dt>
          <dd>{typeof value === "string" ? <Copy value={value} /> : value}</dd>
        </div>
      ))}
    </dl>
  );
}

type Item = { id: string; name: string; summary: ReactNode; marker?: ReactNode };

type Props = {
  store: SelectionStore;
  /** The id of the section, which the title is named after. */
  section: string;
  title: string;
  back: string;
  items: Item[];
  detail: (index: number) => ReactNode;
  /** Shown under the list. */
  children: ReactNode;
};

/** Either every item in a plain list, or one of them. Opening one also moves the camera to it. */
export function RecordPanel({ store, section, title, back, items, detail, children }: Props) {
  const { selected, hovered } = useSelection(store);
  const buttons = useRef<(HTMLButtonElement | null)[]>([]);
  const heading = useRef<HTMLHeadingElement>(null);
  const previous = useRef(-1);
  const item = items[selected];

  useEffect(() => {
    // Focus follows the view, whether it was changed here, in the scene or with Escape.
    if (selected >= 0) {
      heading.current?.closest("[data-panel]")?.scrollTo(0, 0);
      heading.current?.focus();
    } else if (previous.current >= 0) buttons.current[previous.current]?.focus();
    previous.current = selected;
    if (selected < 0) return;
    const onKey = (event: KeyboardEvent) => {
      // Escape closes the menu first when that is open, and leaves panels elsewhere on the page alone.
      if (event.key !== "Escape" || document.querySelector('nav [aria-expanded="true"]')) return;
      const box = heading.current?.closest("[data-panel]")?.getBoundingClientRect();
      if (!box || box.bottom < 0 || box.top > window.innerHeight) return;
      store.set({ selected: -1, hovered: -1 });
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [selected, store]);

  if (item) {
    return (
      <>
        <h2 id={`${section}-title`} className="sr-only">
          {title}
        </h2>
        <button
          type="button"
          onClick={() => store.set({ selected: -1, hovered: -1 })}
          className="-mt-2 -ml-1 flex min-h-11 items-center gap-2 rounded-md px-1 text-sm text-cyan hover:text-starlight"
        >
          <svg aria-hidden="true" viewBox="0 0 8 12" className="w-2">
            <path d="M6.5 1 1.5 6l5 5" fill="none" stroke="currentColor" strokeWidth="1.5" />
          </svg>
          {back}
        </button>
        <h3 ref={heading} tabIndex={-1} className="mt-2 scroll-mt-32 font-display text-2xl font-medium outline-none">
          <Copy value={item.name} />
        </h3>
        <p className="mt-2 leading-relaxed text-starlight/85">{item.summary}</p>
        {detail(selected)}
      </>
    );
  }

  return (
    <>
      <h2 id={`${section}-title`} className="font-display text-3xl font-medium">
        {title}
      </h2>
      <ul className="mt-4 -mx-3">
        {items.map(({ id, name, summary, marker }, index) => (
          <li key={id}>
            <button
              ref={(node) => void (buttons.current[index] = node)}
              type="button"
              data-active={index === hovered}
              onClick={() => store.set({ selected: index, hovered: -1 })}
              onPointerEnter={() => store.set({ hovered: index })}
              onPointerLeave={() => store.set({ hovered: -1 })}
              onFocus={() => store.set({ hovered: index })}
              onBlur={() => store.set({ hovered: -1 })}
              className="flex w-full scroll-mt-32 items-center gap-4 rounded-md p-3 text-left data-[active=true]:bg-starlight/8"
            >
              {marker}
              <span className="min-w-0">
                <span className="block font-display text-lg leading-snug">
                  <Copy value={name} />
                </span>
                <span className="mt-0.5 block text-sm text-starlight/75">{summary}</span>
              </span>
            </button>
          </li>
        ))}
      </ul>
      {children}
    </>
  );
}
