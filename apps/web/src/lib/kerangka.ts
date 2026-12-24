const RUTE = ["/", "/rekomendasi", "/jelajah", "/tersimpan", "/kalender", "/profil", "/notifikasi", "/pengaturan", "/privasi", "/memori", "/chat", "/dokumen", "/dosen", "/dosen/profil"];

/** Memasang service worker (hanya di produksi) dan menyiapkan halaman utama agar bisa dibuka saat luring. */
export function siapkanKerangka() {
  if (process.env.NODE_ENV !== "production" || !("serviceWorker" in navigator)) return;
  void navigator.serviceWorker
    .register("/sw.js")
    .then(() => navigator.serviceWorker.ready)
    .then((r) => r.active?.postMessage({ siapkan: RUTE }))
    .catch(() => undefined);
}
