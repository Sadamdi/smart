"use client";
import { ArrowRight, BookOpenText, CalendarDays, Check, ChevronDown, CircleHelp, CirclePlay, Download, Globe, GraduationCap, Hourglass, Landmark, Menu, Moon, Sun, X, type LucideIcon } from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState, type ReactNode } from "react";
import { KET_PORTAL, MEREK_PORTAL, NAMA_PORTAL, PENGELOLA, TAUTAN_APLIKASI } from "@/lib/edisi";
import { NAMA_BULAN, waktuIndo } from "@/lib/format";
import { BIDANG, bidang, useKonten, useLaporan, useRingkasan, type Agenda, type Butir } from "@/lib/portal";
import { PemandanganLaut } from "./PemandanganLaut";
import { GalatState, KosongState, MemuatState } from "./state";
import { useTema } from "./Tema";
import { JudulBagian, Kartu, Lencana, TautanTombol, cx } from "./ui";

const LEBAR = "mx-auto w-full max-w-[84rem] px-4 sm:px-6";
const MENU = [{ href: "/", menu: "Beranda" }, ...BIDANG];
const aktif = (path: string, href: string) => (href === "/" ? path === "/" || path === "/info" : path.startsWith(href));

function TombolTema() {
  const { terpakai, atur } = useTema();
  const gelap = terpakai === "gelap";
  const Ikon = gelap ? Sun : Moon;
  return (
    <button type="button" suppressHydrationWarning aria-label={gelap ? "Pakai tampilan terang" : "Pakai tampilan gelap"} onClick={() => atur(gelap ? "terang" : "gelap")} className="flex h-11 w-11 shrink-0 items-center justify-center rounded-full text-navy hover:bg-c2">
      <Ikon className="h-5 w-5" aria-hidden />
    </button>
  );
}

export function KepalaPortal() {
  const path = usePathname();
  const [buka, setBuka] = useState(false);
  return (
    <header className="sticky top-0 z-30 border-b border-c3 bg-card">
      <div className={cx(LEBAR, "flex min-h-16 items-center gap-3 py-2")}>
        <Link href="/" aria-label={`${MEREK_PORTAL}, beranda`} className="flex min-w-0 flex-1 items-center gap-2.5">
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src="/tulisan.svg" alt="" className="tulisan-terang h-7 shrink-0" />
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src="/tulisan-putih.svg" alt="" className="tulisan-gelap h-7 shrink-0" />
          <span className="min-w-0">
            <b className="block text-lg font-extrabold leading-none tracking-tight text-primary sm:text-xl">Doktoral</b>
            <span className="mt-0.5 block truncate text-xs text-muted">{PENGELOLA || "Bidang Studi Lanjut"}</span>
          </span>
        </Link>
        <nav aria-label="Menu utama" className="hidden xl:block">
          <ul className="flex gap-0.5">
            {MENU.map((m) => (
              <li key={m.href}>
                <Link href={m.href} aria-current={aktif(path, m.href) ? "page" : undefined} className={cx("flex min-h-11 items-center whitespace-nowrap rounded-kontrol px-3 text-sm font-semibold", aktif(path, m.href) ? "pilihan" : "text-navy hover:bg-c2")}>
                  {m.menu}
                </Link>
              </li>
            ))}
          </ul>
        </nav>
        <TombolTema />
        <button type="button" aria-expanded={buka} aria-controls="menu-portal" aria-label={buka ? "Tutup menu" : "Buka menu"} onClick={() => setBuka((v) => !v)} className="flex h-11 w-11 items-center justify-center rounded-full bg-c2 text-navy xl:hidden">
          {buka ? <X className="h-5 w-5" aria-hidden /> : <Menu className="h-5 w-5" aria-hidden />}
        </button>
      </div>
      {buka && (
        <nav id="menu-portal" aria-label="Menu" className={cx(LEBAR, "pb-4 xl:hidden")}>
          <ul className="grid gap-1 sm:grid-cols-2">
            {MENU.map((m) => (
              <li key={m.href}>
                <Link href={m.href} onClick={() => setBuka(false)} aria-current={aktif(path, m.href) ? "page" : undefined} className={cx("flex min-h-12 items-center rounded-kontrol px-4 text-sm font-semibold", aktif(path, m.href) ? "pilihan" : "text-navy hover:bg-c2")}>
                  {m.menu}
                </Link>
              </li>
            ))}
          </ul>
        </nav>
      )}
    </header>
  );
}

export function KakiPortal() {
  return (
    <footer className="kartu-malam mt-12 text-white">
      <div className={cx(LEBAR, "flex flex-wrap items-center justify-between gap-4 py-7")}>
        <div>
          <p className="font-bold">{MEREK_PORTAL}</p>
          <p className="mt-1 max-w-md text-sm text-[var(--on-hero-muted)]">{NAMA_PORTAL}. Mendorong peningkatan kualifikasi akademik, riset, dan jejaring global dosen.</p>
          {TAUTAN_APLIKASI && (
            <a href={TAUTAN_APLIKASI} className="aksi mt-4 inline-flex min-h-11 items-center gap-2 rounded-kontrol px-5 text-sm font-semibold">
              <Download className="h-4 w-4" aria-hidden /> Unduh aplikasi Android
            </a>
          )}
        </div>
        <div className="max-w-sm text-sm text-[var(--on-hero-muted)]">
          <p>Data beasiswa dipantau SMART dari laman resmi. Pendaftaran dan seleksi dilakukan penyelenggara.</p>
          <Link href="/unggah-laporan" className="mt-2 inline-flex min-h-11 items-center font-semibold text-white hover:underline">
            Unggah laporan (khusus pengelola)
          </Link>
        </div>
      </div>
    </footer>
  );
}

const RAK = [
  ["Research", "var(--fajar-b)", "ml-[8%] w-[84%]"],
  ["Publication", "var(--malam-b)", "ml-[3%] w-[93%]"],
  ["Doctoral Study", "var(--malam-c)", "ml-[7%] w-[88%]"],
  ["Academic Career", "var(--fajar-a)", "w-full"],
];

/** Tumpukan buku bertoga, unsur utama rancangan pengelola. */
function TumpukBuku({ className }: { className?: string }) {
  return (
    <div aria-hidden className={cx("select-none", className)}>
      <svg viewBox="0 0 250 104" className="-mb-2 block w-full">
        <path d="M70 50V84Q125 108 180 84V50Z" fill="var(--langit-a)" />
        <path d="M125 4 236 44 125 84 14 44Z" fill="var(--nila)" stroke="var(--primary-soft)" strokeWidth="2" strokeLinejoin="round" />
        <path d="M125 44 206 56V84" fill="none" stroke="var(--gold)" strokeWidth="4" strokeLinecap="round" />
        <circle cx="206" cy="90" r="8" fill="var(--gold)" />
      </svg>
      {RAK.map(([t, w, k]) => (
        <span key={t} className={cx("mb-0.5 flex h-7 items-center justify-center rounded border-l-[10px] border-gold/90 text-xs font-bold text-white sm:h-8 sm:text-sm", k)} style={{ background: w }}>
          {t}
        </span>
      ))}
    </div>
  );
}

function Pembuka() {
  return (
    <section className="langit relative overflow-hidden text-white">
      <PemandanganLaut mimik={{ rasa: "girang" }} posisi="bottom-8 right-4 w-28 sm:bottom-10 sm:right-[5%] sm:w-44 lg:w-52" />
      <div className={cx(LEBAR, "relative grid gap-6 pb-10 pt-9 lg:grid-cols-[minmax(0,1fr)_minmax(0,1fr)] lg:pb-12 lg:pt-12")}>
        <div>
          <h1 className="text-balance text-[32px] font-extrabold leading-[1.12] sm:text-[46px]">
            Bidang Studi Lanjut <span className="text-gold">(Doctoral)</span>
          </h1>
          <p className="mt-3 max-w-lg text-base text-[var(--on-hero-muted)] sm:text-lg">{KET_PORTAL}</p>
          <div className="mt-6 flex flex-wrap gap-2.5">
            <TautanTombol href="/beasiswa-doktoral">Cari beasiswa S3</TautanTombol>
            <Link href="/kegiatan" className="inline-flex min-h-11 items-center rounded-kontrol bg-[var(--nila)] px-5 text-sm font-semibold text-white hover:brightness-125">
              Lihat agenda
            </Link>
          </div>
        </div>
        <TumpukBuku className="w-44 sm:w-60 lg:w-64 lg:self-end" />
      </div>
    </section>
  );
}

function KartuBidang({ b }: { b: (typeof BIDANG)[number] }) {
  return (
    <li className="relative flex flex-col overflow-hidden rounded-kartu bg-card shadow-kartu transition-transform duration-200 hover:-translate-y-0.5">
      <div className={cx("flex flex-col gap-2.5 p-4 text-white max-sm:min-h-32 max-sm:flex-1 sm:min-h-36", b.latar)}>
        <b.ikon className="h-7 w-7" aria-hidden />
        <h2 className="text-[15px] font-bold leading-snug">
          <Link href={b.href} className="after:absolute after:inset-0">
            {b.judul}
          </Link>
        </h2>
      </div>
      <div className="hidden flex-1 flex-col p-4 sm:flex">
        <ul className="mb-4 space-y-2 text-sm text-ink">
          {b.butir.map((t) => (
            <li key={t} className="flex gap-2">
              <Check className="mt-0.5 h-4 w-4 shrink-0 text-primary" aria-hidden />
              {t}
            </li>
          ))}
        </ul>
        <span aria-hidden className="mt-auto inline-flex items-center gap-1.5 text-sm font-bold text-primary">
          Lihat detail <ArrowRight className="h-4 w-4" />
        </span>
      </div>
    </li>
  );
}

const BUKAN_NEGARA = ["Internasional", "Uni Eropa"];

export function RingkasanAngka({ className }: { className?: string }) {
  const r = useRingkasan();
  const dalam = r.data?.negara.filter((n) => !n.luar_negeri).reduce((a, n) => a + n.jumlah, 0);
  // "Internasional" dan "Uni Eropa" bukan satu negara.
  const luar = r.data?.negara.filter((n) => n.luar_negeri && !BUKAN_NEGARA.includes(n.negara)).length;
  const d = [
    { ikon: GraduationCap, angka: r.data?.jumlah, label: "Beasiswa S3 terbit" },
    { ikon: Globe, angka: luar, label: "Negara tujuan" },
    { ikon: Landmark, angka: dalam, label: "Dalam negeri" },
    { ikon: Hourglass, angka: r.data?.segera_tutup, label: "Tutup dalam 30 hari" },
  ];
  return (
    <Kartu className={className}>
      <JudulBagian>Ringkasan monitoring</JudulBagian>
      {r.isError ? (
        <GalatState galat={r.error} onCoba={() => r.refetch()} />
      ) : (
        <dl className="grid grid-cols-2 gap-x-3 gap-y-5" aria-busy={r.isPending}>
          {d.map((a) => (
            <div key={a.label} className="flex flex-col-reverse">
              <dt className="text-xs text-muted">{a.label}</dt>
              <dd className="text-2xl font-extrabold tabular-nums text-navy">
                <a.ikon className="mb-1 h-5 w-5 text-primary" aria-hidden />
                {a.angka ?? <span className="skeleton block h-8 w-12" />}
              </dd>
            </div>
          ))}
        </dl>
      )}
    </Kartu>
  );
}

function BarisAgenda({ a }: { a: Agenda }) {
  const [, bulan, hari] = a.tanggal.split("-");
  return (
    <li className="flex items-center gap-3 border-b border-c3 py-3 last:border-b-0">
      <span className="flex h-12 w-12 shrink-0 flex-col items-center justify-center rounded-xl bg-c2 text-navy">
        <b className="text-lg leading-none tabular-nums">{+hari}</b>
        <span className="text-xs">{NAMA_BULAN[+bulan - 1].slice(0, 3)}</span>
      </span>
      <div className="min-w-0 flex-1">
        <p className="text-sm font-bold leading-snug text-navy">{a.judul}</p>
        <p className="text-xs text-muted">{a.keterangan ? `${a.jenis}. ${a.keterangan}` : a.jenis}</p>
        {a.tautan && (
          <a href={a.tautan} target="_blank" rel="noopener noreferrer" className="inline-flex min-h-9 items-center text-sm font-bold text-primary hover:underline">
            Daftar kegiatan
          </a>
        )}
      </div>
    </li>
  );
}

export function KartuAgenda({ judul = "Agenda terdekat", className }: { judul?: string; className?: string }) {
  const k = useKonten();
  const agenda = k.data?.agenda ?? [];
  return (
    <Kartu className={className}>
      <JudulBagian aksi={agenda.some((a) => a.contoh) ? <span className="shrink-0 whitespace-nowrap"><Lencana nada="waspada">Contoh jadwal</Lencana></span> : undefined}>{judul}</JudulBagian>
      {k.isPending ? (
        <MemuatState baris={2} />
      ) : k.isError ? (
        <GalatState galat={k.error} onCoba={() => k.refetch()} />
      ) : agenda.length ? (
        <>
          <ul>{agenda.map((a) => <BarisAgenda key={a.tanggal + a.judul} a={a} />)}</ul>
          {agenda.some((a) => a.contoh) && <p className="mt-3 text-xs text-muted">Jadwal resmi menunggu konfirmasi pengelola.</p>}
        </>
      ) : (
        <p className="text-sm text-ink">Belum ada kegiatan yang dijadwalkan.</p>
      )}
    </Kartu>
  );
}

const TAUTAN: [string, string, LucideIcon][] = [
  ["/kemitraan", "Universitas mitra", Landmark],
  ["/beasiswa-doktoral", "Beasiswa S3", GraduationCap],
  ["/kegiatan", "Kalender kegiatan", CalendarDays],
  ["/kegiatan#arsip", "Rekaman dan materi", CirclePlay],
  ["/panduan", "Panduan studi doktoral", BookOpenText],
  ["/panduan#tanya-jawab", "Tanya jawab", CircleHelp],
];

function TautanCepat() {
  return (
    <nav aria-labelledby="tautan-cepat" className="mt-5">
      <h2 id="tautan-cepat" className="mb-3 text-lg font-bold text-navy">
        Tautan cepat
      </h2>
      <ul className="grid grid-cols-2 gap-2.5 lg:grid-cols-3">
        {TAUTAN.map(([href, label, Ikon]) => (
          <li key={href}>
            <Link href={href} className="flex min-h-14 items-center gap-3 rounded-kontrol bg-card px-4 py-2 text-sm font-semibold text-navy shadow-kartu hover:bg-c2">
              <Ikon className="h-5 w-5 shrink-0 text-primary" aria-hidden />
              {label}
            </Link>
          </li>
        ))}
      </ul>
    </nav>
  );
}

export function BerandaPortal() {
  return (
    <>
      <Pembuka />
      <div className={cx(LEBAR, "grid gap-5 pt-6 xl:grid-cols-[minmax(0,1fr)_19rem]")}>
        <div className="min-w-0">
          <ul className="grid grid-cols-2 gap-3 lg:grid-cols-3">{BIDANG.map((b) => <KartuBidang key={b.href} b={b} />)}</ul>
          <TautanCepat />
        </div>
        <div className="grid content-start gap-5 sm:grid-cols-2 xl:grid-cols-1">
          <RingkasanAngka />
          <KartuAgenda />
        </div>
      </div>
    </>
  );
}

/** Kerangka halaman bidang: kepala berwarna sesuai kartunya di beranda. */
export function HalamanBidang({ href, children }: { href: string; children: ReactNode }) {
  const b = bidang(href);
  return (
    <>
      <section className={cx("text-white", b.latar)}>
        <div className={cx(LEBAR, "flex items-start gap-4 py-7 sm:py-9")}>
          <b.ikon className="mt-1 h-8 w-8 shrink-0 sm:h-10 sm:w-10" aria-hidden />
          <div>
            <h1 className="text-balance text-2xl font-extrabold leading-tight sm:text-[32px]">{b.judul}</h1>
            <p className="mt-1.5 text-sm text-[var(--on-hero-muted)] sm:text-base">{b.ket}</p>
          </div>
        </div>
      </section>
      <div className={cx(LEBAR, "halaman-masuk pt-6")}>{children}</div>
    </>
  );
}

export function DaftarButir({ judul, butir, nomor, kosong, id }: { judul: string; id?: string; butir?: Butir[]; nomor?: boolean; kosong?: string }) {
  const k = useKonten();
  const Daftar = nomor ? "ol" : "ul";
  return (
    <Kartu id={id} className="scroll-mt-24">
      <JudulBagian>{judul}</JudulBagian>
      {k.isPending ? (
        <MemuatState baris={2} />
      ) : k.isError ? (
        <GalatState galat={k.error} onCoba={() => k.refetch()} />
      ) : !butir?.length ? (
        <p className="text-sm text-ink">{kosong}</p>
      ) : (
        <Daftar className="space-y-4">
          {butir.map((b, i) => (
            <li key={b.judul} className="flex gap-3">
              {nomor && <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-c3 text-sm font-bold text-primary">{i + 1}</span>}
              <div>
                <p className="text-sm font-bold text-navy">{b.tautan ? <a href={b.tautan} target="_blank" rel="noopener noreferrer" className="text-primary hover:underline">{b.judul}</a> : b.judul}</p>
                <p className="mt-0.5 text-sm leading-relaxed text-ink">{b.isi}</p>
              </div>
            </li>
          ))}
        </Daftar>
      )}
    </Kartu>
  );
}

export function TanyaJawab() {
  const k = useKonten();
  return (
    <Kartu id="tanya-jawab" className="scroll-mt-24">
      <JudulBagian>Tanya jawab</JudulBagian>
      {k.isPending && <MemuatState baris={2} />}
      {k.isError && <GalatState galat={k.error} onCoba={() => k.refetch()} />}
      {k.data?.tanya.map((t) => (
        <details key={t.tanya} className="group border-t border-c3 first-of-type:border-t-0">
          <summary className="flex min-h-12 cursor-pointer list-none items-center gap-2 py-2.5 text-sm font-bold text-navy [&::-webkit-details-marker]:hidden">
            <span className="flex-1">{t.tanya}</span>
            <ChevronDown className="h-4 w-4 shrink-0 text-muted transition-transform duration-200 group-open:rotate-180 motion-reduce:transition-none" aria-hidden />
          </summary>
          <p className="pb-4 text-sm leading-relaxed text-ink">{t.jawab}</p>
        </details>
      ))}
    </Kartu>
  );
}

/** Sebaran beasiswa S3 menurut negara, terbanyak dahulu. */
export function SebaranNegara({ batas = 10 }: { batas?: number }) {
  const r = useRingkasan();
  const d = r.data?.negara.slice(0, batas) ?? [];
  return (
    <Kartu>
      <JudulBagian>Beasiswa S3 menurut negara</JudulBagian>
      {r.isPending && <MemuatState baris={3} />}
      {r.isError && <GalatState galat={r.error} onCoba={() => r.refetch()} />}
      <DaftarBatang isi={d.map((n) => ({ nilai: n.negara, jumlah: n.jumlah, href: `/beasiswa-doktoral?negara=${encodeURIComponent(n.negara)}` }))} />
    </Kartu>
  );
}

function DaftarBatang({ isi }: { isi: { nilai: string; jumlah: number; href?: string }[] }) {
  const maks = Math.max(1, ...isi.map((x) => x.jumlah));
  return (
    <ul className="space-y-3">
      {isi.map((x) => (
        <li key={x.nilai} className="grid grid-cols-[7.5rem_minmax(0,1fr)_auto] items-center gap-3 text-sm sm:grid-cols-[10rem_minmax(0,1fr)_auto]">
          {x.href ? (
            <Link href={x.href} className="truncate font-semibold text-navy hover:underline">
              {x.nilai}
            </Link>
          ) : (
            <span className="break-words font-semibold leading-snug text-navy">{x.nilai}</span>
          )}
          <span aria-hidden className="h-3 rounded-full bg-c2">
            <span className="pilihan block h-3 rounded-full" style={{ width: `${(x.jumlah / maks) * 100}%` }} />
          </span>
          <b className="min-w-8 text-right tabular-nums text-navy">{x.jumlah.toLocaleString("id-ID")}</b>
        </li>
      ))}
    </ul>
  );
}

/** Angka studi doktoral dosen dari laporan yang diunggah pengelola. Kolom dan jumlah grafiknya mengikuti laporan itu. */
export function LaporanDosen({ className }: { className?: string }) {
  const l = useLaporan();
  if (l.isPending) return <MemuatState baris={1} />;
  if (l.isError) return <GalatState galat={l.error} onCoba={() => l.refetch()} />;
  const { jumlah_data, diperbarui, grafik } = l.data;
  if (!grafik.length)
    return (
      <Kartu>
        <KosongState judul="Belum ada laporan masuk" pesan="Kampus, tahap studi, dan progres dosen tampil di sini setelah pengelola mengunggah laporan. Yang ditampilkan hanya jumlah, tanpa nama perorangan." />
      </Kartu>
    );
  return (
    <section aria-labelledby="laporan-dosen">
      <div className="mb-3 flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1">
        <h2 id="laporan-dosen" className="text-lg font-bold text-navy sm:text-xl">
          Studi doktoral dosen
        </h2>
        <p className="text-sm text-muted">
          {jumlah_data.toLocaleString("id-ID")} dosen dilaporkan{diperbarui && `, diperbarui ${waktuIndo(diperbarui)}`}
        </p>
      </div>
      <div className={cx("grid grid-cols-1 items-start gap-5", className)}>
        {grafik.map((g) => (
          <Kartu key={g.judul}>
            <JudulBagian>{g.judul}</JudulBagian>
            <DaftarBatang isi={g.isi} />
          </Kartu>
        ))}
      </div>
    </section>
  );
}
