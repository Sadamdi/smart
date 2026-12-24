"use client";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { IsianBeasiswa } from "@/components/IsianBeasiswa";
import { pesanGalat } from "@/components/state";
import { JudulHalaman, TautanTombol, Tombol } from "@/components/ui";
import { kirim } from "@/lib/api";
import { LABEL_SYARAT } from "@/lib/format";
import { useAksi } from "@/lib/hooks";
import type { DetailAdmin } from "@/lib/types";
import { ISIAN_KOSONG, muatanPerbaikan } from "@/lib/validasi";

export default function TambahBeasiswa() {
  const router = useRouter();
  const [i, setI] = useState(ISIAN_KOSONG);
  const [galat, setGalat] = useState<string | null>(null);
  const tambah = useAksi((m: ReturnType<typeof muatanPerbaikan>) => kirim<DetailAdmin>("/admin/beasiswa", "POST", m), ["admin"]);
  return (
    <form
      noValidate
      className="halaman-masuk max-w-4xl space-y-6"
      onSubmit={(e) => {
        e.preventDefault();
        setGalat(null);
        try {
          tambah.mutate(muatanPerbaikan(i, LABEL_SYARAT), {
            onSuccess: (r) => router.push(`/admin/antrean/${r.data.id}`),
            onError: (x) => setGalat(pesanGalat(x).pesan),
          });
        } catch (x) {
          setGalat(x instanceof Error ? x.message : "Isian tidak valid.");
        }
      }}
    >
      <JudulHalaman judul="Tambah Beasiswa" deskripsi="Untuk beasiswa yang tidak terbaca pemantau, misalnya dari surat edaran. Setelah disimpan, periksa sekali lagi lalu terbitkan." />
      <IsianBeasiswa i={i} ubah={setI} judul="Data beasiswa" />
      {galat && (
        <p role="alert" className="text-sm text-danger">
          {galat}
        </p>
      )}
      <div className="flex flex-wrap gap-2">
        <Tombol type="submit" disabled={tambah.isPending}>
          {tambah.isPending ? "Menyimpan" : "Simpan ke antrean"}
        </Tombol>
        <TautanTombol href="/admin/antrean" varian="sekunder">
          Batal
        </TautanTombol>
      </div>
    </form>
  );
}
