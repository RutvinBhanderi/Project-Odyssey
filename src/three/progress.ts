import { useSyncExternalStore } from "react";

/** How much of the opening scene has loaded, from 0 to 1. It never goes backwards. */
let progress = 0;
const listeners = new Set<() => void>();

export function reportProgress(value: number) {
  const next = Math.min(Math.max(value, progress), 1);
  if (next === progress) return;
  progress = next;
  listeners.forEach((listener) => listener());
}

const subscribe = (listener: () => void) => {
  listeners.add(listener);
  return () => void listeners.delete(listener);
};

export const useProgress = () =>
  useSyncExternalStore(
    subscribe,
    () => progress,
    () => 0,
  );
