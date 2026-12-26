"use client";

import { useRef } from "react";
import { content } from "@/data/content";

const style =
  "control inline-flex min-h-12 items-center px-6 text-sm font-medium";

export function ResumeAction() {
  const dialog = useRef<HTMLDialogElement>(null);

  if (content.resumeUrl) {
    return (
      <a href={content.resumeUrl} target="_blank" rel="noopener" className={style}>
        View resume
      </a>
    );
  }

  return (
    <>
      <button type="button" className={style} onClick={() => dialog.current?.showModal()}>
        View resume
      </button>
      <dialog
        ref={dialog}
        aria-labelledby="resume-title"
        className="m-auto w-[min(26rem,calc(100vw-2rem))] rounded-lg border border-starlight/20 bg-navy p-6 text-starlight backdrop:bg-deep/75"
      >
        <h2 id="resume-title" className="font-display text-xl font-medium">
          [RESUME FILE]
        </h2>
        <p className="mt-3 text-sm leading-relaxed">The resume has not been added yet.</p>
        <button
          type="button"
          onClick={() => dialog.current?.close()}
          className="control mt-6 min-h-11 px-5 text-sm"
        >
          Close
        </button>
      </dialog>
    </>
  );
}
