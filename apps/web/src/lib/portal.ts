import { useInfiniteQuery, useQuery } from "@tanstack/react-query";
import { BookOpenText, ChartNoAxesColumn, GraduationCap, Handshake, Map, MessagesSquare, type LucideIcon } from "lucide-react";
import { apiFetch } from "./api";
import type { BeasiswaDetail, BeasiswaRingkas, NegaraTujuan } from "./types";

export type Agenda = { tanggal: string; judul: string; jenis: string; keterangan?: string | null; tautan?: string | null; contoh: boolean };
export type Butir = { judul: string; isi: string; tautan?: string | null };
export type Konten = { agenda: Agenda[]; panduan: Butir[]; tanya: { tanya: string; jawab: string }[]; mentoring: Butir[]; skema: Butir[]; mitra: Butir[]; arsip: Butir[] };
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
