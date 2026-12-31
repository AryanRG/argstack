---
name: diagramming
description: "Design, render, visually inspect, and refine professional diagrams using D2 or Excalidraw. Use whenever the user asks for an architecture diagram, system map, flowchart, sequence diagram, ERD, state machine, conceptual visual, or whiteboard diagram."
---

# Diagramming

Create modern, accurate, visually polished diagrams using free, locally executable tools. This parent skill chooses the right engine, enforces one shared design language, and delegates engine-specific authoring and rendering to its sibling skills:

- **D2 engine:** Load the `d2-diagrams` skill (if unavailable as a named skill, read `../d2-diagrams/SKILL.md` relative to the directory containing this `SKILL.md`).
- **Excalidraw engine:** Load the `excalidraw-diagrams` skill (if unavailable as a named skill, read `../excalidraw-diagrams/SKILL.md` relative to the directory containing this `SKILL.md`).

You can invoke `d2-diagrams` or `excalidraw-diagrams` directly when the user already knows which engine they want, or let this parent skill choose automatically.

## 1. Engine Selection (D2 vs. Excalidraw)

Honor an explicit user choice or existing source format (`.d2` or `.excalidraw`). Otherwise, select automatically:

| Use case | Engine | Why |
| --- | --- | --- |
| System / cloud architecture, C4 (context, container, component) | **D2** (`d2-diagrams`) | Built-in TALA layout handles deep nesting, orthogonal routing, and complex topology cleanly. |
| Database schemas / ERDs (`sql_table`), class diagrams | **D2** (`d2-diagrams`) | Native structured tables, PK/FK constraints, and automatic connector alignment. |
| Sequence diagrams, state machines, CI/CD, dependency graphs | **D2** (`d2-diagrams`) | Native lifelines/containers; easy to diff and regenerate as code evolves. |
| Dense (15+ node) or frequently updated documentation graphs | **D2** (`d2-diagrams`) | Text-as-code stays maintainable in git without manual coordinate pushing. |
| Mental models, conceptual arguments, product/strategy narratives | **Excalidraw** (`excalidraw-diagrams`) | Custom visual metaphors (fan-out, convergence, timelines, cycles, clouds) and free-floating typography. |
| Evidence-heavy technical explainers, talks, blog heroes, workshops | **Excalidraw** (`excalidraw-diagrams`) | Bespoke multi-zoom spatial composition with dark code/JSON evidence artifacts. |
| Diagrams a human will hand-edit on a whiteboard afterwards | **Excalidraw** (`excalidraw-diagrams`) | First-class editable `.excalidraw` canvas that reopens cleanly in Excalidraw / VS Code. |
| Both engines | **Both** | Only when explicitly requested (e.g., side-by-side comparison) or for two distinct audience views. Never maintain one diagram in both long-term (they will drift). |

**Default when unsure:** Choose **D2**.

## 2. Plan the Visual Argument First

Before touching either engine:

1. **State the one-sentence takeaway.** What should the reader conclude in 5 seconds? If you cannot state the argument, you are about to draw an arbitrary box grid.
2. **Ground every label in reality.** When diagramming a real codebase or protocol, inspect the actual files first and use real service names, routes, queues, table names, and payload fields—never `Service A -> Service B`.
3. **Choose the right lens.** Read `references/design-system.md` (relative to this `SKILL.md`) for the diagram taxonomy, tie-breakers, and shared visual rules.
4. **Control density.** Aim for 5–18 primary nodes per canvas. Beyond ~20 nodes, cluster into clean trust/domain zones or split into multiple diagrams / D2 layers.

## 3. Unified Design Language

Both engines share one canonical palette defined in `references/palette.json` and documented in `references/design-system.md` (both relative to this `SKILL.md`). Engine files (`../d2-diagrams/references/theme-classes.d2` and `../excalidraw-diagrams/references/palette.json`) are generated from `references/palette.json` via `scripts/sync_palette.py`.

Core rules across both engines:
- **Light-first canvas:** `#ffffff` background, `#1e293b` ink (at least 13:1 contrast on every light fill), `#64748b` edges.
- **Restrained color:** Most structure stays neutral (`#f8fafc` containers with `#cbd5e1` borders). Use at most 3–4 semantic accent hues per diagram.
- **Separate entity identity from status:** Entity roles (`service`, `actor`, `store`, `external`, `decision`, `ai`, `evidence`) define what something *is*; status accents/overlays (`changed`, `success`, `danger`) highlight state without erasing identity. Always pair color with shape, dash style, or text labels (never color alone).
- **Hierarchy via size and spacing:** Title 28px, container 18px, node 16px, edge/evidence 13px, generous whitespace, predictable left-to-right or top-to-bottom reading flow.

## 4. Mandatory Render, Visual Inspection, and Refinement Loop

A diagram is never finished after writing source code—you must see the rendered pixels.

1. **Delegate to the chosen sibling skill** (`d2-diagrams` or `excalidraw-diagrams`) to author the source and render both `.svg` and `.png` locally and offline.
2. **Inspect the rendered PNG** with your image-viewing tool:
   - View the full image for reading flow, focal hierarchy, balance, and visual argument.
   - For wide or dense diagrams, also inspect zoomed crops of dense regions so downscaling does not hide clipped or colliding small text.
3. **Fix named defects only:** clipped or wrapped text, overlapping shapes/labels, ambiguous or crossing connectors, lopsided whitespace, weak focal point, or broken styling.
4. **Re-render and re-view.** Every source edit invalidates the prior visual check; the final delivered render must be the one you inspected. Cap iterations at ~4 rounds and note any remaining minor trade-off honestly.
5. **No image-viewing capability:** If your host environment cannot view PNG images, explicitly state `"not visually inspected"` in your delivery—structural linters are not a substitute for visual inspection.

## 5. Delivery Contract

Always deliver next to each other (default `./diagrams/` unless the user specifies a path):
- **Editable source:** `<name>.d2` (portable, with classes inlined—never importing absolute paths inside this skill directory) or `<name>.excalidraw` (verified editable with bound arrows).
- **Vector export:** `<name>.svg` (self-contained, zero external font/image URLs).
- **Raster export:** `<name>.png` (high-DPI, visually inspected).

When presenting diagrams or side-by-side comparisons inside a rich UI host (such as T3 Code), also display the rendered visual inline using the host's HTML preview/render mechanism alongside clickable absolute paths to the source and export files.
