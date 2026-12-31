#!/usr/bin/env node
/**
 * Pre-flight structural validator for Excalidraw scenes (.excalidraw)
 * and Excalidraw skeletons (.excalidraw.skeleton.json).
 *
 * Fails (exit 1) on broken JSON, schema issues, duplicate IDs, non-finite
 * geometry, dangling element references, or missing/remote image assets.
 *
 * Warns (exit 0) on likely layout problems (unintentional sibling overlaps,
 * unbound arrows, extreme aspect ratio) while excluding intentional nesting,
 * bound text, arrow labels, grouped illustrations, frames, and deleted items.
 */

import fs from "node:fs";
import path from "node:path";

const args = process.argv.slice(2);
const strict = args.includes("--strict");
const inputArg = args.find((a) => !a.startsWith("-"));

if (!inputArg) {
  console.error("Usage: node validate_excalidraw.mjs [--strict] <file.excalidraw | file.skeleton.json>");
  process.exit(2);
}

const filePath = path.resolve(inputArg);
if (!fs.existsSync(filePath)) {
  console.error(`ERROR: File not found: ${filePath}`);
  process.exit(2);
}

let data;
try {
  data = JSON.parse(fs.readFileSync(filePath, "utf8"));
} catch (err) {
  console.error(`FAIL: Invalid JSON: ${err.message}`);
  process.exit(1);
}

const errors = [];
const warnings = [];

const isSkeleton =
  Array.isArray(data) ||
  data.mode === "skeleton" ||
  Array.isArray(data.skeleton) ||
  filePath.endsWith(".skeleton.json");

const elements = Array.isArray(data)
  ? data
  : isSkeleton
    ? data.skeleton || data.elements
    : data.elements;

if (!isSkeleton && data.type !== "excalidraw") {
  errors.push(`Expected root type "excalidraw", got ${JSON.stringify(data.type)}`);
}
if (!Array.isArray(elements)) {
  errors.push("Missing elements array (expected `elements` or `skeleton` array)");
} else if (elements.length === 0) {
  errors.push("Elements array is empty");
}

if (errors.length > 0) {
  for (const e of errors) console.error(`FAIL: ${e}`);
  process.exit(1);
}

const active = elements.filter((e) => e && !e.isDeleted);
const byId = new Map();

const checkFinite = (val, label) => {
  if (val !== undefined && (typeof val !== "number" || !Number.isFinite(val))) {
    errors.push(`Non-finite numeric value at ${label}: ${val}`);
  }
};

// 1. Identity & geometry checks
for (let i = 0; i < elements.length; i++) {
  const el = elements[i];
  if (!el || typeof el !== "object") {
    errors.push(`Element[${i}] is not an object`);
    continue;
  }
  if (!el.type || typeof el.type !== "string") {
    errors.push(`Element[${i}] missing valid string type`);
  }
  if (el.id !== undefined) {
    if (typeof el.id !== "string" || !el.id.trim()) {
      errors.push(`Element[${i}] has empty/invalid id`);
    } else if (byId.has(el.id)) {
      errors.push(`Duplicate element id: "${el.id}"`);
    } else {
      byId.set(el.id, el);
    }
  } else if (!isSkeleton) {
    errors.push(`Element[${i}] (${el.type}) missing required id`);
  }

  checkFinite(el.x, `${el.id || i}.x`);
  checkFinite(el.y, `${el.id || i}.y`);
  checkFinite(el.width, `${el.id || i}.width`);
  checkFinite(el.height, `${el.id || i}.height`);

  if (Array.isArray(el.points)) {
    for (let pi = 0; pi < el.points.length; pi++) {
      const pt = el.points[pi];
      if (!Array.isArray(pt) || pt.length < 2 || !Number.isFinite(pt[0]) || !Number.isFinite(pt[1])) {
        errors.push(`Invalid point at ${el.id || i}.points[${pi}]`);
      }
    }
  }

  if (el.type === "image") {
    const files = (!Array.isArray(data) && data.files) || {};
    if (!el.fileId || !files[el.fileId]) {
      errors.push(`Image element "${el.id || i}" references missing fileId "${el.fileId}"`);
    } else {
      const url = files[el.fileId]?.dataURL || "";
      if (/^https?:\/\//i.test(url)) {
        errors.push(`Image element "${el.id || i}" uses remote HTTP URL instead of embedded data URL`);
      }
    }
  }
}

// 2. Reference integrity checks
for (const el of active) {
  const tag = el.id || el.type;
  if (el.containerId && !byId.has(el.containerId)) {
    errors.push(`Element "${tag}" references missing containerId "${el.containerId}"`);
  }
  if (el.frameId && !byId.has(el.frameId)) {
    errors.push(`Element "${tag}" references missing frameId "${el.frameId}"`);
  }
  if (Array.isArray(el.boundElements)) {
    for (const b of el.boundElements) {
      if (!b || !b.id || !byId.has(b.id)) {
        warnings.push(`Element "${tag}" boundElements has stale reference "${b?.id}"`);
      }
    }
  }
  if (el.type === "arrow") {
    const sId = el.startBinding?.elementId || el.start?.id;
    const eId = el.endBinding?.elementId || el.end?.id;
    if (sId && !byId.has(sId)) {
      errors.push(`Arrow "${tag}" start references missing element "${sId}"`);
    }
    if (eId && !byId.has(eId)) {
      errors.push(`Arrow "${tag}" end references missing element "${eId}"`);
    }
    if (!sId && !eId && !Array.isArray(el.points)) {
      warnings.push(`Arrow "${tag}" has neither bindings nor explicit points`);
    } else if (!sId || !eId) {
      warnings.push(`Arrow "${tag}" is unbound on ${!sId && !eId ? "both ends" : !sId ? "start" : "end"}`);
    }
  }
}

// 3. Layout warnings (non-fatal)
const shapeTypes = new Set(["rectangle", "ellipse", "diamond"]);
const bboxOf = (el) => {
  const x = el.x ?? 0;
  const y = el.y ?? 0;
  const w = Math.abs(el.width ?? 0);
  const h = Math.abs(el.height ?? 0);
  const x1 = el.width < 0 ? x + el.width : x;
  const y1 = el.height < 0 ? y + el.height : y;
  return { x1, y1, x2: x1 + w, y2: y1 + h, area: w * h };
};

const contains = (outer, inner, margin = 4) =>
  outer.x1 - margin <= inner.x1 &&
  outer.y1 - margin <= inner.y1 &&
  outer.x2 + margin >= inner.x2 &&
  outer.y2 + margin >= inner.y2;

const shapes = active.filter((el) => shapeTypes.has(el.type) && (el.width ?? 0) > 24 && (el.height ?? 0) > 24);
for (let i = 0; i < shapes.length; i++) {
  const a = shapes[i];
  const ba = bboxOf(a);
  const groupsA = new Set(a.groupIds || []);
  for (let j = i + 1; j < shapes.length; j++) {
    const b = shapes[j];
    if ((b.groupIds || []).some((g) => groupsA.has(g))) continue; // grouped illustration
    const bb = bboxOf(b);
    // Deliberate containment (e.g., background section / zone box containing child nodes)
    if (contains(ba, bb) || contains(bb, ba)) continue;
    const ox = Math.min(ba.x2, bb.x2) - Math.max(ba.x1, bb.x1);
    const oy = Math.min(ba.y2, bb.y2) - Math.max(ba.y1, bb.y1);
    if (ox > 4 && oy > 4) {
      warnings.push(
        `Partial overlap (${Math.round(ox)}x${Math.round(oy)}px) between "${a.id || i}" and "${b.id || j}"`
      );
    }
  }
}

// Canvas bounds check
let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
for (const el of active) {
  if ((el.type === "arrow" || el.type === "line") && Array.isArray(el.points)) {
    for (const [px, py] of el.points) {
      minX = Math.min(minX, (el.x ?? 0) + px);
      minY = Math.min(minY, (el.y ?? 0) + py);
      maxX = Math.max(maxX, (el.x ?? 0) + px);
      maxY = Math.max(maxY, (el.y ?? 0) + py);
    }
  } else if (typeof el.x === "number" && typeof el.y === "number") {
    const b = bboxOf(el);
    minX = Math.min(minX, b.x1);
    minY = Math.min(minY, b.y1);
    maxX = Math.max(maxX, b.x2);
    maxY = Math.max(maxY, b.y2);
  }
}
if (Number.isFinite(minX) && maxX > minX && maxY > minY) {
  const w = maxX - minX;
  const h = maxY - minY;
  const aspect = Math.max(w / h, h / w);
  if (aspect > 4.0) {
    warnings.push(`Extreme canvas aspect ratio (${Math.round(w)}x${Math.round(h)}, ${aspect.toFixed(1)}:1)`);
  }
}

for (const e of errors) console.error(`FAIL: ${e}`);
for (const w of warnings) console.warn(`WARN: ${w}`);

if (errors.length > 0 || (strict && warnings.length > 0)) {
  process.exit(1);
}

console.log(
  `OK: ${isSkeleton ? "skeleton" : "scene"} valid (${active.length} active elements, ${warnings.length} warning(s))`
);
