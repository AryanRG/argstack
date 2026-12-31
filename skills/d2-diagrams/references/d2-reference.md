# D2 Reference (Verified for D2 v0.12.1)

Quick syntax, layout, and troubleshooting reference for `d2-diagrams`.

## Layout Engines (All Built-in Since D2 v0.9.0)

| Engine | Flag | Best For |
| --- | --- | --- |
| **TALA** *(default in `render.py`)* | `--layout=tala` | Software architectures, nested containers, orthogonal routing, per-container `direction`. Re-roll layouts with `--seed N`. |
| **ELK** | `--layout=elk` | Strict layered pipelines, deterministic left-to-right data flows, wide DAGs. |
| **Dagre** *(raw CLI default)* | `--layout=dagre` | Simple compact flowcharts and small graphs. |

## Core Syntax & Patterns

### Shapes
```d2
rect: "Service" { shape: rectangle }
db: "PostgreSQL" { shape: cylinder }
q: "Event Queue" { shape: queue }
dec: "Confidence >= 0.85?" { shape: diamond }
ext: "Identity Provider" { shape: cloud }
user: "Customer" { shape: person }
doc: "Audit Log" { shape: page }
```

### Nested Containers & Cross-Container Edges
```d2
direction: right

edge: "Edge Layer" {
  class: container
  gw: "API Gateway" { class: service }
}

data: "Data Layer" {
  class: container
  pg: "Postgres" { shape: cylinder; class: store }
}

edge.gw -> data.pg: "SQL" { class: edge_default }
```

### Applying Entity + Status Overlays
D2 supports multiple classes on one node; later classes override matching properties while preserving earlier ones:
```d2
dlq: "Dead-Letter Queue" {
  shape: queue
  class: [store; status_danger]
}
```

### Code / Evidence Blocks (Dark Monospace Card)
Avoid `|json ... |` when styling a dark custom evidence card: D2's built-in code syntax highlighter overrides `style.fill` with a light background while keeping your light `font-color`, making text unreadable. Use a plain quoted multiline string with `class: evidence` (`font: mono`, `#1e293b` fill, `#e2e8f0` text) instead:
```d2
evidence: "EVIDENCE: VERDICT PAYLOAD\n{\n  \"ticket_id\": \"tkt_9041\",\n  \"confidence\": 0.91,\n  \"route\": \"auto_resolve\"\n}" {
  class: evidence
  style.text-transform: none
}
```
Note: Avoid literal `$` inside block strings or quoted labels because D2 treats `$` as a variable substitution sigil.

### Sequence Diagram
```d2
shape: sequence_diagram
client: "Client" { class: actor }
api: "Ticket API" { class: service }
llm: "Model Gateway" { class: ai }

client -> api: "POST /tickets"
api -> llm: "synthesize(context)"
llm -> api: "draft + confidence"
api -> client: "202 Accepted"
```

### SQL Table / ERD
```d2
tickets: {
  shape: sql_table
  id: uuid { constraint: primary_key }
  customer_id: uuid { constraint: foreign_key }
  status: text
  confidence: numeric
}

audit_events: {
  shape: sql_table
  id: bigserial { constraint: primary_key }
  ticket_id: uuid { constraint: foreign_key }
  payload: jsonb
}

audit_events.ticket_id -> tickets.id
```

### Positioning Titles & Legends (`near:`)
```d2
title: |md
  # Support Resolution Platform
| {
  near: top-center
  shape: text
  style: {
    font-size: 28
    font-color: "#1e293b"
    bold: false
  }
}
```
Valid `near:` anchors include `top-left`, `top-center`, `top-right`, `bottom-left`, `bottom-center`, `bottom-right`, `center-left`, `center-right`.

### Multi-Board Sources (`layers`, `scenarios`, `steps`)
```d2
layers: {
  overview: { ... }
  failure_path: { ... }
}
```
`render.py` outputs `<name>/` (one SVG per board) and `<name>-preview/` (one PNG per board). Inspect every board's PNG.

## Common Syntax Traps

1. **Reserved keywords:** `layers`, `scenarios`, and `steps` cannot be used as node keys anywhere (even nested inside containers). Rename to `tiers`, `cases`, `stages`.
2. **Literal `$` in labels:** Throws `substitutions must begin on {`. Reword (`USD` instead of `$`) or escape.
3. **Connecting labels instead of keys:** `api: "API Gateway"` followed by `"API Gateway" -> db` silently creates a second box. Always connect `api -> db`.
4. **Unquoted `#` or `;`:** `#` starts a comment and `;` splits statements without compile errors. Always quote labels with punctuation.
5. **Silent undefined classes:** `d2 validate` ignores `class: typo`. Always run `render.py` (which lints class names before compiling).
6. **Unstyled containers:** Always apply `class: container` to grouping boxes so D2's saturated default blue does not hijack the visual hierarchy.

## Theme IDs (D2 v0.12.1 `d2 themes`)

Light themes:
- `0` Neutral Default *(recommended with custom `classes:`)*
- `1` Neutral Grey
- `3` Flagship Terrastruct
- `4` Cool Classics
- `8` Colorblind Clear
- `100` Vanilla Nitro Cola · `101` Orange Creamsicle · `103` Earth Tones · `104` Everglade Green
- `300` Terminal · `301` Terminal Grayscale · `302` Origami · `303` C4

Dark themes:
- `200` Dark Mauve · `201` Dark Flagship Terrastruct

Note: Light pastel `classes:` fills override dark themes. If a dark-mode diagram is explicitly requested, author a dedicated dark palette and inspect the dark render separately rather than passing `--dark-theme` blindly.
