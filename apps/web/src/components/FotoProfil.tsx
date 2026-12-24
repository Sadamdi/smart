"use client";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { Camera, ImageUp, Trash2 } from "lucide-react";
import { useEffect, useRef, useState, type KeyboardEvent, type PointerEvent } from "react";
import { api, unduhBerkas } from "@/lib/api";
import { bacaBrankas, tulisBrankas } from "@/lib/brankas";
import { inisial } from "@/lib/format";
import { kunci } from "@/lib/hooks";
import type { Pengguna } from "@/lib/types";
import { Lembar } from "./Lembar";
import { pesanGalat } from "./state";
import { Tombol, cx } from "./ui";

const jadiUrl = (b: Blob) =>
  new Promise<string>((ok, gagal) => {
    const f = new FileReader();
    f.onload = () => ok(String(f.result));
    f.onerror = () => gagal(f.error);
    f.readAsDataURL(b);
  });

type Tersegel = { versi: string; url: string };

/** Foto milik akun yang masuk. Salinannya di peramban tersegel, jadi tetap tampil saat luring. */
function useFoto(p: Pengguna) {
  const versi = p.foto_pada ?? null;
  return useQuery({
    queryKey: ["foto", p.id, versi],
    enabled: versi !== null,
    staleTime: Infinity,
    retry: false,
    queryFn: async () => {
      const lama = await bacaBrankas<Tersegel>("foto");
      if (lama?.versi === versi) return lama.url;
      const url = await jadiUrl(await unduhBerkas("/me/foto"));
      await tulisBrankas("foto", { versi, url });
      return url;
    },
  }).data;
}

export function AvatarSaya({ pengguna, className }: { pengguna: Pengguna; className?: string }) {
  const url = useFoto(pengguna);
  const bentuk = cx("flex shrink-0 items-center justify-center overflow-hidden rounded-full bg-fill font-bold text-white ring-2 ring-gold/70", className ?? "h-10 w-10 text-xs");
  return url && pengguna.foto_pada ? (
    // eslint-disable-next-line @next/next/no-img-element
    <img src={url} alt="" className={cx(bentuk, "object-cover")} />
  ) : (
    <span aria-hidden className={bentuk}>
      {inisial(pengguna.nama)}
    </span>
  );
}

const CATATAN = "Disimpan terenkripsi di server SMART. Lokasi dan data kamera dibuang.";

/** Foto dengan lencana kamera, nama, dan email di halaman profil. */
export function KepalaAkun({ pengguna }: { pengguna: Pengguna }) {
  const [buka, setBuka] = useState(false);
  return (
    <div className="flex items-center gap-4">
      <button type="button" aria-label="Ubah foto profil" onClick={() => setBuka(true)} className="relative shrink-0 rounded-full">
        <AvatarSaya pengguna={pengguna} className="h-[72px] w-[72px] text-xl" />
        <span aria-hidden className="absolute -bottom-0.5 -right-1 flex h-8 w-8 items-center justify-center rounded-full border-2 border-card bg-fill text-white">
          <Camera className="h-4 w-4" />
        </span>
      </button>
      <div className="min-w-0">
        <p className="break-words text-lg font-bold leading-snug text-navy">{pengguna.nama}</p>
        <p className="truncate text-sm text-muted">{pengguna.email}</p>
      </div>
      {buka && <LembarFoto pengguna={pengguna} tutup={() => setBuka(false)} />}
    </div>
  );
}

function LembarFoto({ pengguna, tutup }: { pengguna: Pengguna; tutup: () => void }) {
  const qc = useQueryClient();
  const berkas = useRef<HTMLInputElement>(null);
  const [gambar, setGambar] = useState<ImageBitmap | null>(null);
  const [sibuk, setSibuk] = useState(false);
  const [galat, setGalat] = useState("");

  async function jalankan(aksi: () => Promise<unknown>) {
    setSibuk(true);
    setGalat("");
    try {
      await aksi();
      await qc.invalidateQueries({ queryKey: kunci.saya });
      tutup();
    } catch (e) {
      setGalat(pesanGalat(e).pesan);
      setSibuk(false);
    }
  }

  async function pilih(f?: File) {
    if (!f) return;
    setGalat("");
    try {
      setGambar(await createImageBitmap(f));
    } catch {
      setGalat("Gambar tidak dapat dibaca. Pilih berkas JPG, PNG, atau WebP.");
    }
  }

  return (
    <Lembar judul={gambar ? "Atur foto" : "Foto profil"} tutup={tutup} lebar="sm:max-w-md">
      {gambar ? (
        <AturFoto
          gambar={gambar}
          sibuk={sibuk}
          batal={() => setGambar(null)}
          simpan={(b) =>
            jalankan(() => {
              const fd = new FormData();
              fd.set("berkas", b, "foto.jpg");
              return api("/me/foto", { method: "POST", body: fd });
            })
          }
        />
      ) : (
        <>
          <AvatarSaya pengguna={pengguna} className="mx-auto h-32 w-32 text-4xl" />
          <div className="mt-6 grid gap-2">
            <Tombol disabled={sibuk} onClick={() => berkas.current?.click()}>
              <ImageUp className="h-4 w-4" aria-hidden /> Pilih foto
            </Tombol>
            {pengguna.foto_pada && (
              <Tombol varian="hantu" disabled={sibuk} onClick={() => jalankan(() => api("/me/foto", { method: "DELETE" }))}>
                <Trash2 className="h-4 w-4" aria-hidden /> Hapus foto
              </Tombol>
            )}
          </div>
          <input ref={berkas} type="file" accept="image/jpeg,image/png,image/webp" aria-label="Berkas foto" className="sr-only" tabIndex={-1} onChange={(e) => pilih(e.target.files?.[0])} />
        </>
      )}
      {galat && (
        <p role="alert" className="mt-3 text-sm text-danger">
          {galat}
        </p>
      )}
      <p className="mt-4 text-xs text-muted">{CATATAN}</p>
    </Lembar>
  );
}

const SISI = 512;
const ZOOM_MAKS = 4;

/** Potongan persegi: seret atau panah untuk menggeser, penggeser untuk memperbesar. Hasilnya digambar ulang di kanvas. */
function AturFoto({ gambar, simpan, batal, sibuk }: { gambar: ImageBitmap; simpan: (b: Blob) => void; batal: () => void; sibuk: boolean }) {
  const kanvas = useRef<HTMLCanvasElement>(null);
  const seret = useRef<{ x: number; y: number } | null>(null);
  const [zoom, setZoom] = useState(1);
  /** Titik tengah potongan dalam koordinat gambar. */
  const [tengah, setTengah] = useState({ x: gambar.width / 2, y: gambar.height / 2 });
  const sisi = Math.min(gambar.width, gambar.height) / zoom;
  const jepit = (v: number, maks: number, s: number) => Math.min(maks - s / 2, Math.max(s / 2, v));
  const x = jepit(tengah.x, gambar.width, sisi);
  const y = jepit(tengah.y, gambar.height, sisi);

  useEffect(() => {
    const c = kanvas.current?.getContext("2d");
    if (!c) return;
    c.fillStyle = "#fff"; // PNG tembus pandang menjadi latar putih, bukan hitam
    c.fillRect(0, 0, SISI, SISI);
    c.imageSmoothingQuality = "high";
    c.drawImage(gambar, x - sisi / 2, y - sisi / 2, sisi, sisi, 0, 0, SISI, SISI);
  }, [gambar, x, y, sisi]);

  const pindah = (dx: number, dy: number) => {
    const skala = sisi / (kanvas.current?.clientWidth || SISI);
    setTengah({ x: jepit(x - dx * skala, gambar.width, sisi), y: jepit(y - dy * skala, gambar.height, sisi) });
  };
  const PANAH: Record<string, [number, number]> = { ArrowLeft: [12, 0], ArrowRight: [-12, 0], ArrowUp: [0, 12], ArrowDown: [0, -12] };

  return (
    <div>
      <div className="relative mx-auto aspect-square w-full max-w-xs overflow-hidden rounded-[24px]">
        <canvas
          ref={kanvas}
          width={SISI}
          height={SISI}
          tabIndex={0}
          role="img"
          aria-label="Pratinjau foto. Geser dengan tombol panah."
          onKeyDown={(e: KeyboardEvent) => {
            const p = PANAH[e.key];
            if (!p) return;
            e.preventDefault();
            pindah(...p);
          }}
          onPointerDown={(e: PointerEvent<HTMLCanvasElement>) => {
            seret.current = { x: e.clientX, y: e.clientY };
            e.currentTarget.setPointerCapture(e.pointerId);
          }}
          onPointerMove={(e) => {
            const s = seret.current;
            if (!s) return;
            pindah(e.clientX - s.x, e.clientY - s.y);
            seret.current = { x: e.clientX, y: e.clientY };
          }}
          onPointerUp={() => (seret.current = null)}
          onPointerCancel={() => (seret.current = null)}
          className="h-full w-full cursor-grab touch-none active:cursor-grabbing"
        />
        <span aria-hidden className="pointer-events-none absolute inset-1.5 rounded-full border-2 border-white shadow-[0_0_0_999px_var(--scrim)]" />
      </div>
      <label className="mt-4 block text-sm font-semibold text-navy">
        Perbesar
        <input type="range" min={1} max={ZOOM_MAKS} step={0.01} value={zoom} onChange={(e) => setZoom(Number(e.target.value))} className="mt-1 h-11 w-full accent-primary" />
      </label>
      <div className="mt-2 grid grid-cols-2 gap-2">
        <Tombol varian="sekunder" disabled={sibuk} onClick={batal}>
          Ganti foto
        </Tombol>
        <Tombol disabled={sibuk} onClick={() => kanvas.current?.toBlob((b) => b && simpan(b), "image/jpeg", 0.9)}>
          {sibuk ? "Menyimpan" : "Simpan foto"}
        </Tombol>
      </div>
    </div>
  );
}
