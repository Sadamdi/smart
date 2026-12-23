"use client";
import { ArrowUpRight, Bookmark, RotateCcw, X } from "lucide-react";
import Link from "next/link";
import { useRef, useState, type PointerEvent } from "react";
import { gambarBeasiswa } from "@/lib/gambar";
import { kirim } from "@/lib/api";
import { kunci, useAksi, useTersimpan } from "@/lib/hooks";
import type { Rekomendasi } from "@/lib/types";
import { PitaTenggat } from "./PitaTenggat";
import { BarisSyarat, StatusKartu } from "./Skor";
import { pesanGalat } from "./state";
import { Tombol } from "./ui";

/** Geseran sejauh ini dianggap keputusan. */
const BATAS_GESER = 110;

/** Satu beasiswa per kartu: geser atau tekan untuk melewati atau menyimpan, buka detail untuk melihat syarat lengkap. */
export function TumpukanKartu({ daftar }: { daftar: Rekomendasi[] }) {
  const tersimpan = useTersimpan();
  const [diputus, setDiputus] = useState<string[]>([]);
  const [geser, setGeser] = useState(0);
  const [diseret, setDiseret] = useState(false);
  const awal = useRef<number | null>(null);
  const keputusan = useAksi(
    (v: { id: string; aksi: "simpan" | "lewati" }) => kirim(`/beasiswa/${v.id}/interaksi`, "POST", { aksi: v.aksi }),
    kunci.tersimpan,
    kunci.kalender,
    kunci.checklist,
  );
  const ulang = useAksi(() => kirim("/me/lewati", "DELETE"), ["rekomendasi"]);

  const sudah = new Set([...diputus, ...(tersimpan.data?.map((t) => t.beasiswa.id) ?? [])]);
  const antrean = daftar.filter((r) => !sudah.has(r.beasiswa.id));
  const r = antrean[0];

  function putuskan(aksi: "simpan" | "lewati") {
    if (!r) return;
    const id = r.beasiswa.id;
    setDiputus((d) => [...d, id]);
    setGeser(0);
    keputusan.mutate({ id, aksi }, { onError: () => setDiputus((d) => d.filter((x) => x !== id)) });
  }

  function lepas() {
    awal.current = null;
    setDiseret(false);
    if (geser > BATAS_GESER) putuskan("simpan");
    else if (geser < -BATAS_GESER) putuskan("lewati");
    else setGeser(0);
  }

  const tombolUlang = (
    <Tombol varian="hantu" disabled={ulang.isPending} onClick={() => ulang.mutate(undefined, { onSuccess: () => setDiputus([]) })}>
      <RotateCcw className="h-4 w-4" aria-hidden /> Munculkan lagi yang dilewati
    </Tombol>
  );

  if (!r)
    return (
      <div className="mx-auto max-w-md rounded-[24px] border border-c4/60 bg-card p-8 text-center shadow-kartu">
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img src="/nyala-girang.svg" alt="" className="mx-auto h-36 w-36" />
        <h2 className="mt-3 text-xl font-bold text-navy">Semua kartu sudah dilihat</h2>
        <p className="mt-1 text-sm text-ink">Yang Anda simpan ada di Tersimpan.</p>
        <div className="mt-4 flex justify-center">{tombolUlang}</div>
      </div>
    );

  const b = r.beasiswa;
  const berikutnya = antrean.slice(1, 5);
  return (
    <div className={berikutnya.length ? "grid items-start gap-6 xl:grid-cols-[minmax(0,1fr)_18rem]" : undefined}>
    <div className="mx-auto w-full max-w-md lg:max-w-3xl">
      <div className="relative">
        {antrean.length > 2 && <span aria-hidden className="absolute inset-x-8 -bottom-4 h-8 rounded-b-[24px] bg-c3" />}
        {antrean.length > 1 && <span aria-hidden className="absolute inset-x-4 -bottom-2 h-8 rounded-b-[24px] bg-c4" />}
        <article
          key={b.id}
          aria-label={b.nama}
          onPointerDown={(e: PointerEvent<HTMLElement>) => {
            if ((e.target as HTMLElement).closest("a,button")) return;
            awal.current = e.clientX;
            setDiseret(true);
            e.currentTarget.setPointerCapture?.(e.pointerId);
          }}
          onPointerMove={(e) => awal.current !== null && setGeser(e.clientX - awal.current)}
          onPointerUp={lepas}
          onPointerCancel={lepas}
          style={{
            transform: `translateX(${geser}px) rotate(${Math.max(-8, Math.min(8, geser / 20))}deg)`,
            transition: diseret ? "none" : "transform 280ms cubic-bezier(.22,1,.36,1)",
          }}
          className="halaman-masuk relative touch-pan-y select-none overflow-hidden rounded-[24px] bg-card shadow-kartu lg:grid lg:grid-cols-[2fr_3fr]"
        >
          <div className="flex h-40 items-center justify-center bg-c3 lg:h-full lg:min-h-80">
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img src={gambarBeasiswa(b)} alt="" draggable={false} className="h-36 lg:h-52" />
          </div>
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
        </article>
      </div>
      <div className="mt-8 grid grid-cols-3 gap-2">
        <Tombol varian="sekunder" onClick={() => putuskan("lewati")}>
          <X className="h-4 w-4" aria-hidden /> Lewati
        </Tombol>
        <Tombol onClick={() => putuskan("simpan")}>
          <Bookmark className="h-4 w-4" aria-hidden /> Simpan
        </Tombol>
        <Link href={`/beasiswa/${b.id}`} className="inline-flex min-h-11 items-center justify-center gap-2 rounded-kontrol bg-c2 text-sm font-semibold text-primary hover:bg-c3">
          Detail <ArrowUpRight className="h-4 w-4" aria-hidden />
        </Link>
      </div>
      {keputusan.isError && (
        <p role="alert" className="mt-3 rounded-kontrol bg-danger-soft px-3 py-2 text-sm text-danger-ink">
          {pesanGalat(keputusan.error).pesan}
        </p>
      )}
      <div className="mt-3 flex flex-wrap items-center justify-between gap-2">
        <p className="text-sm text-muted">{antrean.length} kartu tersisa</p>
        {tombolUlang}
      </div>
    </div>
    {berikutnya.length > 0 && (
      <aside aria-label="Berikutnya" className="rounded-kartu bg-card p-4 shadow-kartu">
        <p className="mb-3 text-sm font-bold text-navy">Berikutnya</p>
        <ul className="space-y-2">
          {berikutnya.map((x) => (
            <li key={x.beasiswa.id}>
              <Link href={`/beasiswa/${x.beasiswa.id}`} className="flex items-center gap-3 rounded-[14px] bg-c1 p-2.5 hover:bg-c2">
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img src={gambarBeasiswa(x.beasiswa)} alt="" className="h-10 w-10 shrink-0 rounded-[10px] bg-c3 object-contain p-1" />
                <span className="line-clamp-2 text-sm font-semibold text-navy">{x.beasiswa.nama}</span>
              </Link>
            </li>
          ))}
        </ul>
      </aside>
    )}
    </div>
  );
}
