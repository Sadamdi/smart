import { apiFetch, kirim } from "./api";

export type TujuanVerifikasi = "email_akun" | "ganti_sandi" | "ganti_email" | "hapus_akun";
export type KeadaanVerifikasi = "menunggu" | "disetujui" | "ditolak" | "kedaluwarsa" | "dipakai";
export type PermintaanVerifikasi = { tujuan: TujuanVerifikasi; kata_sandi?: string; email_baru?: string };
/** `perlu` false: pengiriman email di server mati, jadi perubahan langsung dikerjakan tanpa kode. */
export type Verifikasi = { perlu: boolean; id: string | null; dikirim_ke: string | null; berlaku_detik: number; jeda_detik: number };
/** Dikirim bersama perubahannya. Tanpa kode bila sudah disetujui lewat tautan di email. */
export type BuktiVerifikasi = { verifikasi_id?: string; kode?: string };
export type IsiTautan = { tujuan: TujuanVerifikasi; email: string; status: KeadaanVerifikasi; diminta_pada: string };

export const NAMA_TUJUAN: Record<TujuanVerifikasi, string> = {
  email_akun: "Verifikasi email",
  ganti_sandi: "Ganti kata sandi",
  ganti_email: "Ganti email",
  hapus_akun: "Hapus akun",
};

export const mintaVerifikasi = async (p: PermintaanVerifikasi) => (await kirim<Verifikasi>("/auth/verifikasi", "POST", p)).data;
export const keadaanVerifikasi = async (id: string) => (await kirim<{ status: KeadaanVerifikasi }>(`/auth/verifikasi/${id}`, "GET")).data.status;

const pos = async (jalur: string, isi: unknown) => (await apiFetch<IsiTautan>(jalur, { method: "POST", body: JSON.stringify(isi) })).data;
export const periksaTautan = (rahasia: string) => pos("/auth/tautan/periksa", { rahasia });
export const putuskanTautan = (rahasia: string, setuju: boolean) => pos("/auth/tautan/putuskan", { rahasia, setuju });
