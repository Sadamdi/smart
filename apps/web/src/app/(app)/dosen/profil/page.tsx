"use client";
import { FormProfilDosen } from "@/components/FormProfilDosen";
import { KepalaAkun } from "@/components/FotoProfil";
import { KartuDataDiri } from "@/components/KartuDataDiri";
import { KartuPublikasi } from "@/components/KartuPublikasi";
import { GalatState } from "@/components/state";
import { MemuatHalaman } from "@/components/Ilustrasi";
import { JudulHalaman, Kartu } from "@/components/ui";
import { aksiDosen, kunci, useAksi, useProfilDosen, useSaya } from "@/lib/hooks";

export default function ProfilAkademik() {
  const profil = useProfilDosen();
  const saya = useSaya().data;
  // rekomendasi dihitung ulang dari profil akademik, jadi daftar dan ringkasannya dimuat ulang setelah menyimpan
  const simpan = useAksi(aksiDosen.simpan, kunci.dosen, ["rekomendasi"]);
  const ambilPublikasi = useAksi(aksiDosen.ambilPublikasi, kunci.dosen, ["rekomendasi"]);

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
        <div className="space-y-5">
          {saya && (
            <Kartu>
              <KepalaAkun pengguna={saya} />
            </Kartu>
          )}
          {saya && <KartuDataDiri saya={saya} />}
          {profil.data && <KartuPublikasi profil={profil.data} ambil={() => ambilPublikasi.mutateAsync(undefined)} />}
          <FormProfilDosen profil={profil.data} simpan={(m) => simpan.mutateAsync(m)} />
        </div>
      )}
    </div>
  );
}
