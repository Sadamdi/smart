/**
 * Hitungan bola dunia: proyeksi ortografik (bumi dilihat dari jauh), tanpa pustaka 3D.
 * Aplikasi mobile memakai hitungan yang sama di lib/core/bola_dunia.dart; ubah keduanya bersama.
 */
export type Titik3 = readonly [number, number, number];
/** Koordinat dalam sepersepuluh derajat, bujur lalu lintang, berselang-seling. */
export type BerkasPeta = { bentuk: Record<string, number[][]>; pusat: Record<string, [number, number]> };
export type Cincin = { derajat: number[]; ruang: Float32Array };
export type Peta = { negara: { kode: string; cincin: Cincin[] }[]; pusat: Record<string, readonly [number, number]> };
export type Pandangan = { bujur: number; lintang: number; perbesar: number };
export type Pin = { kode: string; jumlah: number; x: number; y: number };
export type Kelompok = { kode: string[]; jumlah: number; x: number; y: number };

export const PERBESAR_MAKS = 14;
const RAD = Math.PI / 180;

/** Perkiraan pusat tiap provinsi (bujur, lintang), untuk titik beasiswa dalam negeri. */
export const PUSAT_PROVINSI: Record<string, readonly [number, number]> = {
  "Aceh": [96.9, 4.2],
  "Sumatera Utara": [99.0, 2.4],
  "Sumatera Barat": [100.5, -0.9],
  "Riau": [101.8, 0.5],
  "Kepulauan Riau": [104.5, 0.9],
  "Jambi": [102.7, -1.6],
  "Bengkulu": [102.4, -3.6],
  "Sumatera Selatan": [104.1, -3.2],
  "Kepulauan Bangka Belitung": [106.4, -2.4],
  "Lampung": [105.0, -4.9],
  "Banten": [106.1, -6.4],
  "DKI Jakarta": [106.8, -6.2],
  "Jawa Barat": [107.6, -6.9],
  "Jawa Tengah": [110.2, -7.2],
  "DI Yogyakarta": [110.4, -7.9],
  "Jawa Timur": [112.7, -7.7],
  "Bali": [115.1, -8.4],
  "Nusa Tenggara Barat": [117.4, -8.7],
  "Nusa Tenggara Timur": [121.1, -8.7],
  "Kalimantan Barat": [111.1, -0.1],
  "Kalimantan Tengah": [113.4, -1.6],
  "Kalimantan Selatan": [115.4, -3.0],
  "Kalimantan Timur": [116.4, 0.5],
  "Kalimantan Utara": [116.2, 3.1],
  "Sulawesi Utara": [124.5, 1.2],
  "Gorontalo": [122.4, 0.7],
  "Sulawesi Tengah": [121.0, -1.2],
  "Sulawesi Barat": [119.3, -2.5],
  "Sulawesi Selatan": [120.0, -4.0],
  "Sulawesi Tenggara": [122.1, -4.1],
  "Maluku Utara": [127.8, 0.7],
  "Maluku": [129.4, -3.2],
  "Papua Barat Daya": [131.7, -1.0],
  "Papua Barat": [133.5, -2.2],
  "Papua Tengah": [136.2, -3.7],
  "Papua": [139.3, -2.7],
  "Papua Pegunungan": [139.4, -4.2],
  "Papua Selatan": [139.5, -7.1],
};

export function keRuang(bujur: number, lintang: number): Titik3 {
  const c = Math.cos(lintang * RAD);
  return [c * Math.cos(bujur * RAD), c * Math.sin(bujur * RAD), Math.sin(lintang * RAD)];
}

export function siapkanPeta(b: BerkasPeta): Peta {
  return {
    negara: Object.entries(b.bentuk).map(([kode, daftar]) => ({
      kode,
      cincin: daftar.map((q) => {
        const derajat = q.map((v) => v / 10);
        const ruang = new Float32Array((q.length / 2) * 3);
        for (let i = 0; i < q.length / 2; i++) ruang.set(keRuang(derajat[2 * i], derajat[2 * i + 1]), i * 3);
        return { derajat, ruang };
      }),
    })),
    pusat: Object.fromEntries(Object.entries(b.pusat).map(([k, [x, y]]) => [k, [x / 10, y / 10] as const])),
  };
}

/** Sembilan bilangan: arah kanan, atas, dan depan layar untuk pandangan yang berpusat di titik itu. */
export function sumbu(p: Pick<Pandangan, "bujur" | "lintang">): number[] {
  const [sa, ca, sb, cb] = [Math.sin(p.bujur * RAD), Math.cos(p.bujur * RAD), Math.sin(p.lintang * RAD), Math.cos(p.lintang * RAD)];
  return [-sa, ca, 0, -sb * ca, -sb * sa, cb, cb * ca, cb * sa, sb];
}

/** x ke kanan, y ke atas, z ke arah mata; z negatif berarti di balik bola. */
export function proyeksi(s: number[], v: ArrayLike<number>, i = 0): [number, number, number] {
  const [a, b, c] = [v[i], v[i + 1], v[i + 2]];
  return [s[0] * a + s[1] * b, s[3] * a + s[4] * b + s[5] * c, s[6] * a + s[7] * b + s[8] * c];
}

/** Kebalikan proyeksi: titik pada piringan berjari-jari 1 menjadi bujur dan lintang, atau null di luar bola. */
export function balik(s: number[], x: number, y: number): [number, number] | null {
  const d = x * x + y * y;
  if (d > 1) return null;
  const z = Math.sqrt(1 - d);
  const [a, b, c] = [s[0] * x + s[3] * y + s[6] * z, s[1] * x + s[4] * y + s[7] * z, s[5] * y + s[8] * z];
  return [Math.atan2(b, a) / RAD, Math.asin(Math.max(-1, Math.min(1, c))) / RAD];
}

function diDalam(q: number[], x: number, y: number): boolean {
  let ada = false;
  for (let i = 0, j = q.length - 2; i < q.length; j = i, i += 2)
    if (q[i + 1] > y !== q[j + 1] > y && x < ((q[j] - q[i]) * (y - q[i + 1])) / (q[j + 1] - q[i + 1]) + q[i]) ada = !ada;
  return ada;
}

export function negaraDi(peta: Peta, bujur: number, lintang: number): string | null {
  // Cincin yang menyeberangi garis tanggal memakai bujur di luar -180 sampai 180.
  const cocok = (q: number[]) => diDalam(q, bujur, lintang) || diDalam(q, bujur + 360, lintang) || diDalam(q, bujur - 360, lintang);
  return peta.negara.find((n) => n.cincin.some((c) => cocok(c.derajat)))?.kode ?? null;
}

/** Angka yang terlalu berdekatan digabung supaya tetap terbaca dan bisa diketuk. */
export function kelompokkan(pin: Pin[], jarak: number): Kelompok[] {
  const hasil: Kelompok[] = [];
  for (const p of [...pin].sort((a, b) => b.jumlah - a.jumlah || a.kode.localeCompare(b.kode))) {
    const dekat = hasil.find((k) => Math.hypot(k.x - p.x, k.y - p.y) < jarak);
    if (dekat) {
      dekat.kode.push(p.kode);
      dekat.jumlah += p.jumlah;
    } else hasil.push({ kode: [p.kode], jumlah: p.jumlah, x: p.x, y: p.y });
  }
  return hasil;
}

/** Titik pada garis lengkung terdekat dari a ke b; t dari 0 sampai 1. */
export function antara(a: Titik3, b: Titik3, t: number): Titik3 {
  const w = Math.acos(Math.max(-1, Math.min(1, a[0] * b[0] + a[1] * b[1] + a[2] * b[2])));
  if (w < 1e-4) return b;
  const [p, q] = [Math.sin((1 - t) * w) / Math.sin(w), Math.sin(t * w) / Math.sin(w)];
  return [a[0] * p + b[0] * q, a[1] * p + b[1] * q, a[2] * p + b[2] * q];
}

/** Bujur tujuan yang ditulis ulang agar bola berputar lewat arah terdekat. */
export const bujurTerdekat = (dari: number, ke: number): number => dari + ((((ke - dari) % 360) + 540) % 360) - 180;
