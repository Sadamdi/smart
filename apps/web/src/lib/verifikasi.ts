import { apiFetch, kirim } from "./api";

export type TujuanVerifikasi = "email_akun" | "ganti_sandi" | "ganti_email" | "hapus_akun";
export type KeadaanVerifikasi = "menunggu" | "disetujui" | "ditolak" | "kedaluwarsa" | "dipakai";
/** Ganti email: tanpa `email_baru` kodenya ke alamat lama. Dengan `email_baru` kodenya ke alamat baru, disertai izin dari langkah pertama. */
export type PermintaanVerifikasi = { tujuan: TujuanVerifikasi; email_baru?: string; izin_id?: string; kata_sandi?: string };
/** `perlu` false: pengiriman email di server mati, jadi buktinya kata sandi akun. */
export type Verifikasi = { perlu: boolean; id: string | null; dikirim_ke: string | null; berlaku_detik: number; jeda_detik: number };
/** Dikirim bersama perubahannya. Tanpa kode bila sudah disetujui lewat kode sebelumnya atau tautan di email. */
export type BuktiVerifikasi = { verifikasi_id?: string; kode?: string; kata_sandi?: string };
export type IsiTautan = { tujuan: TujuanVerifikasi; email: string; status: KeadaanVerifikasi; diminta_pada: string; alamat_baru?: boolean };

export const NAMA_TUJUAN: Record<TujuanVerifikasi, string> = {
  email_akun: "Verifikasi email",
  ganti_sandi: "Ganti kata sandi",
  ganti_email: "Ganti email",
  hapus_akun: "Hapus akun",
};

export const mintaVerifikasi = async (p: PermintaanVerifikasi) => (await kirim<Verifikasi>("/auth/verifikasi", "POST", p)).data;
/** Kode benar membuka formulir perubahannya. Sesudah ini kode dan tautannya tidak berlaku lagi. */
export const konfirmasiKode = (id: string, kode: string) => kirim(`/auth/verifikasi/${id}/kode`, "POST", { kode });
export const keadaanVerifikasi = async (id: string) => (await kirim<{ status: KeadaanVerifikasi }>(`/auth/verifikasi/${id}`, "GET")).data.status;

export async function tandaiEmail(bukti: BuktiVerifikasi) {
  try {
    await kirim("/auth/verifikasi-email", "POST", bukti);
  } catch (x) {
    // Tautan di email menyelesaikannya sendiri, jadi permintaan dari sini bisa datang terlambat.
    const saya = (await kirim<{ email_terverifikasi_pada?: string | null }>("/me", "GET")).data;
    if (!saya.email_terverifikasi_pada) throw x;
  }
}

const pos = async (jalur: string, isi: unknown) => (await apiFetch<IsiTautan>(jalur, { method: "POST", body: JSON.stringify(isi) })).data;
export const periksaTautan = (rahasia: string) => pos("/auth/tautan/periksa", { rahasia });
export const putuskanTautan = (rahasia: string, setuju: boolean) => pos("/auth/tautan/putuskan", { rahasia, setuju });
