import { useSyncExternalStore } from "react";

/** Which item is open or pointed at, shared by the page and the scene. -1 means none. */
type Selection = { selected: number; hovered: number };

const NONE: Selection = { selected: -1, hovered: -1 };

function createSelection() {
  let state = NONE;
  const listeners = new Set<() => void>();
  return {
    get: () => state,
    set(change: Partial<Selection>) {
      const next = { ...state, ...change };
      if (next.selected === state.selected && next.hovered === state.hovered) return;
      state = next;
      listeners.forEach((listener) => listener());
    },
    subscribe(listener: () => void) {
      listeners.add(listener);
      return () => void listeners.delete(listener);
    },
  };
}

export type SelectionStore = ReturnType<typeof createSelection>;

export const projectSelection = createSelection();
export const jobSelection = createSelection();

export const useSelection = (store: SelectionStore) => useSyncExternalStore(store.subscribe, store.get, () => NONE);
