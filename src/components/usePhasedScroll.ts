import { useEffect } from "react";
import gsap from "gsap";
import { destinations } from "@/data/destinations";

/** A whole flight between two destinations. Shorter distances take less time. */
const FLIGHT_SECONDS = 3.8;
/** How far a scroll or swipe has to go before it counts, so that a nudge does nothing. */
const WHEEL_START = 30;
const SWIPE_START = 24;
/** A pause this long means that a new scroll has begun, not the tail of the last one. */
const PAUSE_MS = 180;

const FORWARD = ["ArrowDown", "PageDown", " "];
const BACK = ["ArrowUp", "PageUp"];

type Direction = 1 | -1;

/** Where the page rests at each destination. Tall ones have room to scroll between top and end. */
function restingPlaces() {
  return destinations.flatMap(({ id }) => {
    const section = document.getElementById(id);
    if (!section) return [];
    const rect = section.getBoundingClientRect();
    const top = rect.top + window.scrollY;
    // Empty space below the content is not worth stopping for.
    const space = parseFloat(getComputedStyle(section).paddingBottom) * 0.8;
    return [{ id, top, end: Math.max(top, rect.bottom + window.scrollY - space - window.innerHeight) }];
  });
}

/** The next place to fly to, or nothing when the page should scroll as usual. */
function destinationFrom(direction: Direction) {
  const y = window.scrollY;
  const places = restingPlaces();
  const here = places.findIndex(({ top, end }) => y >= top - 2 && y <= end + 2);
  if (direction > 0) {
    if (here >= 0 && y < places[here].end - 2) return undefined;
    const next = here >= 0 ? places[here + 1] : places.find(({ top }) => top > y);
    return next && { id: next.id, y: next.top };
  }
  if (here >= 0 && y > places[here].top + 2) return undefined;
  const last = here >= 0 ? places[here - 1] : places.findLast(({ end }) => end < y);
  return last && { id: last.id, y: last.end };
}

/** Where this destination stops in that direction, if one more step would run past it. */
function edgeWithin(step: number) {
  const y = window.scrollY;
  const here = restingPlaces().find(({ top, end }) => y >= top - 2 && y <= end + 2);
  if (!here) return undefined;
  const edge = step > 0 ? here.end : here.top;
  return Math.abs(edge - y) > 2 && Math.abs(edge - y) < Math.abs(step) ? { id: here.id, y: edge } : undefined;
}

/** Whether something under the pointer, such as a long panel, can still scroll that way. */
function scrollsInside(target: EventTarget | null, direction: Direction) {
  for (let node = target instanceof Element ? target : null; node && node !== document.body; node = node.parentElement) {
    if (node.scrollHeight <= node.clientHeight + 1 || !/auto|scroll/.test(getComputedStyle(node).overflowY)) continue;
    const room = direction > 0 ? node.scrollHeight - node.clientHeight - node.scrollTop : node.scrollTop;
    if (room > 1) return true;
  }
  return false;
}

/**
 * One scroll, swipe or key press flies the whole way to the next destination, slowly at
 * first, fast through the middle and softly at the end. Scrolling the other way in
 * flight turns back. Long content still scrolls as usual.
 */
export function usePhasedScroll(enabled: boolean, isPassing: () => boolean) {
  useEffect(() => {
    if (!enabled) return;
    let heading: Direction = 1;
    let travel = 0;
    let lastWheel = 0;
    // Set when a scroll has done its work, so that its tail does not start another flight.
    let spent = false;
    // The current scroll started a flight, so what is left of it must not move the page.
    let launched = false;
    let landed = 0;
    let touch: { x: number; y: number; taken: boolean } | null = null;
    let idle = 0;
    let used = false;

    const flying = () => gsap.isTweening(window);
    const blocked = () => document.querySelector("dialog[open]") !== null;

    const fly = (place: { id: string; y: number }, direction: Direction, focus = false) => {
      heading = direction;
      const distance = Math.abs(place.y - window.scrollY) / (window.innerHeight * 3.4);
      gsap.to(window, {
        scrollTo: { y: place.y, autoKill: true },
        duration: Math.max(0.5, FLIGHT_SECONDS * Math.sqrt(Math.min(1, distance))),
        ease: "power2.inOut",
        overwrite: true,
        onComplete: () => {
          landed = performance.now();
          if (focus) document.getElementById(place.id)?.focus({ preventScroll: true });
        },
      });
    };

    /** Starts a flight, or turns one round. False when the page should scroll as usual. */
    const go = (direction: Direction, focus = false) => {
      if (isPassing() || (flying() && direction === heading)) return true;
      const place = destinationFrom(direction);
      if (place) fly(place, direction, focus);
      return Boolean(place);
    };

    const onWheel = (event: WheelEvent) => {
      // Pinching a trackpad to zoom also arrives as a wheel event.
      if (event.ctrlKey || event.defaultPrevented || blocked() || Math.abs(event.deltaY) <= Math.abs(event.deltaX)) return;
      used = true;
      const now = performance.now();
      const direction: Direction = event.deltaY > 0 ? 1 : -1;
      if (now - lastWheel > PAUSE_MS || direction * travel < 0) {
        travel = 0;
        spent = false;
        launched = false;
      }
      lastWheel = now;
      const step = event.deltaY * (event.deltaMode === 1 ? 30 : event.deltaMode === 2 ? window.innerHeight : 1);
      const busy = flying() || isPassing();
      if (!busy && launched) {
        // Someone who keeps turning the wheel after landing does want to go on.
        if (!landed || now - landed < 900) return event.preventDefault();
        launched = false;
        spent = false;
        travel = 0;
      }
      if (!busy) {
        const inside = scrollsInside(event.target, direction);
        if (inside || !destinationFrom(direction)) {
          // Reaching the end of the text is not a request to leave.
          spent = true;
          const edge = inside ? undefined : edgeWithin(step);
          if (edge) {
            event.preventDefault();
            fly(edge, direction);
          }
          return;
        }
      }
      event.preventDefault();
      if (spent) return;
      travel += step;
      if (Math.abs(travel) < WHEEL_START) return;
      spent = true;
      launched = true;
      landed = 0;
      go(direction);
    };

    const onTouchStart = (event: TouchEvent) => {
      touch = event.touches.length === 1 ? { x: event.touches[0].clientX, y: event.touches[0].clientY, taken: false } : null;
    };
    const onTouchMove = (event: TouchEvent) => {
      if (!touch || event.touches.length !== 1 || !event.cancelable || blocked()) return;
      used = true;
      const dy = touch.y - event.touches[0].clientY;
      const direction: Direction = dy > 0 ? 1 : -1;
      if (!touch.taken) {
        if (Math.abs(dy) < Math.abs(touch.x - event.touches[0].clientX)) return;
        const busy = flying() || isPassing();
        if (!busy && (scrollsInside(event.target, direction) || !destinationFrom(direction))) {
          touch = null;
          return;
        }
        touch.taken = true;
      }
      event.preventDefault();
      if (Math.abs(dy) < SWIPE_START) return;
      go(direction);
      // One swipe, one flight. A finger that turns round starts again from here.
      touch.y = event.touches[0].clientY;
    };
    const onTouchEnd = () => {
      touch = null;
      onScroll();
    };

    const onKey = (event: KeyboardEvent) => {
      if (event.defaultPrevented || event.altKey || event.ctrlKey || event.metaKey || blocked()) return;
      const target = event.target instanceof Element ? event.target : null;
      const space = event.key === " ";
      if (target?.closest("input, textarea, select, [role=tablist]") || (space && target?.closest("button, a"))) return;
      const forward = FORWARD.includes(event.key) && !(space && event.shiftKey);
      if (!forward && !space && !BACK.includes(event.key)) return;
      const direction: Direction = forward ? 1 : -1;
      if (!flying() && scrollsInside(target, direction)) return;
      used = true;
      if (event.repeat && performance.now() - landed < 900) return event.preventDefault();
      // A little more to read: show the rest of it instead of running past the end.
      const edge = flying() ? undefined : edgeWithin(direction * (event.key.startsWith("Arrow") ? 40 : window.innerHeight * 0.9));
      if (edge) fly(edge, direction);
      if (edge || go(direction, true)) event.preventDefault();
    };

    // Anything that still stops between two destinations, such as a long flick, is carried on.
    const onScroll = () => {
      window.clearTimeout(idle);
      idle = window.setTimeout(() => {
        if (!used || touch || flying() || isPassing()) return;
        const y = window.scrollY;
        const places = restingPlaces();
        if (places.some(({ top, end }) => y >= top - 2 && y <= end + 2)) return;
        const before = places.findLast(({ end }) => end < y);
        const after = places.find(({ top }) => top > y);
        if (!before || !after) return;
        const margin = window.innerHeight * 0.35;
        const forward = y - before.end < margin ? false : after.top - y < margin ? true : heading > 0;
        fly(forward ? { id: after.id, y: after.top } : { id: before.id, y: before.end }, forward ? 1 : -1);
      }, 160);
    };

    window.addEventListener("wheel", onWheel, { passive: false });
    window.addEventListener("touchstart", onTouchStart, { passive: true });
    window.addEventListener("touchmove", onTouchMove, { passive: false });
    window.addEventListener("touchend", onTouchEnd);
    window.addEventListener("touchcancel", onTouchEnd);
    window.addEventListener("keydown", onKey);
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => {
      window.clearTimeout(idle);
      window.removeEventListener("wheel", onWheel);
      window.removeEventListener("touchstart", onTouchStart);
      window.removeEventListener("touchmove", onTouchMove);
      window.removeEventListener("touchend", onTouchEnd);
      window.removeEventListener("touchcancel", onTouchEnd);
      window.removeEventListener("keydown", onKey);
      window.removeEventListener("scroll", onScroll);
    };
  }, [enabled, isPassing]);
}
