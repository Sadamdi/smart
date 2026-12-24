// Kerangka aplikasi untuk mode luring. Hanya halaman dan aset; jawaban API tidak pernah disimpan di sini karena berisi
// data pribadi (salinannya tersegel di IndexedDB, lihat src/lib/brankas.ts).
const HALAMAN = "smart-halaman-1";
const ASET = "smart-aset-1";
const ASET_MAKS = 400;

self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", (e) =>
  e.waitUntil(
    caches
      .keys()
      .then((k) => Promise.all(k.filter((n) => n.startsWith("smart-") && n !== HALAMAN && n !== ASET).map((n) => caches.delete(n))))
      .then(() => self.clients.claim()),
  ),
);

async function aset(req) {
  const c = await caches.open(ASET);
  const ada = await c.match(req);
  if (ada) return ada;
  const r = await fetch(req);
  if (r.ok) {
    await c.put(req, r.clone());
    const semua = await c.keys();
    // Berkas lama dari rilis sebelumnya dibuang lebih dulu.
    await Promise.all(semua.slice(0, Math.max(0, semua.length - ASET_MAKS)).map((k) => c.delete(k)));
  }
  return r;
}

async function halaman(req) {
  const c = await caches.open(HALAMAN);
  const alamat = new URL(req.url).pathname;
  try {
    const r = await fetch(req);
    if (r.ok && !r.redirected) await c.put(alamat, r.clone());
    return r;
  } catch (e) {
    const ada = await c.match(alamat);
    if (ada) return ada;
    throw e;
  }
}

self.addEventListener("fetch", (e) => {
  const u = new URL(e.request.url);
  if (e.request.method !== "GET" || u.origin !== self.location.origin || u.pathname.startsWith("/backend/")) return;
  if (e.request.mode === "navigate") e.respondWith(halaman(e.request));
  else if (u.pathname.startsWith("/_next/static/") || /\.(svg|png|webp|ico|woff2)$/.test(u.pathname)) e.respondWith(aset(e.request));
});

// Halaman utama disiapkan di muka beserta skripnya, supaya bisa dibuka walau belum pernah dikunjungi.
self.addEventListener("message", (e) => {
  if (!Array.isArray(e.data?.siapkan)) return;
  e.waitUntil(
    (async () => {
      const c = await caches.open(HALAMAN);
      for (const alamat of e.data.siapkan) {
        try {
          const r = await fetch(alamat);
          if (!r.ok || r.redirected) continue;
          const isi = await r.clone().text();
          await c.put(alamat, r);
          const berkas = new Set(isi.match(/\/_next\/static\/[^"'\\\s)]+\.(?:js|css|woff2)/g) ?? []);
          await Promise.all([...berkas].map((b) => aset(new Request(b)).catch(() => undefined)));
        } catch {
          return; // sambungan putus: dicoba lagi saat aplikasi dibuka berikutnya
        }
      }
    })(),
  );
});
