"use client";
import { Upload, Users } from "lucide-react";
import { DaftarJumlah } from "@/components/Instansi";
import { KosongState, Tampil } from "@/components/state";
import { JudulHalaman, Metrik, TautanTombol } from "@/components/ui";
import { tanggalIndo } from "@/lib/format";
import { useRingkasanInstansi } from "@/lib/hooks";
import { persen } from "@/lib/instansi";

export default function RingkasanInstansi() {
  const kueri = useRingkasanInstansi();
  return (
    <div className="halaman-masuk">
      <JudulHalaman
        judul={kueri.data?.instansi.nama ?? "Ringkasan Instansi"}
        deskripsi="Gambaran data dosen instansi Anda. Data ini hanya terlihat oleh admin instansi yang sama."
        aksi={<TautanTombol href="/instansi/unggah">Unggah data dosen</TautanTombol>}
      />
      <Tampil
        kueri={kueri}
        adaIsi={(r) => r.total_dosen > 0}
        kosong={
          <KosongState
            ikon={Users}
            judul="Belum ada data dosen"
            pesan="Isi data dosen dulu, satu per satu atau sekaligus lewat Excel. Setelah itu ringkasannya tampil di sini."
            aksi={
              <span className="flex flex-wrap justify-center gap-2">
                <TautanTombol href="/instansi/unggah">
                  <Upload className="h-4 w-4" aria-hidden /> Unggah lewat Excel
                </TautanTombol>
                <TautanTombol varian="sekunder" href="/instansi/dosen">
                  Tambah satu per satu
                </TautanTombol>
              </span>
            }
          />
        }
      >
        {(r) => (
          <div className="space-y-5">
            <div className="grid grid-cols-3 gap-2 sm:gap-4 max-sm:[&>div]:p-3">
              <Metrik label="Total dosen" nilai={r.total_dosen} catatan={r.diperbarui_terakhir ? `Diperbarui ${tanggalIndo(r.diperbarui_terakhir)}` : undefined} />
              <Metrik label="Profil lengkap" nilai={`${persen(r.profil_lengkap, r.total_dosen)}%`} catatan={`${r.profil_lengkap} dari ${r.total_dosen} dosen`} />
              <Metrik
                label="Menargetkan S3"
                nilai={r.per_jenjang_target.find((j) => j.nilai === "S3")?.jumlah ?? 0}
                catatan="Jenjang target studi lanjut"
              />
            </div>
            <p className="text-sm text-ink">Profil dihitung lengkap bila bidang ilmu, minat riset, jenjang target, dan pendidikan terakhir sudah terisi.</p>
            <div className="grid gap-5 md:grid-cols-2">
              <DaftarJumlah judul="Jenjang target" data={r.per_jenjang_target} total={r.total_dosen} />
              <DaftarJumlah judul="Jabatan fungsional" data={r.per_jabatan_fungsional} total={r.total_dosen} />
              <DaftarJumlah judul="Pendidikan terakhir" data={r.per_pendidikan_terakhir} total={r.total_dosen} />
              <DaftarJumlah judul="Program studi" data={r.per_program_studi} total={r.total_dosen} />
              <DaftarJumlah judul="Minat riset teratas" data={r.minat_teratas} total={r.total_dosen} />
            </div>
          </div>
        )}
      </Tampil>
    </div>
  );
}
