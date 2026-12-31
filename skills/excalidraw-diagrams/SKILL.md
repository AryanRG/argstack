---
name: excalidraw-diagrams
description: "Create or edit Excalidraw (.excalidraw) diagrams and export SVG and PNG completely offline. Use when the user names Excalidraw, supplies a .excalidraw file, asks for a conceptual/whiteboard diagram, or when directed by the diagramming skill."
---

# Excalidraw Diagrams

Author visually compelling, editable `.excalidraw` canvases that argue a point through spatial composition—not flat box grids—then render SVG and high-DPI PNG **100% offline** via local headless Chromium, visually inspect the pixels, and refine until clean.

Resolve all relative paths below against the directory containing this `SKILL.md`.

## Reference Files (Load on Demand)

| File | When to read |
| --- | --- |
| `references/skeleton-guide.md` | Authoring new diagrams via Excalidraw skeletons (auto-measured text, auto-bound arrows, section zones, evidence blocks, editing existing `.excalidraw` scenes) |
| `references/palette.json` | Canonical semantic colors, typography sizes, stroke widths, and connector styles (synced from `../diagramming/references/palette.json`) |

## Step 0 — Verify Offline Runtime & Local Browser

Run once per session:

```bash
bash "<skill-dir>/scripts/setup.sh" --check-only
```

- If `runtime: ok` and `browser: ok` → proceed.
- If `runtime: MISSING` → run `bash "<skill-dir>/scripts/setup.sh"` once. It installs pinned npm packages (`@excalidraw/excalidraw`, `playwright-core`, `esbuild`) into a platform/lockfile-hashed user cache outside the repo, bundles the offline ESM + font subsetting worker, and reuses an existing Chrome/headless-shell binary (never downloads a browser).
- If `browser: MISSING` → ask the user to install Google Chrome or set `EXCALIDRAW_BROWSER_PATH`.

## Step 1 — Design the Visual Argument Before Authoring

1. **Spatial meaning first (Isomorphism check):** If you hid every word of text, would the spatial layout still convey the story (fan-out, convergence, swimlane handoff, cycle/retry loop, before/after contrast, timeline)? If not, redesign before writing JSON.
2. **Multi-zoom composition for technical topics:**
   - **Zoom 1 (Overview):** Title + brief subtitle or summary strip showing the end-to-end flow.
   - **Zoom 2 (Zones):** Light neutral boundary rooms (`#f8fafc` fill, `#cbd5e1` 1px stroke) separating trust domains or phases.
   - **Zoom 3 (Concrete evidence):** Embed at least one dark slate (`#1e293b`, `#e2e8f0` monospace) evidence card showing a real JSON payload, API call, or schema—never abstract placeholders.
3. **Container restraint:** Do not wrap every annotation in a box. Use free-floating Excalifont text (`fontFamily: 5`) for titles, zone headers, callouts, and annotations; reserve shapes for actual entities, actors, stores, decisions, and evidence artifacts.
4. **Classic Excalidraw aesthetic by default:** Use `roughness: 1` (Excalidraw's signature subtle hand-drawn feel) and `fontFamily: 5` (Excalifont) for titles, zones, nodes, and connector labels, paired with `fontFamily: 3` (Cascadia mono) for dark code/JSON evidence blocks, `opacity: 100`, `fillStyle: "solid"`, and `roundness: { "type": 3 }` on rectangles. Switch to `roughness: 0` + `fontFamily: 6` (Nunito sans) only when the user asks for a crisp non-sketch Excalidraw style.
5. **Palette discipline:** Pull every color from `references/palette.json`. Keep at most 4 accent colors on one canvas; separate entity fills (`service`, `store`, `actor`, `ai`, `external`) from 3px status borders (`#c2410c` changed, `#b91c1c` danger, `#15803d` success).

## Step 2 — Author Cleanly (Skeleton First, Then `.excalidraw` Scene)

Read `references/skeleton-guide.md` before writing JSON.

### Creating a New Diagram (Recommended: Skeleton Input)
Never guess pixel text widths or hand-calculate arrow binding geometry from scratch. Instead:
1. Author a compact `<name>.excalidraw.skeleton.json` file containing:
   - Zones/containers first (lowest z-order), then entity shapes (`id`, `type`, `x`, `y`, `width`, `height`, colors, and `label: { text, fontSize, fontFamily, strokeColor }`), then free-floating titles/annotations, then arrows (`start: { id }`, `end: { id }`, optional `points` waypoints for clean routing, and `label`).
   - For complex diagrams (20+ elements), write or refine one zone at a time with descriptive IDs (`zone_edge`, `node_gateway`, `arrow_gw_to_ticket`) and consistent grid spacing (`20px` increments, at least `40–60px` gaps between sibling nodes).
2. Run `render_excalidraw.mjs` on the skeleton. It preloads local Nunito/Cascadia WOFF2 fonts, runs Excalidraw's own `convertToExcalidrawElements(..., { regenerateIds: false })` to measure real font metrics and bind arrows accurately, and writes the fully editable `<name>.excalidraw` scene alongside `<name>.svg` and `<name>.png`.

### Iterating / Editing an Existing `.excalidraw` Diagram
- **Important:** Once a human edits `<name>.excalidraw` (or once you are polishing an existing `.excalidraw`), edit `<name>.excalidraw` directly and render `<name>.excalidraw`—never overwrite a human-edited `.excalidraw` by re-compiling a stale skeleton.
- While you are still in your own initial layout refinement loop (before delivery), iterating on the skeleton and re-compiling is clean and avoids stale bound-text coordinates. Remove any temporary `.skeleton.json` if the user only wants the final `.excalidraw` deliverable (or keep it if useful—always deliver the `.excalidraw` scene as the editable artifact!).

## Step 3 — Validate and Render Offline

```bash
node "<skill-dir>/scripts/render_excalidraw.mjs" diagram.excalidraw.skeleton.json --verify-editable
```

Or on an existing `.excalidraw` scene:

```bash
node "<skill-dir>/scripts/render_excalidraw.mjs" diagram.excalidraw --verify-editable
```

What `render_excalidraw.mjs` guarantees:
- Runs `validate_excalidraw.mjs` first (fails on invalid JSON, duplicate IDs, non-finite numbers, broken references; warns on unintentional sibling overlaps or unbound arrows).
- Serves bundled Excalidraw + local WOFF2 fonts from an in-memory `http://excalidraw.local/` origin and **aborts all outbound network requests** (fails loudly if any CDN fallback triggers or any `http(s)` URL leaks into the SVG).
- Preloads Nunito + Cascadia + Excalifont fonts before measuring text or exporting SVG.
- Captures the PNG directly from the **delivered SVG** with capped resolution (`--scale 2`, max `3840px` / `16MP`) so what you inspect is pixel-identical to what ships.
- Supports `--crop x,y,w,h --crop-out detail.png` to zoom in on dense sections during visual review.

## Step 4 — Visually Inspect and Refine (Mandatory)

JSON never reveals overlaps, cramped labels, or awkward arrow crossings—inspect the PNG every time.

1. **Open the full `<name>.png`** with your image-viewing tool.
2. **Inspect zoomed crops** for wide or dense diagrams (`--crop x,y,w,h --crop-out crop.png`) so downscaling cannot mask small-text clipping or arrow-label collisions.
3. **Pass 1 — Visual argument & hierarchy:** Does the eye travel cleanly from entry to outcome? Do zone boundaries, focal elements, and evidence cards balance cleanly?
4. **Pass 2 — Defect audit:** Check for text wrapping unexpectedly or touching shape borders, arrows cutting across boxes or text, arrow labels colliding with sibling arrows, uneven grid alignment, or giant empty voids next to cramped clusters.
5. **Fix and re-render:** Widen tight boxes, increase inter-node spacing, add explicit `points` waypoints on routed/curved arrows (e.g., retry loops or cross-zone edges), reposition floating labels, and re-run `render_excalidraw.mjs`.
6. **Repeat** up to ~4 rounds. Every edit invalidates the prior check; always inspect the final delivered PNG. If your host cannot view images, explicitly report `"not visually inspected"`.

## Step 5 — Deliver

Provide clickable paths to all three artifacts:
- Editable Excalidraw scene: `<name>.excalidraw` (verified with `--verify-editable` so arrows remain bound when nodes are dragged in Excalidraw)
- Self-contained offline vector: `<name>.svg` (embedded WOFF2 fonts, zero external URLs)
- Visually inspected raster: `<name>.png`
