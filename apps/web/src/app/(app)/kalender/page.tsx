"use client";
import { CalendarPlus, ClipboardCheck, Trash2, X } from "lucide-react";
import Link from "next/link";
import { useEffect, useState } from "react";
import { DaftarChecklist } from "@/components/DaftarChecklist";
import { KalenderBulan, isoTanggal } from "@/components/KalenderBulan";
import { PitaTenggat } from "@/components/PitaTenggat";
import { KosongState, Tampil, pesanGalat } from "@/components/state";
import { BarProgres, JudulBagian, JudulHalaman, Kartu, Lencana, Masukan, Metrik, Tombol, TautanTombol } from "@/components/ui";
import { kirim } from "@/lib/api";
import { aksiTugas, kunci, useAksi, useChecklist, useKalender } from "@/lib/hooks";
import { tanggalIndo } from "@/lib/format";
import { LABEL_JENIS_ACARA, keteranganAcara, ringkasKalender } from "@/lib/kalender";
import type { Acara } from "@/lib/types";

const KETERANGAN_TITIK = [
  { label: "Tenggat tersimpan", kelas: "bg-danger" },
  { label: "Rekomendasi", kelas: "bg-[var(--emas)]" },
  { label: "Tugas pribadi", kelas: "bg-primary-soft" },
];

function DialogAcara({ acara, onTutup }: { acara: Acara; onTutup: () => void }) {
  useEffect(() => {
    const tekan = (e: KeyboardEvent) => {
      if (e.key === "Escape") onTutup();
    };
    window.addEventListener("keydown", tekan);
    return () => window.removeEventListener("keydown", tekan);
  }, [onTutup]);
  return (
    <div role="dialog" aria-modal="true" aria-label={acara.judul} className="fixed inset-0 z-50 flex items-end justify-center bg-black/40 p-4 sm:items-center" onClick={onTutup}>
      <div className="w-full max-w-sm rounded-kartu border border-c4/60 bg-card p-5 shadow-kartu" onClick={(e) => e.stopPropagation()}>
        <div className="flex items-start gap-3">
          <div className="min-w-0 flex-1">
            <Lencana nada={acara.jenis === "rekomendasi" ? "emas" : "bahaya"}>{LABEL_JENIS_ACARA[acara.jenis]}</Lencana>
            <h3 className="mt-2 text-base font-bold text-navy">{acara.judul}</h3>
            <p className="mt-1 text-sm text-ink">{keteranganAcara(acara)}</p>
          </div>
          <button type="button" aria-label="Tutup" onClick={onTutup} className="flex h-11 w-11 shrink-0 items-center justify-center rounded-full text-muted hover:bg-c2">
            <X className="h-4 w-4" />
          </button>
        </div>
        <PitaTenggat tenggat={acara.tanggal} className="mt-3" />
        <div className="mt-4 flex gap-2">
          <TautanTombol href={`/beasiswa/${acara.ref_id}`} className="flex-1">
            Lihat detail
          </TautanTombol>
          <Tombol varian="hantu" onClick={onTutup}>
            Tutup
          </Tombol>
        </div>
      </div>
    </div>
  );
}

export default function KalenderChecklist() {
  const sekarang = new Date();
  const [tahun, setTahun] = useState(sekarang.getFullYear());
  const [bulan, setBulan] = useState(sekarang.getMonth());
  const [dipilih, setDipilih] = useState<string | null>(null);
  const [popup, setPopup] = useState<Acara | null>(null);
  const [judul, setJudul] = useState("");
  const [tanggal, setTanggal] = useState("");

  const dari = isoTanggal(tahun, bulan, 1);
  const sampai = isoTanggal(tahun, bulan, new Date(tahun, bulan + 1, 0).getDate());
  const kalender = useKalender(dari, sampai);
  const semua = useKalender();
  const checklist = useChecklist();

  const centang = useAksi(
    (v: { id: string; selesai: boolean }) => kirim(`/me/checklist/${v.id}`, "PUT", { selesai: v.selesai }),
    kunci.checklist,
  );
  const buat = useAksi(aksiTugas.buat, kunci.kalender);
  const ubah = useAksi(aksiTugas.ubah, kunci.kalender);
  const hapus = useAksi(aksiTugas.hapus, kunci.kalender);

  function geser(n: number) {
    const d = new Date(tahun, bulan + n, 1);
    setTahun(d.getFullYear());
    setBulan(d.getMonth());
    setDipilih(null);
  }

  const acara = kalender.data ?? [];
  const tampilAcara = dipilih ? acara.filter((a) => a.tanggal.slice(0, 10) === dipilih) : acara;
  const ringkas = ringkasKalender(semua.data ?? [], checklist.data ?? []);

  return (
    <div className="halaman-masuk space-y-6">
      {popup && <DialogAcara acara={popup} onTutup={() => setPopup(null)} />}
      <JudulHalaman judul="Kalender dan Checklist" deskripsi="Tenggat beasiswa tersimpan, berkas yang harus siap, dan tugas pribadi Anda." />

      <div className="grid grid-cols-3 gap-2 sm:gap-4 max-sm:[&>div]:p-3 max-sm:[&>div>p:last-child:not(:nth-child(2))]:hidden">
        <Metrik
          label="Tenggat 7 hari"
          nilai={ringkas.tenggatDekat}
          catatan={ringkas.berikutnya ? `Berikutnya: ${ringkas.berikutnya.judul}` : "Belum ada tenggat mendatang"}
          nada={ringkas.tenggatDekat > 0 ? "bahaya" : undefined}
          memuat={semua.isPending}
        />
        <Metrik
          label="Berkas siap"
          nilai={`${ringkas.berkasSiap} dari ${ringkas.berkasTotal}`}
          catatan={ringkas.berkasTotal === 0 ? "Simpan beasiswa untuk melacak berkas" : "Dari semua beasiswa tersimpan"}
          nada="utama"
          memuat={checklist.isPending}
        />
        <Metrik label="Tugas aktif" nilai={ringkas.tugasAktif} catatan="Tugas pribadi yang belum selesai" memuat={semua.isPending} />
      </div>

      <div className="grid gap-6 lg:grid-cols-5">
        <div className="min-w-0 space-y-6 lg:col-span-3">
          <Kartu>
            <KalenderBulan tahun={tahun} bulan={bulan} acara={acara} dipilih={dipilih} onPilih={(d) => setDipilih(dipilih === d ? null : d)} onGeser={geser} />
            <ul aria-label="Keterangan warna" className="mt-4 flex flex-wrap gap-x-4 gap-y-1 text-xs text-ink">
              {KETERANGAN_TITIK.map((k) => (
                <li key={k.label} className="flex items-center gap-1.5">
                  <span aria-hidden className={`h-2 w-2 rounded-full ${k.kelas}`} /> {k.label}
                </li>
              ))}
            </ul>
          </Kartu>
          <Kartu>
            <JudulBagian>Checklist berkas</JudulBagian>
            <Tampil
              kueri={checklist}
              baris={2}
              kosong={
                <KosongState
                  ikon={ClipboardCheck}
                  judul="Belum ada berkas yang dilacak"
                  pesan="Simpan beasiswa untuk melihat daftar berkas wajibnya di sini."
                  aksi={<TautanTombol href="/jelajah">Jelajah beasiswa</TautanTombol>}
                />
              }
            >
              {(daftar) => (
                <div className="space-y-4">
                  {daftar.map((c) => {
                    const siap = c.berkas.filter((b) => b.selesai).length;
                    return (
                      <section key={c.beasiswa.id} className="rounded-[14px] border border-c4/60 p-4">
                        <div className="flex items-baseline justify-between gap-3">
                          <Link href={`/beasiswa/${c.beasiswa.id}`} className="min-w-0 truncate text-sm font-bold text-navy hover:underline">
                            {c.beasiswa.nama}
                          </Link>
                          <span className="shrink-0 text-xs font-semibold text-ink">
                            {c.berkas.length ? `${siap} dari ${c.berkas.length} siap` : "Berkas belum tercatat"}
                          </span>
                        </div>
                        <div className="mt-2">
                          <BarProgres nilai={c.berkas.length ? (siap / c.berkas.length) * 100 : 0} label={`Berkas siap ${c.beasiswa.nama}`} />
                        </div>
                        <div className="mt-2">
                          <DaftarChecklist
                            butir={c.berkas.map((b) => ({ id: b.id, label: b.nama_berkas, selesai: b.selesai }))}
                            onUbah={(id, selesai) => centang.mutate({ id, selesai })}
                            sibuk={centang.isPending}
                          />
                        </div>
                      </section>
                    );
                  })}
                </div>
              )}
            </Tampil>
          </Kartu>
        </div>

        <div className="min-w-0 space-y-6 lg:col-span-2">
          <Kartu>
            <JudulBagian
              aksi={
                dipilih ? (
                  <button type="button" onClick={() => setDipilih(null)} className="min-h-11 text-sm font-bold text-primary">
                    Semua bulan ini
                  </button>
                ) : undefined
              }
            >
              {dipilih ? `Acara ${tanggalIndo(dipilih)}` : "Acara bulan ini"}
            </JudulBagian>
            <Tampil kueri={kalender} baris={2} adaIsi={() => true}>
              {() =>
                tampilAcara.length === 0 ? (
                  <div className="rounded-[14px] border border-dashed border-line/60 px-4 py-6 text-center">
                    <p className="text-sm font-bold text-navy">Tidak ada tenggat atau tugas pada rentang ini</p>
                    <p className="mt-1 text-sm text-ink">Simpan beasiswa untuk melihat tenggatnya, atau tambahkan tugas pribadi.</p>
                    <TautanTombol href="/jelajah" varian="sekunder" className="mt-3">
                      Jelajah beasiswa
                    </TautanTombol>
                  </div>
                ) : (
                  <ul className="space-y-2">
                    {tampilAcara.map((a) =>
                      a.jenis === "tugas" ? (
                        <li key={a.jenis + a.ref_id + a.tanggal} className="flex items-center gap-3 rounded-[14px] bg-c1 px-3 py-2 text-sm">
                          <input
                            type="checkbox"
                            aria-label={`Tandai ${a.judul}`}
                            checked={a.selesai}
                            onChange={(e) => ubah.mutate({ id: a.ref_id, selesai: e.target.checked })}
                            className="h-5 w-5 accent-primary"
                          />
                          <span className="min-w-0 flex-1">
                            <span className={a.selesai ? "text-muted line-through" : "font-semibold text-navy"}>{a.judul}</span>
                            <span className="block text-xs text-muted">Tugas | {tanggalIndo(a.tanggal)}</span>
                          </span>
                          <button
                            type="button"
                            aria-label={`Hapus ${a.judul}`}
                            onClick={() => hapus.mutate(a.ref_id)}
                            className="flex h-11 w-11 items-center justify-center rounded-full text-muted hover:bg-danger-soft hover:text-danger"
                          >
                            <Trash2 className="h-4 w-4" />
                          </button>
                        </li>
                      ) : (
                        <li key={a.jenis + a.ref_id + a.tanggal} className="space-y-1.5 rounded-[14px] bg-c1 px-3 py-2.5">
                          <div className="flex items-center gap-2">
                            <Lencana nada={a.jenis === "rekomendasi" ? "emas" : "bahaya"}>{LABEL_JENIS_ACARA[a.jenis]}</Lencana>
                            <button type="button" onClick={() => setPopup(a)} className="min-w-0 flex-1 truncate text-left text-sm font-semibold text-navy hover:underline">
                              {a.judul}
                            </button>
                          </div>
                          <PitaTenggat tenggat={a.tanggal} />
                        </li>
                      ),
                    )}
                  </ul>
                )
              }
            </Tampil>
          </Kartu>

          <Kartu>
            <JudulBagian>Tugas pribadi</JudulBagian>
            <form
              className="flex flex-col gap-3"
              onSubmit={(e) => {
                e.preventDefault();
                if (!judul.trim() || !tanggal) return;
                buat.mutate({ judul: judul.trim(), tanggal }, { onSuccess: () => setJudul("") });
              }}
            >
              <Masukan aria-label="Judul tugas" placeholder="Contoh: minta surat rekomendasi" value={judul} onChange={(e) => setJudul(e.target.value)} maxLength={200} />
              <Masukan aria-label="Tanggal tugas" type="date" value={tanggal} onChange={(e) => setTanggal(e.target.value)} />
              <Tombol type="submit" disabled={buat.isPending || !judul.trim() || !tanggal}>
                <CalendarPlus className="h-4 w-4" aria-hidden /> Tambah
              </Tombol>
            </form>
            {(buat.isError || ubah.isError || hapus.isError) && (
              <p role="alert" className="mt-2 text-sm text-danger">
                {pesanGalat(buat.error ?? ubah.error ?? hapus.error).pesan}
              </p>
            )}
            <p className="mt-3 text-xs text-muted">Tugas muncul di kalender pada tanggal yang dipilih.</p>
          </Kartu>
        </div>
      </div>
    </div>
  );
}
