import { CircleHelp } from "lucide-react";
import { ChipStatus, cx, Lencana } from "./ui";

/** Penilaian beasiswa terhadap profil untuk kartu. Skor kelayakan = seberapa banyak syarat terukur terpenuhi, bukan peluang diterima. */
export type KelayakanKartu = {
  kategori?: string | null;
  skor_kelayakan?: number | null;
  /** Estimasi peluang diterima, 2 sampai 90. Kosong bila belum ada syarat terukur. */
  estimasi_peluang?: number | null;
  syarat_terpenuhi?: number;
  syarat_total?: number;
  luar_negeri?: boolean;
};

/** Ada penilaian bila server mengirim kolom skor (server lama tidak mengirimnya, kartu memakai tampilan lama). */
export const adaPenilaian = (k?: KelayakanKartu | null): k is KelayakanKartu =>
  !!k && ("skor_kelayakan" in k || "syarat_total" in k || "luar_negeri" in k || "estimasi_peluang" in k);
export const adaSyarat = (k: KelayakanKartu) => (k.syarat_total ?? 0) > 0;

export const WARNA_SKOR: Record<string, string> = {
  memenuhi: "var(--ok)",
  hampir_memenuhi: "#e0a21b",
  belum_memenuhi: "var(--danger-fill)",
};
export const warnaSkor = (kategori?: string | null) => (kategori ? WARNA_SKOR[kategori] : undefined) ?? "var(--primary-soft)";

/**
 * Status kelayakan untuk kartu, sebagai kata dan ikon. Estimasi peluang sengaja tidak ditampilkan
 * (keputusan 18 Desember 2026); kolomnya tetap dikirim server untuk dipakai lagi nanti.
 */
export function StatusKartu({ k }: { k: KelayakanKartu }) {
  if (k.kategori && adaSyarat(k)) return <ChipStatus kategori={k.kategori} />;
  return (
    <Lencana>
      <CircleHelp className="h-3.5 w-3.5" aria-hidden />
      Syarat belum tercatat
    </Lencana>
  );
}

/** Satu titik per syarat, terisi sebanyak yang terpenuhi. */
export function TitikSyarat({ terpenuhi, total, warna }: { terpenuhi: number; total: number; warna: string }) {
  return (
    <span className="inline-flex gap-[5px]" aria-hidden>
      {Array.from({ length: Math.min(total, 10) }, (_, i) => (
        <span key={i} className="h-2 w-2 rounded-full" style={{ background: i < terpenuhi ? warna : "var(--c4)" }} />
      ))}
    </span>
  );
}

/** Baris ringkas di kartu: titik syarat dan "Syarat terpenuhi X dari Y", atau penjelasan bila belum ada syarat terukur. */
export function BarisSyarat({ k }: { k: KelayakanKartu }) {
  if (!adaSyarat(k)) return <p className="text-xs font-semibold text-muted">Syarat belum tercatat, cek laman resmi</p>;
  return (
    <p className="flex items-center gap-2 text-xs font-semibold text-ink">
      <TitikSyarat terpenuhi={k.syarat_terpenuhi ?? 0} total={k.syarat_total ?? 0} warna={warnaSkor(k.kategori)} />
      Syarat terpenuhi {k.syarat_terpenuhi} dari {k.syarat_total}
    </p>
  );
}

export type Wilayah = "dalam" | "luar";

/** Tab pil Dalam negeri dan Luar negeri. */
export function TabWilayah({ nilai, onPilih, className }: { nilai: Wilayah; onPilih: (w: Wilayah) => void; className?: string }) {
  const pil = (w: Wilayah, label: string) => (
    <button
      type="button"
      role="tab"
      aria-selected={nilai === w}
      onClick={() => onPilih(w)}
      className={cx(
        "min-h-10 flex-1 rounded-full px-5 text-sm font-bold transition-colors duration-150 sm:flex-none sm:min-w-40",
        nilai === w ? "bg-card text-primary shadow-kartu" : "text-navy hover:bg-card/50",
      )}
    >
      {label}
    </button>
  );
  return (
    <div role="tablist" aria-label="Wilayah beasiswa" className={cx("flex w-full gap-1 rounded-full bg-c4 p-1 sm:w-fit", className)}>
      {pil("dalam", "Dalam negeri")}
      {pil("luar", "Luar negeri")}
    </div>
  );
}
