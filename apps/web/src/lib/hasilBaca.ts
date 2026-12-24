import { JABATAN_FUNGSIONAL, JENJANG_TARGET, PENDIDIKAN_TERAKHIR } from "./dosen";

export const LABEL_HASIL: Record<string, string> = {
  kampus: "Kampus",
  jenis_kampus: "Jenis kampus",
  program_studi: "Program studi",
  jenjang: "Jenjang",
  semester: "Semester",
  ipk: "IPK",
  skor_bahasa: "Skor bahasa",
  nomor_identitas: "Nomor identitas",
  jabatan_fungsional: "Jabatan fungsional",
  pendidikan_terakhir: "Pendidikan terakhir",
  bidang_ilmu: "Bidang ilmu",
  minat_riset: "Minat riset",
  jenjang_target: "Jenjang target",
  negara_tujuan: "Negara tujuan",
  tahun_mulai_mengabdi: "Mulai mengabdi",
  fakultas: "Fakultas",
  sekolah_asal: "Sekolah asal",
  keahlian: "Keahlian",
  organisasi: "Organisasi",
  prestasi: "Prestasi",
  sertifikat: "Sertifikat",
  pengalaman: "Pengalaman",
  pengalaman_organisasi: "Pengalaman organisasi",
};

const satu = (v: unknown): string => (typeof v === "object" && v !== null ? String((v as { nama?: unknown }).nama ?? "") : String(v));

/** Hasil baca sebagai pasangan label dan teks, urut menurut kepentingannya untuk profil. */
export function ringkasHasil(h?: Record<string, unknown> | null): [string, string][] {
  if (!h) return [];
  return Object.entries(LABEL_HASIL).flatMap(([k, label]): [string, string][] => {
    const v = h[k];
    if (v === undefined || v === null || v === "") return [];
    const teks = Array.isArray(v)
      ? v.map(satu).filter(Boolean).join(", ")
      : k === "skor_bahasa"
        ? Object.entries(v as Record<string, unknown>).map(([a, b]) => `${a.toUpperCase()} ${b}`).join(", ")
        : String(v);
    if (!teks) return [];
    return [[k === "nomor_identitas" ? String(h.jenis_identitas ?? "nidn").toUpperCase() : label, teks]];
  });
}

type Kolom = { kunci: string; label: string; jenis?: "angka" | "daftar"; pilihan?: readonly string[] };
const BAHASA: Kolom[] = [
  { kunci: "toefl", label: "Skor TOEFL ITP", jenis: "angka" },
  { kunci: "ielts", label: "Skor IELTS", jenis: "angka" },
];

/** Kolom yang dapat dikoreksi: persis yang dipakai "Terapkan ke profil" untuk peran itu. */
export const kolomKoreksi = (peran?: string): Kolom[] =>
  peran === "dosen"
    ? [
        { kunci: "jabatan_fungsional", label: "Jabatan fungsional", pilihan: JABATAN_FUNGSIONAL },
        { kunci: "pendidikan_terakhir", label: "Pendidikan terakhir", pilihan: PENDIDIKAN_TERAKHIR },
        { kunci: "bidang_ilmu", label: "Bidang ilmu" },
        { kunci: "minat_riset", label: "Minat riset, pisahkan dengan koma", jenis: "daftar" },
        { kunci: "jenjang_target", label: "Jenjang target", pilihan: JENJANG_TARGET.map((j) => j.nilai) },
        { kunci: "ipk", label: "IPK terakhir", jenis: "angka" },
        ...BAHASA,
      ]
    : [
        { kunci: "kampus", label: "Kampus" },
        { kunci: "program_studi", label: "Program studi" },
        { kunci: "jenjang", label: "Jenjang", pilihan: ["D3", "D4", "S1", "S2", "S3"] },
        { kunci: "semester", label: "Semester", jenis: "angka" },
        { kunci: "ipk", label: "IPK", jenis: "angka" },
        ...BAHASA,
      ];

const bahasaKah = (k: string) => k === "toefl" || k === "ielts";

export function isianKoreksi(h: Record<string, unknown>, peran?: string): Record<string, string> {
  const bahasa = (h.skor_bahasa ?? {}) as Record<string, unknown>;
  return Object.fromEntries(
    kolomKoreksi(peran).map(({ kunci }) => {
      const v = bahasaKah(kunci) ? bahasa[kunci] : h[kunci];
      return [kunci, Array.isArray(v) ? v.join(", ") : v === undefined || v === null ? "" : String(v)];
    }),
  );
}

/** Susun hasil baca dari isian formulir; kolom lain dari hasil lama dipertahankan, kolom yang dikosongkan dihapus. */
export function susunHasil(lama: Record<string, unknown>, isian: Record<string, string>, peran?: string) {
  const hasil: Record<string, unknown> = { ...lama };
  const bahasa: Record<string, number> = {};
  delete hasil.skor_bahasa;
  delete hasil.alasan_gagal;
  for (const { kunci, jenis } of kolomKoreksi(peran)) {
    const teks = (isian[kunci] ?? "").trim();
    delete hasil[kunci];
    if (!teks) continue;
    if (jenis === "daftar") hasil[kunci] = teks.split(",").map((x) => x.trim()).filter(Boolean);
    else if (jenis === "angka") {
      const n = Number(teks.replace(",", "."));
      if (Number.isNaN(n)) continue;
      if (bahasaKah(kunci)) bahasa[kunci] = n;
      else hasil[kunci] = n;
    } else hasil[kunci] = teks;
  }
  if (Object.keys(bahasa).length) hasil.skor_bahasa = bahasa;
  return hasil;
}
