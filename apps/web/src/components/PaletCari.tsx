"use client";
import { ArrowRight, History, Search, X } from "lucide-react";
import { useRouter } from "next/navigation";
import { useEffect, useRef, useState, type KeyboardEvent } from "react";
import { useJelajah, useNegara } from "@/lib/hooks";
import { cariTerakhir, catatCari, hapusCari } from "@/lib/preferensi";
import type { BeasiswaRingkas } from "@/lib/types";
import { sisaHari } from "@/lib/format";
import { Bendera } from "./Bendera";
import { Thumbnail } from "./Gambar";
import { Lembar } from "./Lembar";
import { ChipFilter, cx } from "./ui";

const JENJANG = ["S1", "S2", "S3", "D3", "D4"];

type Pilihan = { id: string; ke: string; isi: React.ReactNode };

/** Pencarian tanpa meninggalkan halaman: hasil muncul sambil mengetik, bisa dipilih dengan papan ketik. */
export function PaletCari({ tutup }: { tutup: () => void }) {
  const router = useRouter();
  const [teks, setTeks] = useState("");
  const [q, setQ] = useState("");
  const [jenjang, setJenjang] = useState("");
  const [sorot, setSorot] = useState(0);
  const [lama, setLama] = useState<string[]>([]);
  const isian = useRef<HTMLInputElement>(null);
  const mencari = q.length >= 2 || jenjang !== "";
  const kueri = useJelajah({ q: q.length >= 2 ? q : "", jenjang, negara: "" }, mencari);
  const negara = useNegara();

  useEffect(() => void cariTerakhir().then(setLama), []);
  useEffect(() => {
    const t = setTimeout(() => {
      setQ(teks.trim());
      setSorot(0);
    }, 250);
    return () => clearTimeout(t);
  }, [teks]);

  const hasil: BeasiswaRingkas[] = mencari ? (kueri.data?.pages[0]?.item ?? []).slice(0, 6) : [];
  const negaraCocok = q.length >= 2 ? (negara.data ?? []).filter((n) => n.negara.toLowerCase().includes(q.toLowerCase())).slice(0, 2) : [];
  const keNegara = (n: { negara: string; luar_negeri: boolean }) => (n.luar_negeri ? `/jelajah?negara=${encodeURIComponent(n.negara)}` : "/jelajah");
  const semua = new URLSearchParams({ ...(q.length >= 2 ? { q } : {}), ...(jenjang ? { jenjang } : {}) });

  const pilihan: Pilihan[] = mencari
    ? [
        ...negaraCocok.map((n) => ({
          id: `negara-${n.negara}`,
          ke: keNegara(n),
          isi: (
            <>
              <Bendera negara={n.negara} className="w-10" />
              <span className="min-w-0 flex-1">
                <span className="block font-bold text-navy">Semua beasiswa di {n.negara}</span>
                <span className="block text-xs text-muted">{n.jumlah} beasiswa</span>
              </span>
            </>
          ),
        })),
        ...hasil.map((b) => {
          const sisa = sisaHari(b.tenggat);
          return {
            id: b.id,
            ke: `/beasiswa/${b.id}`,
            isi: (
              <>
                <Thumbnail beasiswa={b} className="h-10 w-10" />
                <span className="min-w-0 flex-1">
                  <span className="block truncate font-bold text-navy">{b.nama}</span>
                  <span className="block truncate text-xs text-muted">{[b.penyelenggara, b.negara].filter(Boolean).join(", ")}</span>
                </span>
                {sisa !== null && sisa >= 0 && <span className="shrink-0 text-xs text-muted">{sisa === 0 ? "Hari ini" : `${sisa} hari`}</span>}
              </>
            ),
          };
        }),
        ...(hasil.length
          ? [
              {
                id: "semua",
                ke: `/jelajah?${semua}`,
                isi: (
                  <>
                    <Search className="mx-2.5 h-5 w-5 shrink-0 text-primary" aria-hidden />
                    <span className="flex-1 font-bold text-primary">Lihat semua hasil</span>
                    <ArrowRight className="h-4 w-4 text-primary" aria-hidden />
                  </>
                ),
              },
            ]
          : []),
      ]
    : [];

  async function pergi(ke: string, kata = teks) {
    await catatCari(kata);
    tutup();
    router.push(ke);
  }

  function tombol(e: KeyboardEvent) {
    if (!pilihan.length) return;
    if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      e.preventDefault();
      setSorot((s) => (s + (e.key === "ArrowDown" ? 1 : -1) + pilihan.length) % pilihan.length);
    } else if (e.key === "Enter") {
      e.preventDefault();
      void pergi((pilihan[sorot] ?? pilihan[0]).ke);
    }
  }

  return (
    <Lembar judul="Cari beasiswa" tutup={tutup} lebar="sm:max-w-[640px]" atas>
      <div className="flex max-h-[92dvh] flex-col sm:max-h-[78vh]">
        <div className="flex items-center gap-2 border-b-2 border-c4/60 px-4 focus-within:border-primary">
          <Search className="h-5 w-5 shrink-0 text-muted" aria-hidden />
          <input
            ref={isian}
            autoFocus
            role="combobox"
            aria-expanded={pilihan.length > 0}
            aria-controls="hasil-cari"
            aria-activedescendant={pilihan[sorot] ? `cari-${pilihan[sorot].id}` : undefined}
            aria-label="Cari beasiswa"
            placeholder="Nama, kampus, atau negara"
            value={teks}
            onChange={(e) => setTeks(e.target.value)}
            onKeyDown={tombol}
            // Fokusnya ditandai garis di bawah baris ini; bingkai bawaan terpotong tepi jendela.
            style={{ outline: "none" }}
            className="min-h-16 min-w-0 flex-1 bg-transparent text-base text-navy placeholder:text-muted"
          />
          <button type="button" aria-label="Tutup pencarian" onClick={tutup} className="flex h-11 w-11 shrink-0 items-center justify-center rounded-full text-navy hover:bg-c2">
            <X className="h-5 w-5" aria-hidden />
          </button>
        </div>
        <div className="min-h-0 flex-1 space-y-5 overflow-y-auto p-4">
          {!mencari && lama.length > 0 && (
            <section>
              <h3 className="mb-1 text-sm font-bold text-navy">Terakhir dicari</h3>
              <ul>
                {lama.map((k) => (
                  <li key={k} className="flex items-center rounded-[14px] hover:bg-c1">
                    <button
                      type="button"
                      onClick={() => {
                        setTeks(k);
                        isian.current?.focus();
                      }}
                      className="flex min-h-11 min-w-0 flex-1 items-center gap-3 px-2 text-left text-sm text-ink"
                    >
                      <History className="h-4 w-4 shrink-0 text-muted" aria-hidden /> <span className="truncate">{k}</span>
                    </button>
                    <button type="button" aria-label={`Hapus ${k} dari riwayat`} onClick={async () => setLama(await hapusCari(k))} className="flex h-11 w-11 items-center justify-center text-muted hover:text-navy">
                      <X className="h-4 w-4" aria-hidden />
                    </button>
                  </li>
                ))}
              </ul>
            </section>
          )}
          {!mencari && negara.data?.some((n) => n.luar_negeri) && (
            <section>
              <h3 className="mb-2 text-sm font-bold text-navy">Negara tujuan</h3>
              <div className="flex flex-wrap gap-2">
                {negara.data
                  .filter((n) => n.luar_negeri)
                  .slice(0, 8)
                  .map((n) => (
                    <button key={n.negara} type="button" onClick={() => pergi(keNegara(n), n.negara)} className="inline-flex min-h-11 items-center gap-2 rounded-full bg-c1 px-3.5 text-sm font-semibold text-navy hover:bg-c3">
                      <Bendera negara={n.negara} className="w-6" /> {n.negara}
                    </button>
                  ))}
              </div>
            </section>
          )}
          <section>
            <h3 className="mb-2 text-sm font-bold text-navy">Jenjang</h3>
            <div className="flex flex-wrap gap-2">
              {JENJANG.map((j) => (
                <ChipFilter
                  key={j}
                  aktif={jenjang === j}
                  onClick={() => {
                    setJenjang(jenjang === j ? "" : j);
                    setSorot(0);
                    isian.current?.focus();
                  }}
                >
                  {j}
                </ChipFilter>
              ))}
            </div>
          </section>
          {mencari && (
            <div>
              <p role="status" className="mb-1 text-sm text-muted">
                {kueri.isPending ? "Mencari" : kueri.isError ? "Pencarian belum dapat dimuat. Periksa sambungan lalu coba lagi." : pilihan.length === 0 ? "Tidak ada hasil. Coba kata yang lebih pendek atau nama negara." : "Paling mendekati"}
              </p>
              <ul id="hasil-cari" role="listbox" aria-label="Hasil pencarian">
                {pilihan.map((p, i) => (
                  <li
                    key={p.id}
                    id={`cari-${p.id}`}
                    role="option"
                    aria-selected={i === sorot}
                    onPointerMove={() => setSorot(i)}
                    onClick={() => pergi(p.ke)}
                    className={cx("flex min-h-14 cursor-pointer items-center gap-3 rounded-[14px] px-2 py-1.5 text-sm", i === sorot && "bg-c2")}
                  >
                    {p.isi}
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
        <p className="hidden gap-4 border-t border-c4/60 px-4 py-2.5 text-xs text-muted sm:flex">
          <span>Panah atas dan bawah untuk memilih</span>
          <span>Enter untuk membuka</span>
          <span>Esc untuk menutup</span>
        </p>
      </div>
    </Lembar>
  );
}
