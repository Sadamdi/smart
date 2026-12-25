import { useInfiniteQuery, useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { BookOpenText, ChartNoAxesColumn, GraduationCap, Handshake, Map, MessagesSquare, type LucideIcon } from "lucide-react";
import { ApiError, apiFetch } from "./api";
import type { BeasiswaDetail, BeasiswaRingkas, NegaraTujuan } from "./types";

export type Agenda = { tanggal: string; judul: string; jenis: string; keterangan?: string | null; tautan?: string | null; contoh: boolean };
export type Butir = { judul: string; isi: string; tautan?: string | null };
export type Konten = { agenda: Agenda[]; panduan: Butir[]; tanya: { tanya: string; jawab: string }[]; mentoring: Butir[]; skema: Butir[]; mitra: Butir[]; arsip: Butir[] };
export type Jumlah = { nilai: string; jumlah: number };
export type Laporan = { jumlah_data: number; jumlah_laporan: number; diperbarui: string | null; grafik: { judul: string; isi: Jumlah[] }[] };
export type LaporanMasuk = { id: string; nama: string; jumlah_baris: number; diunggah_pada: string; kolom: string[] };
export type KolomLaporan = { judul: string; larangan: string | null; disarankan: boolean; ragam: number; contoh: Jumlah[] };
export type HasilPeriksa = { jumlah_baris: number; kolom: KolomLaporan[] };
export type Ringkasan = { jumlah: number; segera_tutup: number; negara: NegaraTujuan[] };

/** Enam bidang portal. Urutan dan isinya mengikuti rancangan pengelola; warnanya bergerak dari malam ke fajar. */
export const BIDANG: { href: string; menu: string; judul: string; ket: string; butir: string[]; ikon: LucideIcon; latar: string }[] = [
  { href: "/pemetaan", menu: "Pemetaan Dosen", judul: "Pemetaan Dosen dan Kebutuhan Studi Doktoral", ket: "Gambaran kualifikasi, minat riset, dan rencana studi lanjut.", butir: ["Pemetaan kualifikasi dan minat riset", "Analisis kebutuhan studi doktor", "Roadmap studi lanjut prodi"], ikon: Map, latar: "bidang-1" },
  { href: "/panduan", menu: "Information Hub", judul: "Doctoral Information Hub", ket: "Panduan pendaftaran dan jawaban untuk pertanyaan yang sering muncul.", butir: ["Panduan dan prosedur pendaftaran", "Informasi negara dan beasiswa", "Tenggat terdekat", "Tanya jawab seputar doktor"], ikon: BookOpenText, latar: "bidang-2" },
  { href: "/kegiatan", menu: "Talk dan Mentoring", judul: "Doctoral Talk dan Mentoring", ket: "Jadwal talkshow, mentoring, dan boot camp, beserta arsip materinya.", butir: ["Jadwal talkshow", "Program mentoring dosen", "Doctoral boot camp", "Arsip rekaman dan materi"], ikon: MessagesSquare, latar: "bidang-3" },
  { href: "/kemitraan", menu: "Kemitraan", judul: "Kemitraan Program Doktor", ket: "Skema kerja sama dan universitas mitra dalam dan luar negeri.", butir: ["Daftar universitas mitra", "Skema double degree dan joint research", "Prosedur pengajuan kemitraan"], ikon: Handshake, latar: "bidang-4" },
  { href: "/beasiswa-doktoral", menu: "Beasiswa", judul: "Fasilitasi Beasiswa Studi Doktoral", ket: "Beasiswa S3 dari laman resmi penyelenggara, bisa dibaca tanpa akun.", butir: ["Beasiswa dalam negeri", "Beasiswa luar negeri", "Syarat dan berkas dari laman resmi"], ikon: GraduationCap, latar: "bidang-5" },
  { href: "/statistik", menu: "Dashboard", judul: "Dashboard Monitoring Studi Doktoral", ket: "Statistik beasiswa S3 dan perkembangan studi dosen.", butir: ["Statistik beasiswa S3", "Sebaran negara tujuan", "Status progres studi dosen"], ikon: ChartNoAxesColumn, latar: "bidang-6" },
];
export const bidang = (href: string) => BIDANG.find((b) => b.href === href)!;

const baca = async <T,>(jalur: string) => (await apiFetch<T>(`/publik${jalur}`)).data;
const LAMA = { staleTime: 5 * 60_000 };

export const useKonten = () => useQuery({ queryKey: ["publik", "konten"], queryFn: () => baca<Konten>("/konten"), ...LAMA });
export const useRingkasan = () => useQuery({ queryKey: ["publik", "ringkasan"], queryFn: () => baca<Ringkasan>("/ringkasan?jenjang=S3"), ...LAMA });
/** Dibaca ulang tiap menit supaya Dashboard yang sedang terbuka mengikuti laporan yang baru masuk. */
export const useLaporan = () => useQuery({ queryKey: ["publik", "laporan"], queryFn: () => baca<Laporan>("/laporan"), refetchInterval: 60_000, refetchOnWindowFocus: true });
export const useDetailPublik = (id: string) => useQuery({ queryKey: ["publik", "beasiswa", id], queryFn: () => baca<BeasiswaDetail>(`/beasiswa/${id}`), ...LAMA });

export function useBeasiswaS3(saring: { q: string; negara: string; wilayah: string }) {
  return useInfiniteQuery({
    queryKey: ["publik", "daftar", saring],
    initialPageParam: "",
    queryFn: async ({ pageParam }) => {
      const p = new URLSearchParams({ jenjang: "S3", batas: "12" });
      for (const [k, v] of Object.entries({ ...saring, kursor: pageParam })) if (v) p.set(k, v);
      const r = await apiFetch<BeasiswaRingkas[]>(`/publik/beasiswa?${p}`);
      return { item: r.data, berikut: r.meta?.kursor_berikut ?? null };
    },
    getNextPageParam: (h) => h.berikut ?? undefined,
    ...LAMA,
  });
}

/** Pintu pengelola. Kodenya hanya dipegang selama halaman terbuka, tidak disimpan di perangkat. */
async function pengelola<T>(kode: string, jalur = "", init: RequestInit = {}) {
  // Kepala HTTP hanya menerima huruf ASCII; kode yang benar selalu ASCII.
  if (!/^[\x21-\x7e]+$/.test(kode)) throw new ApiError("UNAUTHORIZED", "Kode pengelola salah", 401);
  return (await apiFetch<T>(`/pengelola/laporan${jalur}`, { ...init, headers: { "X-Kode-Pengelola": kode } })).data;
}

export const KUNCI_MASUK = ["pengelola", "laporan"];
export const bacaLaporanMasuk = (kode: string) => pengelola<LaporanMasuk[]>(kode);
export const useLaporanMasuk = (kode: string) => useQuery({ queryKey: KUNCI_MASUK, queryFn: () => bacaLaporanMasuk(kode) });

export const usePeriksaLaporan = (kode: string) =>
  useMutation({
    mutationFn: (berkas: File) => {
      const fd = new FormData();
      fd.append("berkas", berkas);
      return pengelola<HasilPeriksa>(kode, "/periksa", { method: "POST", body: fd });
    },
  });

export function useUbahLaporan(kode: string) {
  const qc = useQueryClient();
  const onSuccess = async () => {
    void qc.invalidateQueries({ queryKey: ["publik", "laporan"] });
    await qc.invalidateQueries({ queryKey: KUNCI_MASUK });
  };
  const simpan = useMutation({
    mutationFn: ({ berkas, nama, kolom }: { berkas: File; nama: string; kolom: string[] }) => {
      const fd = new FormData();
      fd.append("berkas", berkas);
      fd.append("nama", nama);
      for (const k of kolom) fd.append("kolom", k);
      return pengelola<LaporanMasuk>(kode, "", { method: "POST", body: fd });
    },
    onSuccess,
  });
  const hapus = useMutation({ mutationFn: (id: string) => pengelola(kode, `/${id}`, { method: "DELETE" }), onSuccess });
  return { simpan, hapus };
}
