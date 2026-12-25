const BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"];
export const NAMA_BULAN = BULAN;

/** Tanggal "2026-12-01" menjadi "1 Desember 2026". Nilai kosong atau tak valid menjadi tanda hubung. */
export function tanggalIndo(iso?: string | null): string {
  if (!iso) return "-";
  const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(iso);
  if (!m) return "-";
  return `${Number(m[3])} ${BULAN[Number(m[2]) - 1]} ${m[1]}`;
}

/** "25 Desember 2026 pukul 10.35" menurut jam perangkat. */
export function waktuIndo(iso: string): string {
  const t = new Date(iso);
  const jam = [t.getHours(), t.getMinutes()].map((n) => String(n).padStart(2, "0")).join(".");
  return `${t.getDate()} ${BULAN[t.getMonth()]} ${t.getFullYear()} pukul ${jam}`;
}

/** Selisih hari dari hari ini (zona waktu lokal) ke tanggal ISO. */
export function sisaHari(iso?: string | null, sekarang: Date = new Date()): number | null {
  if (!iso) return null;
  const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(iso);
  if (!m) return null;
  const target = Date.UTC(Number(m[1]), Number(m[2]) - 1, Number(m[3]));
  const hariIni = Date.UTC(sekarang.getFullYear(), sekarang.getMonth(), sekarang.getDate());
  return Math.round((target - hariIni) / 86400000);
}

export function labelSisa(iso?: string | null): string {
  const s = sisaHari(iso);
  if (s === null) return "Cek laman resmi";
  if (s < 0) return "Sudah lewat";
  if (s === 0) return "Hari ini";
  return `${s} hari lagi`;
}

/** Tulisan tombol tautan yang jujur tentang tujuannya, dan catatan bila bukan laman beasiswanya langsung. */
export function labelTautan(jenis?: string | null): { tombol: string; catatan: string | null } {
  if (jenis === "informasi")
    return { tombol: "Buka laman informasi", catatan: "Ini artikel di situs informasi beasiswa. Pastikan lagi ke penyelenggaranya sebelum mendaftar." };
  if (jenis === "situs")
    return { tombol: "Buka situs penyelenggara", catatan: "Laman khusus beasiswa ini belum ditemukan. Cari namanya di situs penyelenggara." };
  return { tombol: "Buka laman resmi", catatan: null };
}

export const LABEL_KATEGORI: Record<string, string> = {
  memenuhi: "Memenuhi",
  hampir_memenuhi: "Hampir memenuhi",
  belum_memenuhi: "Belum memenuhi",
};

export const LABEL_SYARAT: Record<string, string> = {
  ipk_minimum: "IPK minimum",
  semester_minimum: "Semester minimum",
  semester_maksimum: "Semester maksimum",
  jenjang: "Jenjang",
  jenis_kampus: "Jenis kampus",
  domisili: "Domisili",
  usia_maksimum: "Usia maksimum",
  sertifikat_bahasa: "Sertifikat bahasa",
  penghasilan_maksimum: "Penghasilan orang tua maksimum",
  kewarganegaraan: "Kewarganegaraan",
  berkas_pendukung: "Berkas pendukung",
  lainnya: "Persyaratan lain",
};

export function nilaiBatas(v?: Record<string, unknown> | null): string {
  if (!v) return "";
  return Object.entries(v)
    .map(([k, x]) => {
      const isi = Array.isArray(x) ? x.join(", ") : String(x);
      return k === "nilai" || k === "teks" ? isi : `${k.replace(/_/g, " ")}: ${isi}`;
    })
    .join("; ");
}

export function inisial(nama: string): string {
  return nama
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((k) => k[0]?.toUpperCase())
    .join("");
}
