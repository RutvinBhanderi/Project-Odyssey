// node blender/textures.mjs spaceship|surface|station|zone|airlock|archive|ridge|planet BAKE_DIR
// node blender/textures.mjs panel PANEL_DIR
// Compresses baked images and copies the model into the site.
import { copyFileSync, mkdirSync } from "node:fs";
import { join } from "node:path";
import sharp from "sharp";

const [scene, from] = process.argv.slice(2);
const sets = {
  spaceship: { model: "cockpit.glb", images: { shell: [4096, 2048], console: [4096, 2048], pilot: [2048, 1024] } },
  surface: { model: "surface.glb", images: { terrain: [4096, 2048], rocks: [4096, 2048], ship: [4096, 2048], explorer: [2048, 1024], sky: [4096, 2048] } },
  station: { model: "station.glb", images: { room: [4096, 2048], deck: [4096, 2048], explorer: [2048, 1024] } },
  // Planet images keep the ground height in their alpha channel.
  zone: { model: "drifter.glb", alpha: ["ocean", "giant", "desert"], images: { explorer: [2048, 1024], ocean: [4096, 2048], giant: [4096, 2048], desert: [4096, 2048], nebula: [2048, 1024], galaxy: [1024, 512] } },
  airlock: { folder: "zone", model: "airlock.glb", images: { lock: [2048, 1024] } },
  archive: { model: "archive.glb", images: { room: [4096, 2048], racks: [4096, 2048], bay0: [2048, 1024], bay1: [2048, 1024], bay2: [2048, 1024] } },
  ridge: { model: "ridge.glb", images: { terrain: [4096, 2048], rocks: [2048, 1024], ship: [4096, 2048], explorer: [2048, 1024], sky: [4096, 2048] } },
  planet: { images: { planet: [4096, 2048] } },
};
if (scene === "panel") {
  mkdirSync("public/panel", { recursive: true });
  const parts = { laptop: 1000, "planet-ocean": 144, "planet-giant": 144, "planet-desert": 144 };
  await Promise.all(
    Object.entries(parts).map(([name, width]) =>
      sharp(join(from, `${name}.png`)).resize({ width }).webp({ quality: 86, alphaQuality: 95 }).toFile(`public/panel/${name}.webp`),
    ),
  );
  process.exit();
}
const { model, images, alpha = [], folder = scene } = sets[scene];
const to = join("public/models", scene === "planet" ? "" : folder);

mkdirSync(to, { recursive: true });
if (model) copyFileSync(join(from, model), join(to, model));
await Promise.all(
  Object.entries(images).flatMap(([name, widths]) =>
    ["high", "low"].map((quality, i) =>
      (alpha.includes(name) ? sharp(join(from, `${name}.png`)) : sharp(join(from, `${name}.png`)).removeAlpha()).resize({ width: widths[i] }).webp({ quality: 82, effort: 5 }).toFile(join(to, `${name}-${quality}.webp`)),
    ),
  ),
);
