"use client";

import type { ReactNode } from "react";
import { content } from "@/data/content";
import { jobSelection } from "@/three/selection";
import { Copy, Details, RecordPanel } from "./RecordPanel";

/** Work experience, most recent first. */
export function JobsPanel({ children }: { children: ReactNode }) {
  return (
    <RecordPanel
      store={jobSelection}
      section="mission-archives"
      title="Mission Archives"
      back="All experience"
      items={content.jobs.map(({ id, company, title, dates }) => ({
        id,
        name: title,
        summary: (
          <>
            <span className="block">
              <Copy value={company} />
            </span>
            <span className="block">
              <Copy value={dates} />
            </span>
          </>
        ),
      }))}
      detail={(index) => {
        const { responsibilities, contributions, achievements } = content.jobs[index];
        return (
          <Details
            rows={[
              ["Responsible for", responsibilities],
              ["Built", contributions],
              ["Results", achievements],
            ]}
          />
        );
      }}
    >
      {children}
    </RecordPanel>
  );
}
