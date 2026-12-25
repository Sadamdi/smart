"use client";
import { Bookmark, LayoutList, X } from "lucide-react";
import { Lembar } from "./Lembar";
import { Tombol, cx } from "./ui";

const LANGKAH = [
  { ikon: Bookmark, gerak: "peraga-kanan", warna: "bg-fill", judul: "Geser ke kanan untuk menyimpan", teks: "Masuk ke Tersimpan, dan tenggatnya masuk Kalender." },
  { ikon: X, gerak: "peraga-kiri", warna: "bg-danger-fill", judul: "Geser ke kiri untuk melewati", teks: "Yang dilewati tidak hilang. Bisa dimunculkan lagi." },
  { ikon: LayoutList, gerak: "", warna: "bg-navy", judul: "Lebih suka membaca daftar?", teks: "Ubah di Pengaturan, bagian Tampilan. Pilihanmu diingat." },
];

/** Panduan sekali tampil untuk tumpukan kartu; bisa dibuka lagi lewat Cara memilih. */
export function PanduanKartu({ tutup }: { tutup: () => void }) {
  return (
    <Lembar judul="Cara memilih beasiswa" tutup={tutup} lebar="sm:max-w-3xl">
      <ol className="grid gap-4 sm:grid-cols-3">
        {LANGKAH.map((l) => (
          <li key={l.judul} className="flex gap-4 sm:block">
            <span aria-hidden className="relative flex h-24 w-24 shrink-0 items-center justify-center overflow-hidden rounded-[18px] bg-c2 sm:h-36 sm:w-full">
              <span className="absolute h-16 w-12 translate-y-2 scale-90 rounded-[10px] bg-c4 sm:h-24 sm:w-[4.5rem]" />
              <span className={cx("absolute flex h-16 w-12 items-center justify-center rounded-[10px] border border-c4 bg-card shadow-kartu sm:h-24 sm:w-[4.5rem]", l.gerak)}>
                <span className={cx("flex h-8 w-8 items-center justify-center rounded-full", l.warna === "bg-navy" ? "bg-navy text-surface" : `${l.warna} text-white`)}>
                  <l.ikon className="h-4 w-4" />
                </span>
              </span>
            </span>
            <span className="min-w-0 sm:mt-3 sm:block">
              <span className="block font-bold text-navy">{l.judul}</span>
              <span className="mt-1 block text-sm text-muted">{l.teks}</span>
            </span>
          </li>
        ))}
      </ol>
      <Tombol onClick={tutup} className="mt-6 w-full sm:ml-auto sm:flex sm:w-40">
        Mulai
      </Tombol>
    </Lembar>
  );
}
