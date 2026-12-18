"use client";
import { Users } from "lucide-react";
import { useState } from "react";
import { KosongState, pesanGalat, Tampil } from "@/components/state";
import { JudulHalaman, Masukan, TautanTombol, Tombol } from "@/components/ui";
import { aksiInstansi, kunci, useAksi, useDosenInstansi } from "@/lib/hooks";

const PER_HALAMAN = 25;

export default function DataDosen() {
  const [cari, setCari] = useState("");
  const [halaman, setHalaman] = useState(1);
  const kueri = useDosenInstansi(cari, halaman, PER_HALAMAN);
  const hapus = useAksi(aksiInstansi.hapus, kunci.instansi);
  const [konfirmasi, setKonfirmasi] = useState<string | null>(null);
  const jumlahHalaman = Math.max(1, Math.ceil((kueri.data?.total ?? 0) / PER_HALAMAN));

  return (
    <div className="halaman-masuk space-y-5">
      <JudulHalaman judul="Data Dosen" deskripsi="Data dosen yang diunggah untuk instansi Anda." aksi={<TautanTombol href="/instansi/unggah">Unggah data</TautanTombol>} />
      <Masukan
        type="search"
        aria-label="Cari nama, NIDN, NUPTK, email, atau program studi"
        placeholder="Cari nama, NIDN, NUPTK, email, atau program studi"
        value={cari}
        onChange={(e) => {
          setCari(e.target.value);
          setHalaman(1);
        }}
        className="max-w-md"
      />
      {hapus.isError && (
        <p role="alert" className="text-sm text-danger">
          {pesanGalat(hapus.error).pesan}
        </p>
      )}
      <Tampil
        kueri={kueri}
        adaIsi={(h) => h.butir.length > 0}
        kosong={
          <KosongState
            ikon={Users}
            judul={cari ? "Tidak ada yang cocok" : "Belum ada data dosen"}
            pesan={cari ? "Coba kata kunci lain." : "Unggah berkas CSV atau XLSX untuk menambahkan data dosen."}
          />
        }
      >
        {(h) => (
          <div className="space-y-3">
            <div className="overflow-x-auto rounded-kartu border border-c4/60 bg-card shadow-kartu">
              <table className="w-full min-w-[720px] text-left text-sm">
                <thead className="bg-c1 text-[11px] uppercase tracking-wide text-muted">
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
                      <td className="px-4 py-3">
                        <p className="font-semibold text-navy">{d.nama}</p>
                        {d.email && <p className="text-xs text-muted">{d.email}</p>}
                      </td>
                      <td className="px-4 py-3 tabular-nums">
                        {d.jenis_identitas.toUpperCase()} {d.nomor_identitas}
                      </td>
                      <td className="px-4 py-3">{d.program_studi ?? "Belum diisi"}</td>
                      <td className="px-4 py-3">{d.jabatan_fungsional ?? "Belum diisi"}</td>
                      <td className="px-4 py-3">{d.jenjang_target ?? "Belum diisi"}</td>
                      <td className="px-4 py-3 text-right">
                        {konfirmasi === d.id ? (
                          <span className="inline-flex gap-2">
                            <Tombol varian="bahaya" disabled={hapus.isPending} onClick={() => d.id && hapus.mutate(d.id, { onSettled: () => setKonfirmasi(null) })}>
                              Hapus
                            </Tombol>
                            <Tombol varian="hantu" onClick={() => setKonfirmasi(null)}>
                              Batal
                            </Tombol>
                          </span>
                        ) : (
                          <Tombol varian="hantu" aria-label={`Hapus data ${d.nama}`} onClick={() => setKonfirmasi(d.id)}>
                            Hapus
                          </Tombol>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <div className="flex flex-wrap items-center justify-between gap-3 text-sm text-ink">
              <span>
                {h.total} dosen, halaman {h.halaman} dari {jumlahHalaman}
              </span>
              <span className="flex gap-2">
                <Tombol varian="sekunder" disabled={halaman <= 1} onClick={() => setHalaman((n) => n - 1)}>
                  Sebelumnya
                </Tombol>
                <Tombol varian="sekunder" disabled={halaman >= jumlahHalaman} onClick={() => setHalaman((n) => n + 1)}>
                  Berikutnya
                </Tombol>
              </span>
            </div>
          </div>
        )}
      </Tampil>
    </div>
  );
}
