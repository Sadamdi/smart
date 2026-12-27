// Peramban uji tanpa jendela (Edge lewat CDP, tanpa paket tambahan). Dipakai skrip uji web dan pengambilan gambar layar.
//   import { buka, tidur } from "./peramban.mjs";
//   const h = await buka({ port: 9400 });            // tiap proses yang berjalan bersamaan butuh port sendiri
//   await h.ukuran(390, 844, true); await h.tema("dark"); await h.ke("/masuk"); await h.foto("masuk-gelap", true);
// Env: URL_UJI (bawaan http://localhost:3000), LAYAR (folder gambar, bawaan ./layar). Contoh lengkap: periksa-web.mjs.
import { spawn } from "node:child_process";
import { mkdirSync, mkdtempSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
export const tidur = (ms) => new Promise((r) => setTimeout(r, ms));
export const URL0 = (process.env.URL_UJI ?? "http://localhost:3000");
export const LAYAR = process.env.LAYAR ?? "layar";
export async function buka({ port = 9333, dir } = {}) {
  dir ??= mkdtempSync(join(tmpdir(), "smart-uji-"));
  const p = spawn("C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
    ["--headless=new", `--remote-debugging-port=${port}`, `--user-data-dir=${dir}`, "--no-first-run", "--disable-gpu", "about:blank"], { stdio: "ignore" });
  let t; for (let i = 0; i < 60 && !t; i++) { await tidur(500); t = await fetch(`http://127.0.0.1:${port}/json`).then((r) => r.json()).then((d) => d.find((x) => x.type === "page")).catch(() => null); }
  const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise((r) => (ws.onopen = r));
  let n = 0; const tunggu = new Map(); const galat = [];
  ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id) { tunggu.get(d.id)?.(d); tunggu.delete(d.id); }
    else if (d.method === "Runtime.exceptionThrown") galat.push("EXC " + (d.params.exceptionDetails.exception?.description ?? d.params.exceptionDetails.text).slice(0, 1500));
    else if (d.method === "Runtime.consoleAPICalled" && d.params.type === "error") galat.push("LOG " + d.params.args.map((a) => a.value ?? a.description).join(" ").slice(0, 1500));
    else if (d.method === "Network.loadingFailed") galat.push("PUTUS " + d.params.errorText + " " + d.params.type + " batal=" + d.params.canceled); else if (d.method === "Network.responseReceived" && d.params.response.status >= 400) galat.push(d.params.response.status + " " + d.params.response.url); };
  const kirim = (method, params = {}) => new Promise((r) => { const id = ++n; tunggu.set(id, r); ws.send(JSON.stringify({ id, method, params })); });
  for (const d of ["Page", "Runtime", "Network"]) await kirim(d + ".enable");
  const js = async (e) => { const r = await kirim("Runtime.evaluate", { expression: e, awaitPromise: true, returnByValue: true, userGesture: true }); if (r.result?.exceptionDetails) return "GALAT " + r.result.exceptionDetails.exception?.description; return r.result?.result?.value; };
  const h = { kirim, js, galat, dir,
    sampai: async (e, ms = 30000) => { const s = Date.now(); while (Date.now() - s < ms) { if (await js(`!!(${e})`) === true) return true; await tidur(250); } return false; },
    ke: async (a) => { await kirim("Page.navigate", { url: URL0 + a }); await tidur(600); await h.sampai("document.readyState==='complete'"); },
    ukuran: (w, t, hp = false) => kirim("Emulation.setDeviceMetricsOverride", { width: w, height: t, deviceScaleFactor: 1, mobile: hp }),
    tema: (v) => kirim("Emulation.setEmulatedMedia", { features: [{ name: "prefers-color-scheme", value: v }] }),
    ketik: (text) => kirim("Input.insertText", { text }),
    tombol: async (key, code, mod = 0, vk = 0) => { for (const type of ["keyDown", "keyUp"]) await kirim("Input.dispatchKeyEvent", { type, key, code, modifiers: mod, windowsVirtualKeyCode: vk, ...(key === "Enter" && type === "keyDown" ? { text: "\r" } : {}) }); },
    klik: (teks) => js(`(()=>{const e=[...document.querySelectorAll('button,a,[role=button],[role=tab],[role=radio]')].find(x=>x.offsetParent!==null&&((x.innerText||'').trim()===${JSON.stringify(teks)}||x.getAttribute('aria-label')===${JSON.stringify(teks)}));if(!e)return 'TIDAK ADA';e.click();return 'ok'})()`),
    teks: () => js("document.body.innerText"),
    foto: async (nama, penuh = false) => { const r = await kirim("Page.captureScreenshot", { format: "jpeg", quality: 70, captureBeyondViewport: penuh }); mkdirSync(LAYAR, { recursive: true }); writeFileSync(`${LAYAR}/${nama}.jpg`, Buffer.from(r.result.data, "base64")); },
    masuk: async (email) => { await h.ke("/masuk"); await h.sampai("document.querySelector('button[type=submit]')&&!document.querySelector('button[type=submit]').disabled"); await js("document.querySelector('input[type=email]').focus()"); await h.ketik(email); await js("document.querySelector('input[type=password]').focus()"); await h.ketik(process.env.SANDI_UJI); await h.tombol("Enter", "Enter", 0, 13); return h.sampai("location.pathname==='/'"); },
    tutup: () => { ws.close(); p.kill(); } };
  return h;
}
