"use client";
import { useState } from "react";
import { gambarBeasiswa, inisialPenyelenggara } from "@/lib/gambar";
import { urlLogo } from "@/lib/logo";
import type { BeasiswaRingkas } from "@/lib/types";
import { cx } from "./ui";

/** Logo penyelenggara di atas [cadangan]; cadangan tetap tampil bila logo tidak ada atau terlalu kecil. */
export function LogoAtau({ tautan, cadangan, kelas }: { tautan?: string | null; cadangan: React.ReactNode; kelas: string }) {
  const url = urlLogo(tautan);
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

/** Thumbnail beasiswa: logo penyelenggara atau ilustrasi ditambah inisial penyelenggara. Murni hiasan, nama ada di teks sebelahnya. */
export function Thumbnail({ beasiswa, className }: { beasiswa: BeasiswaRingkas; className?: string }) {
  return (
    <span aria-hidden className={cx("relative flex h-14 w-14 shrink-0 items-center justify-center rounded-[14px] bg-c2", className)}>
      <LogoAtau
        key={beasiswa.id}
        tautan={beasiswa.tautan_resmi}
        kelas="h-[70%] w-[70%] rounded-[10px] bg-white object-contain p-1"
        // eslint-disable-next-line @next/next/no-img-element
        cadangan={<img src={gambarBeasiswa(beasiswa)} alt="" className="w-[88%]" />}
      />
      <span className="absolute -bottom-1 -right-1 flex h-6 min-w-6 items-center justify-center rounded-full border-2 border-card bg-[var(--hero-a)] px-1 text-[10px] font-extrabold text-white">
        {inisialPenyelenggara(beasiswa)}
      </span>
    </span>
  );
}
