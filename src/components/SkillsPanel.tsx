"use client";

import { type KeyboardEvent, useRef, useState } from "react";
import { soundSkill } from "@/audio/sound";
import { content } from "@/data/content";
import { showModule } from "@/three/rig";
import { OwnerText } from "./OwnerText";

/** The four technology modules as tabs. Choosing one turns the projection to it. */
export function SkillsPanel() {
  const [selected, setSelected] = useState(0);
  const tabs = useRef<(HTMLButtonElement | null)[]>([]);
  const skill = content.skills[selected];

  const choose = (index: number) => {
    showModule(index);
    soundSkill(index);
    setSelected(index);
  };

  const onKeyDown = (event: KeyboardEvent) => {
    const last = content.skills.length - 1;
    const next = {
      ArrowRight: selected === last ? 0 : selected + 1,
      ArrowDown: selected === last ? 0 : selected + 1,
      ArrowLeft: selected === 0 ? last : selected - 1,
      ArrowUp: selected === 0 ? last : selected - 1,
      Home: 0,
      End: last,
    }[event.key];
    if (next === undefined) return;
    event.preventDefault();
    choose(next);
    tabs.current[next]?.focus();
  };

  return (
    <>
      <div role="tablist" aria-label="Technology modules" onKeyDown={onKeyDown} className="mt-5 grid grid-cols-2 gap-2">
        {content.skills.map((item, index) => (
          <button
            key={item.id}
            ref={(node) => void (tabs.current[index] = node)}
            type="button"
            role="tab"
            id={`tab-${item.id}`}
            aria-selected={index === selected}
            aria-controls="skill-details"
            tabIndex={index === selected ? 0 : -1}
            onClick={() => choose(index)}
            className="control min-h-11 px-3.5 py-2 text-left text-sm"
          >
            {item.name}
          </button>
        ))}
      </div>
      <div
        id="skill-details"
        role="tabpanel"
        tabIndex={0}
        aria-labelledby={`tab-${skill.id}`}
        className="mt-5 border-t border-starlight/15 pt-5"
      >
        <p className="font-display text-lg leading-snug">
          <OwnerText value={skill.technologies} />
        </p>
        <dl className="mt-4 space-y-4">
          {[
            ["What it's for", skill.purpose],
            ["How I've used it", skill.usage],
            ["Related projects", skill.projects],
            ["Challenges and outcomes", skill.outcomes],
          ].map(([label, value]) => (
            <div key={label}>
              <dt className="text-sm text-starlight/75">{label}</dt>
              <dd className="mt-1.5 leading-relaxed">
                <OwnerText value={value} />
              </dd>
            </div>
          ))}
        </dl>
      </div>
    </>
  );
}
