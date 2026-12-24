"use client";
import { Building2, UserPlus } from "lucide-react";
import { useState } from "react";
import { BantuanAdmin } from "@/components/BantuanAdmin";
import { KartuInstansi, LembarCabutAdmin, LembarKode, LembarUndang } from "@/components/KelolaAkses";
import { KosongState, pesanGalat, Tampil } from "@/components/state";
import { JudulHalaman, Masukan, Tombol } from "@/components/ui";
import type { InstansiKelola, KodeBaru } from "@/lib/akses";
import { aksiAkses, kunci, useAksi, useKelolaInstansi } from "@/lib/hooks";

type Buka = { apa: "undang"; instansi?: InstansiKelola } | { apa: "kode"; k: KodeBaru } | { apa: "cabut"; admin: { id: string; nama: string } } | null;

export default function KelolaInstansi() {
  const kueri = useKelolaInstansi();
  const [cari, setCari] = useState("");
  const [buka, setBuka] = useState<Buka>(null);
  const undang = useAksi(aksiAkses.undang, kunci.kelolaInstansi);
  const cabutAdmin = useAksi(aksiAkses.cabutAdmin, kunci.kelolaInstansi);
  const cabutKode = useAksi(aksiAkses.cabutKode, kunci.kelolaInstansi);
  const tombolUndang = (
    <Tombol onClick={() => setBuka({ apa: "undang" })}>
      <UserPlus className="h-4 w-4" aria-hidden /> Undang admin instansi
    </Tombol>
  );
  const c = cari.trim().toLowerCase();

  return (
    <div className="halaman-masuk space-y-5">
      <JudulHalaman judul="Instansi" deskripsi="Kampus dan lembaga yang mengelola data dosennya di SMART, beserta adminnya." aksi={tombolUndang} />
      <BantuanAdmin judul="Mengajukan sendiri atau diundang">
        <p>Seseorang menjadi admin instansi lewat dua jalan. Ia mengajukan diri dari Pengaturan lalu Anda putuskan di Pengajuan Peran, atau Anda undang langsung dari sini.</p>
        <p>Undangan berupa kode sekali pakai untuk satu email. Penerima membuat kata sandinya sendiri, jadi Anda tidak pernah mengetahuinya.</p>
      </BantuanAdmin>
      {cabutKode.isError && (
        <p role="alert" className="text-sm text-danger">
          {pesanGalat(cabutKode.error).pesan}
        </p>
      )}
      <Tampil kueri={kueri} kosong={<KosongState ikon={Building2} judul="Belum ada instansi" pesan="Undang admin pertama. Instansinya dibuat bersama undangannya." aksi={tombolUndang} />}>
        {(daftar) => {
          const tampil = daftar.filter((i) => [i.nama, ...i.admin.flatMap((a) => [a.nama, a.email])].some((t) => t.toLowerCase().includes(c)));
          return (
            <>
              {daftar.length > 4 && <Masukan type="search" aria-label="Cari instansi atau admin" placeholder="Cari instansi atau admin" value={cari} onChange={(e) => setCari(e.target.value)} className="max-w-md" />}
              {tampil.length === 0 ? (
                <KosongState judul="Tidak ada yang sesuai" pesan="Coba nama instansi, nama admin, atau emailnya." />
              ) : (
                <div className="grid gap-4 lg:grid-cols-2">
                  {tampil.map((i) => (
                    <KartuInstansi
                      key={i.id}
                      i={i}
                      undang={() => setBuka({ apa: "undang", instansi: i })}
                      cabutAdmin={(admin) => setBuka({ apa: "cabut", admin })}
                      cabutUndangan={(id) => cabutKode.mutate(id)}
                    />
                  ))}
                </div>
              )}
            </>
          );
        }}
      </Tampil>
      {buka?.apa === "undang" && (
        <LembarUndang instansi={buka.instansi} daftar={kueri.data ?? []} tutup={() => setBuka(null)} undang={async (v) => setBuka({ apa: "kode", k: await undang.mutateAsync(v) })} />
      )}
      {buka?.apa === "kode" && <LembarKode k={buka.k} tutup={() => setBuka(null)} />}
      {buka?.apa === "cabut" && (
        <LembarCabutAdmin
          nama={buka.admin.nama}
          tutup={() => setBuka(null)}
          cabut={async (v) => {
            await cabutAdmin.mutateAsync({ id: buka.admin.id, ...v });
            setBuka(null);
          }}
        />
      )}
    </div>
  );
}
