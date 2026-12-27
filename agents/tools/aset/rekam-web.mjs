// Merekam animasi web atau SVG bergerak menjadi MP4, WebP, atau GIF. Tiap bingkai diatur waktunya, jadi hasilnya mulus walau laptop lambat.
//   node agents/tools/aset/rekam-web.mjs https://alamat/jalur keluar.mp4 --detik 4 --lebar 390 --tinggi 844 [--gelap]
//   node agents/tools/aset/rekam-web.mjs design/logo/logo-animasi.svg logo.webp --detik 2.4 --lebar 600 --tinggi 160
// Pilihan: --fps 25, --pilih ".kelas" (hanya satu elemen), --skala 2, --tunggu 1500 (milidetik sebelum merekam).
// Yang terekam: animasi CSS, transisi, Web Animations, dan SMIL. Gerak dari requestAnimationFrame dan canvas tidak ikut diatur waktunya.
import { spawn } from "node:child_process";
import { existsSync } from "node:fs";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";
const a = process.argv.slice(2), nilai = (n, b) => { const i = a.indexOf("--" + n); return i < 0 ? b : a[i + 1]; };
const [asal, keluar] = a;
if (!keluar) { console.error("pakai: rekam-web.mjs <alamat atau berkas> <keluar.mp4|webp|gif>"); process.exit(2); }
const alamat = existsSync(asal) ? pathToFileURL(resolve(asal)).href : asal;
process.env.URL_UJI = "";
const { buka, tidur } = await import("../peramban.mjs");
const [detik, fps, w, t, skala] = [["detik", 4], ["fps", 25], ["lebar", 390], ["tinggi", 844], ["skala", 1]].map(([n, b]) => Number(nilai(n, b)));
const h = await buka({ port: 9490 + (process.pid % 60) });
await h.kirim("Emulation.setDeviceMetricsOverride", { width: w, height: t, deviceScaleFactor: skala, mobile: w < 600 });
await h.tema(a.includes("--gelap") ? "dark" : "light");
await h.kirim("Page.navigate", { url: alamat }); await tidur(Number(nilai("tunggu", 1500)));
const pilih = nilai("pilih");
const kotak = pilih ? JSON.parse(await h.js(`JSON.stringify((({x,y,width,height})=>({x:x+scrollX,y:y+scrollY,width,height}))(document.querySelector(${JSON.stringify(pilih)}).getBoundingClientRect()))`)) : { x: 0, y: 0, width: w, height: t };
const jumlah = Math.round(detik * fps), genap = (v) => Math.floor(v * skala / 2) * 2;
const akhir = keluar.split(".").pop().toLowerCase();
const kode = { mp4: ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart"], webp: ["-c:v", "libwebp_anim", "-quality", "80", "-loop", "0"], gif: ["-filter_complex", "split[a][b];[a]palettegen[p];[b][p]paletteuse", "-loop", "0"] }[akhir];
if (!kode) { console.error("akhiran: mp4, webp, gif"); h.tutup(); process.exit(2); }
const f = spawn("ffmpeg", ["-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", String(fps), "-c:v", "png", "-i", "-", ...(akhir === "mp4" ? ["-vf", `crop=${genap(kotak.width)}:${genap(kotak.height)}:0:0`] : []), ...kode, keluar], { stdio: ["pipe", "inherit", "inherit"] });
const selesai = new Promise((r) => f.on("close", r));
const adaGerak = await h.js("document.getAnimations({subtree:true}).length+document.querySelectorAll('animate,animateTransform,animateMotion').length");
for (let i = 0; i < jumlah; i++) {
  await h.js(`(async()=>{const w=${(i / fps) * 1000};document.getAnimations({subtree:true}).forEach(x=>{x.pause();x.currentTime=w});document.querySelectorAll('svg').forEach(s=>{s.pauseAnimations?.();s.setCurrentTime?.(w/1000)});await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))})()`);
  const r = await h.kirim("Page.captureScreenshot", { format: "png", clip: { ...kotak, scale: 1 }, captureBeyondViewport: true });
  if (!f.stdin.write(Buffer.from(r.result.data, "base64"))) await new Promise((s) => f.stdin.once("drain", s));
}
f.stdin.end(); const k = await selesai; h.tutup();
console.log(k ? "ffmpeg gagal" : `${keluar} ${jumlah} bingkai, ${adaGerak} animasi${adaGerak ? "" : " (tidak ada yang bergerak)"}`); process.exit(k);
