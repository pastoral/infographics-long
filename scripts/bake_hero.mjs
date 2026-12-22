// Bake a Three.js hero shot to assets/hero/<name>.mp4 with a headless GPU Chrome (--headless=new + ANGLE d3d11: no window opens).
// HERO_HEADED=1 opens a visible window instead (only if the user asks). Always run it in the background with a log file.
// usage (from the project dir):  node <skill>/scripts/bake_hero.mjs <name> <scene> <seconds> [paletteJSON]
//   scene: globe | iso_city | iso_bars | seesaw   (templates/three-hero/hero.html)
// Needs the shared workspace (IL_REMOTION, default D:/ENV/il-remotion) with three + puppeteer-core installed
// (render_charts.py installs it). Serves a temp folder on PORT (default 8791; give each project its own) and writes
// PNG frames to out/hero/<name>/ (incremental: existing frames are skipped), then encodes 30 fps H.264.
import fs from "node:fs";
import path from "node:path";
import http from "node:http";
import { execFileSync } from "node:child_process";
import { createRequire } from "node:module";
import { pathToFileURL, fileURLToPath } from "node:url";
const [, , name, sceneName = "globe", secs = "4", pal = "{}"] = process.argv;
if (!name) { console.log("usage: node bake_hero.mjs <name> <scene> <seconds> [paletteJSON]"); process.exit(2); }
const WS = process.env.IL_REMOTION || "D:/ENV/il-remotion";
const SKILL = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const PORT = Number(process.env.PORT || 8791), FPS = 30, N = Math.round(Number(secs) * FPS);
const serveDir = path.resolve("out/hero/_serve"); fs.mkdirSync(serveDir, { recursive: true });
fs.copyFileSync(path.join(SKILL, "templates/three-hero/hero.html"), path.join(serveDir, "hero.html"));
fs.copyFileSync(path.join(WS, "node_modules/three/build/three.module.min.js"), path.join(serveDir, "three.module.min.js"));
const server = http.createServer((req, res) => {
  const f = path.join(serveDir, decodeURIComponent(req.url.split("?")[0]));
  if (!fs.existsSync(f)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { "Content-Type": f.endsWith(".js") ? "text/javascript" : "text/html" }); fs.createReadStream(f).pipe(res);
}).listen(PORT);
const req = createRequire(path.join(WS, "package.json"));
const mod = await import(pathToFileURL(req.resolve("puppeteer-core")).href); const puppeteer = mod.default ?? mod;
const outDir = path.resolve(`out/hero/${name}`); fs.mkdirSync(outDir, { recursive: true });
const browser = await puppeteer.launch({ executablePath: process.env.CHROME || "C:/Program Files/Google/Chrome/Application/chrome.exe", headless: process.env.HERO_HEADED === "1" ? false : "new",
  protocolTimeout: 600000, args: ["--use-angle=d3d11", "--enable-gpu", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist", "--window-size=1920,1080", "--disable-background-timer-throttling", "--disable-renderer-backgrounding", "--disable-backgrounding-occluded-windows"] });
const page = await browser.newPage();
page.on("pageerror", (e) => console.log("[pageerror]", e.message));
await page.goto(`http://127.0.0.1:${PORT}/hero.html?scene=${sceneName}&p=${encodeURIComponent(pal)}`, { waitUntil: "load" });
await page.waitForFunction(() => document.title === "ready", { timeout: 120000 });
console.log("[gl]", await page.evaluate(() => { const g = document.querySelector("canvas").getContext("webgl2"); const d = g && g.getExtension("WEBGL_debug_renderer_info"); return d ? g.getParameter(d.UNMASKED_RENDERER_WEBGL) : "unknown"; }));
const tStart = Date.now();
for (let f = 0; f < N; f++) {
  const file = path.join(outDir, `f_${String(f).padStart(4, "0")}.png`);
  if (fs.existsSync(file)) continue;
  const b64 = await page.evaluate(async (t) => { window.renderAt(t); const c = document.querySelector("canvas");
    const blob = await new Promise((r) => c.toBlob(r, "image/png")); const buf = new Uint8Array(await blob.arrayBuffer());
    let s = ""; for (let i = 0; i < buf.length; i += 0x8000) s += String.fromCharCode.apply(null, buf.subarray(i, i + 0x8000)); return btoa(s); }, f / FPS);
  fs.writeFileSync(file, Buffer.from(b64, "base64"));
  if (f % 30 === 0) console.log(`frame ${f}/${N} (${((Date.now() - tStart) / 1000).toFixed(0)} s)`);
}
await browser.close(); server.close();
fs.mkdirSync("assets/hero", { recursive: true });
execFileSync("ffmpeg", ["-y", "-v", "error", "-framerate", "30", "-i", path.join(outDir, "f_%04d.png"), "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", `assets/hero/${name}.mp4`]);
console.log(`assets/hero/${name}.mp4 (${N} frames)`);
