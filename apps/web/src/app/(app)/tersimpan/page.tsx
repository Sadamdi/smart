"use client";
import { BarisBeasiswa } from "@/components/BarisBeasiswa";
import { Bookmark } from "lucide-react";
import { KosongState, MemuatKisi, Tampil } from "@/components/state";
import { cx, JudulHalaman, TautanTombol } from "@/components/ui";
import { useChecklist, useTersimpan } from "@/lib/hooks";

const RENCANA: Record<string, string> = { akan_daftar: "Akan mendaftar", sudah_daftar: "Sudah mendaftar", tidak_jadi: "Tidak jadi" };

const TAHAP = [
  { judul: "Disimpan", petunjuk: "Buka detailnya lalu tandai akan mendaftar." },
  { judul: "Akan daftar", petunjuk: "Mulai kumpulkan berkas wajibnya." },
  { judul: "Siapkan berkas", petunjuk: "Sebagian berkas sudah dicentang." },
  { judul: "Selesai", petunjuk: "Sudah mendaftar atau diputuskan tidak jadi." },
];

export default function Tersimpan() {
  const kueri = useTersimpan();
  const checklist = useChecklist();
  const tahapDari = (id: string, status?: string | null) => {
    if (status === "sudah_daftar" || status === "tidak_jadi") return 3;
    if (status !== "akan_daftar") return 0;
    return checklist.data?.find((c) => c.beasiswa.id === id)?.berkas.some((b) => b.selesai) ? 2 : 1;
  };
  return (
    <div className="halaman-masuk">
      <JudulHalaman judul="Beasiswa Tersimpan" deskripsi="Persiapan pendaftaran: dari disimpan sampai mendaftar di laman resmi." />
      <Tampil
        kueri={kueri}
        memuat={<MemuatKisi jumlah={3} />}
        kosong={
          <KosongState ikon={Bookmark} judul="Belum ada beasiswa tersimpan" pesan="Simpan beasiswa dari halaman detail agar tenggatnya masuk kalender." aksi={<TautanTombol href="/jelajah">Jelajah beasiswa</TautanTombol>} />
        }
      >
        {(daftar) => (
          <ol className="grid items-start gap-4 md:grid-cols-2 xl:grid-cols-4" aria-label="Persiapan pendaftaran">
            {TAHAP.map((tahap, i) => {
              const isi = daftar.filter((x) => tahapDari(x.beasiswa.id, x.status_rencana) === i);
              return (
                <li key={tahap.judul} className={cx("rounded-kartu p-3", isi.length ? "bg-c3" : "border border-dashed border-line/60")}>
                  <h2 className="px-1 text-sm font-bold text-navy">
                    {i + 1}. {tahap.judul} ({isi.length})
                  </h2>
                  <p className={cx("px-1 text-xs text-ink", isi.length > 0 && "mb-3")}>{tahap.petunjuk}</p>
                  <ul className="space-y-2.5">
                    {isi.map((t) => (
                      <li key={t.beasiswa.id}>
                        <BarisBeasiswa beasiswa={t.beasiswa} />
                        {t.status_rencana && <p className="mt-1 px-1 text-xs font-semibold text-navy">{RENCANA[t.status_rencana]}</p>}
                      </li>
                    ))}
                  </ul>
                </li>
              );
            })}
          </ol>
        )}
      </Tampil>
    </div>
  );
}
