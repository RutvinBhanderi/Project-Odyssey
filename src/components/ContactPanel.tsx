import type { ReactNode } from "react";
import { content, isPlaceholder } from "@/data/content";
import { Copy } from "./RecordPanel";
import { ResumeAction } from "./ResumeAction";

const { email, linkedinUrl, githubUrl, closing } = content.contact;

/** Shows the address itself, and only becomes a link once it is real. */
function Address({ value, href }: { value: string; href: string }) {
  if (isPlaceholder(value)) return <Copy value={value} />;
  const web = href.startsWith("http");
  return (
    <a
      href={href}
      {...(web && { target: "_blank", rel: "noopener" })}
      className="inline-block py-1 break-all text-cyan underline underline-offset-4 hover:text-starlight"
    >
      {value.replace(/^https?:\/\/(www\.)?/, "").replace(/\/$/, "")}
    </a>
  );
}

export function ContactPanel({ children }: { children: ReactNode }) {
  const [possibility, invitation] = closing;
  return (
    <>
      <h2 id="next-destination-title" className="font-display text-3xl font-medium">
        Next Destination
      </h2>
      <p className="mt-4 leading-relaxed text-starlight/85">{possibility}</p>
      <p className="mt-2 leading-relaxed">{invitation}</p>
      <div className="mt-6 flex flex-wrap gap-3">
        {!isPlaceholder(email) && (
          <a
            href={`mailto:${email}`}
            className="control control-main inline-flex min-h-12 items-center px-6 text-sm font-semibold"
          >
            Email me
          </a>
        )}
        <ResumeAction />
      </div>
      <dl className="mt-6 space-y-2 border-t border-starlight/15 pt-5">
        {[
          ["Email", email, `mailto:${email}`],
          ["LinkedIn", linkedinUrl, linkedinUrl],
          ["GitHub", githubUrl, githubUrl],
        ].map(([label, value, href]) => (
          <div key={label} className="grid items-baseline gap-x-4 sm:grid-cols-[5.5rem_1fr]">
            <dt className="text-starlight/70">{label}</dt>
            <dd>
              <Address value={value} href={href} />
            </dd>
          </div>
        ))}
      </dl>
      {children}
    </>
  );
}
