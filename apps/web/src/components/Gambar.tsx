"use client";
import { useState } from "react";
import { gambarBeasiswa, inisialPenyelenggara } from "@/lib/gambar";
import { urlLogoBeasiswa } from "@/lib/logo";
import type { BeasiswaRingkas } from "@/lib/types";
import { cx } from "./ui";

/** Logo penyelenggara; [cadangan] tampil selama memuat, dan seterusnya bila logo tidak ada atau hanya gambar bawaan kecil. */
export function LogoAtau({ beasiswa, cadangan, kelas }: { beasiswa: BeasiswaRingkas; cadangan: React.ReactNode; kelas: string }) {
  const url = urlLogoBeasiswa(beasiswa);
  const [ada, setAda] = useState(false);
  return (
    <>
      {!ada && cadangan}
      {url && (
        // eslint-disable-next-line @next/next/no-img-element
        <img src={url} alt="" referrerPolicy="no-referrer" onLoad={(e) => setAda(e.currentTarget.naturalWidth >= 32)} onError={() => setAda(false)} className={ada ? kelas : "hidden"} />
      )}
    </>
  );
}

/** Thumbnail beasiswa: logo penyelenggara, atau ilustrasi berinisial bila logonya tidak ada. Murni hiasan, nama ada di teks sebelahnya. */
export function Thumbnail({ beasiswa, className }: { beasiswa: BeasiswaRingkas; className?: string }) {
  return (
    <span aria-hidden className={cx("relative flex h-14 w-14 shrink-0 items-center justify-center rounded-[14px] bg-c2", className)}>
      <LogoAtau
        key={beasiswa.id}
        beasiswa={beasiswa}
        kelas="h-full w-full rounded-[inherit] bg-white object-contain p-[14%] ring-1 ring-inset ring-c4"
        cadangan={
          <>
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img src={gambarBeasiswa(beasiswa)} alt="" className="w-[88%]" />
            <span className="absolute -bottom-1 -right-1 flex h-6 min-w-6 items-center justify-center rounded-full border-2 border-card bg-[var(--hero-a)] px-1 text-[10px] font-extrabold text-white">
              {inisialPenyelenggara(beasiswa)}
            </span>
          </>
        }
      />
    </span>
  );
}

/** Gambar lebar di kartu rekomendasi: logo penyelenggara di atas bidang lembut, atau ilustrasi bila belum ada logo. */
export function GambarBesar({ beasiswa, className }: { beasiswa: BeasiswaRingkas; className?: string }) {
  return (
    <span aria-hidden className={cx("flex items-center justify-center bg-c3", className)}>
      <LogoAtau
        key={beasiswa.id}
        beasiswa={beasiswa}
        kelas="h-28 w-28 rounded-[24px] bg-white object-contain p-4 shadow-kartu lg:h-36 lg:w-36"
        // eslint-disable-next-line @next/next/no-img-element
        cadangan={<img src={gambarBeasiswa(beasiswa)} alt="" draggable={false} className="h-36 lg:h-52" />}
      />
    </span>
  );
}
