import { Bed, dip, glass, glide, type Kit } from "./kit";

const side = () => Math.random() * 1.4 - 0.7;
const pick = (notes: number[]) => notes[Math.floor(Math.random() * notes.length)];

/** A quick run of digital notes, like a computer working something out. */
function data(bed: Bed, notes: number[], count: number, gain: number, step = 0.085) {
  const pan = side();
  for (let i = 0; i < count; i++)
    glass(bed.kit, bed.level, { from: pick(notes), seconds: 0.12, gain, ratio: 2, bite: 1.2, echo: 0.5, pan, delay: i * step });
}

/** A single glassy note that trails away in echoes. */
const ping = (bed: Bed, from: number, gain: number) =>
  glass(bed.kit, bed.level, { from, seconds: 2.4, gain, ratio: 3.5, bite: 1.6, echo: 0.9, pan: side() });

/**
 * One for each destination, in the order visitors meet them: a synthesiser chord whose
 * tone opens and closes, with signals over it. No hiss, which sounds like wind, and no
 * low buzz or throb, which sounds like a motorbike.
 */
export const SCENES: ((bed: Bed) => void)[] = [
  // Mission Control: a calm bridge and its telemetry.
  (bed) => {
    bed.synth([110, 164.8, 220, 329.6], 0.042, 420, 260);
    bed.every(3, 6.5, () => data(bed, [880, 1174.7, 1318.5, 1760], 3 + Math.floor(Math.random() * 3), 0.022));
  },
  // Planet Origin: a scanner sweeping an empty horizon.
  (bed) => {
    bed.synth([98, 146.8, 220, 293.7], 0.05, 460, 300);
    bed.every(4.5, 7, () => ping(bed, pick([587.3, 880]), 0.032));
  },
  // Technology Station: the busiest, with streams of data.
  (bed) => {
    bed.synth([110, 164.8, 246.9, 277.2], 0.042, 560, 380);
    bed.every(1.8, 4, () => data(bed, [554.4, 659.3, 880, 1108.7, 1318.5], 5 + Math.floor(Math.random() * 4), 0.02, 0.11));
    bed.every(7, 12, () => ping(bed, 1108.7, 0.02));
  },
  // Discovery Zone: weightless signals from far away.
  (bed) => {
    bed.synth([87.3, 130.8, 196, 329.6], 0.052, 480, 340);
    bed.every(2.8, 5.5, () => ping(bed, pick([523.3, 784, 987.8, 1174.7]), 0.034));
  },
  // Mission Archives: machines reading back old records.
  (bed) => {
    bed.synth([82.4, 123.5, 185, 246.9], 0.048, 360, 200);
    bed.every(2.5, 6, () => data(bed, [329.6, 493.9, 659.3], 4 + Math.floor(Math.random() * 5), 0.026, 0.065));
  },
  // Next Destination: bright signals and an open sky.
  (bed) => {
    bed.synth([98, 146.8, 220, 370], 0.052, 620, 420);
    bed.every(3.5, 7, () => ping(bed, pick([740, 880, 1174.7, 1480]), 0.03));
  },
];

/** Played as one world gives way to the next: power building up, then the new world answering. */
const warp = (root: number) => (kit: Kit) => {
  glide(kit, kit.out, { from: root * 3, to: root * 4, seconds: 1.8, gain: 0.05, echo: 0.6 });
  [4, 6, 8].forEach((overtone, i) =>
    glass(kit, kit.out, { from: root * overtone, seconds: 1.6, gain: 0.04, ratio: 3.5, bite: 1.5, echo: 0.9, delay: 0.7 + i * 0.09, pan: (i - 1) * 0.6 }),
  );
};
export const CROSSINGS: ((kit: Kit) => void)[] = [() => {}, warp(98), warp(110), warp(130.8), warp(82.4), warp(146.8)];

/** A touch panel: a short upward chirp. */
export function press(kit: Kit) {
  dip(kit, 0.15);
  glass(kit, kit.out, { from: 780, to: 1250, seconds: 0.11, gain: 0.3, ratio: 2, bite: 1, echo: 0.25 });
}

/** A root for each item, chosen to fit the chord of the scene it belongs to. */
const ITEM_NOTES = {
  skill: [440, 493.9, 554.4, 659.3],
  project: [392, 523.3, 587.3, 659.3, 784],
  job: [370, 440, 493.9, 587.3, 659.3],
};
export type ItemKind = keyof typeof ITEM_NOTES;

/** A hologram switching on, or folding away again. */
export function choose(kit: Kit, kind: ItemKind, index: number, open = true) {
  dip(kit, 0.5);
  const notes = ITEM_NOTES[kind];
  const root = notes[Math.max(index, 0) % notes.length];
  const run = open ? [1, 1.5, 2, 3] : [3, 2, 1.5, 1];
  run.forEach((step, i) =>
    glass(kit, kit.out, { from: root * step, seconds: i === 3 ? 0.55 : 0.13, gain: 0.26, ratio: 2, bite: 1.8, echo: 0.45, delay: i * 0.05, pan: (i - 1.5) * 0.25 }),
  );
}
