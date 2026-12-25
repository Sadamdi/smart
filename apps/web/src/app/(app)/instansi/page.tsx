"use client";
import { CircleCheck, GraduationCap, Upload, Users } from "lucide-react";
import { DaftarJumlah } from "@/components/Instansi";
import { DeretPintasan, KepalaSenja } from "@/components/KepalaSenja";
import { KosongState, Tampil } from "@/components/state";
import { TautanTombol } from "@/components/ui";
import { tanggalIndo } from "@/lib/format";
import { useRingkasanInstansi } from "@/lib/hooks";

export default function RingkasanInstansi() {
  const kueri = useRingkasanInstansi();
  return (
    <div className="halaman-masuk">
      <div className="mb-6 space-y-5">
        <KepalaSenja
          sapaan={kueri.data?.instansi.nama ?? "Panel instansi"}
          judul="Data dosen kampusmu, satu tempat"
          keterangan="Pantau siapa yang siap studi lanjut. Hanya terlihat oleh admin instansi yang sama."
          mimik={{ rasa: "senang", kacamata: true }}
          angka={[
            { ikon: Users, angka: kueri.data?.total_dosen ?? "...", label: "Dosen", href: "/instansi/dosen" },
            { ikon: CircleCheck, angka: kueri.data?.profil_lengkap ?? "...", label: "Profil lengkap" },
            { ikon: GraduationCap, angka: kueri.data?.per_jenjang_target.find((j) => j.nilai === "S3")?.jumlah ?? (kueri.data ? 0 : "..."), label: "Menuju S3" },
          ]}
        />
        <DeretPintasan
          butir={[
            { href: "/instansi/dosen", label: "Data dosen", ikon: Users },
            { href: "/instansi/unggah", label: "Unggah data dosen", ikon: Upload },
          ]}
        />
      </div>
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
            <p className="text-sm text-ink">
              Profil dihitung lengkap bila bidang ilmu, minat riset, jenjang target, dan pendidikan terakhir sudah terisi.
              {r.diperbarui_terakhir ? ` Diperbarui ${tanggalIndo(r.diperbarui_terakhir)}.` : ""}
            </p>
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
