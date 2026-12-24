/**
 * Penggabungan tiga arah untuk perubahan yang dibuat saat luring; aturannya sama dengan aplikasi HP (core/lokal/gabung.dart).
 * Kolom yang hanya berubah di satu sisi digabung sendiri. Kolom yang berubah di dua sisi dengan nilai berbeda menjadi
 * bentrok dan diputuskan pengguna.
 */
export type Objek = Record<string, unknown>;
export type Beda = { kolom: string; milikku: unknown; server: unknown };

const objek = (x: unknown): x is Objek => typeof x === "object" && x !== null && !Array.isArray(x);
const kosong = (x: unknown) =>
  x === null || x === undefined || (typeof x === "string" && x.trim() === "") || (Array.isArray(x) && x.length === 0) || (objek(x) && Object.keys(x).length === 0);

/** Server mengirim desimal sebagai teks ("3.80") dan formulir mengirim angka (3.8); keduanya sama. */
export function samaNilai(a: unknown, b: unknown): boolean {
  if (kosong(a) || kosong(b)) return kosong(a) && kosong(b);
  if (objek(a) && objek(b)) return [...new Set([...Object.keys(a), ...Object.keys(b)])].every((k) => samaNilai(a[k], b[k]));
  if (Array.isArray(a) && Array.isArray(b)) return a.length === b.length && a.every((x, i) => samaNilai(x, b[i]));
  if (typeof a === "number" || typeof b === "number") {
    const x = Number(a);
    const y = Number(b);
    if (!Number.isNaN(x) && !Number.isNaN(y)) return Math.abs(x - y) < 1e-9;
  }
  return String(a) === String(b);
}

export function gabungTigaArah(dasar: Objek, milikku: Objek, server: Objek, awalan = ""): { hasil: Objek; bentrok: Beda[] } {
  const hasil: Objek = {};
  const bentrok: Beda[] = [];
  for (const k of Object.keys(milikku)) {
    const [d, m, s] = [dasar[k], milikku[k], server[k]];
    if (samaNilai(m, d) || samaNilai(m, s)) hasil[k] = s ?? null;
    else if (samaNilai(s, d)) hasil[k] = m;
    else if (objek(m) && objek(s)) {
      const semua = Object.fromEntries([...new Set([...Object.keys(m), ...Object.keys(s)])].map((x) => [x, m[x]]));
      const dalam = gabungTigaArah(objek(d) ? d : {}, semua, s, `${awalan}${k}.`);
      hasil[k] = Object.fromEntries(Object.entries(dalam.hasil).filter(([, v]) => v !== null && v !== undefined));
      bentrok.push(...dalam.bentrok);
    } else {
      hasil[k] = s ?? null;
      bentrok.push({ kolom: `${awalan}${k}`, milikku: m, server: s });
    }
  }
  return { hasil, bentrok };
}

const LABEL: Record<string, string> = {
  ipk: "IPK",
  ips_terakhir: "IPS terakhir",
  ipk_terakhir: "IPK terakhir",
  toefl: "TOEFL",
  ielts: "IELTS",
  orcid: "ORCID",
  nidn: "NIDN",
};
export const labelKolom = (kolom: string) => {
  const k = kolom.split(".").at(-1)!;
  return LABEL[k] ?? k.replaceAll("_", " ");
};
