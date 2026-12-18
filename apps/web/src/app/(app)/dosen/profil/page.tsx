"use client";
import { FormProfilDosen } from "@/components/FormProfilDosen";
import { GalatState } from "@/components/state";
import { MemuatHalaman } from "@/components/Ilustrasi";
import { JudulHalaman } from "@/components/ui";
import { aksiDosen, kunci, useAksi, useProfilDosen } from "@/lib/hooks";

export default function ProfilAkademik() {
  const profil = useProfilDosen();
  const simpan = useAksi(aksiDosen.simpan, kunci.dosen);

  return (
    <div className="mx-auto max-w-3xl">
      <JudulHalaman
        judul="Profil Akademik"
        deskripsi="Data ini hanya diisi oleh Anda dan dipakai untuk mencari beasiswa studi lanjut serta riset yang sesuai."
      />
      {profil.isError ? (
        <GalatState galat={profil.error} onCoba={() => profil.refetch()} />
      ) : profil.isPending ? (
        <MemuatHalaman />
      ) : (
        <FormProfilDosen profil={profil.data} simpan={(m) => simpan.mutateAsync(m)} />
      )}
    </div>
  );
}
