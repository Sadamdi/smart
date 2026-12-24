"use client";
import { Download, Pencil, Trash2, Upload, UserPlus, Users } from "lucide-react";
import { useState } from "react";
import { LembarDosen } from "@/components/FormDosen";
import { Lembar } from "@/components/Lembar";
import { KosongState, pesanGalat, Tampil } from "@/components/state";
import { JudulHalaman, Masukan, TautanTombol, Tombol } from "@/components/ui";
import { aksiInstansi, kunci, useAksi, useDosenInstansi } from "@/lib/hooks";
import { unduhDataDosen, type DosenInstansi } from "@/lib/instansi";

const PER_HALAMAN = 25;
const isi = (v: string | null) => v ?? <span className="text-muted">Belum diisi</span>;

function AksiBaris({ d, ubah, hapus }: { d: DosenInstansi; ubah: () => void; hapus: () => void }) {
  return (
    <span className="inline-flex">
      <button type="button" aria-label={`Ubah data ${d.nama}`} onClick={ubah} className="flex h-11 w-11 items-center justify-center rounded-full text-primary hover:bg-c2">
        <Pencil className="h-4 w-4" aria-hidden />
      </button>
      <button type="button" aria-label={`Hapus data ${d.nama}`} onClick={hapus} className="flex h-11 w-11 items-center justify-center rounded-full text-muted hover:bg-danger-soft hover:text-danger">
        <Trash2 className="h-4 w-4" aria-hidden />
      </button>
    </span>
  );
}

export default function DataDosen() {
  const [cari, setCari] = useState("");
  const [halaman, setHalaman] = useState(1);
  const kueri = useDosenInstansi(cari, halaman, PER_HALAMAN);
  const hapus = useAksi(aksiInstansi.hapus, kunci.instansi);
  const simpan = useAksi(aksiInstansi.simpanDosen, kunci.instansi);
  const unduh = useAksi(unduhDataDosen);
  const [ubah, setUbah] = useState<DosenInstansi | "baru" | null>(null);
  const [yakin, setYakin] = useState<DosenInstansi | null>(null);
  const jumlahHalaman = Math.max(1, Math.ceil((kueri.data?.total ?? 0) / PER_HALAMAN));

  return (
    <div className="halaman-masuk space-y-5">
      <JudulHalaman
        judul="Data Dosen"
        deskripsi="Dosen yang tercatat untuk instansi Anda."
        aksi={
          <div className="flex flex-wrap gap-2">
            <TautanTombol varian="sekunder" href="/instansi/unggah">
              <Upload className="h-4 w-4" aria-hidden /> Unggah berkas
            </TautanTombol>
            <Tombol onClick={() => setUbah("baru")}>
              <UserPlus className="h-4 w-4" aria-hidden /> Tambah dosen
            </Tombol>
          </div>
        }
      />
      <div className="flex flex-wrap items-center gap-2">
        <Masukan
          type="search"
          aria-label="Cari nama, NIDN, NUPTK, email, atau program studi"
          placeholder="Cari nama, NIDN, atau program studi"
          value={cari}
          onChange={(e) => {
            setCari(e.target.value);
            setHalaman(1);
          }}
          className="min-w-0 flex-1 basis-60 sm:max-w-md"
        />
        {(kueri.data?.total ?? 0) > 0 && (
          <Tombol varian="hantu" disabled={unduh.isPending} onClick={() => unduh.mutate(undefined)}>
            <Download className="h-4 w-4" aria-hidden /> {unduh.isPending ? "Menyiapkan" : "Unduh Excel"}
          </Tombol>
        )}
      </div>
      {unduh.isError && (
        <p role="alert" className="text-sm text-danger">
          {pesanGalat(unduh.error).pesan}
        </p>
      )}
      <Tampil
        kueri={kueri}
        adaIsi={(h) => h.butir.length > 0}
        kosong={
          cari ? (
            <KosongState ikon={Users} judul="Tidak ada yang sesuai" pesan="Periksa ejaan nama atau nomor identitasnya." />
          ) : (
            <KosongState
              ikon={Users}
              judul="Belum ada data dosen"
              pesan="Tambahkan satu per satu, atau unggah berkas Excel untuk banyak dosen sekaligus."
              aksi={<Tombol onClick={() => setUbah("baru")}>Tambah dosen pertama</Tombol>}
            />
          )
        }
      >
        {(h) => (
          <div className="space-y-3">
            <ul className="divide-y divide-c4/60 rounded-kartu bg-card shadow-kartu md:hidden">
              {h.butir.map((d) => (
                <li key={d.id} className="flex items-start gap-2 py-3 pl-4 pr-1">
                  <div className="min-w-0 flex-1 text-sm">
                    <p className="font-semibold text-navy">{d.nama}</p>
                    <p className="tabular-nums text-ink">
                      {d.jenis_identitas.toUpperCase()} {d.nomor_identitas}
                    </p>
                    <p className="text-xs text-muted">{[d.program_studi, d.jabatan_fungsional, d.jenjang_target && `target ${d.jenjang_target}`].filter(Boolean).join(", ") || "Data akademik belum diisi"}</p>
                  </div>
                  <AksiBaris d={d} ubah={() => setUbah(d)} hapus={() => setYakin(d)} />
                </li>
              ))}
            </ul>
            <div className="hidden overflow-x-auto rounded-kartu bg-card shadow-kartu md:block">
              <table className="w-full min-w-[720px] text-left text-sm">
                <thead className="bg-c1 text-xs text-muted">
                  <tr>
                    <th scope="col" className="px-4 py-3">Nama</th>
                    <th scope="col" className="px-4 py-3">Identitas</th>
                    <th scope="col" className="px-4 py-3">Program studi</th>
                    <th scope="col" className="px-4 py-3">Jabatan</th>
                    <th scope="col" className="px-4 py-3">Jenjang target</th>
                    <th scope="col" className="px-4 py-3"><span className="sr-only">Aksi</span></th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-c4/60">
                  {h.butir.map((d) => (
                    <tr key={d.id}>
                      <td className="px-4 py-2">
                        <p className="font-semibold text-navy">{d.nama}</p>
                        {d.email && <p className="text-xs text-muted">{d.email}</p>}
                      </td>
                      <td className="px-4 py-2 tabular-nums">
                        {d.jenis_identitas.toUpperCase()} {d.nomor_identitas}
                      </td>
                      <td className="px-4 py-2">{isi(d.program_studi)}</td>
                      <td className="px-4 py-2">{isi(d.jabatan_fungsional)}</td>
                      <td className="px-4 py-2">{isi(d.jenjang_target)}</td>
                      <td className="py-2 pl-4 pr-2 text-right">
                        <AksiBaris d={d} ubah={() => setUbah(d)} hapus={() => setYakin(d)} />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <div className="flex flex-wrap items-center justify-between gap-3 text-sm text-ink">
              <span>
                {h.total} dosen{jumlahHalaman > 1 && `, halaman ${h.halaman} dari ${jumlahHalaman}`}
              </span>
              {jumlahHalaman > 1 && (
                <span className="flex gap-2">
                  <Tombol varian="sekunder" disabled={halaman <= 1} onClick={() => setHalaman((n) => n - 1)}>
                    Sebelumnya
                  </Tombol>
                  <Tombol varian="sekunder" disabled={halaman >= jumlahHalaman} onClick={() => setHalaman((n) => n + 1)}>
                    Berikutnya
                  </Tombol>
                </span>
              )}
            </div>
          </div>
        )}
      </Tampil>
      {ubah && <LembarDosen dosen={ubah === "baru" ? undefined : ubah} tutup={() => setUbah(null)} simpan={(v) => simpan.mutateAsync({ id: ubah === "baru" ? null : ubah.id, isi: v })} />}
      {yakin && (
        <Lembar judul={`Hapus ${yakin.nama}?`} tutup={() => setYakin(null)}>
          <p className="text-sm text-ink">Data dosen ini dihapus dari instansi Anda. Akun SMART milik dosen, bila ada, tidak terpengaruh.</p>
          {hapus.isError && (
            <p role="alert" className="mt-3 text-sm text-danger">
              {pesanGalat(hapus.error).pesan}
            </p>
          )}
          <div className="mt-5 flex gap-2">
            <Tombol varian="bahaya" disabled={hapus.isPending} onClick={() => yakin.id && hapus.mutate(yakin.id, { onSuccess: () => setYakin(null) })}>
              Hapus
            </Tombol>
            <Tombol varian="hantu" onClick={() => setYakin(null)}>
              Batal
            </Tombol>
          </div>
        </Lembar>
      )}
    </div>
  );
}
