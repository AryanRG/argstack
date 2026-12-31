# Excalidraw Skeleton & Authoring Guide

Author new Excalidraw diagrams as compact `.excalidraw.skeleton.json` files and compile them with `scripts/render_excalidraw.mjs`. Excalidraw's own `convertToExcalidrawElements(..., { regenerateIds: false })` measures real Excalifont/Nunito/Cascadia font metrics, creates centered bound text elements, and computes accurate arrow bindings automatically—producing a standard, fully editable `.excalidraw` scene.

Default classic Excalidraw look: `roughness: 1`, `fontFamily: 5` (Excalifont) for titles, zones, nodes, and arrows, `fontFamily: 3` (Cascadia) for dark code/JSON evidence blocks, `fillStyle: "solid"`, `opacity: 100`. Switch to `roughness: 0` + `fontFamily: 6` (Nunito) if the user explicitly asks for a crisp non-sketch Excalidraw variant.

## Top-Level Skeleton Format

```json
{
  "mode": "skeleton",
  "appState": {
    "viewBackgroundColor": "#ffffff",
    "gridSize": 20
  },
  "skeleton": [
    ...elements in z-order (back to front)...
  ]
}
```

**Z-order rule:** Put background zone containers FIRST, then entity shapes and evidence cards, then free-floating text/headers, then arrows LAST so arrowheads sit cleanly above zone borders.

## Reusable Element Patterns

Pull exact colors from `palette.json` (same directory).

### 1. Free-Floating Title / Subtitle (No Box)
```json
{
  "id": "title",
  "type": "text",
  "x": 40,
  "y": 20,
  "text": "AI Support Resolution Platform",
  "fontSize": 28,
  "fontFamily": 5,
  "strokeColor": "#1e293b",
  "textAlign": "left"
}
```

### 2. Trust Boundary / Zone Container + Top-Left Label
Keep zone containers un-labeled (so the label does not center behind child nodes) and place a free-floating 16px header at `(x + 18, y + 14)`:
```json
{
  "id": "zone_edge",
  "type": "rectangle",
  "x": 40,
  "y": 100,
  "width": 280,
  "height": 420,
  "backgroundColor": "#f8fafc",
  "strokeColor": "#cbd5e1",
  "fillStyle": "solid",
  "strokeWidth": 1,
  "strokeStyle": "solid",
  "roughness": 1,
  "opacity": 100,
  "roundness": { "type": 3 }
},
{
  "id": "zone_edge_label",
  "type": "text",
  "x": 58,
  "y": 114,
  "text": "EDGE & IDENTITY",
  "fontSize": 16,
  "fontFamily": 5,
  "strokeColor": "#334155",
  "textAlign": "left"
}
```

### 3. Entity Node with Auto-Measured Label
```json
{
  "id": "node_gateway",
  "type": "rectangle",
  "x": 70,
  "y": 240,
  "width": 220,
  "height": 76,
  "backgroundColor": "#eff6ff",
  "strokeColor": "#2563eb",
  "fillStyle": "solid",
  "strokeWidth": 2,
  "strokeStyle": "solid",
  "roughness": 1,
  "opacity": 100,
  "roundness": { "type": 3 },
  "label": {
    "text": "API Gateway\nREST / OAuth2",
    "fontSize": 16,
    "fontFamily": 5,
    "strokeColor": "#1e293b",
    "textAlign": "center",
    "verticalAlign": "middle"
  }
}
```

**Sizing rule of thumb:** Give each labeled rectangle at least `width >= max_line_chars * 10 + 44` and `height >= lines * 24 + 28`. For diamonds (`type: "diamond"`), make them ~1.5× wider and taller than the text block so text never clips at the tapered corners.

### 4. Status Overlay on an Entity (Keep Entity Identity)
Example: Dead-Letter Queue (`store` teal fill `#f0fdfa`, `danger` 3px crimson border `#b91c1c`):
```json
{
  "id": "node_dlq",
  "type": "rectangle",
  "x": 1040,
  "y": 420,
  "width": 220,
  "height": 74,
  "backgroundColor": "#f0fdfa",
  "strokeColor": "#b91c1c",
  "fillStyle": "solid",
  "strokeWidth": 3,
  "strokeStyle": "solid",
  "roughness": 1,
  "opacity": 100,
  "roundness": { "type": 3 },
  "label": {
    "text": "Dead-Letter Queue\n[EXHAUSTED]",
    "fontSize": 15,
    "fontFamily": 5,
    "strokeColor": "#1e293b"
  }
}
```

### 5. Evidence Artifact (Dark Code / JSON Block)
Use a dark slate rectangle + left-aligned free-floating Cascadia (`fontFamily: 3`) monospace text inside it (left-aligned reads much cleaner for JSON/code than centered `label`):
```json
{
  "id": "evidence_box",
  "type": "rectangle",
  "x": 40,
  "y": 560,
  "width": 440,
  "height": 130,
  "backgroundColor": "#1e293b",
  "strokeColor": "#0f172a",
  "fillStyle": "solid",
  "strokeWidth": 2,
  "roughness": 1,
  "opacity": 100,
  "roundness": { "type": 3 }
},
{
  "id": "evidence_code",
  "type": "text",
  "x": 58,
  "y": 574,
  "text": "// Policy verdict payload\n{\n  \"ticket_id\": \"tkt_9041\",\n  \"confidence\": 0.91,\n  \"route\": \"auto_resolve\"\n}",
  "fontSize": 13,
  "fontFamily": 3,
  "strokeColor": "#e2e8f0",
  "textAlign": "left"
}
```

### 6. Bound Arrow (Straight or Routed)
Set `x`, `y` near the source edge and `start: { "id": "..." }`, `end: { "id": "..." }`. Excalidraw automatically binds both ends so dragging either box in Excalidraw keeps the arrow attached.

**Straight bound arrow:**
```json
{
  "id": "arr_gw_ticket",
  "type": "arrow",
  "x": 290,
  "y": 278,
  "width": 90,
  "height": 0,
  "strokeColor": "#64748b",
  "strokeWidth": 2,
  "strokeStyle": "solid",
  "roughness": 1,
  "endArrowhead": "arrow",
  "start": { "id": "node_gateway" },
  "end": { "id": "node_ticket" },
  "label": {
    "text": "POST /tickets",
    "fontSize": 13,
    "fontFamily": 5,
    "strokeColor": "#475569"
  }
}
```

**Multi-point routed arrow (retry loop or avoiding intervening nodes):**
Include `points` relative to `(x, y)` and place labels on straight segments—if an arrow's geometric midpoint lands on an elbow corner, use an adjacent free-floating text label or adjust segment lengths so the label rests cleanly on a straight leg:
```json
{
  "id": "arr_retry",
  "type": "arrow",
  "x": 800,
  "y": 316,
  "strokeColor": "#c2410c",
  "strokeWidth": 2,
  "strokeStyle": "dashed",
  "roughness": 1,
  "endArrowhead": "arrow",
  "points": [[0, 0], [0, 48], [-180, 48], [-180, 0]],
  "start": { "id": "node_eval" },
  "end": { "id": "node_orch" },
  "label": {
    "text": "Retry (max 2)",
    "fontSize": 13,
    "fontFamily": 5,
    "strokeColor": "#c2410c"
  }
}
```

### 7. Structural Lines & Timeline Markers
For timelines, trees, or dividers, prefer thin `line` elements + 12px `ellipse` dots + free-floating text over boxes:
- `type: "line"`, `points: [[0, 0], [0, 240]]`, `strokeColor: "#cbd5e1"`, `strokeWidth": 2`, `roughness: 1`
- `type: "ellipse"`, `width: 12`, `height: 12`, `backgroundColor: "#2563eb"`, `strokeColor: "#2563eb"`, `roughness: 1`

## Editing Existing `.excalidraw` Scenes

Once a `.excalidraw` file exists (and especially if a human has moved nodes in Excalidraw):
- Edit the `.excalidraw` JSON directly—do not re-compile from a skeleton.
- Remember that bound text elements live as separate `type: "text"` items with `"containerId": "<shapeId>"` and must stay listed in the parent shape's `"boundElements": [{"id": "<textId>", "type": "text"}]`.
- Re-run `node scripts/render_excalidraw.mjs <file>.excalidraw --verify-editable` after every edit and visually inspect the updated PNG.
