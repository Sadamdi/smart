"use client";
import { Minus, Plus } from "lucide-react";
import { type PointerEvent as Penunjuk, useEffect, useMemo, useRef, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import {
  antara,
  balik,
  type BerkasPeta,
  bujurTerdekat,
  type Kelompok,
  kelompokkan,
  keRuang,
  negaraDi,
  type Pandangan,
  PERBESAR_MAKS,
  PUSAT_PROVINSI,
  type Pin,
  proyeksi,
  siapkanPeta,
  sumbu,
} from "@/lib/globe";
import { kodeNegara } from "@/lib/logo";
import type { NegaraTujuan } from "@/lib/types";

export type Lingkup = "semua" | "dalam" | "luar";
const AWAL: Record<Lingkup, Pandangan> = {
  semua: { bujur: 112, lintang: 8, perbesar: 1 },
  dalam: { bujur: 117.5, lintang: -2.4, perbesar: 3.2 },
  luar: { bujur: 60, lintang: 30, perbesar: 1 },
};
const TERBANG_MS = 650;
/** Bola berputar pelan sampai disentuh, paling lama sekian milidetik. */
const PUTAR_MS = 30_000;
const DERAJAT_PER_DETIK = 4;
const TOMBOL = "flex h-11 w-11 items-center justify-center rounded-full bg-[var(--nila)] text-white hover:brightness-125 disabled:opacity-40";

const kurangiGerak = () => typeof window.matchMedia === "function" && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const halus = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2);
const jepit = (v: number, a: number, b: number) => Math.max(a, Math.min(b, v));

type Gerak = { mulai: number; lama: number; dari: Pandangan; ke: Pandangan; tujuan?: string; selesai?: () => void };

/**
 * Bola dunia yang bisa diputar, digambar untuk latar gelap. Hanya negara atau provinsi yang punya beasiswa terbit yang
 * berangka dan bisa dipilih. Untuk pembaca layar dan papan ketik, daftar di bawahnya memuat pilihan yang sama, jadi
 * kanvas disembunyikan.
 */
export function BolaDunia({
  daftar,
  onPilih,
  lingkup = "luar",
  terpilih = "",
}: {
  /** Negara, atau provinsi bila lingkupnya dalam negeri. */
  daftar: NegaraTujuan[];
  onPilih: (nama: string) => void;
  lingkup?: Lingkup;
  /** Negara atau provinsi yang sedang dibuka; bola mendekat dan menandainya kuning. */
  terpilih?: string;
}) {
  const berkas = useQuery({
    queryKey: ["peta-dunia"],
    queryFn: async () => {
      const r = await fetch("/peta/dunia.json");
      if (!r.ok) throw new Error("Peta tidak dapat dimuat");
      return siapkanPeta((await r.json()) as BerkasPeta);
    },
    staleTime: Infinity,
  });
  const peta = berkas.data;
  const kanvas = useRef<HTMLCanvasElement>(null);
  const provinsi = lingkup === "dalam";
  const [perbesar, setPerbesar] = useState(AWAL[lingkup].perbesar);
  const negara = useMemo(() => {
    const m = new Map<string, NegaraTujuan>();
    for (const n of daftar) {
      const k = provinsi ? n.negara : kodeNegara(n.negara);
      if (k && (provinsi ? PUSAT_PROVINSI[k] : peta?.pusat[k]) && !m.has(k)) m.set(k, n);
    }
    return m;
  }, [daftar, peta, provinsi]);
  const kodeTerpilih = [...negara].find(([, n]) => n.negara === terpilih)?.[0] ?? null;

  // Keadaan gambar disimpan di ref: berubah tiap bingkai dan tidak perlu menggambar ulang komponen React.
  const k = useRef({
    p: AWAL[lingkup],
    gerak: null as Gerak | null,
    laju: [0, 0] as [number, number],
    putarSampai: 0,
    sorot: null as string | null,
    pin: [] as Kelompok[],
    jari: new Map<number, { x: number; y: number }>(),
    geser: 0,
    jadwal: 0,
    lalu: 0,
    tampak: true,
    gambar: () => {},
  }).current;
  const pilihTerbaru = useRef(onPilih);
  useEffect(() => {
    pilihTerbaru.current = onPilih;
  });

  const jadwalkan = () => {
    if (!k.jadwal && k.tampak) k.jadwal = requestAnimationFrame(() => k.gambar());
  };
  const jariJari = (el: HTMLCanvasElement) => Math.min(el.clientWidth, el.clientHeight) / 2 - 18;

  useEffect(() => {
    const el = kanvas.current;
    const c = el?.getContext("2d");
    if (!el || !c || !peta) return;
    k.putarSampai = kurangiGerak() || provinsi || kodeTerpilih ? 0 : performance.now() + PUTAR_MS;
    const pusat = provinsi ? PUSAT_PROVINSI : peta.pusat;
    // Kuning: yang disorot atau dibuka; pada lingkup semua negara, Indonesia sebagai penanda rumah.
    const penanda = kodeTerpilih ?? (lingkup === "semua" ? "id" : null);

    const langkah = (kini: number): boolean => {
      const dt = Math.min(64, kini - (k.lalu || kini)) / 1000;
      k.lalu = kini;
      if (k.gerak) {
        const g = k.gerak;
        const t = halus(jepit((kini - g.mulai) / g.lama, 0, 1));
        const campur = (a: number, b: number) => a + (b - a) * t;
        k.p = { bujur: campur(g.dari.bujur, g.ke.bujur), lintang: campur(g.dari.lintang, g.ke.lintang), perbesar: campur(g.dari.perbesar, g.ke.perbesar) };
        if (kini - g.mulai >= g.lama) {
          k.gerak = null;
          setPerbesar(k.p.perbesar);
          g.selesai?.();
        }
        return true;
      }
      if (k.jari.size) return false;
      if (Math.hypot(...k.laju) > 2) {
        k.p = { ...k.p, bujur: k.p.bujur + k.laju[0] * dt, lintang: jepit(k.p.lintang + k.laju[1] * dt, -75, 75) };
        const redam = Math.exp(-4 * dt);
        k.laju = [k.laju[0] * redam, k.laju[1] * redam];
        return true;
      }
      if (kini < k.putarSampai) {
        k.p = { ...k.p, bujur: k.p.bujur - DERAJAT_PER_DETIK * dt };
        return true;
      }
      return false;
    };

    k.gambar = () => {
      k.jadwal = 0;
      const tujuan = k.gerak?.tujuan;
      const lanjut = langkah(performance.now());
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const [W, H] = [el.clientWidth, el.clientHeight];
      if (el.width !== Math.round(W * dpr) || el.height !== Math.round(H * dpr)) {
        el.width = Math.round(W * dpr);
        el.height = Math.round(H * dpr);
      }
      const gaya = getComputedStyle(el);
      const w = (n: string) => gaya.getPropertyValue(n).trim();
      const [cx, cy, r0] = [W / 2, H / 2, jariJari(el)];
      if (r0 <= 0) return;
      const r = r0 * k.p.perbesar;
      const s = sumbu(k.p);
      const lingkar = (x: number, y: number, jari: number) => {
        c.beginPath();
        c.arc(x, y, jari, 0, 7);
      };
      c.setTransform(dpr, 0, 0, dpr, 0, 0);
      c.clearRect(0, 0, W, H);
      c.fillStyle = w("--fajar");
      for (const [tambah, pekat] of [[16, 0.1], [8, 0.15]]) {
        c.globalAlpha = pekat;
        lingkar(cx, cy, r0 + tambah);
        c.fill();
      }
      c.globalAlpha = 1;
      c.save();
      lingkar(cx, cy, r0);
      c.clip();
      const laut = c.createLinearGradient(0, cy - r0, 0, cy + r0);
      laut.addColorStop(0, w("--langit-c"));
      laut.addColorStop(1, w("--langit-b"));
      c.fillStyle = laut;
      c.fillRect(0, 0, W, H);

      const kuning = tujuan ?? k.sorot ?? penanda;
      const jalur = { kosong: new Path2D(), ada: new Path2D(), sorot: new Path2D() };
      for (const n of peta.negara) {
        const j = jalur[n.kode === kuning ? "sorot" : (provinsi ? n.kode === "id" : negara.has(n.kode)) ? "ada" : "kosong"];
        for (const { ruang } of n.cincin) {
          const titik: number[] = [];
          let depan = false;
          for (let i = 0; i < ruang.length; i += 3) {
            const [px, py, z] = proyeksi(s, ruang, i);
            let [x, y] = [px, py];
            if (z >= 0) depan = true;
            else {
              // Titik di balik bola ditarik ke tepi supaya bentuk negara terpotong rapi oleh cakrawala.
              const d = Math.hypot(x, y) || 1;
              x /= d;
              y /= d;
            }
            titik.push(cx + x * r, cy - y * r);
          }
          if (!depan) continue;
          j.moveTo(titik[0], titik[1]);
          for (let i = 2; i < titik.length; i += 2) j.lineTo(titik[i], titik[i + 1]);
          j.closePath();
        }
      }
      c.fillStyle = w("--darat");
      c.fill(jalur.kosong);
      c.fillStyle = w("--darat-ada");
      c.fill(jalur.ada);
      c.strokeStyle = w("--langit-c");
      c.lineWidth = 0.6;
      c.stroke(jalur.kosong);
      c.stroke(jalur.ada);
      c.fillStyle = w("--gold");
      c.fill(jalur.sorot);
      // Bayangan di tepi memberi kesan bulat.
      const bulat = c.createRadialGradient(cx - r0 * 0.35, cy - r0 * 0.4, r0 * 0.2, cx, cy, r0);
      bulat.addColorStop(0, "rgba(255,255,255,0.16)");
      bulat.addColorStop(0.55, "rgba(255,255,255,0)");
      bulat.addColorStop(1, "rgba(10,20,64,0.3)");
      c.fillStyle = bulat;
      c.fillRect(0, 0, W, H);

      const pin: Pin[] = [];
      for (const [kode, n] of negara) {
        const [x, y, z] = proyeksi(s, keRuang(...pusat[kode]));
        if (z > 0.12 && Math.hypot(x, y) * r < r0 - 6) pin.push({ kode, jumlah: n.jumlah, x: cx + x * r, y: cy - y * r });
      }
      k.pin = kelompokkan(pin, provinsi ? 26 : 32);
      c.restore();
      if (tujuan && !provinsi && peta.pusat[tujuan] && k.gerak) {
        const t = jepit((performance.now() - k.gerak.mulai) / (TERBANG_MS * 0.85), 0, 1);
        const [a, b] = [keRuang(...peta.pusat.id), keRuang(...peta.pusat[tujuan])];
        c.save();
        lingkar(cx, cy, r0 + 6);
        c.clip();
        c.beginPath();
        let sambung = false;
        for (let i = 0; i <= 40; i++) {
          const u = (i / 40) * t;
          const tinggi = 1 + 0.12 * Math.sin(Math.PI * u);
          const [x, y, z] = proyeksi(s, antara(a, b, u));
          const terlihat = z > 0;
          if (terlihat && sambung) c.lineTo(cx + x * r * tinggi, cy - y * r * tinggi);
          else if (terlihat) c.moveTo(cx + x * r * tinggi, cy - y * r * tinggi);
          sambung = terlihat;
        }
        c.strokeStyle = w("--gold");
        c.lineWidth = 3;
        c.lineCap = "round";
        c.stroke();
        c.restore();
      }

      c.textAlign = "center";
      c.textBaseline = "middle";
      c.font = `700 12px ${gaya.fontFamily}`;
      for (const p of k.pin) {
        const aktif = kuning !== null && p.kode.includes(kuning);
        const gabungan = !aktif && p.kode.length > 1;
        const lebar = Math.max(28, c.measureText(String(p.jumlah)).width + 16);
        c.beginPath();
        c.roundRect(p.x - lebar / 2, p.y - 13, lebar, 26, 13);
        c.fillStyle = aktif ? w("--aksi-b") : gabungan ? w("--senja-b") : "#fff";
        c.fill();
        c.strokeStyle = gabungan ? "#fff" : w("--langit-b");
        c.lineWidth = 2;
        c.stroke();
        c.fillStyle = gabungan ? "#fff" : w("--langit-b");
        c.fillText(String(p.jumlah), p.x, p.y + 0.5);
      }
      if (lanjut || k.gerak) jadwalkan();
      else k.lalu = 0;
    };

    const tema = new MutationObserver(jadwalkan);
    tema.observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
    const ukuran = new ResizeObserver(jadwalkan);
    ukuran.observe(el);
    const layar = new IntersectionObserver(([e]) => {
      k.tampak = e.isIntersecting;
      k.lalu = 0;
      jadwalkan();
    });
    layar.observe(el);
    k.tampak = true;
    jadwalkan();
    return () => {
      tema.disconnect();
      ukuran.disconnect();
      layar.disconnect();
      cancelAnimationFrame(k.jadwal);
      k.jadwal = 0;
    };
    // k adalah ref yang tetap; jadwalkan hanya memakai k.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [peta, negara, provinsi, lingkup, kodeTerpilih]);

  const gerakkan = (ke: Partial<Pandangan>, tambahan: Pick<Gerak, "tujuan" | "selesai"> = {}, lama = 320) => {
    const penuh = { ...k.p, ...ke };
    penuh.bujur = bujurTerdekat(k.p.bujur, penuh.bujur);
    k.putarSampai = 0;
    k.laju = [0, 0];
    if (kurangiGerak()) {
      k.p = penuh;
      setPerbesar(penuh.perbesar);
      tambahan.selesai?.();
    } else k.gerak = { mulai: performance.now(), lama, dari: k.p, ke: penuh, ...tambahan };
    jadwalkan();
  };

  const pusatKode = (kode: string) => (provinsi ? PUSAT_PROVINSI[kode] : peta?.pusat[kode]);

  // Mendekat ke yang dipilih, atau kembali ke pandangan awal saat lingkupnya berganti.
  const siap = Boolean(peta);
  useEffect(() => {
    if (!siap) return;
    const p = kodeTerpilih ? pusatKode(kodeTerpilih) : null;
    gerakkan(p ? { bujur: p[0], lintang: p[1], perbesar: provinsi ? 6 : 1.8 } : AWAL[lingkup], {}, TERBANG_MS);
    if (!p && !provinsi && !kurangiGerak()) k.putarSampai = performance.now() + PUTAR_MS;
    // gerakkan dan pusatKode dibuat ulang tiap render, isinya hanya bergantung pada nilai di bawah ini.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [siap, lingkup, kodeTerpilih]);

  const terbang = (kode: string) => {
    const n = negara.get(kode);
    const pusat = pusatKode(kode);
    if (!n || !pusat || k.gerak?.tujuan) return;
    gerakkan({ bujur: pusat[0], lintang: jepit(pusat[1], -75, 75), perbesar: provinsi ? 6 : Math.max(1.8, jepit(k.p.perbesar, 1, 2.5)) }, { tujuan: kode, selesai: () => pilihTerbaru.current(n.negara) }, TERBANG_MS);
  };

  /** Kode negara atau kelompok angka di titik itu. */
  const diTitik = (x: number, y: number): Kelompok | null => {
    const el = kanvas.current;
    if (!el || !peta) return null;
    const jarak = (p: { x: number; y: number }) => Math.hypot(p.x - x, p.y - y);
    const pin = [...k.pin].sort((a, b) => jarak(a) - jarak(b))[0];
    if (pin && jarak(pin) <= 16) return pin;
    const r0 = jariJari(el);
    const [dx, dy] = [x - el.clientWidth / 2, el.clientHeight / 2 - y];
    if (Math.hypot(dx, dy) > r0) return null;
    // Batas provinsi tidak ada di peta; angkanya saja yang bisa dipilih.
    if (provinsi) return pin && jarak(pin) <= 26 ? pin : null;
    const di = balik(sumbu(k.p), dx / (r0 * k.p.perbesar), dy / (r0 * k.p.perbesar));
    const kode = di && negaraDi(peta, ...di);
    if (kode && negara.has(kode)) return { kode: [kode], jumlah: 0, x, y };
    return pin && jarak(pin) <= 24 ? pin : null;
  };

  const ketuk = (x: number, y: number) => {
    const kena = diTitik(x, y);
    if (!kena || !peta) return;
    if (kena.kode.length === 1 || k.p.perbesar >= PERBESAR_MAKS - 0.01) return terbang(kena.kode[0]);
    const n = kena.kode.length;
    const rata = kena.kode.reduce<[number, number, number]>((a, kd) => keRuang(...pusatKode(kd)!).map((v, i) => a[i] + v / n) as [number, number, number], [0, 0, 0]);
    gerakkan({
      bujur: (Math.atan2(rata[1], rata[0]) * 180) / Math.PI,
      lintang: (Math.atan2(rata[2], Math.hypot(rata[0], rata[1])) * 180) / Math.PI,
      perbesar: Math.min(PERBESAR_MAKS, k.p.perbesar * 2),
    });
  };

  const posisi = (e: Penunjuk<HTMLCanvasElement>) => {
    const q = e.currentTarget.getBoundingClientRect();
    return { x: e.clientX - q.left, y: e.clientY - q.top };
  };
  const turun = (e: Penunjuk<HTMLCanvasElement>) => {
    if (k.gerak?.tujuan) return;
    k.gerak = null;
    k.putarSampai = 0;
    k.laju = [0, 0];
    if (!k.jari.size) k.geser = 0;
    k.jari.set(e.pointerId, posisi(e));
    e.currentTarget.setPointerCapture?.(e.pointerId);
  };
  const pindah = (e: Penunjuk<HTMLCanvasElement>) => {
    const kini = posisi(e);
    const lalu = k.jari.get(e.pointerId);
    if (!lalu) {
      const kena = e.pointerType === "mouse" ? diTitik(kini.x, kini.y) : null;
      const sorot = kena?.kode.length === 1 ? kena.kode[0] : null;
      e.currentTarget.style.cursor = kena ? "pointer" : "grab";
      if (sorot !== k.sorot) {
        k.sorot = sorot;
        jadwalkan();
      }
      return;
    }
    const lain = [...k.jari].find(([id]) => id !== e.pointerId)?.[1];
    if (lain) {
      const [a, b] = [Math.hypot(lalu.x - lain.x, lalu.y - lain.y), Math.hypot(kini.x - lain.x, kini.y - lain.y)];
      k.p = { ...k.p, perbesar: jepit((k.p.perbesar * b) / Math.max(1, a), 1, PERBESAR_MAKS) };
      k.geser = 99;
    } else {
      const skala = 180 / Math.PI / (jariJari(e.currentTarget) * k.p.perbesar);
      const [dx, dy] = [kini.x - lalu.x, kini.y - lalu.y];
      k.geser += Math.hypot(dx, dy);
      k.p = { ...k.p, bujur: k.p.bujur - dx * skala, lintang: jepit(k.p.lintang + dy * skala, -75, 75) };
      k.laju = [k.laju[0] * 0.6 - dx * skala * 60 * 0.4, k.laju[1] * 0.6 + dy * skala * 60 * 0.4];
    }
    k.sorot = null;
    k.jari.set(e.pointerId, kini);
    jadwalkan();
  };
  const lepas = (e: Penunjuk<HTMLCanvasElement>, batal = false) => {
    if (!k.jari.delete(e.pointerId)) return;
    if (k.jari.size) return;
    setPerbesar(k.p.perbesar);
    if (!batal && k.geser < 8) {
      k.laju = [0, 0];
      const p = posisi(e);
      ketuk(p.x, p.y);
    } else if (batal || kurangiGerak()) k.laju = [0, 0];
    jadwalkan();
  };

  if (berkas.isError) return null;

  return (
    <div className="relative mx-auto w-full max-w-[26rem]">
      <canvas
        ref={kanvas}
        aria-hidden
        data-testid="bola-dunia"
        className="block aspect-square w-full cursor-grab select-none active:cursor-grabbing"
        style={{ touchAction: perbesar > AWAL[lingkup].perbesar * 1.05 ? "none" : "pan-y" }}
        onPointerDown={turun}
        onPointerMove={pindah}
        onPointerUp={lepas}
        onPointerCancel={(e) => lepas(e, true)}
        onPointerLeave={() => {
          if (k.sorot) {
            k.sorot = null;
            jadwalkan();
          }
        }}
      />
      <div className="absolute bottom-1 right-1 flex gap-1.5">
        <button type="button" aria-label="Perkecil bola dunia" className={TOMBOL} disabled={perbesar <= 1.01} onClick={() => gerakkan({ perbesar: Math.max(1, k.p.perbesar / 1.6) })}>
          <Minus className="h-5 w-5" aria-hidden />
        </button>
        <button type="button" aria-label="Perbesar bola dunia" className={TOMBOL} disabled={perbesar >= PERBESAR_MAKS - 0.01} onClick={() => gerakkan({ perbesar: Math.min(PERBESAR_MAKS, k.p.perbesar * 1.6) })}>
          <Plus className="h-5 w-5" aria-hidden />
        </button>
      </div>
    </div>
  );
}
