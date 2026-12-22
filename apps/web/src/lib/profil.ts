import type { Pengguna } from "./types";

// Hanya syarat yang paling sering diminta beasiswa terbit (jenjang, kewarganegaraan, domisili, IPK, jenis kampus,
// semester, usia). Kolom lain (kampus, prodi, minat, penghasilan, skor bahasa) opsional dan tidak dihitung.
const BUTIR: [keyof Pengguna, string][] = [
  ["jenjang", "Jenjang"],
  ["semester", "Semester"],
  ["ipk", "IPK"],
  ["jenis_kampus", "Jenis kampus"],
  ["kota_domisili", "Kota domisili"],
  ["kewarganegaraan", "Kewarganegaraan"],
  ["tanggal_lahir", "Tanggal lahir"],
];

/** Kelengkapan profil sebagai bilangan 0-100 dan daftar kolom yang masih kosong. */
export function kelengkapanProfil(p: Pengguna): { nilai: number; kosong: string[] } {
  const kosong = BUTIR.filter(([k]) => {
    const v = p[k];
    return v === null || v === undefined || v === "" || (Array.isArray(v) && v.length === 0);
  }).map(([, l]) => l);
  return { nilai: Math.round(((BUTIR.length - kosong.length) / BUTIR.length) * 100), kosong };
}

export const NEGARA_ASAL = "Indonesia";

export type KolomDomisili = {
  negara_domisili: string;
  provinsi_domisili: string;
  kota_domisili: string;
};

export type IsianProfil = KolomDomisili & {
  nama: string;
  tanggal_lahir: string;
  kampus: string;
  jenis_kampus: string;
  program_studi: string;
  jenjang: string;
  semester: string;
  ipk: string;
  ips_terakhir: string;
  minat: string;
  penghasilan_orang_tua: string;
  toefl: string;
  ielts: string;
  kewarganegaraan: string;
  kondisi_khusus: string[];
  catatan_tambahan: string;
};

export const PILIHAN_KONDISI: [string, string][] = [
  ["disabilitas", "Penyandang disabilitas"],
  ["ekonomi_kurang_mampu", "Ekonomi kurang mampu"],
  ["yatim_piatu", "Yatim, piatu, atau yatim piatu"],
  ["daerah_3t", "Berasal dari daerah 3T (terdepan, terluar, tertinggal)"],
  ["penghafal_quran", "Penghafal Al-Qur'an"],
  ["anak_tenaga_kesehatan", "Anak tenaga kesehatan"],
];

export function isianDariPengguna(p: Pengguna): IsianProfil {
  const s = (v: unknown) => (v === null || v === undefined ? "" : String(v));
  return {
    nama: p.nama,
    tanggal_lahir: s(p.tanggal_lahir),
    negara_domisili: s(p.negara_domisili) || NEGARA_ASAL,
    provinsi_domisili: s(p.provinsi_domisili),
    kota_domisili: s(p.kota_domisili),
    kampus: s(p.kampus),
    jenis_kampus: s(p.jenis_kampus),
    program_studi: s(p.program_studi),
    jenjang: s(p.jenjang),
    semester: s(p.semester),
    ipk: s(p.ipk),
    ips_terakhir: s(p.ips_terakhir),
    minat: (p.minat ?? []).join(", "),
    penghasilan_orang_tua: s(p.penghasilan_orang_tua),
    toefl: s(p.skor_bahasa?.toefl),
    ielts: s(p.skor_bahasa?.ielts),
    kewarganegaraan: s(p.kewarganegaraan),
    kondisi_khusus: p.kondisi_khusus ?? [],
    catatan_tambahan: s(p.catatan_tambahan),
  };
}

/** Mengubah isian formulir menjadi muatan PUT /me/profil. Kolom kosong dikirim null agar dapat dikosongkan. */
export function muatanProfil(i: IsianProfil) {
  const teks = (v: string) => (v.trim() === "" ? null : v.trim());
  const angka = (v: string) => (v.trim() === "" ? null : Number(v.replace(",", ".")));
  const bahasa: Record<string, number> = {};
  const toefl = angka(i.toefl);
  const ielts = angka(i.ielts);
  if (toefl !== null) bahasa.toefl = toefl;
  if (ielts !== null) bahasa.ielts = ielts;
  const minat = i.minat.split(",").map((x) => x.trim()).filter(Boolean);
  return {
    nama: teks(i.nama) ?? undefined,
    tanggal_lahir: teks(i.tanggal_lahir),
    negara_domisili: teks(i.negara_domisili),
    // provinsi hanya berlaku untuk domisili di Indonesia
    provinsi_domisili: i.negara_domisili === NEGARA_ASAL ? teks(i.provinsi_domisili) : null,
    kota_domisili: teks(i.kota_domisili),
    kampus: teks(i.kampus),
    jenis_kampus: teks(i.jenis_kampus),
    program_studi: teks(i.program_studi),
    jenjang: teks(i.jenjang),
    semester: angka(i.semester),
    ipk: angka(i.ipk),
    ips_terakhir: angka(i.ips_terakhir),
    minat: minat.length ? minat : null,
    penghasilan_orang_tua: angka(i.penghasilan_orang_tua),
    skor_bahasa: Object.keys(bahasa).length ? bahasa : null,
    kewarganegaraan: teks(i.kewarganegaraan),
    kondisi_khusus: i.kondisi_khusus.length ? i.kondisi_khusus : null,
    catatan_tambahan: teks(i.catatan_tambahan),
  };
}

/** Data diri dosen: kolom akun yang juga dibaca mesin rekomendasi tetapi tidak ada di profil akademik. */
export type IsianDataDiri = Pick<IsianProfil, "nama" | "kampus" | "kewarganegaraan" | keyof KolomDomisili>;

export function dataDiriDariPengguna(p: Pengguna): IsianDataDiri {
  const { nama, kampus, kewarganegaraan, negara_domisili, provinsi_domisili, kota_domisili } = isianDariPengguna(p);
  return { nama, kampus, kewarganegaraan, negara_domisili, provinsi_domisili, kota_domisili };
}

/** Muatan PUT /me/profil yang hanya memuat data diri, sehingga kolom profil lain tidak tersentuh. */
export function muatanDataDiri(i: IsianDataDiri) {
  const teks = (v: string) => (v.trim() === "" ? null : v.trim());
  return {
    nama: i.nama.trim(),
    kampus: teks(i.kampus),
    kewarganegaraan: teks(i.kewarganegaraan),
    negara_domisili: teks(i.negara_domisili),
    provinsi_domisili: i.negara_domisili === NEGARA_ASAL ? teks(i.provinsi_domisili) : null,
    kota_domisili: teks(i.kota_domisili),
  };
}

const LABEL_KOLOM: Record<string, string> = {
  ipk: "IPK",
  ipk_terakhir: "IPK terakhir",
  semester: "semester",
  skor_bahasa: "skor bahasa",
};

/** Keterangan setelah "Terapkan ke profil", sama dengan ponsel. */
export function pesanTerapkan(terisi: string[], catatan?: string | null): string {
  const nama = terisi.map((k) => LABEL_KOLOM[k] ?? k.replace("profil_lanjutan.", "").replaceAll("_", " "));
  if (nama.length) return [`Terisi di profil: ${nama.join(", ")}.`, catatan].filter(Boolean).join(" ");
  return catatan ?? "Tidak ada kolom profil kosong yang bisa diisi. Data profil yang sudah ada tidak ditimpa.";
}

/** Pesan galat per kolom (kosong bila valid). Hanya rentang dan format; kolom boleh kosong. */
export function galatProfil(i: IsianProfil): Partial<Record<keyof IsianProfil, string>> {
  const g: Partial<Record<keyof IsianProfil, string>> = {};
  const angka = (v: string) => (v.trim() === "" ? null : Number(v.replace(",", ".")));
  const rentang = (kunciKolom: keyof IsianProfil, v: string, min: number, maks: number, nama: string, bulat = false) => {
    const n = angka(v);
    if (n === null) return;
    if (Number.isNaN(n) || n < min || n > maks) g[kunciKolom] = `${nama} harus antara ${min} dan ${maks}.`;
    else if (bulat && !Number.isInteger(n)) g[kunciKolom] = `${nama} harus bilangan bulat.`;
  };
  if (!i.nama.trim()) g.nama = "Nama lengkap wajib diisi.";
  rentang("semester", i.semester, 1, 14, "Semester", true);
  rentang("ipk", i.ipk, 0, 4, "IPK");
  rentang("ips_terakhir", i.ips_terakhir, 0, 4, "IPS");
  rentang("toefl", i.toefl, 0, 677, "Skor TOEFL");
  rentang("ielts", i.ielts, 0, 9, "Skor IELTS");
  const gaji = angka(i.penghasilan_orang_tua);
  if (gaji !== null && (Number.isNaN(gaji) || gaji < 0)) g.penghasilan_orang_tua = "Penghasilan tidak boleh negatif.";
  if (i.tanggal_lahir && new Date(i.tanggal_lahir) > new Date()) g.tanggal_lahir = "Tanggal lahir tidak boleh di masa depan.";
  return g;
}

/** Urutan bagian formulir profil beserta data utama yang menjadi tanggungannya. */
export const BAGIAN_PROFIL: { id: string; judul: string; butir: string[] }[] = [
  { id: "identitas", judul: "Identitas", butir: ["Tanggal lahir", "Kewarganegaraan"] },
  { id: "akademik", judul: "Akademik", butir: ["Jenjang", "Semester", "IPK", "Jenis kampus"] },
  { id: "bahasa", judul: "Bahasa", butir: [] },
  { id: "domisili", judul: "Domisili", butir: ["Kota domisili"] },
  { id: "ekonomi", judul: "Ekonomi", butir: [] },
  { id: "minat", judul: "Minat", butir: [] },
];

/** Jumlah data utama yang masih kosong pada setiap bagian, dari daftar `kosong` milik kelengkapanProfil. */
export function kosongPerBagian(kosong: string[]): Record<string, number> {
  return Object.fromEntries(BAGIAN_PROFIL.map((b) => [b.id, b.butir.filter((x) => kosong.includes(x)).length]));
}
