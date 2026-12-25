import type { NextConfig } from "next";

// Backend belum punya domain sendiri. Peramban memanggil /backend/... pada alamat web yang sama,
// lalu Next meneruskannya ke BACKEND_ORIGIN (mis. alamat tunnel). Dengan begitu tidak ada masalah
// campuran HTTP dan HTTPS maupun CORS. Ubah BACKEND_ORIGIN lalu deploy ulang bila alamat backend berganti.
const backendOrigin = process.env.BACKEND_ORIGIN;

// Satu kode, dua situs. NEXT_PUBLIC_EDISI=portal: portal studi lanjut yang terbuka tanpa akun. Tanpa nilai: SMART.
const portal = process.env.NEXT_PUBLIC_EDISI === "portal";
const HALAMAN_PORTAL = ["/info", "/pemetaan", "/panduan", "/kegiatan", "/kemitraan", "/beasiswa-doktoral", "/statistik", "/unggah-laporan"];
const HALAMAN_SMART = ["/masuk", "/daftar", "/lupa-sandi", "/kode", "/verifikasi", "/rekomendasi", "/jelajah", "/tersimpan", "/kalender", "/dokumen", "/chat", "/memori", "/profil", "/pengaturan", "/privasi", "/notifikasi", "/beasiswa", "/dosen", "/instansi", "/admin"];

const nextConfig: NextConfig = {
  async redirects() {
    return (portal ? HALAMAN_SMART : HALAMAN_PORTAL).map((h) => ({ source: `${h}/:sisa*`, destination: "/", permanent: false }));
  },
  async rewrites() {
    return {
      beforeFiles: portal ? [{ source: "/", destination: "/info" }] : [],
      afterFiles: backendOrigin ? [{ source: "/backend/:path*", destination: `${backendOrigin}/:path*` }] : [],
      fallback: [],
    };
  },
  cacheComponents: true,
  partialPrefetching: true,
  // Halaman aplikasi memuat data di klien setelah token diperiksa, jadi validasi navigasi instan
  // hanya dijalankan untuk segmen yang memintanya secara eksplisit.
  experimental: { instantInsights: { validationLevel: "manual-warning" } },
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
