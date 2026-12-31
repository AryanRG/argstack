#!/usr/bin/env node
/**
 * 100% offline Excalidraw compiler & renderer.
 *
 * Accepts either:
 *   1. An Excalidraw skeleton JSON (*.skeleton.json or { mode: "skeleton", skeleton: [...] }):
 *      - Preloads local Excalifont / Nunito / Cascadia WOFF2 fonts
 *      - Runs convertToExcalidrawElements(..., { regenerateIds: false }) to measure real text & bind arrows
 *      - Writes a clean, fully editable .excalidraw file
 *      - Exports crisp offline .svg (valid XML via XMLSerializer, zero external resource loaders)
 *      - Screenshots the exact delivered .svg to a high-DPI .png
 *   2. An existing .excalidraw scene:
 *      - Never overwrites the .excalidraw source
 *      - Exports .svg and screenshots the delivered .svg to .png
 *
 * Usage:
 *   node render_excalidraw.mjs <input.excalidraw | input.skeleton.json> [options]
 */

import crypto from "node:crypto";
import fs from "node:fs";
import { createRequire } from "node:module";
import os from "node:os";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const __filename = fileURLToPath(import.meta.url);
const SCRIPT_DIR = path.dirname(__filename);
const SKILL_DIR = path.resolve(SCRIPT_DIR, "..");
const RUNTIME_SRC = path.join(SKILL_DIR, "runtime");
const LOCKFILE = path.join(RUNTIME_SRC, "package-lock.json");

function parseArgs(argv) {
  const opts = {
    input: null,
    svg: null,
    png: null,
    scene: null,
    scale: 2,
    pad: 24,
    maxDim: 3840,
    maxPixels: 16_000_000,
    crop: null,
    cropOut: null,
    skipValidate: false,
    verifyEditable: false,
  };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "--svg") opts.svg = argv[++i];
    else if (a === "--png") opts.png = argv[++i];
    else if (a === "--scene") opts.scene = argv[++i];
    else if (a === "--scale") opts.scale = Number(argv[++i]);
    else if (a === "--pad") opts.pad = Number(argv[++i]);
    else if (a === "--max-dim") opts.maxDim = Number(argv[++i]);
    else if (a === "--max-pixels") opts.maxPixels = Number(argv[++i]);
    else if (a === "--crop") opts.crop = argv[++i];
    else if (a === "--crop-out") opts.cropOut = argv[++i];
    else if (a === "--skip-validate") opts.skipValidate = true;
    else if (a === "--verify-editable") opts.verifyEditable = true;
    else if (a === "-h" || a === "--help") {
      console.log("Usage: node render_excalidraw.mjs <input.excalidraw|input.skeleton.json> [--svg p] [--png p] [--scene p] [--scale 2] [--pad 24] [--max-dim 3840] [--max-pixels 16000000] [--crop x,y,w,h --crop-out p] [--verify-editable]");
      process.exit(0);
    } else if (a.startsWith("-")) {
      console.error(`ERROR: Unknown option: ${a}`);
      process.exit(2);
    } else if (!opts.input) {
      opts.input = a;
    } else {
      console.error(`ERROR: Unexpected argument: ${a}`);
      process.exit(2);
    }
  }
  if (!opts.input) {
    console.error("ERROR: Input file required.");
    process.exit(2);
  }
  return opts;
}

function normalizedPlatformTag() {
  const osTag = process.platform; // darwin, linux, win32
  const rawArch = os.arch();
  const archTag = rawArch === "aarch64" ? "arm64" : rawArch === "x86_64" ? "x64" : rawArch;
  return `${osTag}-${archTag}`;
}

function resolveRuntimeDir() {
  const tag = normalizedPlatformTag();
  const hash = crypto.createHash("sha256").update(fs.readFileSync(LOCKFILE)).digest("hex").slice(0, 16);
  const cacheBase = path.join(process.env.XDG_CACHE_HOME || path.join(os.homedir(), ".cache"), "diagramming-skill", "excalidraw-runtime");
  const dir = path.join(cacheBase, `${tag}-${hash}`);
  if (fs.existsSync(path.join(dir, ".ready"))) return dir;
  console.error(`ERROR: Excalidraw offline runtime not installed for ${tag}.\nRun: bash "${path.join(SCRIPT_DIR, "setup.sh")}"`);
  process.exit(3);
}

function detectBrowser() {
  if (process.env.EXCALIDRAW_BROWSER_PATH && fs.existsSync(process.env.EXCALIDRAW_BROWSER_PATH)) {
    return process.env.EXCALIDRAW_BROWSER_PATH;
  }
  const home = os.homedir();
  const semverDesc = (a, b) => {
    const pa = a.match(/\d+/g)?.map(Number) || [0];
    const pb = b.match(/\d+/g)?.map(Number) || [0];
    for (let i = 0; i < Math.max(pa.length, pb.length); i++) {
      const d = (pb[i] || 0) - (pa[i] || 0);
      if (d !== 0) return d;
    }
    return b.localeCompare(a);
  };
  const candidates = [];
  for (const archDir of ["mac-arm64", "mac-x64", "linux64"]) {
    const base = path.join(home, ".t3/tools/chrome-headless-shell", archDir);
    if (fs.existsSync(base)) {
      for (const ver of fs.readdirSync(base).sort(semverDesc)) {
        candidates.push(path.join(base, ver, "chrome-headless-shell"));
      }
    }
  }
  for (const pwBase of [path.join(home, "Library/Caches/ms-playwright"), path.join(home, ".cache/ms-playwright")]) {
    if (fs.existsSync(pwBase)) {
      const dirs = fs.readdirSync(pwBase).filter((d) => d.startsWith("chromium_headless_shell-")).sort(semverDesc);
      for (const d of dirs) {
        for (const sub of ["chrome-headless-shell-mac-arm64", "chrome-headless-shell-mac-x64", "chrome-mac", "chrome-linux"]) {
          candidates.push(path.join(pwBase, d, sub, "chrome-headless-shell"));
        }
      }
    }
  }
  candidates.push(
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
  );
  for (const c of candidates) {
    try {
      fs.accessSync(c, fs.constants.X_OK);
      return c;
    } catch {}
  }
  console.error("ERROR: No local Chrome/Chromium binary found. Install Google Chrome or set EXCALIDRAW_BROWSER_PATH.");
  process.exit(3);
}

function buildFontFaceCss(fontsDir) {
  const rules = [];
  const addDir = (family, subDir) => {
    const dir = path.join(fontsDir, subDir);
    if (!fs.existsSync(dir)) return;
    for (const f of fs.readdirSync(dir).sort()) {
      if (!f.endsWith(".woff2")) continue;
      rules.push(`@font-face { font-family: "${family}"; src: url("http://excalidraw.local/fonts/${subDir}/${f}") format("woff2"); font-weight: 400; font-style: normal; font-display: block; }`);
    }
  };
  addDir("Nunito", "Nunito");
  addDir("Cascadia", "Cascadia");
  addDir("Excalifont", "Excalifont");
  addDir("Assistant", "Assistant");
  return rules.join("\n");
}

function atomicWrite(targetPath, content) {
  const dir = path.dirname(targetPath);
  fs.mkdirSync(dir, { recursive: true });
  const tmp = path.join(dir, `.${path.basename(targetPath)}.tmp.${process.pid}.${Date.now()}`);
  fs.writeFileSync(tmp, content);
  fs.renameSync(tmp, targetPath);
}

function stripExt(p) {
  if (p.endsWith(".excalidraw.skeleton.json")) return p.slice(0, -".excalidraw.skeleton.json".length);
  if (p.endsWith(".skeleton.json")) return p.slice(0, -".skeleton.json".length);
  if (p.endsWith(".excalidraw")) return p.slice(0, -".excalidraw".length);
  return p.replace(/\.[^.]+$/, "");
}

function computeSafeRasterScale(cssW, cssH, targetScale, maxDim, maxPixels) {
  const limitDim = Math.min(maxDim / cssW, maxDim / cssH);
  const limitArea = Math.sqrt(maxPixels / (cssW * cssH));
  const raw = Math.min(targetScale, limitDim, limitArea);
  const scale = Math.floor(raw * 100) / 100;
  if (!(scale >= 0.1)) {
    throw new Error(
      `Canvas ${cssW}x${cssH} CSS px exceeds raster limits (maxDim=${maxDim}, maxPixels=${maxPixels}) even at scale < 0.1`
    );
  }
  const pngW = Math.ceil(cssW * scale);
  const pngH = Math.ceil(cssH * scale);
  if (pngW > maxDim || pngH > maxDim || pngW * pngH > maxPixels) {
    // Nudge down by 0.01 if ceiling pushed a pixel over the cap
    const nudged = Math.floor((scale - 0.01) * 100) / 100;
    const nw = Math.ceil(cssW * nudged);
    const nh = Math.ceil(cssH * nudged);
    if (nudged < 0.1 || nw > maxDim || nh > maxDim || nw * nh > maxPixels) {
      throw new Error(
        `Canvas ${cssW}x${cssH} CSS px cannot satisfy raster caps (maxDim=${maxDim}, maxPixels=${maxPixels})`
      );
    }
    return { scale: nudged, pngW: nw, pngH: nh };
  }
  return { scale, pngW, pngH };
}

function verifySceneEditability(elements, skeletonInput) {
  const active = (elements || []).filter((e) => e && !e.isDeleted);
  const byId = new Map(active.map((e) => [e.id, e]));
  const problems = [];

  const checkBinding = (arrow, side, binding) => {
    if (!binding) return;
    const target = byId.get(binding.elementId);
    if (!target) {
      problems.push(`Arrow "${arrow.id}" ${side}Binding targets missing/deleted element "${binding.elementId}"`);
      return;
    }
    const recip = Array.isArray(target.boundElements) && target.boundElements.some((b) => b && b.id === arrow.id);
    if (!recip) {
      problems.push(`Arrow "${arrow.id}" ${side}Binding to "${target.id}" lacks reciprocal boundElements entry`);
    }
  };

  for (const el of active) {
    if (el.type !== "arrow") continue;
    checkBinding(el, "start", el.startBinding);
    checkBinding(el, "end", el.endBinding);
    // Enforce in BOTH skeleton and scene mode: completely unbound arrows fail
    // (one-sided callout arrows bound on at least one active endpoint are permitted).
    if (!el.startBinding && !el.endBinding) {
      problems.push(`Arrow "${el.id}" is completely unbound on both ends`);
    }
  }

  if (Array.isArray(skeletonInput)) {
    for (const sk of skeletonInput) {
      if (!sk || sk.type !== "arrow" || sk.isDeleted) continue;
      const compiled = byId.get(sk.id);
      if (!compiled) {
        problems.push(`Skeleton arrow "${sk.id}" missing from compiled scene`);
        continue;
      }
      if (sk.start?.id && compiled.startBinding?.elementId !== sk.start.id) {
        problems.push(`Skeleton arrow "${sk.id}" failed to bind start to "${sk.start.id}"`);
      }
      if (sk.end?.id && compiled.endBinding?.elementId !== sk.end.id) {
        problems.push(`Skeleton arrow "${sk.id}" failed to bind end to "${sk.end.id}"`);
      }
    }
  }

  if (problems.length > 0) {
    console.error("ERROR: --verify-editable failed:\n  - " + problems.join("\n  - "));
    process.exit(1);
  }
}

const MIME = {
  ".html": "text/html; charset=utf-8",
  ".js": "application/javascript; charset=utf-8",
  ".mjs": "application/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".woff2": "font/woff2",
  ".wasm": "application/wasm",
  ".svg": "image/svg+xml",
  ".json": "application/json",
};

async function main() {
  const opts = parseArgs(process.argv.slice(2));
  const inputPath = path.resolve(opts.input);
  if (!fs.existsSync(inputPath)) {
    console.error(`ERROR: Input file not found: ${inputPath}`);
    process.exit(2);
  }

  if (!opts.skipValidate) {
    const val = spawnSync(process.execPath, [path.join(SCRIPT_DIR, "validate_excalidraw.mjs"), inputPath], {
      encoding: "utf8",
    });
    if (val.stderr) process.stderr.write(val.stderr);
    if (val.status !== 0) {
      process.exit(val.status || 1);
    }
  }

  const rawData = JSON.parse(fs.readFileSync(inputPath, "utf8"));
  const isSkeleton =
    Array.isArray(rawData) ||
    rawData.mode === "skeleton" ||
    Array.isArray(rawData.skeleton) ||
    inputPath.endsWith(".skeleton.json");

  const skeletonElements = isSkeleton
    ? Array.isArray(rawData)
      ? rawData
      : rawData.skeleton || rawData.elements
    : null;

  const stem = stripExt(inputPath);
  const outSvg = path.resolve(opts.svg || `${stem}.svg`);
  const outPng = path.resolve(opts.png || `${stem}.png`);
  const outScene = isSkeleton ? path.resolve(opts.scene || `${stem}.excalidraw`) : inputPath;

  const runtimeDir = resolveRuntimeDir();
  const browserPath = detectBrowser();
  const req = createRequire(path.join(runtimeDir, "package.json"));
  const { chromium } = req("playwright-core");

  const bundleDir = path.join(runtimeDir, "bundle");
  const fontsDir = path.join(runtimeDir, "node_modules/@excalidraw/excalidraw/dist/prod/fonts");
  const fontCss = buildFontFaceCss(fontsDir);

  const browser = await chromium.launch({
    executablePath: browserPath,
    headless: true,
    args: ["--no-sandbox", "--disable-gpu"],
  });

  try {
    const context = await browser.newContext({ viewport: { width: 1600, height: 1000 }, deviceScaleFactor: 1 });
    const blockedUrls = [];
    const missingLocalUrls = [];
    let deliveredSvgXml = "";

    await context.route("**/*", async (route) => {
      const url = route.request().url();
      if (url.startsWith("data:") || url.startsWith("blob:")) {
        return route.continue();
      }
      if (!url.startsWith("http://excalidraw.local/")) {
        blockedUrls.push(url);
        return route.abort("blockedbyclient");
      }
      const rel = decodeURIComponent(new URL(url).pathname).replace(/^\/+/, "");
      if (rel === "" || rel === "index.html") {
        return route.fulfill({
          status: 200,
          contentType: "text/html; charset=utf-8",
          body: `<!doctype html><html><head><meta charset="utf-8"><style>${fontCss}</style><script>window.EXCALIDRAW_ASSET_PATH="http://excalidraw.local/";</script></head><body style="margin:0;background:#ffffff"><div id="root"></div></body></html>`,
        });
      }
      let fp = null;
      if (rel.startsWith("bundle/")) {
        fp = path.join(bundleDir, rel.slice("bundle/".length));
      } else if (rel.startsWith("fonts/")) {
        fp = path.join(fontsDir, rel.slice("fonts/".length));
      } else {
        const directFont = path.join(fontsDir, rel);
        const directBundle = path.join(bundleDir, rel);
        if (fs.existsSync(directFont) && fs.statSync(directFont).isFile()) fp = directFont;
        else if (fs.existsSync(directBundle) && fs.statSync(directBundle).isFile()) fp = directBundle;
      }
      if (!fp || !fs.existsSync(fp) || !fs.statSync(fp).isFile()) {
        missingLocalUrls.push(url);
        return route.fulfill({ status: 404, body: "Not found" });
      }
      const ext = path.extname(fp);
      return route.fulfill({
        status: 200,
        contentType: MIME[ext] || "application/octet-stream",
        headers: { "Access-Control-Allow-Origin": "*" },
        body: fs.readFileSync(fp),
      });
    });

    const page = await context.newPage();
    const pageErrors = [];
    page.on("pageerror", (err) => pageErrors.push(String(err)));

    await page.goto("http://excalidraw.local/index.html", { waitUntil: "domcontentloaded" });

    const payload = {
      isSkeleton,
      elements: isSkeleton ? skeletonElements : rawData.elements,
      appState: (!Array.isArray(rawData) && rawData.appState) || {},
      files: (!Array.isArray(rawData) && rawData.files) || {},
      pad: opts.pad,
    };

    const result = await page.evaluate(async (p) => {
      await Promise.all([
        document.fonts.load('16px "Excalifont"'),
        document.fonts.load('16px "Nunito"'),
        document.fonts.load('13px "Cascadia"'),
      ]);
      await document.fonts.ready;
      const loadedFamilies = [...new Set([...document.fonts].filter((f) => f.status === "loaded").map((f) => f.family.replace(/^"|"$/g, "")))];

      const mod = await import("http://excalidraw.local/bundle/entry.js");
      let elements = p.elements;
      if (p.isSkeleton) {
        elements = mod.convertToExcalidrawElements(p.elements, { regenerateIds: false });
      }

      const appState = {
        viewBackgroundColor: p.appState.viewBackgroundColor || "#ffffff",
        gridSize: p.appState.gridSize ?? 20,
        exportBackground: true,
        exportWithDarkMode: false,
      };

      const svg = await mod.exportToSvg({
        elements,
        appState,
        files: p.files,
        exportPadding: p.pad,
      });

      const vb = (svg.getAttribute("viewBox") || "").trim().split(/\s+/).map(Number);
      const cssWidth = vb.length === 4 && vb[2] > 0 ? vb[2] : Number(svg.getAttribute("width")) || 800;
      const cssHeight = vb.length === 4 && vb[3] > 0 ? vb[3] : Number(svg.getAttribute("height")) || 600;
      svg.setAttribute("width", String(cssWidth));
      svg.setAttribute("height", String(cssHeight));

      // Inspect ONLY external resource-loading elements/styles (not text labels or <a href> hyperlinks)
      const externalResources = [];
      for (const el of svg.querySelectorAll("image, use, feImage, script")) {
        for (const attr of ["href", "xlink:href", "src"]) {
          const val = el.getAttribute(attr);
          if (val && /^https?:\/\//i.test(val.trim())) {
            externalResources.push(`${el.tagName}@${attr}=${val}`);
          }
        }
      }
      for (const styleEl of svg.querySelectorAll("style")) {
        const css = styleEl.textContent || "";
        for (const m of css.matchAll(/url\(\s*['"]?(https?:\/\/[^)'"\s]+)['"]?\s*\)/gi)) {
          externalResources.push(`style:url(${m[1]})`);
        }
        for (const m of css.matchAll(/@import\s+(?:url\()?['"]?(https?:\/\/[^)'"\s;]+)['"]?\)?/gi)) {
          externalResources.push(`style:@import(${m[1]})`);
        }
      }

      // Use XMLSerializer so strict XML entities (e.g. \u00a0 instead of &nbsp;) remain valid XML
      const svgXml = new XMLSerializer().serializeToString(svg);

      return {
        elements,
        appState: { viewBackgroundColor: appState.viewBackgroundColor, gridSize: appState.gridSize },
        files: p.files,
        svgXml,
        cssWidth,
        cssHeight,
        loadedFamilies,
        externalResources,
      };
    }, payload);

    if (pageErrors.length > 0) {
      console.error("ERROR: Page exception(s) during Excalidraw render:\n" + pageErrors.join("\n"));
      process.exit(1);
    }
    if (blockedUrls.length > 0) {
      console.error("ERROR: Offline guarantee violated — blocked external request(s):\n" + blockedUrls.join("\n"));
      process.exit(1);
    }
    if (missingLocalUrls.length > 0) {
      console.error("ERROR: Missing local runtime asset(s):\n" + missingLocalUrls.join("\n"));
      process.exit(1);
    }
    if (result.externalResources.length > 0) {
      console.error("ERROR: Exported SVG references external resource(s):\n" + result.externalResources.join("\n"));
      process.exit(1);
    }

    // Verify editability IN-MEMORY before writing any output or creating temp files
    if (opts.verifyEditable) {
      verifySceneEditability(result.elements, skeletonElements);
    }

    // Validate raster dimensions BEFORE writing outputs or opening the raster viewport
    const cssW = Math.ceil(result.cssWidth);
    const cssH = Math.ceil(result.cssHeight);
    let raster;
    try {
      raster = computeSafeRasterScale(cssW, cssH, opts.scale, opts.maxDim, opts.maxPixels);
    } catch (err) {
      console.error(`ERROR: ${err.message}`);
      process.exit(1);
    }

    // Stage PNG screenshot of the exact delivered SVG before committing outputs
    deliveredSvgXml = result.svgXml;
    const pngContext = await browser.newContext({
      viewport: { width: Math.max(cssW, 100), height: Math.max(cssH, 100) },
      deviceScaleFactor: raster.scale,
    });
    await pngContext.route("**/*", async (route) => {
      const url = route.request().url();
      if (url === "http://excalidraw.local/preview.html") {
        return route.fulfill({
          status: 200,
          contentType: "text/html; charset=utf-8",
          body: `<!doctype html><html><head><meta charset="utf-8"><style>*{margin:0;padding:0;box-sizing:border-box}html,body{background:#ffffff;overflow:hidden}#preview{display:inline-block}#preview svg{display:block}</style></head><body><div id="preview">${deliveredSvgXml}</div></body></html>`,
        });
      }
      if (url.startsWith("data:") || url.startsWith("blob:")) return route.continue();
      blockedUrls.push(url);
      return route.abort("blockedbyclient");
    });

    let tmpPng = null;
    let tmpCrop = null;
    let cropOut = null;
    let cropReport = null;
    let committed = false;
    try {
      const pngPage = await pngContext.newPage();
      await pngPage.goto("http://excalidraw.local/preview.html", { waitUntil: "load" });
      await pngPage.evaluate(() => document.fonts.ready);

      const svgEl = await pngPage.$("#preview svg");
      if (!svgEl) {
        console.error("ERROR: Failed to mount delivered SVG for PNG capture.");
        process.exit(1);
      }

      fs.mkdirSync(path.dirname(outPng), { recursive: true });
      tmpPng = path.join(path.dirname(outPng), `.${path.basename(outPng)}.tmp.${process.pid}.png`);
      await svgEl.screenshot({ path: tmpPng, type: "png" });

      if (opts.crop) {
        const [cx, cy, cw, ch] = opts.crop.split(",").map(Number);
        if ([cx, cy, cw, ch].some((n) => !Number.isFinite(n)) || cw <= 0 || ch <= 0) {
          console.error(`ERROR: Invalid --crop "${opts.crop}" (expected x,y,w,h)`);
          process.exit(2);
        }
        cropOut = path.resolve(opts.cropOut || `${stem}-crop.png`);
        fs.mkdirSync(path.dirname(cropOut), { recursive: true });
        tmpCrop = path.join(path.dirname(cropOut), `.${path.basename(cropOut)}.tmp.${process.pid}.png`);
        await pngPage.screenshot({ path: tmpCrop, type: "png", clip: { x: cx, y: cy, width: cw, height: ch } });
        cropReport = cropOut;
      }

      if (blockedUrls.length > 0) {
        console.error("ERROR: Offline guarantee violated during PNG capture:\n" + blockedUrls.join("\n"));
        process.exit(1);
      }

      // Commit all outputs cleanly only after every validation & render check succeeded
      if (isSkeleton) {
        const sceneObj = {
          type: "excalidraw",
          version: 2,
          source: "excalidraw-diagrams-skill",
          elements: result.elements,
          appState: result.appState,
          files: result.files,
        };
        atomicWrite(outScene, JSON.stringify(sceneObj, null, 2) + "\n");
      }

      const svgWithXml = result.svgXml.startsWith("<?xml")
        ? result.svgXml
        : `<?xml version="1.0" encoding="UTF-8"?>\n${result.svgXml}\n`;
      atomicWrite(outSvg, svgWithXml);
      fs.renameSync(tmpPng, outPng);
      if (tmpCrop && cropOut) fs.renameSync(tmpCrop, cropOut);
      committed = true;
    } finally {
      await pngContext.close();
      if (!committed) {
        if (tmpPng) fs.rmSync(tmpPng, { force: true });
        if (tmpCrop) fs.rmSync(tmpCrop, { force: true });
      }
    }

    const embeddedFonts = (result.svgXml.match(/data:font\/woff2/g) || []).length;
    console.log(`engine: excalidraw 0.18.1 (offline)`);
    console.log(`fonts_loaded: ${result.loadedFamilies.join(", ") || "none"} (embedded_woff2=${embeddedFonts})`);
    console.log(`dimensions: ${cssW}x${cssH} CSS px -> ${raster.pngW}x${raster.pngH} PNG px (scale=${raster.scale})`);
    console.log(`scene: ${outScene}`);
    console.log(`svg: ${outSvg}`);
    console.log(`png: ${outPng}`);
    if (cropReport) console.log(`crop: ${cropReport}`);
  } finally {
    await browser.close();
  }
}

main().catch((err) => {
  console.error(`ERROR: ${err?.stack || err}`);
  process.exit(1);
});
