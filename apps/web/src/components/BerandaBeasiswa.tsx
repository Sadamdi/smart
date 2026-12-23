"use client";
import { Bookmark, CalendarCheck, CalendarClock, ChevronRight, ClipboardCheck, MessageCircle, Sparkles } from "lucide-react";
import Link from "next/link";
import { useState, type ReactNode } from "react";
import { DaftarChecklist } from "@/components/DaftarChecklist";
import { BarisBeasiswa } from "@/components/BarisBeasiswa";
import { TabWilayah, type Wilayah } from "@/components/Skor";
import { PitaTenggat } from "@/components/PitaTenggat";
import { KosongState, Tampil } from "@/components/state";
import { Donat, JudulBagian, Kartu, Metrik, TautanTombol } from "@/components/ui";
import { kirim } from "@/lib/api";
import { kunci, useAksi, useChecklist, useKalender, useRekomendasi, useRingkasan, useTersimpan } from "@/lib/hooks";
import { sisaHari } from "@/lib/format";

function TautanLihat({ href, children }: { href: string; children: ReactNode }) {
  return (
    <Link href={href} className="inline-flex min-h-11 items-center gap-1 text-sm font-bold text-primary">
      {children} <ChevronRight className="h-4 w-4" aria-hidden />
    </Link>
  );
}

/**
 * Isi beranda yang sama untuk mahasiswa dan dosen: sapaan dan kelengkapan profil, jumlah beasiswa yang memenuhi dan hampir
 * memenuhi, pilihan utama, checklist, tenggat terdekat, beasiswa tersimpan, serta pintasan Kalender dan Asisten.
 * Server menilai beasiswa dari profil sesuai peran, jadi komponen ini tidak perlu tahu perannya. Bagian khusus peran
 * (misalnya profil akademik dan publikasi dosen) dimasukkan lewat `children`.
 */
export function BerandaBeasiswa({
  nama,
  deskripsi,
  kelengkapan: kel,
  tautanProfil,
  pesanLengkapi,
  children,
}: {
  nama: string;
  deskripsi: string;
  /** Kosong selama profil masih dimuat atau gagal dimuat. */
  kelengkapan: { nilai: number; kosong: string[] } | null;
  tautanProfil: string;
  /** Ajakan saat belum ada rekomendasi. */
  pesanLengkapi: string;
  children?: ReactNode;
}) {
  const [wilayah, setWilayah] = useState<Wilayah>("dalam");
  const ringkasan = useRingkasan(wilayah);
  const rekom = useRekomendasi(undefined, wilayah);
  const checklist = useChecklist();
  const kalender = useKalender();
  const tersimpan = useTersimpan();
  const centang = useAksi(
    (v: { id: string; selesai: boolean }) => kirim(`/me/checklist/${v.id}`, "PUT", { selesai: v.selesai }),
    kunci.checklist,
  );

  const utama = rekom.data?.find((r) => r.kategori === "memenuhi") ?? rekom.data?.[0];
  const terdekat = kalender.data?.filter((a) => a.jenis === "tenggat" && (sisaHari(a.tanggal) ?? -1) >= 0).sort((a, b) => a.tanggal.localeCompare(b.tanggal));
  const yangPertama = checklist.data?.[0];
  const dalam7 = terdekat?.filter((a) => (sisaHari(a.tanggal) ?? 99) <= 7).length ?? 0;

  return (
    <div className="halaman-masuk space-y-8">
      <header>
        <h1 className="text-2xl font-extrabold leading-tight text-navy sm:text-[28px]">Halo, {nama.split(" ")[0]}</h1>
        <p className="mt-1 max-w-2xl text-sm text-muted">{deskripsi}</p>
      </header>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <div className="min-w-0 space-y-6 lg:col-span-2">
          <section className="flex items-center gap-4 rounded-hero bg-c4 p-6">
            <div className="min-w-0 flex-1">
              <h2 className="text-xl font-extrabold text-navy">{kel && kel.nilai < 100 ? "Lengkapi profilmu" : "Temukan yang pas untukmu"}</h2>
              <p className="mt-1 text-sm text-navy">
                {kel && kel.kosong.length > 0
                  ? `Belum diisi: ${kel.kosong.slice(0, 3).join(", ")}${kel.kosong.length > 3 ? ", dan lainnya" : ""}.`
                  : "Lihat rekomendasi satu per satu beserta alasannya."}
              </p>
              {kel && (
                <div
                  role="progressbar"
                  aria-valuenow={kel.nilai}
                  aria-valuemin={0}
                  aria-valuemax={100}
                  aria-label="Kelengkapan profil"
                  className="mt-3 h-2 max-w-xs overflow-hidden rounded-full bg-card"
                >
                  <div className="h-full rounded-full bg-fill transition-[width] duration-300" style={{ width: `${kel.nilai}%` }} />
                </div>
              )}
              <div className="mt-4 flex flex-wrap gap-2">
                {kel && kel.nilai < 100 ? (
                  <TautanTombol href={tautanProfil}>Lengkapi profil</TautanTombol>
                ) : (
                  <TautanTombol href="/rekomendasi">Lihat rekomendasi</TautanTombol>
                )}
                <TautanTombol href="/jelajah" varian="sekunder">Jelajah beasiswa</TautanTombol>
              </div>
            </div>
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img src="/gambar/buku.svg" alt="" className="hidden w-40 shrink-0 sm:block" />
          </section>

          <TabWilayah nilai={wilayah} onPilih={setWilayah} />

          <section>
            <JudulBagian aksi={<TautanLihat href="/rekomendasi">Semua</TautanLihat>}>Pilihan utama untuk Anda</JudulBagian>
            <Tampil
              kueri={rekom}
              baris={1}
              kosong={
                <KosongState
                  ikon={Sparkles}
                  judul="Belum ada rekomendasi"
                  pesan={pesanLengkapi}
                  aksi={<TautanTombol href={tautanProfil}>Isi data profil</TautanTombol>}
                />
              }
            >
              {() => (utama ? <BarisBeasiswa beasiswa={utama.beasiswa} kelayakan={utama} /> : null)}
            </Tampil>
          </section>

          <section>
            <JudulBagian aksi={tersimpan.data?.length ? <TautanLihat href="/tersimpan">Lihat semua</TautanLihat> : undefined}>Beasiswa tersimpan</JudulBagian>
            <Tampil
              kueri={tersimpan}
              baris={1}
              kosong={
                <KosongState
                  ikon={Bookmark}
                  judul="Belum ada beasiswa tersimpan"
                  pesan="Simpan beasiswa agar tenggat dan berkasnya mudah dipantau."
                  aksi={<TautanTombol href="/jelajah" varian="sekunder">Jelajah beasiswa</TautanTombol>}
                />
              }
            >
              {(daftar) => (
                <ul className="space-y-2.5">
                  {daftar.slice(0, 3).map((t) => (
                    <li key={t.beasiswa.id}>
                      <BarisBeasiswa beasiswa={t.beasiswa} />
                    </li>
                  ))}
                </ul>
              )}
            </Tampil>
          </section>

          <Kartu>
            <JudulBagian>Checklist berkas</JudulBagian>
            <Tampil
              kueri={checklist}
              baris={2}
              kosong={
                <KosongState
                  ikon={ClipboardCheck}
                  judul="Belum ada berkas yang dilacak"
                  pesan="Simpan sebuah beasiswa untuk mulai melacak berkas yang harus disiapkan."
                  aksi={<TautanTombol href="/jelajah">Jelajah beasiswa</TautanTombol>}
                />
              }
            >
              {() =>
                yangPertama ? (
                  <div>
                    <p className="mb-2 text-sm font-bold text-navy">{yangPertama.beasiswa.nama}</p>
                    <DaftarChecklist
                      butir={yangPertama.berkas.map((b) => ({ id: b.id, label: b.nama_berkas, selesai: b.selesai }))}
                      onUbah={(id, selesai) => centang.mutate({ id, selesai })}
                      sibuk={centang.isPending}
                    />
                    <TautanLihat href="/kalender">Lihat semua checklist</TautanLihat>
                  </div>
                ) : null
              }
            </Tampil>
          </Kartu>
        </div>

        <div className="min-w-0 space-y-6">
          <div className="grid grid-cols-3 gap-3">
            <Metrik label="Memenuhi syarat" nilai={ringkasan.data?.memenuhi ?? "-"} nada="utama" memuat={ringkasan.isPending} />
            <Metrik label="Hampir memenuhi" nilai={ringkasan.data?.hampir_memenuhi ?? "-"} memuat={ringkasan.isPending} />
            <Metrik label="Tenggat 7 hari" nilai={kalender.isPending ? "-" : dalam7} nada={dalam7 > 0 ? "bahaya" : undefined} memuat={kalender.isPending} />
          </div>

          <Kartu>
            <JudulBagian>Tenggat terdekat</JudulBagian>
            <Tampil
              kueri={kalender}
              baris={1}
              adaIsi={() => Boolean(terdekat && terdekat.length > 0)}
              kosong={
                <KosongState
                  ikon={CalendarClock}
                  judul="Belum ada tenggat"
                  pesan="Simpan beasiswa untuk melihat tenggatnya di sini."
                  aksi={<TautanTombol href="/jelajah" varian="sekunder">Jelajah beasiswa</TautanTombol>}
                />
              }
            >
              {() => (
                <ul className="space-y-2">
                  {terdekat?.slice(0, 3).map((a) => (
                    <li key={a.ref_id + a.tanggal} className="space-y-1.5 rounded-[14px] bg-c1 px-3.5 py-2.5">
                      <p className="text-sm font-bold text-navy">{a.judul}</p>
                      <PitaTenggat tenggat={a.tanggal} />
                    </li>
                  ))}
                </ul>
              )}
            </Tampil>
          </Kartu>

          <Kartu>
            <JudulBagian>Peta kelayakan</JudulBagian>
            <Tampil kueri={ringkasan} baris={1} adaIsi={() => true}>
              {(r) => (
                <Donat
                  bagian={[
                    { label: "Memenuhi", nilai: r.memenuhi, warna: "var(--ok)" },
                    { label: "Hampir memenuhi", nilai: r.hampir_memenuhi, warna: "var(--primary-soft)" },
                    { label: "Belum memenuhi", nilai: r.belum_memenuhi, warna: "var(--error)" },
                  ]}
                />
              )}
            </Tampil>
          </Kartu>

          <div className="grid grid-cols-1 gap-3">
            <TautanTombol href="/kalender" varian="sekunder" className="w-full">
              <CalendarCheck className="h-4 w-4" aria-hidden /> Buka Kalender
            </TautanTombol>
            <TautanTombol href="/chat" varian="sekunder" className="w-full">
              <MessageCircle className="h-4 w-4" aria-hidden /> Tanya Asisten
            </TautanTombol>
          </div>
        </div>
      </div>

      {children}
    </div>
  );
}
