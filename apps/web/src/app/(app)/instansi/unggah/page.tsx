"use client";
import { Download } from "lucide-react";
import { useState } from "react";
import { HasilUnggahPanel } from "@/components/Instansi";
import { KolomUnggah } from "@/components/KolomUnggah";
import { pesanGalat } from "@/components/state";
import { JudulHalaman, Kartu, Tombol } from "@/components/ui";
import { aksiInstansi, kunci, useAksi } from "@/lib/hooks";
import { EKSTENSI_TABEL, LABEL_KOLOM, periksaBerkasTabel, unduhTemplat, type HasilUnggah } from "@/lib/instansi";

export default function UnggahMassal() {
  const [berkas, setBerkas] = useState<File | null>(null);
  const [hasil, setHasil] = useState<HasilUnggah | null>(null);
  const kirim = useAksi(aksiInstansi.unggah, kunci.instansi);

  function pratinjau(f: File) {
    setBerkas(f);
    setHasil(null);
    kirim.mutate({ berkas: f, simpan: false }, { onSuccess: setHasil });
  }

  return (
    <div className="halaman-masuk space-y-5">
      <JudulHalaman judul="Unggah Massal" deskripsi="Masukkan data banyak dosen sekaligus dari satu berkas CSV atau XLSX." />
      <Kartu className="space-y-4">
        <h2 className="text-lg font-bold text-navy">Langkah</h2>
        <ol className="list-decimal space-y-1.5 pl-5 text-sm text-ink">
          <li>Unduh templat, lalu isi satu baris untuk satu dosen. Kolom nama dan NIDN atau NUPTK wajib diisi.</li>
          <li>Di Excel, ubah format kolom NIDN atau NUPTK menjadi Teks agar angka nol di depan tidak hilang.</li>
          <li>Unggah berkas. SMART menampilkan pratinjau dan baris yang perlu diperbaiki tanpa menyimpan apa pun.</li>
          <li>Bila semua baris sah, tekan Simpan. NIDN atau NUPTK yang sudah ada diperbarui, bukan digandakan.</li>
        </ol>
        <p className="text-xs text-muted">Kolom yang dikenali: {Object.values(LABEL_KOLOM).join(", ")}. Minat riset dipisah dengan koma.</p>
        <Tombol varian="sekunder" onClick={unduhTemplat}>
          <Download className="h-4 w-4" aria-hidden /> Unduh templat CSV
        </Tombol>
      </Kartu>
      <KolomUnggah
        onPilih={pratinjau}
        sibuk={kirim.isPending}
        teksSibuk="Memeriksa"
        ekstensi={EKSTENSI_TABEL}
        periksa={periksaBerkasTabel}
        petunjuk="CSV atau XLSX, maksimal 2 MB dan 5.000 baris. Untuk XLSX, hanya lembar pertama yang dibaca."
      />
      {kirim.isError && (
        <p role="alert" className="text-sm text-danger">
          {pesanGalat(kirim.error).pesan}
        </p>
      )}
      {hasil && berkas && (
        <HasilUnggahPanel
          hasil={hasil}
          menyimpan={kirim.isPending}
          simpan={() => kirim.mutate({ berkas, simpan: true }, { onSuccess: setHasil })}
        />
      )}
    </div>
  );
}
