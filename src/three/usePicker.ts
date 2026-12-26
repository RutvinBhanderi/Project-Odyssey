import { useThree } from "@react-three/fiber";
import { useEffect } from "react";
import { type Box3, Raycaster, Sphere, Vector2, Vector3 } from "three";
import type { SelectionStore } from "./selection";

/** Lets the pointer find things in the scene. The canvas sits behind the page, so this listens on the window. */
export function usePicker(active: boolean, targets: (Sphere | Box3)[], store: SelectionStore) {
  const camera = useThree((state) => state.camera);
  useEffect(() => {
    if (!active) return;
    const caster = new Raycaster();
    const find = (event: MouseEvent) => {
      if ((event.target as Element).closest?.("[data-panel], header, dialog, button, a")) return -1;
      caster.setFromCamera(new Vector2((event.clientX / window.innerWidth) * 2 - 1, 1 - (event.clientY / window.innerHeight) * 2), camera);
      const { ray } = caster;
      const hits = targets
        .map((target, index) => ({
          index,
          point: target instanceof Sphere ? ray.intersectSphere(target, new Vector3()) : ray.intersectBox(target, new Vector3()),
        }))
        .filter(({ point }) => point)
        .sort((a, b) => a.point!.distanceTo(ray.origin) - b.point!.distanceTo(ray.origin));
      return hits[0]?.index ?? -1;
    };
    const root = document.documentElement;
    let last = -1;
    const onMove = (event: PointerEvent) => {
      if (event.pointerType !== "mouse") return;
      const hovered = find(event);
      root.style.cursor = hovered >= 0 && store.get().selected !== hovered ? "pointer" : "";
      // Only report changes, so that keyboard focus in the list is not overridden.
      if (hovered !== last) store.set({ hovered });
      last = hovered;
    };
    const onClick = (event: MouseEvent) => {
      const index = find(event);
      if (index < 0 || index === store.get().selected) return;
      store.set({ selected: index, hovered: -1 });
      root.style.cursor = "";
    };
    window.addEventListener("pointermove", onMove, { passive: true });
    window.addEventListener("click", onClick);
    return () => {
      window.removeEventListener("pointermove", onMove);
      window.removeEventListener("click", onClick);
      root.style.cursor = "";
      store.set({ hovered: -1 });
    };
  }, [active, camera, targets, store]);
}
