"use client";
import { useState } from "react";
import { urlBendera } from "@/lib/logo";
import { cx } from "./ui";

/** Bendera negara; bila tidak ada atau gagal dimuat (misalnya luring), dua huruf nama negara. */
export function Bendera({ negara, className }: { negara: string; className?: string }) {
  const url = urlBendera(negara);
  const [gagal, setGagal] = useState(false);
  const bentuk = cx("aspect-[3/2] shrink-0 overflow-hidden rounded-[4px] ring-1 ring-c4", className ?? "w-8");
  return url && !gagal ? (
    // eslint-disable-next-line @next/next/no-img-element
    <img src={url} alt="" loading="lazy" onError={() => setGagal(true)} className={cx(bentuk, "object-cover")} />
  ) : (
    <span aria-hidden className={cx(bentuk, "flex items-center justify-center bg-fill text-[10px] font-extrabold text-white")}>
      {negara.slice(0, 2).toUpperCase()}
    </span>
  );
}
