"use client";
import { KartuBeasiswa } from "@/components/KartuBeasiswa";
import { Bookmark } from "lucide-react";
import { KosongState, MemuatKisi, Tampil } from "@/components/state";
import { JudulBagian, JudulHalaman, TautanTombol } from "@/components/ui";
import { useTersimpan } from "@/lib/hooks";

const RENCANA: Record<string, string> = { akan_daftar: "Akan mendaftar", sudah_daftar: "Sudah mendaftar", tidak_jadi: "Tidak jadi" };

const TAHAP = [
  { judul: "Disimpan", petunjuk: "Buka detailnya lalu tandai akan mendaftar." },
  { judul: "Disiapkan", petunjuk: "Lengkapi berkas di Kalender dan Checklist, lalu daftar di laman resmi." },
  { judul: "Selesai", petunjuk: "Sudah mendaftar atau diputuskan tidak jadi." },
];
const tahapDari = (status?: string | null) => (status === "akan_daftar" ? 1 : status ? 2 : 0);

export default function Tersimpan() {
  const kueri = useTersimpan();
  return (
    <div className="halaman-masuk">
      <JudulHalaman judul="Beasiswa Tersimpan" deskripsi="Beasiswa yang Anda simpan untuk dipantau tenggat dan berkasnya." />
      <Tampil
        kueri={kueri}
        memuat={<MemuatKisi jumlah={3} />}
        kosong={
          <KosongState ikon={Bookmark} judul="Belum ada beasiswa tersimpan" pesan="Simpan beasiswa dari halaman detail agar tenggatnya masuk kalender." aksi={<TautanTombol href="/jelajah">Jelajah beasiswa</TautanTombol>} />
        }
      >
        {(daftar) => (
          <div className="space-y-8">
            <ol className="grid grid-cols-3 gap-2" aria-label="Persiapan pendaftaran">
              {TAHAP.map((t, i) => (
                <li key={t.judul} className="rounded-kartu border border-c4/60 bg-card p-4">
                  <p className="text-2xl font-extrabold text-primary">{daftar.filter((x) => tahapDari(x.status_rencana) === i).length}</p>
                  <p className="text-sm font-bold text-navy">{t.judul}</p>
                </li>
              ))}
            </ol>
            {TAHAP.map((tahap, i) => {
              const isi = daftar.filter((x) => tahapDari(x.status_rencana) === i);
              if (isi.length === 0) return null;
              return (
                <section key={tahap.judul}>
                  <JudulBagian>{tahap.judul}</JudulBagian>
                  <p className="-mt-2 mb-3 text-sm text-muted">{tahap.petunjuk}</p>
                  <ul className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
                    {isi.map((t) => (
                      <li key={t.beasiswa.id}>
                        <KartuBeasiswa beasiswa={t.beasiswa}>
                          <p className="text-sm text-ink">{t.status_rencana ? RENCANA[t.status_rencana] : "Rencana mendaftar belum ditentukan"}</p>
                        </KartuBeasiswa>
                      </li>
                    ))}
                  </ul>
                </section>
              );
            })}
          </div>
        )}
      </Tampil>
    </div>
  );
}
