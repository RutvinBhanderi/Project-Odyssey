"use client";

import Image from "next/image";
import type { ReactNode } from "react";
import { content, type Project } from "@/data/content";
import { projectSelection } from "@/three/selection";
import { Copy, Details, RecordPanel } from "./RecordPanel";

/** One per planet, in the order of src/three/worlds.ts. */
const PORTRAITS = ["ocean", "giant", "desert"];

function Links({ project }: { project: Project }) {
  return (
    <span className="flex flex-wrap gap-x-5 gap-y-2">
      {project.links.map(({ label, url }) => (
        <a key={url} href={url} target="_blank" rel="noopener" className="text-cyan underline underline-offset-4 hover:text-starlight">
          {label}
        </a>
      ))}
    </span>
  );
}

function CaseStudy({ project }: { project: Project }) {
  const [cover, ...more] = project.images;
  return (
    <>
      <div className="laptop mt-4">
        <div className="laptop-screen">
          {cover ? (
            <Image {...cover} alt={cover.alt} sizes="16rem" className="size-full object-cover object-top" />
          ) : (
            <Copy value="[SCREENSHOT]" />
          )}
        </div>
      </div>
      <Details
        rows={[
          ["Purpose", project.purpose],
          ["My role", project.role],
          ["Technologies", project.technologies],
          ["Technical focus", project.focus],
          ["Outcome", project.outcome],
          ...(project.links.length ? [["See it", <Links key="links" project={project} />] as [string, ReactNode]] : []),
        ]}
      />
      {more.length > 0 && (
        <div className="mt-6 space-y-3">
          {more.map((image) => (
            <Image key={image.src} {...image} alt={image.alt} sizes="26rem" className="h-auto w-full rounded-sm" />
          ))}
        </div>
      )}
    </>
  );
}

export function ProjectsPanel({ children }: { children: ReactNode }) {
  return (
    <RecordPanel
      store={projectSelection}
      section="discovery-zone"
      title="Discovery Zone"
      back="All projects"
      items={content.projects.map(({ id, name, summary }, index) => ({
        id,
        name,
        summary: <Copy value={summary} />,
        marker: PORTRAITS[index] ? (
          <Image src={`/panel/planet-${PORTRAITS[index]}.webp`} alt="" width={48} height={48} unoptimized className="size-12 shrink-0" />
        ) : (
          // Projects without a planet of their own keep the same alignment.
          <span aria-hidden="true" className="grid size-12 shrink-0 place-items-center">
            <span className="size-2.5 rotate-45 border border-nebula" />
          </span>
        ),
      }))}
      detail={(index) => <CaseStudy project={content.projects[index]} />}
    >
      {children}
    </RecordPanel>
  );
}
