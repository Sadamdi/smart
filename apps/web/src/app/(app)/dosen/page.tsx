"use client";
import { IdCard } from "lucide-react";
import { BerandaBeasiswa } from "@/components/BerandaBeasiswa";
import { KartuPublikasi } from "@/components/KartuPublikasi";
import { GalatState, MemuatState } from "@/components/state";
import { JudulBagian, Kartu, KotakIkon, Lencana, TautanTombol } from "@/components/ui";
import { JENJANG_TARGET, kelengkapanDosen } from "@/lib/dosen";
import { aksiDosen, kunci, useAksi, useProfilDosen, useSaya } from "@/lib/hooks";
import type { ProfilDosen } from "@/lib/types";

const labelJenjang = (v?: string | null) => JENJANG_TARGET.find((j) => j.nilai === v)?.label ?? null;

function RingkasanProfil({ profil }: { profil: ProfilDosen }) {
  const butir: [string, string][] = [
    [profil.jenis_identitas.toUpperCase(), profil.nomor_identitas],
    ["Jenjang target", labelJenjang(profil.jenjang_target) ?? "Belum dipilih"],
    ["Bidang ilmu", profil.bidang_ilmu ?? "Belum diisi"],
    ["Jabatan fungsional", profil.jabatan_fungsional ?? "Belum diisi"],
  ];
  return (
    <Kartu className="space-y-4">
      <JudulBagian aksi={<TautanTombol href="/dosen/profil" varian="hantu">Ubah</TautanTombol>}>Profil akademik</JudulBagian>
      <dl className="grid gap-3 text-sm sm:grid-cols-2">
        {butir.map(([label, nilai]) => (
          <div key={label}>
            <dt className="text-muted">{label}</dt>
            <dd className="font-semibold tabular-nums text-navy">{nilai}</dd>
          </div>
        ))}
      </dl>
      {profil.minat_riset?.length ? (
        <ul aria-label="Minat riset" className="flex flex-wrap gap-2">
          {profil.minat_riset.map((m) => (
            <li key={m}>
              <Lencana nada="info">{m}</Lencana>
            </li>
          ))}
        </ul>
      ) : null}
    </Kartu>
  );
}

/** Beranda dosen: isi yang sama dengan beranda mahasiswa, ditambah profil akademik dan publikasi. */
export default function BerandaDosen() {
  const saya = useSaya().data;
  const profil = useProfilDosen();
  const ambilPublikasi = useAksi(aksiDosen.ambilPublikasi, kunci.dosen, ["rekomendasi"]);
  if (!saya) return null;
  const kel = kelengkapanDosen(profil.data);

  return (
    <BerandaBeasiswa
      nama={saya.nama}
      deskripsi="Berikut ringkasan beasiswa studi lanjut dan tenggat terdekat untuk Anda."
      kelengkapan={profil.isSuccess ? { nilai: kel.nilai, kosong: kel.kurang } : null}
      tautanProfil="/dosen/profil"
      pesanLengkapi="Lengkapi profil akademik (pendidikan terakhir, jenjang target, bidang ilmu) agar Mesin Rekomendasi dapat memeriksa syarat beasiswa."
    >
      {profil.isError ? (
        <GalatState galat={profil.error} onCoba={() => profil.refetch()} />
      ) : profil.isPending ? (
        <MemuatState baris={2} />
      ) : !profil.data ? (
        <Kartu className="flex flex-col items-start gap-4 sm:flex-row sm:items-center">
          <KotakIkon>
            <IdCard className="h-6 w-6" aria-hidden />
          </KotakIkon>
          <div className="flex-1">
            <h2 className="text-lg font-bold text-navy">Lengkapi profil akademik</h2>
            <p className="mt-1 text-sm text-ink">
              Isi NIDN atau NUPTK, pendidikan terakhir, jenjang target, bidang ilmu, dan syarat beasiswa seperti tanggal lahir dan status kepegawaian agar
              rekomendasi sesuai rencana Anda.
            </p>
          </div>
          <TautanTombol href="/dosen/profil">Isi profil</TautanTombol>
        </Kartu>
      ) : (
        <div className="grid gap-6 lg:grid-cols-2">
          <RingkasanProfil profil={profil.data} />
          <KartuPublikasi profil={profil.data} ambil={() => ambilPublikasi.mutateAsync(undefined)} />
        </div>
      )}
    </BerandaBeasiswa>
  );
}
