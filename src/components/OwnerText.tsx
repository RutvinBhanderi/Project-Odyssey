import { isPlaceholder } from "@/data/content";

/** Owner-supplied copy, highlighted for as long as it is a placeholder. */
export function OwnerText({ value }: { value: string }) {
  if (!isPlaceholder(value)) return value;
  return (
    <span className="rounded-sm box-decoration-clone text-solar outline-1 outline-offset-4 outline-dashed outline-solar/60">
      {value}
    </span>
  );
}
