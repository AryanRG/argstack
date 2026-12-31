# Unified Diagramming Design System

Single source of visual truth shared across `diagramming`, `d2-diagrams`, and `excalidraw-diagrams`. Machine-readable tokens live in `palette.json` (same directory); run `../scripts/sync_palette.py` after any token edit to regenerate the D2 and Excalidraw palette files.

## 1. Semantic Palette (Light-First, High Contrast)

Canvas background: `#ffffff`. Primary text ink: `#1e293b` (minimum 13:1 contrast on every light fill). Muted/edge label ink: `#475569`. Default edges: `#64748b` (minimum 4.7:1 on white).

### Entity Roles (what a node *is*)

| Role | Fill | Stroke | Text | Style Cue | Use For |
| --- | --- | --- | --- | --- | --- |
| `service` | `#eff6ff` | `#2563eb` | `#1e293b` | 2px solid, 8px radius | Application services, APIs, gateways, orchestrators, workers |
| `actor` | `#f8fafc` | `#475569` | `#1e293b` | 2px solid, 8px radius | Users, browsers, clients, human reviewers/operators |
| `store` | `#f0fdfa` | `#0f766e` | `#1e293b` | 2px solid (cylinder/queue when applicable) | Databases, caches, queues, vector indexes, audit logs |
| `external` | `#f8fafc` | `#64748b` | `#1e293b` | 2px **dashed**, 8px radius | Third-party APIs, identity providers, external LLM/SaaS |
| `decision` | `#fffbeb` | `#b45309` | `#1e293b` | 2px solid, **diamond** | Policy gates, confidence thresholds, routing branches |
| `ai` | `#f5f3ff` | `#7c3aed` | `#1e293b` | 2px solid, 8px radius | Retrievers, model gateways, LLM evaluators, agents |
| `evidence` | `#1e293b` | `#0f172a` | `#e2e8f0` | 2px solid, **monospace** | Concrete JSON payloads, code snippets, event schemas |
| `container` | `#f8fafc` | `#cbd5e1` | `#334155` | 1px solid, 12px radius, 18px title | Trust boundaries, subsystems, zones, phase rooms |

### Status Accents & Overlays (what state a node is *in*)

| Role / Overlay | Fill | Stroke | Width | Use For |
| --- | --- | --- | --- | --- |
| `changed` / `status_changed` | `#fff7ed` *(role)* / keep entity fill *(overlay)* | `#c2410c` | 3px | Newly added, modified, or primary focal element |
| `success` / `status_success` | `#f0fdf4` *(role)* / keep entity fill *(overlay)* | `#15803d` | 2px / 3px | Resolved, healthy, confirmed terminal path |
| `danger` / `status_danger` | `#fef2f2` *(role)* / keep entity fill *(overlay)* | `#b91c1c` | 2px / 3px | Failure path, dead-letter queue, alert, rejection |

**Overlay rule:** When a stateful entity (like a failing database or modified queue) needs a status signal, keep its entity shape/fill and apply the 3px status overlay border (`class: [store; status_danger]` in D2; `store` fill + `#b91c1c` 3px stroke in Excalidraw) plus a short text tag (`DLQ`, `FAIL`, `NEW`). Never rely on color alone.

### Connector Styles

| Connector | Stroke | Width | Dash | Use For |
| --- | --- | --- | --- | --- |
| `edge_default` | `#64748b` | 2px | solid | Synchronous calls, primary data flow |
| `edge_async` | `#64748b` | 2px | dashed | Async events, queue pub/sub, background writes |
| `edge_danger` | `#b91c1c` | 2px | dashed | Failure paths, retries exhausted, DLQ routing |
| `edge_accent` | `#c2410c` | 2.5px | solid | Highlighted primary path or escalation branch |
| `edge_success` | `#15803d` | 2px | solid | Verified resolution / happy-path confirmation |

## 2. Typography & Visual Hierarchy

Build hierarchy from size and whitespace rather than heavy bolding:
- **Diagram title:** 28px (`#1e293b`)
- **Subtitle / summary flow:** 15px (`#475569`)
- **Container / zone heading:** 18px (`#334155`)
- **Node label:** 16px (`#1e293b`, `bold: false` in D2 for crisp architectural typography; `Excalifont` / `fontFamily: 5` with `roughness: 1` by default in Excalidraw to preserve its classic hand-drawn whiteboard character, or `Nunito` / `fontFamily: 6` with `roughness: 0` when clean/non-sketch Excalidraw is requested)
- **Edge label:** 13px (`#475569`) — keep concise (1–4 words) so labels stay anchored cleanly to connectors
- **Evidence block (code/JSON):** 13px monospace (`Cascadia` / `fontFamily: 3` in Excalidraw; `font: mono` in D2) on `#1e293b` with `#e2e8f0` text

**Color restraint:** Use at most 4 accent colors in one diagram. Neutral containers + 2–3 entity accents + 1 emphasis/status accent reads cleanly; rainbows destroy scannability.

## 3. Diagram Taxonomy & Tie-Breakers

Pick the fewest diagrams that make the point. One clear lens beats three cluttered canvases:

- **Structure (what exists):** System architecture, C4 (context → container → component), deployment/infra topology, dependency/module graph → **D2**.
- **Behavior (what happens at runtime):** Multi-actor request chain → **D2 `sequence_diagram`**. Bounded entity lifecycle → **D2 state machine** (directed graph of states).
- **Boundaries & data:** Bounded-context map, API surface, data/ETL pipeline, event/pub-sub topology, blast-radius/failure mode → **D2** (or **Excalidraw** if explaining conceptually to non-implementers).
- **Data schema:** Entities, columns, PK/FK/unique constraints → **D2 `sql_table`**.
- **Conceptual / narrative:** Mental models, visual arguments, multi-zoom tutorials with embedded code/JSON/UI evidence, workshops, whiteboards → **Excalidraw**.

**Tie-breakers:**
- Branching driven by handoffs across actors → swimlane / zoned flow.
- Branching driven by one entity's bounded states → state machine.
- Need a diffable artifact that stays current with code → D2.
- Need bespoke spatial metaphor or human whiteboard editing → Excalidraw.

## 4. Universal Quality Gate

Before delivering any diagram, verify every item against the rendered PNG:
1. **Immediate 5-second takeaway:** Entry point, flow direction, and focal point are unmistakable.
2. **Real names & concrete evidence:** Actual service/queue/API names and real payload/schema samples where technical.
3. **Zero text clipping or overlap:** Every label fits comfortably with margin inside its node or clearly beside its edge.
4. **Clean routing:** No ambiguous crossings, no orphaned connectors, no drifting edge labels.
5. **Balanced composition:** Consistent spacing, clean trust/zone boundaries, legible at 1200px viewing width.
6. **Offline & portable deliverables:** Editable source, self-contained SVG (zero external URLs), visually inspected PNG.
