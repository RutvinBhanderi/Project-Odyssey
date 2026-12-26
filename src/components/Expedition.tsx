"use client";

import dynamic from "next/dynamic";
import { useCallback, useEffect, useRef, useState } from "react";
import gsap from "gsap";
import { ScrollToPlugin } from "gsap/ScrollToPlugin";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { content } from "@/data/content";
import { useCapabilities } from "@/hooks/useCapabilities";
import { destinations } from "@/data/destinations";
import { rig } from "@/three/rig";
import { Arrow } from "./Arrow";
import { ContactPanel } from "./ContactPanel";
import { JobsPanel } from "./JobsPanel";
import { JourneyTracker } from "./JourneyTracker";
import { Loader } from "./Loader";
import { Navigation } from "./Navigation";
import { OwnerText } from "./OwnerText";
import { ProjectsPanel } from "./ProjectsPanel";
import { ResumeAction } from "./ResumeAction";
import { SceneBoundary } from "./SceneBoundary";
import { SkillsPanel } from "./SkillsPanel";
import { SoundButton } from "./SoundButton";
import { settleScene, usePassage } from "./usePassage";
import { usePhasedScroll } from "./usePhasedScroll";

const Experience = dynamic(() => import("@/three/Experience"), { ssr: false });

const INTRO_SECONDS = 6;
/** The full journey between two destinations; the menu gets there faster. */
const JOURNEY_SECONDS = 7.5;
/** Stop waiting for a slow scene and show the introduction. */
const LOAD_LIMIT_MS = 8000;

const PANEL_SECTION = "flex min-h-svh items-end px-5 pt-[46svh] pb-8 outline-none md:px-10 md:py-28";
const PANEL = "w-full rounded-lg border border-starlight/15 bg-deep/80 p-6 md:max-w-[30rem] md:p-8";
/** On wide screens long content scrolls inside the panel, clear of the header. */
const SCROLLING =
  "md:max-h-[calc(100svh-11rem)] md:overflow-y-auto md:bg-deep/95";
const PRIMARY = "control control-main min-h-11 px-4 text-sm font-semibold";
const SECONDARY = "control min-h-11 px-4 text-sm";

export function Expedition() {
  const capabilities = useCapabilities();
  const main = useRef<HTMLElement>(null);
  const start = useRef<HTMLButtonElement>(null);
  const [sceneReady, setSceneReady] = useState(false);
  const [sceneFailed, setSceneFailed] = useState(false);
  const [introDone, setIntroDone] = useState(false);
  const [current, setCurrent] = useState(0);
  const { cover, pass, isPassing } = usePassage();

  const reducedMotion = capabilities?.reducedMotion ?? false;
  const show3D = Boolean(capabilities?.webgl) && !sceneFailed;
  const settled = introDone || (capabilities !== null && (!show3D || reducedMotion));
  const phase = settled ? "ready" : sceneReady ? "intro" : "loading";

  const finishIntro = useCallback(() => setIntroDone(true), []);
  const onSceneReady = useCallback(() => setSceneReady(true), []);
  const onSceneFailed = useCallback(() => setSceneFailed(true), []);

  // The opening camera move, or a quick glide to its end when it is skipped.
  useEffect(() => {
    if (phase === "loading") {
      const timer = window.setTimeout(finishIntro, LOAD_LIMIT_MS);
      return () => window.clearTimeout(timer);
    }
    const tween =
      phase === "intro"
        ? gsap.to(rig, { intro: 1, duration: INTRO_SECONDS, ease: "sine.inOut", onComplete: finishIntro })
        : gsap.to(rig, { intro: 1, duration: reducedMotion ? 0 : 0.7, ease: "power2.out" });
    return () => {
      tween.kill();
    };
  }, [phase, reducedMotion, finishIntro]);

  // Scrolling is never locked: scrolling during the opening ends it.
  useEffect(() => {
    if (settled) return;
    const onScroll = () => {
      if (window.scrollY > 8) finishIntro();
    };
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, [settled, finishIntro]);

  useEffect(() => {
    gsap.registerPlugin(ScrollTrigger, ScrollToPlugin);
    // Filled in below. A page that opens part-way down reports progress while it is still being filled.
    let legs: gsap.core.Tween[] = [];
    const countLegs = () => setCurrent(legs.filter((leg) => (leg.scrollTrigger?.progress ?? 0) > 0.5).length);
    const context = gsap.context(() => {
      legs = [
        { value: "scroll", trigger: main.current, start: "top top", endTrigger: "#planet-origin" },
        { value: "boarding", trigger: "#planet-origin", start: "bottom bottom", endTrigger: "#technology-station" },
        { value: "diving", trigger: "#technology-station", start: "bottom bottom", endTrigger: "#discovery-zone" },
        { value: "returning", trigger: "#discovery-zone", start: "bottom bottom", endTrigger: "#mission-archives" },
        { value: "departing", trigger: "#mission-archives", start: "bottom bottom", endTrigger: "#next-destination" },
      ].map(({ value, ...range }) =>
        gsap.to(rig, {
          [value]: 1,
          ease: "none",
          scrollTrigger: {
            ...range,
            end: "top top",
            scrub: reducedMotion ? true : 0.6,
            onUpdate: countLegs,
          },
        }),
      );
    });
    // A page reloaded part-way down starts there.
    ScrollTrigger.refresh();
    settleScene();
    countLegs();
    return () => context.revert();
  }, [reducedMotion]);

  // Without 3D or with reduced motion there is no flight to show, so the page scrolls as usual.
  usePhasedScroll(show3D && !reducedMotion && phase !== "loading", isPassing);

  const navigate = useCallback(
    (id: string, seconds = 2.4) => {
      finishIntro();
      const distance = Math.abs(destinations.findIndex((destination) => destination.id === id) - current);
      if (distance > 1 && show3D && !reducedMotion) {
        gsap.killTweensOf(window);
        pass(id, () => document.getElementById(id)?.focus({ preventScroll: true }));
        return;
      }
      gsap.to(window, {
        scrollTo: { y: `#${id}`, autoKill: true },
        duration: reducedMotion ? 0 : seconds,
        ease: "power2.inOut",
        overwrite: true,
        onComplete: () => document.getElementById(id)?.focus({ preventScroll: true }),
      });
    },
    [finishIntro, reducedMotion, show3D, current, pass],
  );

  return (
    <div data-phase={phase}>
      <div aria-hidden="true" className="fixed inset-0 overflow-hidden">
        <div className="backdrop absolute inset-0" />
        {show3D && capabilities && (
          <div className="scene absolute inset-0" data-visible={sceneReady}>
            <SceneBoundary onError={onSceneFailed}>
              <Experience
                quality={capabilities.quality}
                reducedMotion={reducedMotion}
                onReady={onSceneReady}
                onContextLost={onSceneFailed}
              />
            </SceneBoundary>
          </div>
        )}
      </div>

      <header className="bg-linear-to-b from-deep/90 to-transparent fixed inset-x-0 top-0 z-20 flex items-center justify-between gap-3 px-5 py-4 md:px-10 md:py-6">
        <a
          href="#mission-control"
          onClick={(event) => {
            event.preventDefault();
            navigate("mission-control");
          }}
          className="w-min shrink-0 font-display text-sm leading-tight font-medium md:w-auto md:whitespace-nowrap"
        >
          Project Odyssey
        </a>
        <div className="flex min-w-0 items-center gap-2 md:gap-3">
          <SoundButton current={current} />
          <Navigation current={current} onNavigate={navigate} />
        </div>
      </header>

      {phase !== "ready" && (
        <button
          type="button"
          onClick={() => {
            finishIntro();
            start.current?.focus({ preventScroll: true });
          }}
          className="skip-intro control fixed right-5 bottom-6 z-20 min-h-11 px-5 text-sm md:right-10 md:bottom-10"
        >
          Skip intro
        </button>
      )}

      <Loader loading={phase === "loading"} />

      {/* Covers a jump to a distant destination. */}
      <div ref={cover} aria-hidden="true" className="passage pointer-events-none invisible fixed inset-0 z-10 opacity-0" />

      <main ref={main} className="relative">
        <section
          id="mission-control"
          tabIndex={-1}
          aria-label="Mission Control"
          className="flex min-h-svh items-end outline-none md:items-stretch"
        >
          <div
            onFocus={finishIntro}
            className="intro-copy relative isolate w-full px-5 pt-28 pb-8 md:flex md:w-[46rem] md:max-w-[62%] md:flex-col md:justify-center md:py-28 md:pl-10"
          >
            <div aria-hidden="true" className="scrim" />
            <p className="text-sm text-starlight/85">Odyssey Exploration Program</p>
            <h1 className="mt-3 font-display text-4xl leading-[1.08] font-medium text-balance md:text-6xl">
              Hello, explorer.
              <br />
              I&apos;m <OwnerText value={content.name} />
            </h1>
            <p className="mt-5 font-display text-lg md:text-xl">
              <OwnerText value={content.title} />
            </p>
            <p className="mt-4 max-w-md leading-relaxed text-starlight/90">{content.tagline}</p>
            <div className="mt-8 flex flex-wrap gap-3">
              <button
                ref={start}
                type="button"
                onClick={() => navigate("planet-origin", JOURNEY_SECONDS)}
                className="control control-main min-h-12 px-6 text-sm font-semibold"
              >
                Initiate exploration
                <Arrow />
              </button>
              <ResumeAction />
            </div>
            <p className="mt-6 text-sm text-starlight/85">Mission status: Ready</p>
          </div>
        </section>

        {/* Scroll distance for the flight and landing. */}
        <div aria-hidden="true" className="h-[260svh]" />

        <section
          id="planet-origin"
          tabIndex={-1}
          aria-labelledby="planet-origin-title"
          className={`${PANEL_SECTION} md:items-center`}
        >
          <div className={PANEL}>
            <h2 id="planet-origin-title" className="font-display text-3xl font-medium">
              Planet Origin
            </h2>
            <p className="mt-3 leading-relaxed">
              <OwnerText value={content.about.intro} />
            </p>
            <dl className="mt-6 space-y-5 border-t border-starlight/15 pt-5">
              {[
                ["Background", content.about.background],
                ["Enjoys building", content.about.building],
                ["Interests", content.about.interests],
              ].map(([label, value]) => (
                <div key={label}>
                  <dt className="text-sm text-starlight/75">{label}</dt>
                  <dd className="mt-1.5 leading-relaxed">
                    <OwnerText value={value} />
                  </dd>
                </div>
              ))}
            </dl>
            <div className="mt-6 flex flex-wrap gap-3 border-t border-starlight/15 pt-6">
              <button type="button" onClick={() => navigate("technology-station", JOURNEY_SECONDS)} className={PRIMARY}>
                Board the station
                <Arrow />
              </button>
              <button type="button" onClick={() => navigate("mission-control")} className={SECONDARY}>
                Return to Mission Control
              </button>
            </div>
          </div>
        </section>

        {/* Scroll distance for the walk up the ramp. */}
        <div aria-hidden="true" className="h-[240svh]" />

        <section
          id="technology-station"
          tabIndex={-1}
          aria-labelledby="technology-station-title"
          className={`${PANEL_SECTION} md:items-center`}
        >
          <div className={PANEL}>
            <h2 id="technology-station-title" className="font-display text-3xl font-medium">
              Technology Station
            </h2>
            <SkillsPanel />
            <div className="mt-6 flex flex-wrap gap-3 border-t border-starlight/15 pt-6">
              <button type="button" onClick={() => navigate("discovery-zone", JOURNEY_SECONDS)} className={PRIMARY}>
                Explore the projects
                <Arrow />
              </button>
              <button type="button" onClick={() => navigate("planet-origin")} className={SECONDARY}>
                Return to Planet Origin
              </button>
            </div>
          </div>
        </section>

        {/* Scroll distance for the flight through the projection. */}
        <div aria-hidden="true" className="h-[220svh]" />

        <section
          id="discovery-zone"
          tabIndex={-1}
          aria-labelledby="discovery-zone-title"
          className={`${PANEL_SECTION} md:items-start md:py-24`}
        >
          <div data-panel className={`${PANEL} ${SCROLLING}`}>
            <ProjectsPanel>
              <div className="mt-4 flex flex-wrap gap-3 border-t border-starlight/15 pt-6">
                <button type="button" onClick={() => navigate("mission-archives", JOURNEY_SECONDS)} className={PRIMARY}>
                  Enter the archives
                  <Arrow />
                </button>
                <button type="button" onClick={() => navigate("technology-station")} className={SECONDARY}>
                  Return to Technology Station
                </button>
              </div>
            </ProjectsPanel>
          </div>
        </section>

        {/* Scroll distance for the flight along the tether. */}
        <div aria-hidden="true" className="h-[240svh]" />

        <section
          id="mission-archives"
          tabIndex={-1}
          aria-labelledby="mission-archives-title"
          className={`${PANEL_SECTION} md:items-start md:py-24`}
        >
          <div data-panel className={`${PANEL} ${SCROLLING}`}>
            <JobsPanel>
              <div className="mt-4 flex flex-wrap gap-3 border-t border-starlight/15 pt-6">
                <button type="button" onClick={() => navigate("next-destination", JOURNEY_SECONDS)} className={PRIMARY}>
                  See what&apos;s next
                  <Arrow />
                </button>
                <button type="button" onClick={() => navigate("discovery-zone")} className={SECONDARY}>
                  Return to Discovery Zone
                </button>
              </div>
            </JobsPanel>
          </div>
        </section>

        {/* Scroll distance for the flight out of the window. */}
        <div aria-hidden="true" className="h-[240svh]" />

        <section
          id="next-destination"
          tabIndex={-1}
          aria-labelledby="next-destination-title"
          className={`${PANEL_SECTION} md:items-center`}
        >
          <div className={PANEL}>
            <ContactPanel>
              <button type="button" onClick={() => navigate("mission-control")} className={`mt-6 ${SECONDARY}`}>
                Return to Mission Control
              </button>
            </ContactPanel>
          </div>
        </section>
      </main>

      <JourneyTracker current={current} onNavigate={navigate} />
    </div>
  );
}
