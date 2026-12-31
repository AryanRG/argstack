---
name: d2-diagrams
description: "Create or edit D2 (.d2) diagrams and export SVG and PNG locally using built-in TALA or ELK layout. Use when the user names D2/d2lang, supplies a .d2 file, or when directed by the diagramming skill."
---

# D2 Diagrams

Author clean, portable `.d2` diagrams-as-code, render SVG and native 2x PNG locally with `d2` (v0.9+ with built-in unwatermarked TALA), then visually inspect and refine the rendered PNG before delivery.

Resolve all relative paths below against the directory containing this `SKILL.md`.

## Reference Files (Load on Demand)

| File | When to read |
| --- | --- |
| `references/d2-reference.md` | Writing non-trivial D2 syntax: containers, `sql_table`, `sequence_diagram`, `class`, `layers`, `near`, themes, and common syntax traps |
| `references/theme-classes.d2` | Canonical semantic `classes: { ... }` block (generated from `../diagramming/references/palette.json`) |

## Step 0 — Verify `d2` CLI

Run once per session:

```bash
bash "<skill-dir>/scripts/setup.sh"
```

- Requires `d2 >= 0.9.0` (built-in open-source TALA + native offline PNG export, no browser required).
- If missing, tell the user the install command printed by `setup.sh` (`brew install d2` on macOS). Do not deliver unrendered `.d2` files blind.

## Step 1 — Plan Before Writing

1. **Takeaway:** State in one sentence what the reader should grasp in 5 seconds.
2. **Diagram shape:** Architecture/topology → containers + semantic classes; interaction over time → `shape: sequence_diagram`; database schema → `shape: sql_table`; rigid matrix/legend → `grid-rows` / `grid-columns`.
3. **Scale:** Keep 5–20 nodes per board. Beyond ~22 nodes, cluster cleanly into containers or split into multiple files / `layers`.
4. **Real identifiers:** Use actual service, queue, table, and event names from the user's repo or specification.

## Step 2 — Author Portable `.d2` Source

Read `references/d2-reference.md` and `references/theme-classes.d2` before authoring complex diagrams.

Rules that prevent the most common D2 bugs:
- **Keep delivered `.d2` files self-contained:** Inline only the semantic classes you use from `references/theme-classes.d2` (or pass `--inline-theme` to `render.py`). Never `@import` an absolute path inside this skill directory—that breaks on any other machine.
- **Style containers and edges explicitly:** Unstyled D2 containers default to saturated blue and oversized headers. Apply `class: container` to boundary containers and `class: edge_default` / `edge_async` / `edge_danger` / `edge_accent` / `edge_success` to edges.
- **Separate identity from status:** Combine an entity class with a status overlay when needed, e.g., `dlq: "Dead-Letter Queue" { shape: queue; class: [store; status_danger] }`.
- **Connect keys, never labels:** After `api: "API Gateway"`, write `api -> db`, never `"API Gateway" -> db` (which silently spawns a duplicate node).
- **Quote punctuated labels** containing `#`, `;`, `:`, or `.`, and **never put an unescaped `$`** inside a label (`$foo` triggers D2 substitution errors).
- **Avoid reserved board keywords as node keys:** Never name a node `layers`, `scenarios`, or `steps` (even inside a container); rename to `tiers`, `cases`, or `stages`.
- **Set explicit `direction: right`** for left-to-right flows (`direction: down` for top-to-bottom hierarchies).
- **Keep edge labels short (1–4 words)** so labels stay tightly attached to connectors.
- Save source to `{name}.d2` (default `./diagrams/` unless the user specifies a path).

## Step 3 — Render SVG + PNG

Always render through the bundled wrapper script:

```bash
python3 "<skill-dir>/scripts/render.py" input.d2 output.svg
```

What `render.py` enforces automatically:
- Explicitly passes `--layout=tala` by default (the raw `d2` CLI defaults to `dagre`). Use `--layout elk` or `--layout dagre` if a diagram's geometry works better there.
- Validates syntax with `d2 validate` AND inspects the compiled D2 JSON (`--stdout-format=json`) to lint applied classes against declared classes (supporting block, dotted, and spread-import class definitions).
- Supports `--untrusted` (mandatory when rendering untrusted/third-party `.d2` files: passes `--allow-local-files=false` AND blocks remote `icon:` URLs) and `--no-remote-assets` (blocks compiled remote `icon:` URLs across all boards without blocking harmless `link:` URLs).
- Stages both SVG and PNG on the same filesystem before replacing outputs, and refuses to overwrite any non-empty multi-board directory lacking its `.d2-diagrams-managed` marker.
- Writes **both** `<output>.svg` and native 2x `<output>.png` (and keeps multi-board PNG previews in `<output>-preview/` so they never overwrite `<output>/` SVGs).
- Useful flags: `--layout tala|elk|dagre`, `--theme N` (default `0`), `--pad N` (default `32`), `--sketch`, `--seed N` (TALA re-roll), `--target PATH`, `--inline-theme`, `--untrusted`, `--no-remote-assets`, `--no-xml-tag --salt VALUE`.

## Step 4 — Visually Inspect and Refine (Mandatory)

Auto-layout engines decide final geometry—you cannot trust the `.d2` text alone.

1. **Open the rendered PNG** with your image-viewing tool. For wide or dense diagrams, also inspect cropped sections (e.g., via `sips` or a quick crop) so downscaling does not hide clipped small text.
2. **Pass 1 — Argument & flow:** Does the eye enter at the origin and follow the story cleanly? Are trust/domain containers obvious? Is the focal path visually dominant?
3. **Pass 2 — Layout defects:** Check for drifted or colliding edge labels, unnecessary edge crossings, awkwardly tall/wide aspect ratios, truncated labels, cramped zones next to empty voids, or unstyled default-blue containers.
4. **Fix with D2 levers (not pixel-pushing):**
   - Adjust `direction` (or per-container `direction` on TALA).
   - Regroup nodes into cleaner containers or break cycles with clearer layering.
   - Shorten edge labels and merge redundant parallel edges.
   - Move legends, titles, or evidence blocks out of the main flow using `near:` or a dedicated side container.
   - Try 1–2 `--seed N` values on TALA, or test `--layout elk` if TALA struggles with a specific topology.
5. **Re-render and re-view.** Every `.d2` edit invalidates the prior inspection. Stop after ~4 rounds when clean, or report any remaining minor trade-off. If your environment cannot view images, explicitly report `"not visually inspected"`.

## Step 5 — Deliver

Provide clickable paths to all three artifacts:
- Editable portable source: `<name>.d2`
- Self-contained vector: `<name>.svg`
- Inspected raster preview: `<name>.png`

For multi-board sources (`layers`/`scenarios`/`steps`), inspect every board's PNG in `<name>-preview/` and deliver the full `<name>/` SVG directory alongside the `.d2` source.
