import { useSyncExternalStore } from "react";
import { jobSelection, projectSelection, type SelectionStore } from "@/three/selection";
import { rig } from "@/three/rig";
import { Bed, createKit, type Kit } from "./kit";
import { choose, CROSSINGS, type ItemKind, press, SCENES } from "./scenes";

const STORAGE_KEY = "odyssey-sound";
const VOLUME = 0.5;
const TICK_MS = 50;

type Player = { ctx: AudioContext; kit: Kit; master: GainNode; stop: () => void };

let on = false;
let scene = 0;
let player: Player | null = null;
let bed: Bed | null = null;
const listeners = new Set<() => void>();

const travelled = () => rig.scroll + rig.boarding + rig.diving + rig.returning + rig.departing;

function enter(next: number, kit: Kit) {
  bed?.leave(1.8);
  bed = new Bed(kit);
  SCENES[next](bed);
  bed.fadeIn(1.8);
}

/**
 * A soft, glassy shimmer while the camera travels. Its pitch stays put: notes that climb
 * with speed sound like an engine revving.
 */
function followMovement(kit: Kit) {
  const { ctx } = kit;
  const volume = ctx.createGain();
  volume.gain.value = 0;
  volume.connect(kit.out);
  const send = ctx.createGain();
  send.gain.value = 0.5;
  volume.connect(send).connect(kit.room);
  [329.6, 493.9, 659.3, 987.8].forEach((frequency, i) => {
    const voice = ctx.createGain();
    voice.gain.value = 0.5 / (i + 1);
    const panner = ctx.createStereoPanner();
    panner.pan.value = (i % 2 ? 1 : -1) * 0.5;
    voice.connect(panner).connect(volume);
    for (const detune of [-5, 5]) {
      const note = ctx.createOscillator();
      note.frequency.value = frequency;
      note.detune.value = detune;
      note.connect(voice);
      note.start();
    }
  });

  let last = travelled();
  let time = performance.now();
  const timer = window.setInterval(() => {
    const now = performance.now();
    const at = travelled();
    const moved = Math.abs(at - last);
    // Jumps behind the dark cover and with reduced motion are not travel.
    const speed = moved > 0.12 ? 0 : Math.min((moved / Math.max(now - time, 1)) * 2500, 1);
    last = at;
    time = now;
    volume.gain.setTargetAtTime(speed * 0.045, ctx.currentTime, 0.6);
  }, TICK_MS);
  return () => window.clearInterval(timer);
}

/** When an item last sounded, so that the button it was chosen with does not sound as well. */
let chosenAt = -Infinity;

function followSelection(kit: Kit, store: SelectionStore, kind: ItemKind) {
  let { selected } = store.get();
  return store.subscribe(() => {
    const next = store.get().selected;
    if (next === selected) return;
    chosenAt = performance.now();
    choose(kit, kind, next >= 0 ? next : selected, next >= 0);
    selected = next;
  });
}

/** A technology module was chosen, with the pointer or the arrow keys. */
export function soundSkill(index: number) {
  if (!player) return;
  chosenAt = performance.now();
  choose(player.kit, "skill", index);
}

function start(): Player {
  const ctx = new AudioContext();
  const master = ctx.createGain();
  master.gain.value = 0;
  // Keeps overlapping sounds from distorting.
  const limiter = ctx.createDynamicsCompressor();
  limiter.threshold.value = -14;
  limiter.ratio.value = 8;
  // Takes the edge off everything.
  const soften = ctx.createBiquadFilter();
  soften.type = "lowpass";
  soften.frequency.value = 5200;
  soften.Q.value = 0.5;
  master.connect(soften).connect(limiter).connect(ctx.destination);
  const kit = createKit(ctx, master);

  const onClick = (event: MouseEvent) => {
    const target = event.target instanceof Element ? event.target.closest("button, a") : null;
    if (on && target && performance.now() - chosenAt > 80) press(kit);
  };
  const onVisibility = () => void (document.hidden || !on ? ctx.suspend() : ctx.resume());
  document.addEventListener("click", onClick);
  document.addEventListener("visibilitychange", onVisibility);
  const undo = [followMovement(kit), followSelection(kit, projectSelection, "project"), followSelection(kit, jobSelection, "job")];
  return {
    ctx,
    kit,
    master,
    stop: () => {
      document.removeEventListener("click", onClick);
      document.removeEventListener("visibilitychange", onVisibility);
      undo.forEach((end) => end());
      void ctx.close();
    },
  };
}

/** Must be called from a click or key press: browsers do not allow sound before one. */
function turnOn() {
  player ??= start();
  const { ctx, kit, master } = player;
  void ctx.resume();
  enter(scene, kit);
  master.gain.cancelScheduledValues(ctx.currentTime);
  master.gain.setTargetAtTime(VOLUME, ctx.currentTime, 0.25);
}

function turnOff() {
  if (!player) return;
  const ending = player;
  player = null;
  ending.master.gain.cancelScheduledValues(ending.ctx.currentTime);
  ending.master.gain.setTargetAtTime(0, ending.ctx.currentTime, 0.08);
  bed?.leave(0.2);
  bed = null;
  window.setTimeout(ending.stop, 500);
}

export function setSound(next: boolean) {
  if (next === on) return;
  on = next;
  try {
    localStorage.setItem(STORAGE_KEY, next ? "on" : "off");
  } catch {
    // Private browsing can refuse storage; the choice then lasts for this visit.
  }
  if (next) turnOn();
  else turnOff();
  listeners.forEach((listener) => listener());
}

/** Changes the soundscape to match the destination on screen. */
export function setSoundScene(next: number) {
  if (next === scene) return;
  const near = Math.abs(next - scene) === 1;
  scene = next;
  if (!player) return;
  enter(next, player.kit);
  if (near) CROSSINGS[next](player.kit);
}

/** Someone who chose sound last time hears it again from their first click or key press. */
export function resumeSoundChoice() {
  let saved: string | null = null;
  try {
    saved = localStorage.getItem(STORAGE_KEY);
  } catch {
    return () => {};
  }
  if (saved !== "on") return () => {};
  const end = () => {
    window.removeEventListener("click", begin);
    window.removeEventListener("keydown", begin);
  };
  const begin = (event: Event) => {
    // The sound button handles its own press, and Escape does not count as interaction.
    if (event instanceof KeyboardEvent && event.key === "Escape") return;
    end();
    if (event.target instanceof Element && event.target.closest("[data-sound]")) return;
    setSound(true);
  };
  window.addEventListener("click", begin);
  window.addEventListener("keydown", begin);
  return end;
}

const subscribe = (listener: () => void) => {
  listeners.add(listener);
  return () => void listeners.delete(listener);
};

export const useSoundOn = () =>
  useSyncExternalStore(
    subscribe,
    () => on,
    () => false,
  );
