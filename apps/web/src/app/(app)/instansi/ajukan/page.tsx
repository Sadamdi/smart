"use client";
import { FormPengajuan, StatusPengajuan } from "@/components/Instansi";
import { MemuatHalaman } from "@/components/Ilustrasi";
import { GalatState } from "@/components/state";
import { JudulHalaman } from "@/components/ui";
import { aksiInstansi, kunci, useAksi, usePengajuanSaya } from "@/lib/hooks";

export default function AjukanAdminInstansi() {
  const kueri = usePengajuanSaya();
  const ajukan = useAksi(aksiInstansi.ajukan, kunci.pengajuanSaya);
  const terakhir = kueri.data;
  const bolehMengajukan = !terakhir || terakhir.status === "ditolak";

  return (
    <div className="halaman-masuk mx-auto max-w-3xl space-y-5">
      <JudulHalaman
        judul="Ajukan Admin Instansi"
        deskripsi="Admin instansi mengunggah dan mengelola data dosen kampus atau lembaganya. Setiap pengajuan diperiksa admin sistem SMART."
      />
      {kueri.isError ? (
        <GalatState galat={kueri.error} onCoba={() => kueri.refetch()} />
      ) : kueri.isPending ? (
        <MemuatHalaman />
      ) : (
        <>
          {terakhir && <StatusPengajuan pengajuan={terakhir} />}
          {bolehMengajukan && <FormPengajuan kirim={(v) => ajukan.mutateAsync(v)} />}
        </>
      )}
    </div>
  );
}
