"use client";
import { ArrowLeft, ArrowRight, ArrowUpRight, Bookmark, CircleHelp, RotateCcw, X } from "lucide-react";
import { useRouter } from "next/navigation";
import { useEffect, useEffectEvent, useRef, useState, type PointerEvent } from "react";
import { kirim } from "@/lib/api";
import { kunci, useAksi, useTersimpan } from "@/lib/hooks";
import { PANDUAN_KARTU, aturPreferensi, usePreferensi } from "@/lib/preferensi";
import type { Rekomendasi } from "@/lib/types";
import { GambarBesar } from "./Gambar";
import { PanduanKartu } from "./PanduanKartu";
import { PitaTenggat } from "./PitaTenggat";
import { BarisSyarat, StatusKartu } from "./Skor";
import { pesanGalat } from "./state";
import { Tombol, cx } from "./ui";

/** Geseran sejauh ini dianggap keputusan. */
const BATAS_GESER = 110;
type Aksi = "simpan" | "lewati";
type Keluar = { r: Rekomendasi; aksi: Aksi; dari: number };

function IsiKartu({ r }: { r: Rekomendasi }) {
  const b = r.beasiswa;
  return (
    <div className="h-full overflow-hidden rounded-[24px] border border-c4/60 bg-card shadow-kartu lg:grid lg:grid-cols-[2fr_3fr]">
      <GambarBesar beasiswa={b} className="h-40 lg:h-full lg:min-h-80" />
      <div className="p-5">
        <h2 className="text-xl font-bold leading-snug text-navy">{b.nama}</h2>
        {b.penyelenggara && <p className="text-sm text-muted">{b.penyelenggara}</p>}
        <div className="mt-3 flex flex-col items-start gap-2">
          <StatusKartu k={r} />
          <BarisSyarat k={r} />
        </div>
        {r.alasan.length > 0 && (
          <ul className="mt-3 list-disc space-y-1 pl-5 text-sm text-ink">
            {r.alasan.slice(0, 3).map((a) => (
              <li key={a}>{a}</li>
            ))}
          </ul>
        )}
        {r.catatan_kekurangan.length > 0 && <p className="mt-3 rounded-[14px] bg-warn-soft p-3 text-sm text-ink">{r.catatan_kekurangan[0]}</p>}
        <PitaTenggat tenggat={b.tenggat} className="mt-4" />
      </div>
    </div>
  );
}

/** Cap yang menjelaskan akibat geseran sebelum kartu dilepas. */
function Cap({ aksi, kuat }: { aksi: Aksi; kuat: number }) {
  const simpan = aksi === "simpan";
  return (
    <span
      aria-hidden
      style={{ opacity: Math.min(1, kuat) }}
      className={cx(
        "absolute top-5 z-10 inline-flex items-center gap-2 rounded-[14px] px-4 py-2 text-base font-extrabold text-white",
        simpan ? "left-5 bg-fill" : "right-5 bg-danger-fill",
      )}
    >
      {simpan ? <Bookmark className="h-5 w-5" /> : <X className="h-5 w-5" />}
      {simpan ? "Simpan" : "Lewati"}
    </span>
  );
}

/**
 * Tumpukan kartu: dua kartu berikutnya terlihat di belakang, jadi jelas bahwa yang depan bisa disingkirkan. Geser atau
 * seret, tekan tombol, atau pakai papan ketik; setiap keputusan dapat diurungkan.
 */
export function TumpukanKartu({ daftar }: { daftar: Rekomendasi[] }) {
  const router = useRouter();
  const tersimpan = useTersimpan();
  const [diputus, setDiputus] = useState<string[]>([]);
  const [geser, setGeser] = useState(0);
  const [diseret, setDiseret] = useState(false);
  const [keluar, setKeluar] = useState<Keluar | null>(null);
  const [urung, setUrung] = useState<{ r: Rekomendasi; aksi: Aksi } | null>(null);
  const [bukaPanduan, setBukaPanduan] = useState(false);
  const panduanSelesai = usePreferensi(PANDUAN_KARTU);
  const [siap, setSiap] = useState(false);
  const awal = useRef<number | null>(null);
  const segar = [kunci.tersimpan, kunci.kalender, kunci.checklist];
  const keputusan = useAksi((v: { id: string; aksi: Aksi }) => kirim(`/beasiswa/${v.id}/interaksi`, "POST", { aksi: v.aksi }), ...segar);
  const urungkan = useAksi((v: { id: string; aksi: Aksi }) => kirim(`/beasiswa/${v.id}/interaksi/${v.aksi}`, "DELETE"), ...segar);
  const ulang = useAksi(() => kirim("/me/lewati", "DELETE"), ["rekomendasi"]);

  const sudahDisimpan = new Set(tersimpan.data?.map((t) => t.beasiswa.id));
  const antrean = daftar.filter((r) => !diputus.includes(r.beasiswa.id) && !sudahDisimpan.has(r.beasiswa.id));
  const nomor = diputus.length + 1;
  const jumlah = diputus.length + antrean.length;
  const r = antrean[0];

  // Preferensi baru terbaca sesudah hidrasi; tanpa jeda ini panduan sempat berkedip bagi yang sudah melihatnya.
  useEffect(() => {
    const t = setTimeout(() => setSiap(true), 400);
    return () => clearTimeout(t);
  }, []);
  const panduan = bukaPanduan || (siap && panduanSelesai === null && Boolean(r));

  function putuskan(aksi: Aksi) {
    if (!r) return;
    const id = r.beasiswa.id;
    setKeluar({ r, aksi, dari: geser });
    setDiputus((d) => [...d, id]);
    setGeser(0);
    setUrung({ r, aksi });
    keputusan.mutate(
      { id, aksi },
      {
        onError: () => {
          setDiputus((d) => d.filter((x) => x !== id));
          setUrung(null);
        },
      },
    );
  }

  useEffect(() => {
    if (!urung) return;
    const t = setTimeout(() => setUrung(null), 6000);
    return () => clearTimeout(t);
  }, [urung]);

  const papanKetik = useEffectEvent((e: KeyboardEvent) => {
    const t = e.target as HTMLElement;
    if (!r || e.altKey || e.ctrlKey || e.metaKey || t.closest("input,textarea,select,[role=tablist]") || document.querySelector("dialog[open]")) return;
    if (e.key === "ArrowRight") putuskan("simpan");
    else if (e.key === "ArrowLeft") putuskan("lewati");
    else if (e.key === "Enter" && !t.closest("a,button")) router.push(`/beasiswa/${r.beasiswa.id}`);
    else return;
    e.preventDefault();
  });
  useEffect(() => {
    const f = (e: KeyboardEvent) => papanKetik(e);
    window.addEventListener("keydown", f);
    return () => window.removeEventListener("keydown", f);
  }, []);

  function lepas() {
    if (awal.current === null) return;
    awal.current = null;
    setDiseret(false);
    if (geser > BATAS_GESER) putuskan("simpan");
    else if (geser < -BATAS_GESER) putuskan("lewati");
    else setGeser(0);
  }

  function kembalikan() {
    if (!urung) return;
    const id = urung.r.beasiswa.id;
    const aksi = urung.aksi;
    setUrung(null);
    setKeluar(null);
    urungkan.mutate({ id, aksi }, { onSuccess: () => setDiputus((d) => d.filter((x) => x !== id)) });
  }

  const tombolUlang = (
    <Tombol varian="hantu" disabled={ulang.isPending} onClick={() => ulang.mutate(undefined, { onSuccess: () => setDiputus([]) })}>
      <RotateCcw className="h-4 w-4" aria-hidden /> Munculkan lagi yang dilewati
    </Tombol>
  );
  const pemberitahuan = (
    <div aria-live="polite" className="pointer-events-none fixed inset-x-4 bottom-24 z-40 flex justify-center">
      {urung && (
        <div className="halaman-masuk pointer-events-auto flex max-w-md items-center gap-3 rounded-kontrol bg-navy py-1 pl-4 pr-2 text-sm text-surface shadow-xl">
          <span className="line-clamp-2 min-w-0">
            {urung.r.beasiswa.nama} {urung.aksi === "simpan" ? "disimpan" : "dilewati"}
          </span>
          <button type="button" onClick={kembalikan} className="min-h-11 shrink-0 px-3 font-extrabold underline">
            Urungkan
          </button>
        </div>
      )}
    </div>
  );
  const galat = keputusan.error ?? urungkan.error;

  if (!r)
    return (
      <>
        <div className="mx-auto max-w-md rounded-[24px] border border-c4/60 bg-card p-8 text-center shadow-kartu">
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src="/nyala-girang.svg" alt="" className="mx-auto h-36 w-36" />
          <h2 className="mt-3 text-xl font-bold text-navy">Semua kartu sudah dilihat</h2>
          <p className="mt-1 text-sm text-ink">Yang Anda simpan ada di Tersimpan.</p>
          <div className="mt-4 flex justify-center">{tombolUlang}</div>
        </div>
        {pemberitahuan}
      </>
    );

  const maju = Math.min(1, Math.abs(geser) / 160);
  return (
    <div className="mx-auto w-full max-w-[760px]">
      <div className="mb-3 flex items-center justify-between gap-3">
        <p className="text-sm font-bold text-navy" aria-live="polite">
          Kartu {nomor} dari {jumlah}
        </p>
        <button type="button" onClick={() => setBukaPanduan(true)} className="inline-flex min-h-11 items-center gap-1.5 text-sm font-bold text-primary">
          <CircleHelp className="h-4 w-4" aria-hidden /> Cara memilih
        </button>
      </div>
      <div className="relative grid grid-cols-1 pb-8 [&>*]:col-start-1 [&>*]:row-start-1">
        {antrean
          .slice(0, 3)
          .map((x, i) => ({ x, i }))
          .reverse()
          .map(({ x, i }) => {
            const depan = i === 0;
            const dalam = Math.max(0, i - maju);
            return (
              <article
                key={x.beasiswa.id}
                aria-label={x.beasiswa.nama}
                aria-hidden={!depan}
                inert={!depan}
                onPointerDown={
                  depan
                    ? (e: PointerEvent<HTMLElement>) => {
                        if (e.button !== 0) return;
                        awal.current = e.clientX;
                        setDiseret(true);
                        e.currentTarget.setPointerCapture?.(e.pointerId);
                      }
                    : undefined
                }
                onPointerMove={depan ? (e) => awal.current !== null && setGeser(e.clientX - awal.current) : undefined}
                onPointerUp={depan ? lepas : undefined}
                onPointerCancel={depan ? lepas : undefined}
                style={{
                  transform: depan
                    ? `translateX(${geser}px) rotate(${Math.max(-8, Math.min(8, geser / 24))}deg)`
                    : `translateY(${dalam * 16}px) scale(${1 - dalam * 0.05})`,
                  transition: diseret ? "none" : "transform 280ms cubic-bezier(.22,1,.36,1)",
                }}
                className={cx("relative origin-bottom select-none", depan && "cursor-grab touch-pan-y active:cursor-grabbing")}
              >
                <IsiKartu r={x} />
                {depan && geser !== 0 && <Cap aksi={geser > 0 ? "simpan" : "lewati"} kuat={Math.abs(geser) / BATAS_GESER} />}
              </article>
            );
          })}
        {keluar && (
          <div
            key={`keluar-${keluar.r.beasiswa.id}`}
            aria-hidden
            onAnimationEnd={(e) => e.target === e.currentTarget && setKeluar(null)}
            style={{ "--dari": `${keluar.dari}px` } as React.CSSProperties}
            className={cx("pointer-events-none relative", keluar.aksi === "simpan" ? "kartu-keluar-kanan" : "kartu-keluar-kiri")}
          >
            <IsiKartu r={keluar.r} />
            <Cap aksi={keluar.aksi} kuat={1} />
          </div>
        )}
      </div>
      {/* Menempel di bawah layar selama kartu terlihat, supaya jelas apa yang bisa dilakukan tanpa menggulir. */}
      <div className="sticky bottom-3 z-20 grid grid-cols-3 gap-2 rounded-kontrol bg-surface/90 p-1.5">
        <Tombol varian="sekunder" onClick={() => putuskan("lewati")}>
          <X className="h-4 w-4" aria-hidden /> Lewati
        </Tombol>
        <Tombol varian="sekunder" onClick={() => router.push(`/beasiswa/${r.beasiswa.id}`)}>
          Detail <ArrowUpRight className="h-4 w-4" aria-hidden />
        </Tombol>
        <Tombol onClick={() => putuskan("simpan")}>
          <Bookmark className="h-4 w-4" aria-hidden /> Simpan
        </Tombol>
      </div>
      <p className="mt-3 text-center text-sm text-muted">
        <span className="lg:hidden">Geser kartu atau tekan tombol.</span>
        <span className="hidden flex-wrap items-center justify-center gap-x-2 gap-y-1 lg:flex">
          Seret kartu, tekan tombol, atau pakai papan ketik:
          <kbd className="inline-flex items-center gap-1 rounded bg-c3 px-1.5 py-0.5 text-xs text-navy">
            <ArrowLeft className="h-3 w-3" aria-label="Panah kiri" /> Lewati
          </kbd>
          <kbd className="inline-flex items-center gap-1 rounded bg-c3 px-1.5 py-0.5 text-xs text-navy">
            <ArrowRight className="h-3 w-3" aria-label="Panah kanan" /> Simpan
          </kbd>
          <kbd className="rounded bg-c3 px-1.5 py-0.5 text-xs text-navy">Enter Detail</kbd>
        </span>
      </p>
      {galat && (
        <p role="alert" className="mt-3 rounded-kontrol bg-danger-soft px-3 py-2 text-sm text-danger-ink">
          {pesanGalat(galat).pesan}
        </p>
      )}
      <div className="mt-2 flex justify-center">{tombolUlang}</div>
      {pemberitahuan}
      {panduan && (
        <PanduanKartu
          tutup={() => {
            aturPreferensi(PANDUAN_KARTU, "selesai");
            setBukaPanduan(false);
          }}
        />
      )}
    </div>
  );
}
