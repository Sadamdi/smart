import { z } from "zod";
import { unduhBerkas } from "./api";
import { simpanBerkas } from "./berkas";

export type StatusPengajuan = "menunggu" | "disetujui" | "ditolak";
export type JenisInstansi = "perguruan_tinggi" | "lembaga" | "asosiasi";

export type InstansiRingkas = { id: string; nama: string; jenis: JenisInstansi | string; domain_surel: string | null; status: string };
export type Pengajuan = {
  id: string;
  status: StatusPengajuan;
  alasan: string | null;
  catatan_keputusan: string | null;
  dibuat_pada: string | null;
  diputuskan_pada: string | null;
  instansi: InstansiRingkas;
  pemohon: { id: string; nama: string; email: string; peran: string };
  domain_surel_cocok: boolean;
};
export type DosenInstansi = {
  id: string | null;
  nama: string;
  email: string | null;
  jenis_identitas: "nidn" | "nuptk" | string;
  nomor_identitas: string;
  program_studi: string | null;
  jabatan_fungsional: string | null;
  pendidikan_terakhir: string | null;
  bidang_ilmu: string | null;
  minat_riset: string[] | null;
  jenjang_target: string | null;
  diubah_pada?: string | null;
  /** Pada pratinjau unggahan: baris ini memperbarui data yang sudah ada. */
  sudah_ada?: boolean;
};
export type GalatBaris = { baris: number; kolom: string | null; pesan: string };
export type HasilUnggah = {
  nama_berkas: string;
  total_baris: number;
  baris_sah: number;
  baru: number;
  diperbarui: number;
  disimpan: boolean;
  galat: GalatBaris[];
  peringatan: string[];
  pratinjau: DosenInstansi[];
};
export type HalamanDosen = { butir: DosenInstansi[]; total: number; halaman: number; per_halaman: number };
export type JumlahPerNilai = { nilai: string; jumlah: number };
export type RingkasanInstansi = {
  instansi: InstansiRingkas;
  total_dosen: number;
  profil_lengkap: number;
  per_jenjang_target: JumlahPerNilai[];
  per_jabatan_fungsional: JumlahPerNilai[];
  per_pendidikan_terakhir: JumlahPerNilai[];
  per_program_studi: JumlahPerNilai[];
  minat_teratas: JumlahPerNilai[];
  diperbarui_terakhir: string | null;
};

export const JENIS_INSTANSI: { nilai: JenisInstansi; label: string }[] = [
  { nilai: "perguruan_tinggi", label: "Perguruan tinggi" },
  { nilai: "lembaga", label: "Lembaga" },
  { nilai: "asosiasi", label: "Asosiasi" },
];

export const LABEL_STATUS: Record<StatusPengajuan, string> = {
  menunggu: "Menunggu keputusan",
  disetujui: "Disetujui",
  ditolak: "Ditolak",
};

export const LABEL_KOLOM: Record<string, string> = {
  nama: "Nama",
  email: "Email",
  nidn_atau_nuptk: "NIDN atau NUPTK",
  program_studi: "Program studi",
  jabatan_fungsional: "Jabatan fungsional",
  pendidikan_terakhir: "Pendidikan terakhir",
  bidang_ilmu: "Bidang ilmu",
  minat_riset: "Minat riset",
  jenjang_target: "Jenjang target",
};

export const EKSTENSI_TABEL = [".csv", ".xlsx"];
export const BATAS_TABEL_BYTE = 2 * 1024 * 1024;

export const unduhTemplat = async (bentuk: "xlsx" | "csv") =>
  simpanBerkas(await unduhBerkas(`/instansi/dosen/templat?bentuk=${bentuk}`, "Templat belum dapat diunduh. Coba lagi."), `templat-data-dosen.${bentuk}`);
export const unduhDataDosen = async () => simpanBerkas(await unduhBerkas("/instansi/dosen/ekspor", "Data dosen belum dapat diunduh. Coba lagi."), "data-dosen.xlsx");

/** Isian satu dosen dalam bentuk teks; aturan rincinya diperiksa server, sama dengan berkas unggahan. */
export const skemaDosen = z.object({
  nama: z.string().trim().min(1, "Nama wajib diisi").max(200),
  nidn_atau_nuptk: z
    .string()
    .trim()
    .transform((v) => v.replace(/[\s.-]/g, ""))
    .refine((v) => /^(\d{10}|\d{16})$/.test(v), "NIDN 10 digit atau NUPTK 16 digit"),
  email: z.union([z.literal(""), z.string().trim().email("Format email tidak valid")]),
  program_studi: z.string().trim().max(200),
  jabatan_fungsional: z.string(),
  pendidikan_terakhir: z.string(),
  bidang_ilmu: z.string().trim().max(200),
  minat_riset: z.string(),
  jenjang_target: z.string(),
});
export type IsianDosen = z.input<typeof skemaDosen>;

export const isianDosen = (d?: DosenInstansi): IsianDosen => ({
  nama: d?.nama ?? "",
  nidn_atau_nuptk: d?.nomor_identitas ?? "",
  email: d?.email ?? "",
  program_studi: d?.program_studi ?? "",
  jabatan_fungsional: d?.jabatan_fungsional ?? "",
  pendidikan_terakhir: d?.pendidikan_terakhir ?? "",
  bidang_ilmu: d?.bidang_ilmu ?? "",
  minat_riset: (d?.minat_riset ?? []).join(", "),
  jenjang_target: d?.jenjang_target ?? "",
});

/** Kolom kosong dikirim null; minat riset dipisah koma. */
export function muatanDosen(v: z.output<typeof skemaDosen>) {
  const { minat_riset, ...teks } = v;
  const minat = minat_riset.split(",").map((x) => x.trim()).filter(Boolean);
  return { ...Object.fromEntries(Object.entries(teks).map(([k, x]) => [k, x || null])), minat_riset: minat.length ? minat : null };
}

const domain = /^@?[a-z0-9-]+(\.[a-z0-9-]+)+$/i;

export const skemaPengajuan = z.object({
  nama_instansi: z.string().trim().min(3, "Nama instansi minimal 3 karakter").max(200),
  jenis: z.enum(["perguruan_tinggi", "lembaga", "asosiasi"]),
  domain_surel: z
    .string()
    .trim()
    .max(120)
    .refine((v) => v === "" || domain.test(v), "Domain surel tidak valid, contoh: uin-malang.ac.id"),
  alasan: z.string().trim().min(10, "Jelaskan peran Anda di instansi, minimal 10 karakter").max(1000),
});
export type IsianPengajuan = z.infer<typeof skemaPengajuan>;

export const muatanPengajuan = (v: IsianPengajuan) => ({
  nama_instansi: v.nama_instansi.trim(),
  jenis: v.jenis,
  domain_surel: v.domain_surel.trim() ? v.domain_surel.trim().replace(/^@/, "").toLowerCase() : null,
  alasan: v.alasan.trim(),
});

/** Kelompokkan galat menurut nomor baris agar satu baris tampil satu kali dengan semua masalahnya. */
export function galatPerBaris(galat: GalatBaris[]): { baris: number; pesan: string[] }[] {
  const peta = new Map<number, string[]>();
  for (const g of galat) {
    const teks = g.kolom ? `${LABEL_KOLOM[g.kolom] ?? g.kolom}: ${g.pesan}` : g.pesan;
    peta.set(g.baris, [...(peta.get(g.baris) ?? []), teks]);
  }
  return [...peta.entries()].sort((a, b) => a[0] - b[0]).map(([baris, pesan]) => ({ baris, pesan }));
}

export function persen(bagian: number, total: number) {
  return total > 0 ? Math.round((bagian / total) * 100) : 0;
}

export function periksaBerkasTabel(f: { name: string; size: number }): string | null {
  const ext = f.name.slice(f.name.lastIndexOf(".")).toLowerCase();
  if (!EKSTENSI_TABEL.includes(ext)) return "Tipe berkas harus CSV atau XLSX.";
  if (f.size > BATAS_TABEL_BYTE) return "Ukuran berkas maksimal 2 MB. Pecah menjadi beberapa berkas.";
  if (f.size === 0) return "Berkas kosong.";
  return null;
}
