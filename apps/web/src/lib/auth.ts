import { apiFetch, api } from "./api";
import { bersihkanLuring } from "./luring";
import { tokenStore } from "./token";
import type { HasilDaftar, TokenOut } from "./types";

export async function masuk(email: string, kataSandi: string) {
  const r = await apiFetch<TokenOut>("/auth/login", {
    method: "POST",
    body: JSON.stringify({ email, kata_sandi: kataSandi }),
  });
  tokenStore.simpan(r.data);
}

/** Peran yang boleh dipilih sendiri saat daftar. Peran admin diberikan oleh admin sistem. */
export type PeranDaftar = "mahasiswa" | "dosen";

export async function daftar(nama: string, email: string, kataSandi: string, peran: PeranDaftar = "mahasiswa") {
  const r = await apiFetch<HasilDaftar>("/auth/register", {
    method: "POST",
    body: JSON.stringify({ nama, email, kata_sandi: kataSandi, peran }),
  });
  tokenStore.simpan(r.data);
  return r.data.pengguna;
}

export async function keluar() {
  try {
    await api("/auth/logout", { method: "POST" });
  } catch {
    /* token mungkin sudah tidak berlaku; tetap hapus di sisi klien */
  }
  tokenStore.hapus();
  await bersihkanLuring();
}
