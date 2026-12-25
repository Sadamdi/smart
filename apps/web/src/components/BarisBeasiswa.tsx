import { Check, Clock } from "lucide-react";
import Link from "next/link";
import type { ReactNode } from "react";
import { sisaHari } from "@/lib/format";
import type { BeasiswaRingkas } from "@/lib/types";
import { Thumbnail } from "./Gambar";
import { adaPenilaian, adaSyarat, type KelayakanKartu } from "./Skor";
import { cx } from "./ui";

/** Baris ringkas beasiswa: gambar berinisial, nama, penyelenggara, sisa hari, dan jumlah syarat terpenuhi. */
export function BarisBeasiswa({ beasiswa, kelayakan, ekor, akar = "/beasiswa" }: { beasiswa: BeasiswaRingkas; kelayakan?: KelayakanKartu; ekor?: ReactNode; akar?: string }) {
  const kel = adaPenilaian(kelayakan) ? kelayakan : adaPenilaian(beasiswa) ? beasiswa : null;
  const sisa = sisaHari(beasiswa.tenggat);
  const genting = sisa !== null && sisa >= 0 && sisa <= 7;
  return (
    <article className="relative flex items-center gap-3 rounded-[18px] bg-card p-3 shadow-kartu transition-shadow hover:shadow-md">
      <Thumbnail beasiswa={beasiswa} />
      <div className="min-w-0 flex-1">
        <h3 className="text-sm font-bold leading-snug text-navy">
          <Link href={`${akar}/${beasiswa.id}`} className="after:absolute after:inset-0">
            {beasiswa.nama}
          </Link>
        </h3>
        {beasiswa.penyelenggara && <p className="truncate text-xs text-muted">{beasiswa.penyelenggara}</p>}
        <p className="mt-1 flex flex-wrap items-center gap-x-3 text-xs">
          <span className={cx("inline-flex items-center gap-1", genting ? "font-bold text-danger" : "text-muted")}>
            <Clock className={cx("h-3.5 w-3.5", !genting && "text-primary")} aria-hidden />
            {sisa === null ? "Tanpa tenggat" : sisa < 0 ? "Ditutup" : sisa === 0 ? "Hari ini" : `${sisa} hari`}
          </span>
          {kel && adaSyarat(kel) && (
            <span className="inline-flex items-center gap-1 text-muted">
              <Check className="h-3.5 w-3.5 text-primary" aria-hidden />
              {kel.syarat_terpenuhi}/{kel.syarat_total} syarat
            </span>
          )}
        </p>
      </div>
      {ekor && <div className="relative shrink-0">{ekor}</div>}
    </article>
  );
}
