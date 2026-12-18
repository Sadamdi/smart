import { Building2, CircleAlert, GraduationCap, Globe } from "lucide-react";
import Link from "next/link";
import type { ReactNode } from "react";
import type { BeasiswaRingkas } from "@/lib/types";
import { PitaTenggat } from "./PitaTenggat";
import { adaPenilaian, adaSyarat, BarisSyarat, StatusKartu, type KelayakanKartu } from "./Skor";
import { cx, KotakIkon, Lencana } from "./ui";

/** Berapa butir alasan dan "yang masih kurang" yang tampil di varian ringkas; sisanya ada di halaman detail. */
const MAKS_RINGKAS = 2;

export function KartuBeasiswa({
  beasiswa,
  kepala,
  kelayakan,
  varian = "ringkas",
  alasan = [],
  kurang = [],
  children,
}: {
  beasiswa: BeasiswaRingkas;
  kepala?: ReactNode;
  /** Penilaian untuk kartu; bila kosong dipakai milik beasiswa (Jelajah). Tanpa keduanya kartu tidak menampilkan status. */
  kelayakan?: KelayakanKartu;
  /** ringkas untuk daftar (dua alasan dan dua kekurangan teratas); lengkap untuk Pilihan utama di Beranda (semuanya). */
  varian?: "ringkas" | "lengkap";
  /** Alasan beasiswa ini sesuai menurut Mesin Rekomendasi. */
  alasan?: string[];
  /** Syarat yang masih kurang menurut Mesin Rekomendasi. */
  kurang?: string[];
  children?: ReactNode;
}) {
  const kel = adaPenilaian(kelayakan) ? kelayakan : adaPenilaian(beasiswa) ? beasiswa : null;
  const lengkap = varian === "lengkap";
  const alasanTampil = lengkap ? alasan : alasan.slice(0, MAKS_RINGKAS);
  const kurangTampil = lengkap ? kurang : kurang.slice(0, MAKS_RINGKAS);
  const kurangSisa = kurang.length - kurangTampil.length;
  return (
    <article
      data-varian={varian}
      className={cx(
        "relative flex h-full flex-col rounded-kartu border border-c4/60 bg-card shadow-kartu transition-[border-color,box-shadow] duration-200 hover:border-primary-soft/70",
        lengkap ? "p-6" : "p-5",
      )}
    >
      {kepala && <div className="relative mb-3">{kepala}</div>}
      <div className="flex items-start gap-3">
        <KotakIkon>
          <GraduationCap className="h-5 w-5" aria-hidden />
        </KotakIkon>
        <div className="min-w-0">
          <h3 className={cx("font-bold leading-snug text-navy", lengkap ? "text-lg" : "text-base")}>
            <Link href={`/beasiswa/${beasiswa.id}`} className="after:absolute after:inset-0 hover:text-primary hover:underline">
              {beasiswa.nama}
            </Link>
          </h3>
          {beasiswa.penyelenggara && (
            <p className="mt-0.5 flex items-center gap-1.5 text-xs text-muted">
              <Building2 className="h-3.5 w-3.5 shrink-0" aria-hidden />
              {beasiswa.penyelenggara}
            </p>
          )}
        </div>
      </div>
      <div className="mt-3 flex flex-wrap gap-1.5">
        {beasiswa.jenjang?.map((j) => (
          <Lencana key={j}>{j}</Lencana>
        ))}
        {beasiswa.negara && (
          <Lencana nada="info">
            <Globe className="h-3 w-3" aria-hidden />
            {beasiswa.negara}
          </Lencana>
        )}
      </div>
      {kel && (
        <div className="mt-3 flex flex-col items-start gap-2">
          <StatusKartu k={kel} />
          {adaSyarat(kel) && <BarisSyarat k={kel} />}
        </div>
      )}
      {alasanTampil.length > 0 && (
        <div className="mt-4">
          <p className="text-[11px] font-bold uppercase tracking-wide text-muted">Kenapa sesuai</p>
          <ul className="mt-1 list-disc space-y-1 pl-5 text-sm text-ink">
            {alasanTampil.map((a) => (
              <li key={a}>{a}</li>
            ))}
          </ul>
        </div>
      )}
      {kurangTampil.length > 0 && (
        <div className="mt-3 rounded-[14px] bg-warn-soft p-3">
          <p className="flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-wide text-warn">
            <CircleAlert className="h-3.5 w-3.5" aria-hidden />
            Yang masih kurang
          </p>
          <ul className="mt-1 list-disc space-y-1 pl-5 text-sm text-ink">
            {kurangTampil.map((a) => (
              <li key={a}>{a}</li>
            ))}
          </ul>
          {kurangSisa > 0 && <p className="mt-1 text-xs font-semibold text-muted">dan {kurangSisa} lainnya di halaman detail</p>}
        </div>
      )}
      <PitaTenggat tenggat={beasiswa.tenggat} className="mt-4" />
      {children && <div className="relative mt-4 flex-1">{children}</div>}
    </article>
  );
}
