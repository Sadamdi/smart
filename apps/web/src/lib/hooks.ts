"use client";
import { useInfiniteQuery, useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api, kirim } from "./api";
import type { InstansiKelola, KodeAkses, KodeBaru, MuatanUndangan } from "./akses";
import type { MulaiDuaLangkah, StatusDuaLangkah } from "./duaLangkah";
import type { DosenInstansi, HalamanDosen, HasilUnggah, Pengajuan, RingkasanInstansi } from "./instansi";
import type { SesiChat,
  ButirMemori,
  StatistikMemori,
  StatistikChat,
  Acara,
  AntreanItem,
  BeasiswaDetail,
  BeasiswaRingkas,
  Chat,
  ChecklistBeasiswa,
  DetailAdmin,
  Dokumen,
  Laporan,
  NegaraTujuan,
  Notifikasi,
  PengaturanAdmin,
  Pengguna,
  ProfilDosen,
  ReferensiWilayah,
  Rekomendasi,
  Ringkasan,
  Sumber,
  Tersimpan,
  TokenOut,
  Tugas,
} from "./types";

export const kunci = {
  saya: ["saya"] as const,
  rekom: (k?: string, w?: string, u?: string, m?: number) => ["rekomendasi", k ?? "semua", w ?? "semua", u ?? "kecocokan", m ?? 0] as const,
  ringkasan: (w?: string) => ["rekomendasi", "ringkasan", w ?? "semua"] as const,
  tersimpan: ["tersimpan"] as const,
  checklist: ["checklist"] as const,
  kalender: ["kalender"] as const,
  dokumen: ["dokumen"] as const,
  notif: ["notifikasi"] as const,
  dosen: ["dosen", "profil"] as const,
  duaLangkah: ["dua-langkah"] as const,
  pengajuanSaya: ["instansi", "pengajuan", "saya"] as const,
  pengajuanAdmin: (status: string) => ["admin", "pengajuan-peran", status] as const,
  instansi: ["instansi", "data"] as const,
  kelolaInstansi: ["admin", "instansi"] as const,
  lupaSandi: ["admin", "lupa-sandi"] as const,
};

const ambil = async <T>(path: string) => (await api<T>(path)).data;

export const useSaya = (aktif = true) => useQuery({ queryKey: kunci.saya, queryFn: () => ambil<Pengguna>("/me"), enabled: aktif, retry: false });
export const useWilayah = () =>
  useQuery({ queryKey: ["referensi", "wilayah"], queryFn: () => ambil<ReferensiWilayah>("/referensi/wilayah"), staleTime: Infinity });
export const useRekomendasi = (kategori?: string, wilayah?: string, urut: string = "kecocokan", minPeluang = 0) =>
  useQuery({
    queryKey: kunci.rekom(kategori, wilayah, urut, minPeluang),
    queryFn: () => {
      const q = new URLSearchParams();
      if (kategori) q.set("kategori", kategori);
      if (wilayah) q.set("wilayah", wilayah);
      q.set("urut", urut);
      q.set("tanpa_dilewati", "true");
      if (minPeluang) q.set("min_peluang", String(minPeluang));
      return ambil<Rekomendasi[]>(`/rekomendasi${q.size ? `?${q}` : ""}`);
    },
  });
export const useRingkasan = (wilayah?: string) =>
  useQuery({
    queryKey: kunci.ringkasan(wilayah),
    queryFn: () => ambil<Ringkasan>(`/rekomendasi/ringkasan${wilayah ? `?wilayah=${wilayah}` : ""}`),
  });
export const useTersimpan = () => useQuery({ queryKey: kunci.tersimpan, queryFn: () => ambil<Tersimpan[]>("/me/tersimpan") });
export const useChecklist = () => useQuery({ queryKey: kunci.checklist, queryFn: () => ambil<ChecklistBeasiswa[]>("/me/checklist") });
export const useKalender = (dari?: string, sampai?: string) =>
  useQuery({
    queryKey: [...kunci.kalender, dari, sampai],
    queryFn: () => {
      const q = new URLSearchParams();
      if (dari) q.set("dari", dari);
      if (sampai) q.set("sampai", sampai);
      return ambil<Acara[]>(`/me/kalender${q.size ? `?${q}` : ""}`);
    },
  });
export const useDokumen = () => useQuery({ queryKey: kunci.dokumen, queryFn: () => ambil<Dokumen[]>("/me/dokumen") });
/** Kuncinya di bawah "dokumen", jadi ikut segar setiap ada unggahan atau penghapusan. */
export const usePenyimpanan = () =>
  useQuery({ queryKey: [...kunci.dokumen, "penyimpanan"], queryFn: () => ambil<{ terpakai_byte: number; maks_byte: number; persen: number; dokumen_profil: number; dokumen_chat: number }>("/me/dokumen/penyimpanan") });
export const useNotifikasi = () => useQuery({ queryKey: kunci.notif, queryFn: () => ambil<Notifikasi[]>("/notifikasi") });
export const useDetail = (id: string) =>
  useQuery({ queryKey: ["beasiswa", id], queryFn: () => ambil<BeasiswaDetail>(`/beasiswa/${id}`) });

export const useNegara = () =>
  useQuery({ queryKey: ["jelajah", "negara"], queryFn: () => ambil<NegaraTujuan[]>("/beasiswa/negara"), staleTime: 5 * 60_000 });

/** Provinsi kantor penyelenggara beasiswa dalam negeri, terbanyak dahulu; dibentuk seperti daftar negara. */
export const useProvinsi = (aktif = true) =>
  useQuery({
    enabled: aktif,
    queryKey: ["jelajah", "provinsi"],
    queryFn: async () => (await ambil<{ provinsi: string; jumlah: number }[]>("/beasiswa/provinsi")).map((p): NegaraTujuan => ({ negara: p.provinsi, jumlah: p.jumlah, luar_negeri: false })),
    staleTime: 5 * 60_000,
  });

export function useJelajah(filter: { q: string; jenjang: string; negara: string; provinsi?: string; wilayah?: string }, aktif = true) {
  return useInfiniteQuery({
    enabled: aktif,
    queryKey: ["jelajah", filter],
    initialPageParam: "",
    queryFn: async ({ pageParam }) => {
      const q = new URLSearchParams({ batas: "12" });
      if (filter.q) q.set("q", filter.q);
      if (filter.jenjang) q.set("jenjang", filter.jenjang);
      if (filter.negara) q.set("negara", filter.negara);
      if (filter.provinsi) q.set("provinsi", filter.provinsi);
      if (filter.wilayah) q.set("wilayah", filter.wilayah);
      if (pageParam) q.set("kursor", pageParam);
      const r = await api<BeasiswaRingkas[]>(`/beasiswa?${q}`);
      return { item: r.data, berikut: r.meta?.kursor_berikut ?? null };
    },
    getNextPageParam: (h) => h.berikut ?? undefined,
  });
}

export const useStatusChat = () => useQuery({ queryKey: ["chat", "status"], queryFn: () => ambil<{ tersedia: boolean }>("/chat/status") });
/** Isi satu sesi chat; tanpa sesi (percakapan baru) tidak ada yang dimuat. */
export const useRiwayatChat = (sesiId: string | null) =>
  useQuery({
    queryKey: ["chat", "riwayat", sesiId],
    queryFn: () => ambil<Chat[]>(`/chat/riwayat?sesi_id=${sesiId}`),
    enabled: sesiId !== null,
  });
export const useSesiChat = () => useQuery({ queryKey: ["chat", "sesi"], queryFn: () => ambil<SesiChat[]>("/chat/sesi") });

// Admin
export const useAntrean = () => useQuery({ queryKey: ["admin", "antrean"], queryFn: () => ambil<AntreanItem[]>("/admin/antrean-validasi") });
export const useDetailAdmin = (id: string) =>
  useQuery({ queryKey: ["admin", "beasiswa", id], queryFn: () => ambil<DetailAdmin>(`/admin/beasiswa/${id}`) });
export const useSumber = () => useQuery({ queryKey: ["admin", "sumber"], queryFn: () => ambil<Sumber[]>("/admin/sumber") });
export const usePengaturan = () =>
  useQuery({ queryKey: ["admin", "pengaturan"], queryFn: () => ambil<PengaturanAdmin>("/admin/pengaturan") });
export const useLaporan = () => useQuery({ queryKey: ["admin", "laporan"], queryFn: () => ambil<Laporan>("/admin/laporan") });

/** Mutasi generik: kirim lalu batalkan cache kunci terkait. */
export function useAksi<V, R = unknown>(fn: (v: V) => Promise<R>, ...batal: (readonly unknown[])[]) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: fn,
    onSuccess: () => Promise.all(batal.map((k) => qc.invalidateQueries({ queryKey: k as unknown[] }))),
  });
}

export const aksiTugas = {
  buat: (v: { judul: string; tanggal: string }) => kirim<Tugas>("/me/tugas", "POST", v),
  ubah: (v: { id: string; selesai?: boolean; judul?: string; tanggal?: string }) => {
    const { id, ...isi } = v;
    return kirim<Tugas>(`/me/tugas/${id}`, "PUT", isi);
  },
  hapus: (id: string) => kirim(`/me/tugas/${id}`, "DELETE"),
};

export const useProfilDosen = (aktif = true) =>
  useQuery({ queryKey: kunci.dosen, queryFn: () => ambil<ProfilDosen | null>("/me/dosen"), enabled: aktif });
export const aksiDosen = {
  simpan: (v: unknown) => kirim<ProfilDosen>("/me/dosen", "PUT", v),
  ambilPublikasi: () => kirim<ProfilDosen>("/me/dosen/publikasi", "POST"),
};

export const useStatusDuaLangkah = (aktif = true) =>
  useQuery({ queryKey: kunci.duaLangkah, queryFn: () => ambil<StatusDuaLangkah>("/auth/dua-langkah/status"), enabled: aktif, retry: false });
export const aksiDuaLangkah = {
  mulai: async () => (await kirim<MulaiDuaLangkah>("/auth/dua-langkah/mulai", "POST")).data,
  aktifkan: async (kode: string) => (await kirim<TokenOut>("/auth/dua-langkah/aktifkan", "POST", { kode })).data,
  verifikasi: async (kode: string) => (await kirim<TokenOut>("/auth/dua-langkah/verifikasi", "POST", { kode })).data,
};

export const useMemori = () => useQuery({ queryKey: ["memori", "daftar"], queryFn: () => ambil<ButirMemori[]>("/me/memori") });
export const useStatistikMemori = () => useQuery({ queryKey: ["memori", "statistik"], queryFn: () => ambil<StatistikMemori>("/me/memori/statistik") });
export const useStatistikChat = () => useQuery({ queryKey: ["chat", "statistik"], queryFn: () => ambil<StatistikChat>("/chat/statistik") });

/** Saran pertanyaan lanjutan dari model di server; kosong bila model gagal (halaman memakai saran bawaan). */
export const useSaranChat = (sesiId: string | null, aktif: boolean) =>
  useQuery({
    queryKey: ["chat", "saran", sesiId],
    queryFn: () => ambil<string[]>(`/chat/saran?sesi_id=${sesiId}`),
    enabled: aktif && sesiId !== null,
    staleTime: 60_000,
    retry: false,
  });

export const usePengajuanSaya = () =>
  useQuery({ queryKey: kunci.pengajuanSaya, queryFn: () => ambil<Pengajuan | null>("/instansi/pengajuan/saya") });
export const usePengajuanAdmin = (status: string) =>
  useQuery({ queryKey: kunci.pengajuanAdmin(status), queryFn: () => ambil<Pengajuan[]>(`/admin/pengajuan-peran?status=${status}`) });
export const useRingkasanInstansi = () =>
  useQuery({ queryKey: [...kunci.instansi, "ringkasan"], queryFn: () => ambil<RingkasanInstansi>("/instansi/ringkasan") });
export const useDosenInstansi = (cari: string, halaman: number, perHalaman = 25) =>
  useQuery({
    queryKey: [...kunci.instansi, "dosen", cari, halaman, perHalaman],
    queryFn: () => {
      const q = new URLSearchParams({ halaman: String(halaman), per_halaman: String(perHalaman) });
      if (cari.trim()) q.set("cari", cari.trim());
      return ambil<HalamanDosen>(`/instansi/dosen?${q}`);
    },
    placeholderData: (lama) => lama,
  });
export const aksiInstansi = {
  ajukan: async (v: unknown) => (await kirim<Pengajuan>("/instansi/pengajuan", "POST", v)).data,
  putuskan: async (v: { id: string; setujui: boolean; catatan?: string }) =>
    (await kirim<Pengajuan>(`/admin/pengajuan-peran/${v.id}/putuskan`, "POST", { setujui: v.setujui, catatan: v.catatan || null })).data,
  unggah: async (v: { berkas: File; simpan: boolean }) => {
    const fd = new FormData();
    fd.set("berkas", v.berkas);
    return (await api<HasilUnggah>(`/instansi/dosen/unggah?simpan=${v.simpan}`, { method: "POST", body: fd })).data;
  },
  hapus: (id: string) => kirim(`/instansi/dosen/${id}`, "DELETE"),
  simpanDosen: async (v: { id?: string | null; isi: unknown }) =>
    (await kirim<DosenInstansi>(v.id ? `/instansi/dosen/${v.id}` : "/instansi/dosen", v.id ? "PUT" : "POST", v.isi)).data,
};

export const useKelolaInstansi = () => useQuery({ queryKey: kunci.kelolaInstansi, queryFn: () => ambil<InstansiKelola[]>("/admin/instansi") });
export const useLupaSandi = () => useQuery({ queryKey: kunci.lupaSandi, queryFn: () => ambil<KodeAkses[]>("/admin/lupa-sandi") });
export const aksiAkses = {
  undang: async (v: MuatanUndangan) => (await kirim<KodeBaru>("/admin/instansi/undangan", "POST", v)).data,
  cabutAdmin: ({ id, ...isi }: { id: string; alasan: string; peran_baru: string }) => kirim(`/admin/instansi/admin/${id}/cabut`, "POST", isi),
  terbitkan: async (id: string) => (await kirim<KodeBaru>(`/admin/lupa-sandi/${id}/terbitkan`, "POST")).data,
  cabutKode: (id: string) => kirim(`/admin/kode-akses/${id}`, "DELETE"),
};
