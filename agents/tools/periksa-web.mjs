// Pemeriksaan cepat situs, hanya membaca: halaman terbuka, tanpa geser samping, tanpa galat konsol, terang dan gelap.
//   node agents/tools/periksa-web.mjs https://smart-web-three.vercel.app /masuk /daftar
//   node agents/tools/periksa-web.mjs https://smart-doktoral.vercel.app / /statistik /pemetaan
// Gambar tiap layar masuk ke LAYAR (bawaan ./layar). Keluar dengan kode 1 bila ada yang gagal.
const [alamat = "http://localhost:3000", ...mentah] = process.argv.slice(2);
// Git Bash mengubah "/masuk" menjadi "C:/Program Files/Git/masuk"; dikembalikan di sini.
const jalur = mentah.map((j) => "/" + j.replace(/^[A-Z]:\/Program Files\/Git/i, "").replace(/^\//, ""));
process.env.URL_UJI = alamat.replace(/\/$/, "");
const { buka, tidur, LAYAR } = await import("./peramban.mjs");
const h = await buka({ port: 9400 + (process.pid % 90) });
let gagal = 0;
const cek = (nama, ok, isi = "") => { if (!ok) gagal++; console.log(ok ? "OK   " : "GAGAL", nama, ok ? "" : String(isi).slice(0, 300)); };
for (const [w, t, hp, tema] of [[1366, 768, false, "light"], [390, 844, true, "dark"]]) {
  await h.ukuran(w, t, hp); await h.tema(tema);
  for (const j of jalur.length ? jalur : ["/"]) {
    await h.ke(j); await tidur(1500);
    const teks = await h.teks(), nama = `${j === "/" ? "beranda" : j.replace(/\W+/g, "-").replace(/^-/, "")}-${w}-${tema}`;
    const status = await h.js("performance.getEntriesByType('navigation')[0]?.responseStatus"), asal = await h.js("location.origin");
    cek(`${nama} status 200 di alamat yang benar`, status === 200 && asal === new URL(process.env.URL_UJI).origin, `${status} ${asal}`);
    cek(`${nama} terisi`, (teks ?? "").trim().length > 80, teks);
    const lebih = await h.js("document.documentElement.scrollWidth-document.documentElement.clientWidth");
    cek(`${nama} tanpa geser samping`, lebih <= 0, lebih);
    await h.foto(nama, true);
  }
}
// permintaan yang dibatalkan saat pindah halaman bukan galat
const galat = [...new Set(h.galat)].filter((g) => !/^PUTUS|favicon/.test(g));
cek("tanpa galat konsol dan jaringan", !galat.length, galat.join(" | "));
console.log(`gambar di ${LAYAR}, gagal: ${gagal}`); h.tutup(); process.exit(gagal ? 1 : 0);
