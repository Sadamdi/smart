"use client";
import { useState } from "react";
import { Lembar } from "./Lembar";
import { pesanGalat } from "./state";
import { Masukan, Medan, Tombol } from "./ui";

export type Yakin = {
  judul: string;
  pesan?: string;
  aksi: string;
  /** Bila diisi, lembar meminta satu isian (misalnya nama baru) dan meneruskannya ke `jalankan`. */
  isian?: { label: string; nilai: string; maks?: number };
  jalankan: (isi: string) => Promise<unknown>;
};

/** Pengganti confirm dan prompt bawaan peramban. Menutup sendiri bila berhasil; bila gagal, sebabnya tampil di tempat. */
export function LembarYakin({ y, tutup }: { y: Yakin; tutup: () => void }) {
  const [isi, setIsi] = useState(y.isian?.nilai ?? "");
  const [sibuk, setSibuk] = useState(false);
  const [galat, setGalat] = useState<string | null>(null);
  return (
    <Lembar judul={y.judul} tutup={tutup} lebar="sm:max-w-md">
      <form
        noValidate
        className="space-y-4"
        onSubmit={async (e) => {
          e.preventDefault();
          setSibuk(true);
          setGalat(null);
          try {
            await y.jalankan(isi.trim());
            tutup();
          } catch (x) {
            setGalat(pesanGalat(x).pesan);
            setSibuk(false);
          }
        }}
      >
        {y.pesan && <p className="break-words text-sm text-ink">{y.pesan}</p>}
        {y.isian && (
          <Medan label={y.isian.label}>
            <Masukan autoFocus value={isi} maxLength={y.isian.maks} onChange={(e) => setIsi(e.target.value)} />
          </Medan>
        )}
        {galat && (
          <p role="alert" className="text-sm text-danger">
            {galat}
          </p>
        )}
        <div className="flex flex-wrap justify-end gap-2">
          <Tombol varian="sekunder" onClick={tutup}>
            Batal
          </Tombol>
          <Tombol type="submit" varian={y.isian ? "utama" : "bahaya"} disabled={sibuk || (!!y.isian && !isi.trim())}>
            {y.aksi}
          </Tombol>
        </div>
      </form>
    </Lembar>
  );
}
