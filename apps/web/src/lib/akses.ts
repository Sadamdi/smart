import { apiFetch, kirim } from "./api";
import { masuk } from "./auth";
import type { InstansiRingkas } from "./instansi";
import { tokenStore } from "./token";
import type { TokenOut } from "./types";

export type JenisKode = "undangan_admin_instansi" | "atur_ulang_sandi";
export type IsiKode = { jenis: JenisKode; email: string; nama_instansi: string | null; sudah_punya_akun: boolean; kedaluwarsa_pada: string };
export type KodeAkses = {
  id: string;
  jenis: JenisKode;
  email: string;
  nama: string | null;
  status: "diminta" | "aktif" | "dipakai" | "dicabut" | "kedaluwarsa";
  nama_instansi: string | null;
  dibuat_pada: string | null;
  kedaluwarsa_pada: string | null;
};
/** `terkirim` false: email mati atau gagal, admin mengirim kodenya sendiri. */
export type KodeBaru = KodeAkses & { kode: string; terkirim?: boolean };
export type InstansiKelola = InstansiRingkas & { jumlah_dosen: number; admin: { id: string; nama: string; email: string }[]; undangan: KodeAkses[] };
export type MuatanUndangan = { email: string; nama_instansi: string; jenis: string; domain_surel: string | null };

const pos = <T>(jalur: string, isi: unknown) => apiFetch<T>(jalur, { method: "POST", body: JSON.stringify(isi) });

/** True bila kodenya dikirim otomatis, false bila admin yang mengirim. */
export const mintaAturUlang = async (email: string) => (await pos<{ otomatis?: boolean }>("/auth/lupa-sandi", { email })).data?.otomatis ?? false;
export const periksaKode = async (kode: string) => (await pos<IsiKode>("/auth/kode/periksa", { kode })).data;

/** Kode 6 angka ditukar kode panjang untuk mengisi kata sandi baru. Kode dan tautan di emailnya langsung tidak berlaku. */
export const tukarKodeSandi = async (email: string, kode: string) => (await pos<{ kode: string }>("/auth/lupa-sandi/kode", { email, kode })).data.kode;
export async function aturUlangSandi(kode: string, kataSandi: string) {
  tokenStore.simpan((await pos<TokenOut>("/auth/atur-ulang-sandi", { kode, kata_sandi_baru: kataSandi })).data);
}
export async function terimaDenganAkunBaru(kode: string, nama: string, kataSandi: string) {
  tokenStore.simpan((await pos<TokenOut>("/auth/undangan/daftar", { kode, nama, kata_sandi: kataSandi })).data);
}
/** Undangan untuk email yang sudah punya akun: pemiliknya membuktikan diri dengan kata sandinya. */
export async function terimaDenganAkunLama(kode: string, email: string, kataSandi: string) {
  await masuk(email, kataSandi);
  await kirim("/auth/undangan/terima", "POST", { kode });
}

/** Kode ditaruh setelah tanda pagar supaya tidak ikut terkirim ke server mana pun saat tautannya dibuka. */
export const tautanKode = (kode: string, asal = window.location.origin) => `${asal}/kode#${kode}`;
export const kodeDariPagar = (pagar: string) => decodeURIComponent(pagar.replace(/^#/, "")).trim();

/** Surat siap kirim di aplikasi email admin, dipakai bila email otomatis mati atau gagal. */
export function suratKode(k: KodeBaru, tautan: string): string {
  const undangan = k.jenis === "undangan_admin_instansi";
  const judul = undangan ? `Undangan admin ${k.nama_instansi} di SMART` : "Kode atur ulang kata sandi SMART";
  const isi = undangan
    ? `Halo,\n\nAnda diundang menjadi admin ${k.nama_instansi} di SMART untuk mengelola data dosen instansi.\n\nBuka tautan ini, lalu buat kata sandi Anda sendiri:\n${tautan}\n\nAtau masukkan kode ini di halaman Punya kode: ${k.kode}\n\nKode berlaku 7 hari dan hanya bisa dipakai sekali. Abaikan email ini bila Anda tidak merasa terkait.`
    : `Halo,\n\nAda permintaan mengatur ulang kata sandi akun SMART Anda.\n\nBuka tautan ini, lalu buat kata sandi baru:\n${tautan}\n\nAtau masukkan kode ini di halaman Punya kode: ${k.kode}\n\nKode berlaku 24 jam dan hanya bisa dipakai sekali. Abaikan email ini bila Anda tidak memintanya.`;
  return `mailto:${encodeURIComponent(k.email)}?subject=${encodeURIComponent(judul)}&body=${encodeURIComponent(isi)}`;
}
