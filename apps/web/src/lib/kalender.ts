import { sisaHari } from "./format";
import type { Acara, ChecklistBeasiswa } from "./types";

export type RingkasanKalender = {
  /** Tenggat beasiswa tersimpan yang jatuh hari ini sampai tujuh hari lagi. */
  tenggatDekat: number;
  /** Tenggat terdekat yang belum lewat, bila ada. */
  berikutnya: Acara | null;
  berkasSiap: number;
  berkasTotal: number;
  tugasAktif: number;
};

/** Angka ringkas untuk kepala halaman Kalender dan Checklist. */
export function ringkasKalender(acara: Acara[], checklist: ChecklistBeasiswa[], sekarang?: Date): RingkasanKalender {
  const akanDatang = acara
    .filter((a) => a.jenis === "tenggat" && (sisaHari(a.tanggal, sekarang) ?? -1) >= 0)
    .sort((a, b) => a.tanggal.localeCompare(b.tanggal));
  const berkas = checklist.flatMap((c) => c.berkas);
  return {
    tenggatDekat: akanDatang.filter((a) => (sisaHari(a.tanggal, sekarang) ?? 99) <= 7).length,
    berikutnya: akanDatang[0] ?? null,
    berkasSiap: berkas.filter((b) => b.selesai).length,
    berkasTotal: berkas.length,
    tugasAktif: acara.filter((a) => a.jenis === "tugas" && !a.selesai).length,
  };
}

export const LABEL_JENIS_ACARA: Record<Acara["jenis"], string> = {
  tenggat: "Tenggat",
  rekomendasi: "Rekomendasi",
  tugas: "Tugas",
};

/** Kalimat penjelas acara di dialog rincian. */
export function keteranganAcara(a: Acara): string {
  if (a.jenis === "rekomendasi") return a.kategori === "memenuhi" ? "Direkomendasikan: memenuhi syarat" : "Direkomendasikan: hampir memenuhi";
  if (a.jenis === "tenggat") return "Tersimpan: tenggat pendaftaran";
  return "Tugas pribadi";
}
