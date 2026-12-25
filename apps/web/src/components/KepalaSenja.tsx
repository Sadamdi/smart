"use client";
import { ArrowRight, Clock } from "lucide-react";
import Link from "next/link";
import type { ComponentType, ReactNode } from "react";
import { sisaHari } from "@/lib/format";
import type { BeasiswaRingkas } from "@/lib/types";
import { Thumbnail } from "./Gambar";
import type { MimikNyala } from "./Nyala";
import { PemandanganLaut } from "./PemandanganLaut";
import { adaPenilaian, adaSyarat, type KelayakanKartu } from "./Skor";
import { cx } from "./ui";

export type AngkaKepala = { ikon: ComponentType<{ className?: string }>; angka: ReactNode; label: string; href?: string };

const PIL = "inline-flex min-h-11 items-center gap-1.5 rounded-full px-3.5 text-sm";

/** Kepala layar utama: laut senja, Nyala, judul, dan angka penting. Sama dengan KepalaPemandangan di aplikasi HP. */
export function KepalaSenja({ sapaan, judul, keterangan, mimik = { rasa: "girang" }, angka = [] }: { sapaan?: string; judul: string; keterangan: string; mimik?: MimikNyala; angka?: AngkaKepala[] }) {
  return (
    <section className="langit relative overflow-hidden rounded-hero px-5 pb-5 pt-6 text-white sm:px-8 sm:pb-8 sm:pt-9">
      <PemandanganLaut mimik={mimik} posisi="bottom-[4.6rem] -right-2 w-[42%] max-w-[9.5rem] sm:bottom-6 sm:right-[9%] sm:max-w-[13rem]" />
      <div className="relative">
        {sapaan && <p className="mb-2 text-sm font-semibold text-[var(--on-hero-muted)]">{sapaan}</p>}
        <h1 className="max-w-[62%] text-balance text-[26px] font-extrabold leading-tight sm:max-w-[24rem] sm:text-[34px]">{judul}</h1>
        <p className="mt-2 max-w-[58%] text-sm text-[var(--on-hero-muted)] sm:max-w-[24rem]">{keterangan}</p>
        <ul className="mt-7 flex flex-wrap gap-2 sm:mt-12">
          {angka.map((a, i) => {
            const isi = (
              <>
                <a.ikon className="h-4 w-4 shrink-0" aria-hidden />
                <span className="font-extrabold tabular-nums">{a.angka}</span> {a.label}
              </>
            );
            const kelas = cx(PIL, i === 0 ? "aksi font-semibold" : "bg-[var(--nila)] font-medium text-white");
            return (
              <li key={a.label}>
                {a.href ? (
                  <Link href={a.href} className={cx(kelas, "transition-transform hover:-translate-y-0.5")}>
                    {isi}
                  </Link>
                ) : (
                  <span className={kelas}>{isi}</span>
                )}
              </li>
            );
          })}
        </ul>
      </div>
    </section>
  );
}

const WARNA = ["kartu-malam", "kartu-senja", "kartu-fajar"];

/** Pintasan berbentuk pil di bawah kepala. */
export function DeretPintasan({ butir }: { butir: { href: string; label: string; ikon: ComponentType<{ className?: string }> }[] }) {
  return (
    <nav aria-label="Pintasan">
      <ul className="-mx-4 flex gap-2 overflow-x-auto px-4 pb-1 sm:mx-0 sm:flex-wrap sm:px-0">
        {butir.map((b, i) => (
          <li key={b.href} className="shrink-0">
            <Link href={b.href} className="flex min-h-11 items-center gap-2 rounded-full border border-c3 bg-card py-1.5 pl-1.5 pr-4 text-sm font-bold text-navy hover:bg-c2">
              <span className={cx("flex h-8 w-8 items-center justify-center rounded-full text-white", WARNA[i % 3])}>
                <b.ikon className="h-4 w-4" aria-hidden />
              </span>
              {b.label}
            </Link>
          </li>
        ))}
      </ul>
    </nav>
  );
}

/** Kartu besar bergradien untuk pilihan utama; cincin kuning menunjukkan bagian syarat yang sudah terpenuhi. */
export function KartuSorot({ beasiswa: b, kelayakan, urutan = 0 }: { beasiswa: BeasiswaRingkas; kelayakan?: KelayakanKartu; urutan?: number }) {
  const kel = adaPenilaian(kelayakan) ? kelayakan : adaPenilaian(b) ? b : null;
  const syarat = kel && adaSyarat(kel) ? { ada: kel.syarat_terpenuhi ?? 0, dari: kel.syarat_total ?? 1 } : null;
  const sisa = sisaHari(b.tenggat);
  const keliling = 2 * Math.PI * 23;
  return (
    <article className={cx("cincin-latar relative flex h-full flex-col overflow-hidden rounded-[24px] p-4 text-white transition-transform duration-200 hover:-translate-y-0.5", WARNA[urutan % 3])}>
      <div className="flex items-center gap-3">
        <Thumbnail beasiswa={b} />
        <p className="line-clamp-2 min-w-0 flex-1 text-xs text-[var(--on-hero-muted)]">{b.penyelenggara ?? "Penyelenggara belum tercatat"}</p>
      </div>
      <h3 className="mt-3 line-clamp-3 text-lg font-extrabold leading-snug">
        <Link href={`/beasiswa/${b.id}`} className="after:absolute after:inset-0">
          {b.nama}
        </Link>
      </h3>
      <div className="mt-auto flex items-end justify-between gap-3 pt-4">
        <div className="min-w-0">
          <p className="flex items-center gap-1.5 text-sm font-bold text-[var(--tenggat)]">
            <Clock className="h-4 w-4 shrink-0" aria-hidden />
            {sisa === null ? "Tenggat belum diumumkan" : sisa < 0 ? "Ditutup" : sisa === 0 ? "Hari ini" : `${sisa} hari lagi`}
          </p>
          {syarat && <p className="mt-0.5 text-xs">{`${syarat.ada} dari ${syarat.dari} syarat terpenuhi`}</p>}
        </div>
        <span className="relative flex h-[52px] w-[52px] shrink-0 items-center justify-center" aria-hidden>
          <svg viewBox="0 0 52 52" className="absolute inset-0 -rotate-90">
            <circle cx="26" cy="26" r="23" fill="none" stroke="rgba(255,255,255,0.25)" strokeWidth="3" />
            {syarat && syarat.ada > 0 && (
              <circle cx="26" cy="26" r="23" fill="none" stroke="var(--aksi-b)" strokeWidth="3" strokeLinecap="round" strokeDasharray={`${(keliling * syarat.ada) / syarat.dari} ${keliling}`} />
            )}
          </svg>
          <span className="aksi flex h-[38px] w-[38px] items-center justify-center rounded-full">
            <ArrowRight className="h-5 w-5" />
          </span>
        </span>
      </div>
    </article>
  );
}
