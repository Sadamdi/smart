import type { BeasiswaRingkas } from "./types";

/**
 * Data beasiswa tidak menyimpan foto, jadi thumbnail dipilih dari ilustrasi SMART: menurut nama bila dikenali,
 * selain itu tetap untuk beasiswa yang sama. Logo penyelenggara tidak diambil dari laman sumber.
 */
const MENURUT_KATA: [RegExp, string][] = [
  [/riset|research|doktor|ph\.?d|s3\b/i, "gunung"],
  [/prestasi|unggul|teladan|merit/i, "medali"],
  [/tahfiz|santri|sekolah|kuliah|kip/i, "buku"],
  [/magang|intern|karier|bakti/i, "tas"],
];
const CADANGAN = ["buku", "tunas", "bintang", "medali", "amplop"];
const LUAR = ["pesawat", "globe"];

export function gambarBeasiswa(b: Pick<BeasiswaRingkas, "id" | "nama" | "luar_negeri">): string {
  const angka = [...b.id].reduce((n, c) => n + c.charCodeAt(0), 0);
  if (b.luar_negeri) return `/gambar/${LUAR[angka % LUAR.length]}.svg`;
  const cocok = MENURUT_KATA.find(([pola]) => pola.test(b.nama));
  return `/gambar/${cocok ? cocok[1] : CADANGAN[angka % CADANGAN.length]}.svg`;
}

/** Dua huruf penanda penyelenggara di sudut thumbnail. */
export function inisialPenyelenggara(b: Pick<BeasiswaRingkas, "nama" | "penyelenggara">): string {
  const kata = (b.penyelenggara || b.nama).split(/\s+/).filter((k) => /^[A-Za-z0-9]/.test(k));
  return (kata.length > 1 ? kata[0][0] + kata[1][0] : (kata[0] ?? "B").slice(0, 2)).toUpperCase();
}
