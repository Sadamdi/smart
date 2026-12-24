"use client";
import { useSyncExternalStore } from "react";
import { bacaBrankas, tulisBrankas } from "./brankas";

/** Pilihan kecil di peramban: tampilan Rekomendasi dan panduan yang sudah dilihat. Bukan data pribadi, jadi tidak disegel. */
const pendengar = new Set<() => void>();
const memori = new Map<string, string>();

function ambil(k: string): string | null {
  try {
    return window.localStorage.getItem(k) ?? memori.get(k) ?? null;
  } catch {
    return memori.get(k) ?? null;
  }
}
export function aturPreferensi(k: string, v: string) {
  memori.set(k, v);
  try {
    window.localStorage.setItem(k, v);
  } catch {
    /* diingat selama tab terbuka */
  }
  pendengar.forEach((f) => f());
}
/** Nilai di server selalu null, supaya hidrasi tidak berbeda. */
export const usePreferensi = (k: string) =>
  useSyncExternalStore(
    (f) => {
      pendengar.add(f);
      return () => void pendengar.delete(f);
    },
    () => ambil(k),
    () => null,
  );
export const TAMPILAN_REKOMENDASI = "smart.tampilan-rekomendasi";
export const PANDUAN_KARTU = "smart.panduan-kartu";

const BATAS_CARI = 6;
export const cariTerakhir = async () => (await bacaBrankas<string[]>("cari")) ?? [];
export async function catatCari(kata: string): Promise<string[]> {
  const k = kata.trim();
  const lama = await cariTerakhir();
  if (k.length < 2) return lama;
  const baru = [k, ...lama.filter((x) => x.toLowerCase() !== k.toLowerCase())].slice(0, BATAS_CARI);
  await tulisBrankas("cari", baru);
  return baru;
}
export async function hapusCari(kata: string): Promise<string[]> {
  const baru = (await cariTerakhir()).filter((x) => x !== kata);
  await tulisBrankas("cari", baru);
  return baru;
}
