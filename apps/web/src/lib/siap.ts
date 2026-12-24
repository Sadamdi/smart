"use client";
import { useSyncExternalStore } from "react";

const tanpaLangganan = () => () => undefined;

/**
 * Benar setelah JavaScript halaman berjalan. Tombol kirim formulir kata sandi menunggu ini: bila ditekan lebih awal,
 * peramban mengirim formulirnya sendiri dan isinya bisa muncul di alamat halaman.
 */
export const useSiap = () => useSyncExternalStore(tanpaLangganan, () => true, () => false);
