import { gambarBeasiswa, inisialPenyelenggara } from "@/lib/gambar";
import type { BeasiswaRingkas } from "@/lib/types";
import { cx } from "./ui";

/** Thumbnail beasiswa: ilustrasi ditambah inisial penyelenggara. Murni hiasan, nama ada di teks sebelahnya. */
export function Thumbnail({ beasiswa, className }: { beasiswa: BeasiswaRingkas; className?: string }) {
  return (
    <span aria-hidden className={cx("relative flex h-14 w-14 shrink-0 items-center justify-center rounded-[14px] bg-c2", className)}>
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img src={gambarBeasiswa(beasiswa)} alt="" className="w-[88%]" />
      <span className="absolute -bottom-1 -right-1 flex h-6 min-w-6 items-center justify-center rounded-full border-2 border-card bg-[var(--hero-a)] px-1 text-[10px] font-extrabold text-white">
        {inisialPenyelenggara(beasiswa)}
      </span>
    </span>
  );
}
