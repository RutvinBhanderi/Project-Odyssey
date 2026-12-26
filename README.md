# Project Odyssey

The portfolio of Rutvin Bhanderi, presented as a guided space expedition through six 3D scenes.
Built with Next.js, React Three Fiber and GSAP. The 3D models are original and made in Blender.

## Run

    npm install
    npm run dev      # http://localhost:3000
    npm run build && npm start

Add `?scene=off` to the address to see the version shown when 3D is unavailable.

## Where things are

- `src/data/content.ts`: owner details. Text in [SQUARE BRACKETS] is a placeholder.
- `src/data/destinations.ts`: the six destinations and their status.
- `src/components/`: page, navigation and resume action (ordinary HTML).
- `src/three/`: the 3D scene. `CameraController.tsx` holds the camera path; `rig.ts` holds the
  values that the opening and scrolling animate.
- `blender/`: scripts that build the 3D assets (needs Blender 4.3).

## Rebuild the 3D assets

    blender -b --factory-startup --python blender/cockpit.py -- bake BAKE_DIR
    blender -b --factory-startup --python blender/planet.py -- BAKE_DIR/planet.png
    node blender/textures.mjs spaceship BAKE_DIR   # or: planet BAKE_DIR

    blender -b --factory-startup --python blender/surface.py -- bake SURFACE_DIR
    node blender/textures.mjs surface SURFACE_DIR

    blender -b --factory-startup --python blender/station.py -- bake STATION_DIR
    node blender/textures.mjs station STATION_DIR

    blender -b --factory-startup --python blender/worlds.py -- ZONE_DIR
    blender -b --factory-startup --python blender/drifter.py -- bake ZONE_DIR
    node blender/textures.mjs zone ZONE_DIR

    blender -b --factory-startup --python blender/panel.py -- PANEL_DIR ZONE_DIR
    node blender/textures.mjs panel PANEL_DIR

    blender -b --factory-startup --python blender/airlock.py -- bake ARCHIVE_DIR
    blender -b --factory-startup --python blender/archive.py -- bake ARCHIVE_DIR
    node blender/textures.mjs airlock ARCHIVE_DIR
    node blender/textures.mjs archive ARCHIVE_DIR

    blender -b --factory-startup --python blender/ridge.py -- bake RIDGE_DIR
    node blender/textures.mjs ridge RIDGE_DIR

For a quick look, use `-- preview OUT.png ready` (or `opening`, `flight`) with cockpit.py,
or `-- preview OUT.png arrival descent high` with surface.py. Add `quick` after a bake folder for a fast,
low-quality bake.
