"use client";
import { Bookmark, CalendarCheck, CalendarClock, ChevronRight, ClipboardCheck, MessageCircle, Sparkles } from "lucide-react";
import Link from "next/link";
import { useState, type ReactNode } from "react";
import { DaftarChecklist } from "@/components/DaftarChecklist";
import { KartuBeasiswa } from "@/components/KartuBeasiswa";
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
      {/* Hero: sapaan, kelengkapan profil, jalan pintas */}
      <section className="relative overflow-hidden rounded-hero bg-gradient-to-br from-[var(--hero-a)] to-[var(--hero-b)] p-6 text-[var(--on-hero)] shadow-kartu sm:p-8">
        <span aria-hidden className="pointer-events-none absolute -right-16 -top-16 h-56 w-56 rounded-full bg-gold/20" />
        <span aria-hidden className="pointer-events-none absolute -bottom-24 right-24 h-48 w-48 rounded-full bg-white/5" />
        <div className="relative grid gap-6 md:grid-cols-[1fr_280px] md:items-end">
          <div>
            <p className="text-xs font-bold uppercase tracking-wide text-gold">Beranda</p>
            <h1 className="mt-1 text-2xl font-extrabold leading-tight sm:text-[28px]">Halo, {nama.split(" ")[0]}</h1>
            <p className="mt-1 max-w-xl text-sm text-[var(--on-hero-muted)]">{deskripsi}</p>
            <div className="mt-5 flex flex-wrap gap-2">
              <Link
                href="/rekomendasi"
                className="inline-flex min-h-11 items-center gap-2 rounded-kontrol bg-gold px-5 py-2.5 text-sm font-bold text-[#051b38] transition-opacity hover:opacity-90"
              >
                <Sparkles className="h-4 w-4" aria-hidden /> Lihat rekomendasi
              </Link>
              <Link
                href="/jelajah"
                className="inline-flex min-h-11 items-center rounded-kontrol bg-white/15 px-5 py-2.5 text-sm font-semibold text-white transition-colors hover:bg-white/25"
              >
                Jelajah beasiswa
              </Link>
            </div>
          </div>
          {kel && (
            <div className="rounded-[18px] bg-white/10 p-4">
              <p className="flex items-baseline justify-between text-sm font-semibold">
                Kelengkapan profil <span className="text-lg font-extrabold">{kel.nilai}%</span>
              </p>
              <div
                role="progressbar"
                aria-valuenow={kel.nilai}
                aria-valuemin={0}
                aria-valuemax={100}
                aria-label="Kelengkapan profil"
                className="mt-2 h-2 overflow-hidden rounded-full bg-white/20"
              >
                <div className="h-full rounded-full bg-gold transition-[width] duration-300" style={{ width: `${kel.nilai}%` }} />
              </div>
              <p className="mt-2 text-xs text-[var(--on-hero-muted)]">
                {kel.kosong.length > 0 ? `Belum diisi: ${kel.kosong.slice(0, 3).join(", ")}${kel.kosong.length > 3 ? ", dan lainnya" : ""}.` : "Profil lengkap."}
              </p>
              {kel.nilai < 100 && (
                <Link href={tautanProfil} className="mt-1 inline-flex min-h-11 items-center text-sm font-bold text-gold underline underline-offset-2">
                  Lengkapi profil
                </Link>
              )}
            </div>
          )}
        </div>
      </section>

      <TabWilayah nilai={wilayah} onPilih={setWilayah} />

      <div className="grid gap-4 sm:grid-cols-3">
        <Metrik label="Memenuhi syarat" nilai={ringkasan.data?.memenuhi ?? "-"} catatan="Rekomendasi utama" nada="utama" memuat={ringkasan.isPending} />
        <Metrik label="Hampir memenuhi" nilai={ringkasan.data?.hampir_memenuhi ?? "-"} catatan="Ada syarat yang dapat dikejar" memuat={ringkasan.isPending} />
        <Metrik
          label="Tenggat 7 hari"
          nilai={kalender.isPending ? "-" : dalam7}
          catatan={terdekat?.[0] ? `Berikutnya: ${terdekat[0].judul}` : "Belum ada beasiswa tersimpan"}
          nada={dalam7 > 0 ? "bahaya" : undefined}
          memuat={kalender.isPending}
        />
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="space-y-6 lg:col-span-2">
          <section>
            <JudulBagian>Pilihan utama untuk Anda</JudulBagian>
            <Tampil
              kueri={rekom}
              baris={1}
              kosong={
                <KosongState
                  ikon={Sparkles}
                  judul="Belum ada rekomendasi"
                  pesan={pesanLengkapi}
                  aksi={<TautanTombol href={tautanProfil}>Lengkapi profil</TautanTombol>}
                />
              }
            >
              {() =>
                utama ? (
                  <KartuBeasiswa
                    beasiswa={utama.beasiswa}
                    kelayakan={utama}
                    varian="lengkap"
                    alasan={utama.alasan.slice(0, 3)}
                    kurang={utama.catatan_kekurangan}
                  />
                ) : null
              }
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

        <div className="space-y-6">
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

          <Kartu>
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
                <ul className="space-y-2">
                  {daftar.slice(0, 3).map((t) => (
                    <li key={t.beasiswa.id}>
                      <Link href={`/beasiswa/${t.beasiswa.id}`} className="block min-h-11 rounded-[14px] bg-c1 px-3.5 py-2.5 hover:bg-c2">
                        <span className="block text-sm font-bold text-navy">{t.beasiswa.nama}</span>
                        {t.beasiswa.penyelenggara && <span className="block text-xs text-muted">{t.beasiswa.penyelenggara}</span>}
                      </Link>
                    </li>
                  ))}
                </ul>
              )}
            </Tampil>
          </Kartu>

          <div className="grid gap-3">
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
