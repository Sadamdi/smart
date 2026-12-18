import { CalendarClock, CalendarDays, CalendarX } from "lucide-react";
import { sisaHari, tanggalIndo } from "@/lib/format";
import { cx } from "./ui";

export type NadaTenggat = "kosong" | "lewat" | "dekat" | "normal";

/** Nada pita tenggat: dekat bila sisa tujuh hari atau kurang, lewat bila tanggal sudah lewat. */
export function nadaTenggat(tenggat?: string | null, sekarang?: Date): NadaTenggat {
  const sisa = sisaHari(tenggat, sekarang);
  if (sisa === null) return "kosong";
  if (sisa < 0) return "lewat";
  if (sisa <= 7) return "dekat";
  return "normal";
}

const GAYA: Record<NadaTenggat, string> = {
  kosong: "bg-c1 text-muted",
  lewat: "bg-c2 text-muted",
  dekat: "bg-danger-soft text-danger-ink",
  normal: "bg-c1 text-navy",
};

/** Tanggal tenggat dan sisa hari dalam satu pita. Warna bukan satu-satunya penanda: ikon dan kata ikut berubah. */
export function PitaTenggat({ tenggat, sekarang, className }: { tenggat?: string | null; sekarang?: Date; className?: string }) {
  const nada = nadaTenggat(tenggat, sekarang);
  const sisa = sisaHari(tenggat, sekarang);
  const Ikon = nada === "lewat" ? CalendarX : nada === "dekat" ? CalendarClock : CalendarDays;
  const kanan =
    sisa === null ? "Cek laman resmi" : sisa < 0 ? "Sudah lewat" : sisa === 0 ? "Hari ini" : sisa === 1 ? "Besok" : `${sisa} hari lagi`;
  return (
    <div
      data-nada={nada}
      className={cx("flex items-center gap-2 rounded-[14px] px-3 py-2 text-xs font-semibold", GAYA[nada], className)}
    >
      <Ikon className="h-4 w-4 shrink-0" aria-hidden />
      <span>Tenggat {tenggat ? tanggalIndo(tenggat) : "belum diumumkan"}</span>
      <span className={cx("ml-auto shrink-0", nada === "dekat" && "font-bold")}>{kanan}</span>
    </div>
  );
}
