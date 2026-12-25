"use client";
import { Bookmark, CalendarClock, Check, ChevronRight, ClipboardCheck, Clock, Globe, GraduationCap, Lock, MessageCircle, Sparkles, TrendingUp } from "lucide-react";
import Link from "next/link";
import { useState, type ReactNode } from "react";
import { AjakanEmail } from "@/components/AjakanEmail";
import { DaftarChecklist } from "@/components/DaftarChecklist";
import { BarisBeasiswa } from "@/components/BarisBeasiswa";
import { DeretPintasan, KartuSorot, KepalaSenja } from "@/components/KepalaSenja";
import type { MimikNyala } from "@/components/Nyala";
import { TabWilayah, type Wilayah } from "@/components/Skor";
import { PitaTenggat } from "@/components/PitaTenggat";
import { KosongState, Tampil } from "@/components/state";
import { JudulBagian, Kartu, TautanTombol } from "@/components/ui";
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
 * Isi beranda yang sama untuk mahasiswa dan dosen: pemandangan dengan jumlah beasiswa per kategori, pintasan, kelengkapan
 * profil, pilihan utama, checklist, tenggat terdekat, dan beasiswa tersimpan.
 * Server menilai beasiswa dari profil sesuai peran, jadi komponen ini tidak perlu tahu perannya. Bagian khusus peran
 * (misalnya profil akademik dan publikasi dosen) dimasukkan lewat `children`.
 */
export function BerandaBeasiswa({
  nama,
  mimik,
  kelengkapan: kel,
  tautanProfil,
  pesanLengkapi,
  children,
}: {
  nama: string;
  /** Dosen memakai kacamata. */
  mimik?: MimikNyala;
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

  const cocok = rekom.data?.filter((r) => r.kategori === "memenuhi") ?? [];
  const utama = (cocok.length ? cocok : (rekom.data ?? [])).slice(0, 4);
  const terdekat = kalender.data?.filter((a) => a.jenis === "tenggat" && (sisaHari(a.tanggal) ?? -1) >= 0).sort((a, b) => a.tanggal.localeCompare(b.tanggal));
  const yangPertama = checklist.data?.[0];

  return (
    <div className="halaman-masuk space-y-8">
      <KepalaSenja
        sapaan={`Halo, ${nama.split(" ")[0]}`}
        judul="Temukan beasiswa yang cocok untukmu"
        keterangan="Lihat satu per satu beserta alasannya."
        mimik={mimik}
        angka={[
          { ikon: Check, angka: ringkasan.data?.memenuhi ?? "...", label: "Memenuhi", href: "/rekomendasi?kategori=memenuhi" },
          { ikon: TrendingUp, angka: ringkasan.data?.hampir_memenuhi ?? "...", label: "Hampir memenuhi", href: "/rekomendasi?kategori=hampir_memenuhi" },
          { ikon: Lock, angka: ringkasan.data?.belum_memenuhi ?? "...", label: "Belum memenuhi", href: "/rekomendasi?kategori=belum_memenuhi" },
        ]}
      />
      <DeretPintasan
        butir={[
          { href: "/jelajah", label: "Jelajah", ikon: GraduationCap },
          { href: "/jelajah?wilayah=luar", label: "Luar negeri", ikon: Globe },
          { href: "/tersimpan", label: "Tersimpan", ikon: Bookmark },
          { href: "/kalender", label: "Tenggat", ikon: Clock },
          { href: "/chat", label: "Asisten", ikon: MessageCircle },
        ]}
      />

      <AjakanEmail />

      {kel && kel.nilai < 100 && (
        <section className="kartu-senja cincin-latar relative flex flex-wrap items-center gap-4 overflow-hidden rounded-hero p-5 text-white sm:p-6">
          <div className="relative min-w-0 flex-1 basis-64">
            <h2 className="text-lg font-extrabold">Lengkapi profilmu</h2>
            <p className="mt-1 text-sm text-[var(--on-hero-muted)]">
              {`Belum diisi: ${kel.kosong.slice(0, 3).join(", ")}${kel.kosong.length > 3 ? ", dan lainnya" : ""}.`}
            </p>
            <div
              role="progressbar"
              aria-valuenow={kel.nilai}
              aria-valuemin={0}
              aria-valuemax={100}
              aria-label="Kelengkapan profil"
              className="mt-3 h-2 max-w-xs overflow-hidden rounded-full bg-white/25"
            >
              <div className="aksi h-full rounded-full" style={{ width: `${kel.nilai}%` }} />
            </div>
          </div>
          <TautanTombol href={tautanProfil} className="relative">Lengkapi profil</TautanTombol>
        </section>
      )}

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <div className="min-w-0 space-y-8 lg:col-span-2">
          <section>
            <JudulBagian aksi={<TautanLihat href="/rekomendasi">Lihat semua</TautanLihat>}>Pilihan utama</JudulBagian>
            <TabWilayah nilai={wilayah} onPilih={setWilayah} className="mb-4" />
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
              {() => (
                <ul className="grid gap-3 sm:grid-cols-2">
                  {utama.map((r, i) => (
                    <li key={r.beasiswa.id}>
                      <KartuSorot beasiswa={r.beasiswa} kelayakan={r} urutan={i} />
                    </li>
                  ))}
                </ul>
              )}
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

        </div>
      </div>

      {children}
    </div>
  );
}
