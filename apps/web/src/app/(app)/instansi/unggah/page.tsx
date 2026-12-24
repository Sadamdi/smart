"use client";
import { Download } from "lucide-react";
import { useState, type ReactNode } from "react";
import { HasilUnggahPanel } from "@/components/Instansi";
import { KolomUnggah } from "@/components/KolomUnggah";
import { pesanGalat } from "@/components/state";
import { JudulHalaman, Kartu, Tombol } from "@/components/ui";
import { aksiInstansi, kunci, useAksi } from "@/lib/hooks";
import { EKSTENSI_TABEL, LABEL_KOLOM, periksaBerkasTabel, unduhTemplat, type HasilUnggah } from "@/lib/instansi";

function Langkah({ nomor, judul, children }: { nomor: number; judul: string; children: ReactNode }) {
  return (
    <Kartu className="flex gap-4">
      <span aria-hidden className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-c3 text-sm font-extrabold text-primary">
        {nomor}
      </span>
      <div className="min-w-0 flex-1 space-y-3">
        <h2 className="pt-1 text-lg font-bold text-navy">{judul}</h2>
        {children}
      </div>
    </Kartu>
  );
}

export default function UnggahMassal() {
  const [berkas, setBerkas] = useState<File | null>(null);
  const [hasil, setHasil] = useState<HasilUnggah | null>(null);
  const kirim = useAksi(aksiInstansi.unggah, kunci.instansi);
  const templat = useAksi(unduhTemplat);

  function pratinjau(f: File) {
    setBerkas(f);
    setHasil(null);
    kirim.mutate({ berkas: f, simpan: false }, { onSuccess: setHasil });
  }

  return (
    <div className="halaman-masuk space-y-5">
      <JudulHalaman judul="Unggah Massal" deskripsi="Masukkan data banyak dosen sekaligus dari satu berkas." />
      <Langkah nomor={1} judul="Isi templat">
        <p className="text-sm text-ink">Satu baris untuk satu dosen. Hanya nama dan NIDN atau NUPTK yang wajib. Contoh isian dan petunjuk ada di dalam berkasnya.</p>
        <div className="flex flex-wrap gap-2">
          <Tombol disabled={templat.isPending} onClick={() => templat.mutate("xlsx")}>
            <Download className="h-4 w-4" aria-hidden /> Templat Excel
          </Tombol>
          <Tombol varian="sekunder" disabled={templat.isPending} onClick={() => templat.mutate("csv")}>
            Templat CSV
          </Tombol>
        </div>
        {templat.isError && (
          <p role="alert" className="text-sm text-danger">
            {pesanGalat(templat.error).pesan}
          </p>
        )}
        <details className="text-sm text-ink">
          <summary className="flex min-h-11 cursor-pointer items-center font-semibold text-primary">Memakai berkas sendiri</summary>
          <p>Kolom yang dikenali: {Object.values(LABEL_KOLOM).join(", ")}. Kolom lain diabaikan. Pisahkan beberapa minat riset dengan koma, dan simpan kolom NIDN sebagai teks agar angka nol di depan tidak hilang.</p>
        </details>
      </Langkah>
      <Langkah nomor={2} judul="Unggah dan periksa">
        <KolomUnggah
          onPilih={pratinjau}
          sibuk={kirim.isPending}
          teksSibuk="Memeriksa"
          ekstensi={EKSTENSI_TABEL}
          periksa={periksaBerkasTabel}
          petunjuk="Excel (XLSX) atau CSV, paling besar 2 MB dan 5.000 baris. Belum ada yang disimpan sampai Anda menekan Simpan."
        />
        {kirim.isError && (
          <p role="alert" className="text-sm text-danger">
            {pesanGalat(kirim.error).pesan}
          </p>
        )}
      </Langkah>
      {hasil && berkas && <HasilUnggahPanel hasil={hasil} menyimpan={kirim.isPending} simpan={() => kirim.mutate({ berkas, simpan: true }, { onSuccess: setHasil })} />}
    </div>
  );
}
