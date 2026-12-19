"use client";
import { ChevronRight, GraduationCap, IdCard, Sparkles } from "lucide-react";
import Link from "next/link";
import { KartuPublikasi } from "@/components/KartuPublikasi";
import { GalatState } from "@/components/state";
import { MemuatHalaman } from "@/components/Ilustrasi";
import { BarProgres, JudulBagian, JudulHalaman, Kartu, KotakIkon, Lencana, TautanTombol } from "@/components/ui";
import { JENJANG_TARGET, kelengkapanDosen } from "@/lib/dosen";
import { aksiDosen, kunci, useAksi, useProfilDosen, useRingkasan, useSaya } from "@/lib/hooks";

const labelJenjang = (v?: string | null) => JENJANG_TARGET.find((j) => j.nilai === v)?.label ?? null;

export default function BerandaDosen() {
  const saya = useSaya();
  const profil = useProfilDosen();
  const ringkasan = useRingkasan();
  const memenuhi = ringkasan.data?.memenuhi;
  const hampir = ringkasan.data?.hampir_memenuhi;
  const { nilai, kurang } = kelengkapanDosen(profil.data);
  const ambilPublikasi = useAksi(aksiDosen.ambilPublikasi, kunci.dosen, ["rekomendasi"]);
  const nama = saya.data?.nama.split(" ")[0];

  return (
    <div className="mx-auto max-w-4xl">
      <JudulHalaman judul={nama ? `Halo, ${nama}` : "Beranda Dosen"} deskripsi="Pantau profil akademik dan persiapan beasiswa studi lanjut Anda." />
      {profil.isError ? (
        <GalatState galat={profil.error} onCoba={() => profil.refetch()} />
      ) : profil.isPending ? (
        <MemuatHalaman />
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
        <div className="grid gap-5 md:grid-cols-[1.4fr_1fr]">
          <Kartu className="space-y-4">
            <JudulBagian aksi={<TautanTombol href="/dosen/profil" varian="hantu">Ubah</TautanTombol>}>Profil akademik</JudulBagian>
            <dl className="grid gap-3 text-sm sm:grid-cols-2">
              <div>
                <dt className="text-muted">{profil.data.jenis_identitas.toUpperCase()}</dt>
                <dd className="font-semibold tabular-nums text-navy">{profil.data.nomor_identitas}</dd>
              </div>
              <div>
                <dt className="text-muted">Jenjang target</dt>
                <dd className="font-semibold text-navy">{labelJenjang(profil.data.jenjang_target) ?? "Belum dipilih"}</dd>
              </div>
              <div>
                <dt className="text-muted">Bidang ilmu</dt>
                <dd className="font-semibold text-navy">{profil.data.bidang_ilmu ?? "Belum diisi"}</dd>
              </div>
              <div>
                <dt className="text-muted">Jabatan fungsional</dt>
                <dd className="font-semibold text-navy">{profil.data.jabatan_fungsional ?? "Belum diisi"}</dd>
              </div>
            </dl>
            {profil.data.minat_riset?.length ? (
              <ul aria-label="Minat riset" className="flex flex-wrap gap-2">
                {profil.data.minat_riset.map((m) => (
                  <li key={m}>
                    <Lencana nada="info">{m}</Lencana>
                  </li>
                ))}
              </ul>
            ) : null}
          </Kartu>
          <div className="space-y-5">
            <KartuPublikasi profil={profil.data} ambil={() => ambilPublikasi.mutateAsync(undefined)} />
            <Kartu className="space-y-3">
              <JudulBagian>Kelengkapan profil</JudulBagian>
              <p className="text-2xl font-bold tabular-nums text-navy">{nilai} dari 100</p>
              <BarProgres nilai={nilai} label="Kelengkapan profil akademik" />
              {kurang.length > 0 ? (
                <p className="text-sm text-ink">Masih kosong: {kurang.join(", ")}.</p>
              ) : (
                <p className="text-sm text-ok">Semua kolom penting sudah terisi.</p>
              )}
            </Kartu>
            <Link href="/rekomendasi" className="flex min-h-11 items-center gap-3 rounded-kartu border border-c4/60 bg-card p-5 shadow-kartu transition-colors hover:bg-c1">
              <KotakIkon>
                <Sparkles className="h-6 w-6" aria-hidden />
              </KotakIkon>
              <span className="flex-1">
                <span className="block font-bold text-navy">Rekomendasi beasiswa</span>
                <span className="block text-sm text-ink">
                  {memenuhi === undefined
                    ? "Disusun dari profil akademik dan syarat beasiswa Anda."
                    : `${memenuhi} memenuhi syarat, ${hampir ?? 0} hampir memenuhi.`}
                </span>
              </span>
              <ChevronRight className="h-5 w-5 text-muted" aria-hidden />
            </Link>
            <Link href="/jelajah" className="flex min-h-11 items-center gap-3 rounded-kartu border border-c4/60 bg-card p-5 shadow-kartu transition-colors hover:bg-c1">
              <KotakIkon>
                <GraduationCap className="h-6 w-6" aria-hidden />
              </KotakIkon>
              <span className="flex-1">
                <span className="block font-bold text-navy">Jelajah beasiswa</span>
                <span className="block text-sm text-ink">Saring menurut jenjang dan negara tujuan.</span>
              </span>
              <ChevronRight className="h-5 w-5 text-muted" aria-hidden />
            </Link>
          </div>
        </div>
      )}
    </div>
  );
}
