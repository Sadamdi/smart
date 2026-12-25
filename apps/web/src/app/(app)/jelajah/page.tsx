"use client";
import { Building2, ChevronDown, Search, SearchX, X } from "lucide-react";
import { useSearchParams } from "next/navigation";
import { Suspense, useEffect, useMemo, useState } from "react";
import { BarisBeasiswa } from "@/components/BarisBeasiswa";
import { Bendera } from "@/components/Bendera";
import { BolaDunia, type Lingkup } from "@/components/BolaDunia";
import { GalatState, KosongState, MemuatKisi } from "@/components/state";
import { KotakIkon, TabSegmen, Tombol, TautanTombol, cx } from "@/components/ui";
import { labelSisa, sisaHari } from "@/lib/format";
import { useJelajah, useNegara, useProvinsi } from "@/lib/hooks";
import type { NegaraTujuan } from "@/lib/types";

const JENJANG = ["D3", "D4", "S1", "S2", "S3"];
const LINGKUP: { nilai: Lingkup; label: string }[] = [
  { nilai: "semua", label: "Semua" },
  { nilai: "dalam", label: "Dalam negeri" },
  { nilai: "luar", label: "Luar negeri" },
];

/** Negara atau provinsi sebagai pil; memuat pilihan yang sama dengan titik di bola dunia. */
function PilTujuan({ daftar, provinsi, onPilih }: { daftar: NegaraTujuan[]; provinsi: boolean; onPilih: (n: string) => void }) {
  const [semua, setSemua] = useState(false);
  const awal = 10;
  return (
    <ul aria-label={provinsi ? "Provinsi" : "Negara tujuan"} className="mb-6 flex flex-wrap gap-2">
      {(semua ? daftar : daftar.slice(0, awal)).map((n) => (
        <li key={n.negara}>
          <button type="button" onClick={() => onPilih(n.negara)} className="flex min-h-11 items-center gap-2 rounded-full border border-c3 bg-card px-3.5 text-sm font-bold text-navy hover:bg-c2">
            {provinsi ? <Building2 className="h-4 w-4 text-primary" aria-hidden /> : <Bendera negara={n.negara} className="w-6" />}
            {n.negara} <span className="font-medium text-muted">{n.jumlah}</span>
          </button>
        </li>
      ))}
      {!semua && daftar.length > awal && (
        <li>
          <button type="button" onClick={() => setSemua(true)} className="flex min-h-11 items-center gap-1.5 rounded-full bg-c2 px-4 text-sm font-bold text-primary hover:bg-c3">
            {provinsi ? "Semua provinsi" : "Semua negara"} ({daftar.length}) <ChevronDown className="h-4 w-4" aria-hidden />
          </button>
        </li>
      )}
    </ul>
  );
}

function Isi({ awal }: { awal: { q: string; negara: string; jenjang: string; wilayah: Lingkup } }) {
  const [teks, setTeks] = useState(awal.q);
  const [q, setQ] = useState(awal.q);
  const [jenjang, setJenjang] = useState(awal.jenjang);
  const [lingkup, setLingkup] = useState<Lingkup>(awal.negara ? "luar" : awal.wilayah);
  // Negara tujuan, atau provinsi penyelenggara bila lingkupnya dalam negeri.
  const [tujuan, setTujuan] = useState(awal.negara);
  const dalam = lingkup === "dalam";
  const semuaNegara = useNegara().data;
  const daftarProvinsi = useProvinsi(dalam).data;
  const luar = useMemo(() => semuaNegara?.filter((n) => n.luar_negeri) ?? [], [semuaNegara]);
  const daftar = useMemo(() => (dalam ? daftarProvinsi : lingkup === "luar" ? luar : semuaNegara) ?? [], [dalam, daftarProvinsi, lingkup, luar, semuaNegara]);
  const total = (d: NegaraTujuan[]) => d.reduce((a, n) => a + n.jumlah, 0);
  const jumlah = { semua: total(semuaNegara ?? []), luar: total(luar), dalam: total(semuaNegara ?? []) - total(luar) };

  useEffect(() => {
    const t = setTimeout(() => setQ(teks.trim()), 350);
    return () => clearTimeout(t);
  }, [teks]);

  const pindah = (l: Lingkup) => {
    setLingkup(l);
    setTujuan("");
  };
  const pilih = (nama: string) => (nama === "Indonesia" && !dalam ? pindah("dalam") : setTujuan(nama));
  const adaFilter = teks.trim() !== "" || tujuan !== "" || jenjang !== "";
  const hapusFilter = () => {
    setTeks("");
    setTujuan("");
    setJenjang("");
  };
  // Kata kunci mencari di semua wilayah; hasilnya tidak boleh hilang hanya karena tab yang sedang terbuka.
  const kueri = useJelajah({ q, jenjang, negara: dalam ? "" : tujuan, provinsi: dalam ? tujuan : "", wilayah: q || lingkup === "semua" ? undefined : lingkup });
  const item = kueri.data?.pages.flatMap((p) => p.item) ?? [];
  const terpilih = daftar.find((n) => n.negara === tujuan);
  const terdekat = item.map((b) => b.tenggat).filter((t): t is string => !!t && (sisaHari(t) ?? -1) >= 0).sort()[0];
  const n = semuaNegara ? jumlah[lingkup] : null;
  const [judul, ket] = {
    semua: [n === null ? "Beasiswa di seluruh dunia" : `${n} beasiswa di seluruh dunia`, "Putar bola dunia, lalu pilih titiknya."],
    dalam: [n === null ? "Beasiswa dalam negeri" : `${n} beasiswa dalam negeri`, "Titik menurut kantor penyelenggaranya."],
    luar: [n === null ? "Beasiswa luar negeri" : `${n} beasiswa di ${luar.length} negara`, "Putar bola dunia, lalu pilih negaranya."],
  }[lingkup];

  return (
    <div className="halaman-masuk">
      <section className="samudra relative mb-6 grid items-center gap-x-8 overflow-hidden rounded-hero p-5 text-white sm:p-8 lg:grid-cols-[minmax(0,1fr)_minmax(0,25rem)] lg:py-5">
        <div className="min-w-0">
          <h1 className="text-balance text-[26px] font-extrabold leading-tight sm:text-[34px]">{judul}</h1>
          <p className="mt-2 text-sm text-[var(--on-hero-muted)]">{ket}</p>
          <div role="group" aria-label="Lingkup beasiswa" className="mt-6 flex max-w-md rounded-[20px] bg-[var(--langit-a)]/55 p-1">
            {LINGKUP.map((l) => (
              <button
                key={l.nilai}
                type="button"
                aria-pressed={lingkup === l.nilai}
                onClick={() => pindah(l.nilai)}
                className={cx("min-h-12 min-w-0 flex-1 rounded-2xl px-2 py-1 text-[13px] font-bold leading-tight transition-colors", lingkup === l.nilai ? "aksi" : "text-white hover:bg-white/10")}
              >
                {l.label}
                {semuaNegara && <span className="block text-xs font-medium tabular-nums">{jumlah[l.nilai]}</span>}
              </button>
            ))}
          </div>
          <div className="relative mt-4 max-w-md">
            <Search className="pointer-events-none absolute left-4 top-1/2 h-4 w-4 -translate-y-1/2 text-[var(--on-hero-muted)]" aria-hidden />
            <input
              aria-label="Cari nama, kampus, atau negara"
              placeholder="Cari nama, kampus, atau negara"
              value={teks}
              onChange={(e) => setTeks(e.target.value)}
              className="min-h-12 w-full rounded-full border border-white/20 bg-[var(--nila)] pl-11 pr-4 text-[15px] text-white placeholder:text-[var(--on-hero-muted)] focus:border-white/60"
            />
          </div>
        </div>
        {!q && <BolaDunia daftar={daftar} onPilih={pilih} lingkup={lingkup} terpilih={tujuan} />}
      </section>

      {tujuan ? (
        <div className="mb-6 flex items-center gap-4 rounded-kartu bg-card p-4 shadow-kartu">
          {dalam ? (
            <KotakIkon>
              <Building2 className="h-5 w-5" aria-hidden />
            </KotakIkon>
          ) : (
            <Bendera negara={tujuan} className="w-14" />
          )}
          <div className="min-w-0 flex-1">
            <h2 className="text-lg font-bold text-navy">{tujuan}</h2>
            <p className="text-sm text-muted">
              {terpilih ? `${terpilih.jumlah} beasiswa` : ""}
              {terdekat ? `${terpilih ? ", " : ""}tenggat terdekat ${labelSisa(terdekat).toLowerCase()}` : ""}
            </p>
          </div>
          <button type="button" aria-label={`Tutup ${tujuan}, tampilkan semua ${dalam ? "provinsi" : "negara"}`} onClick={() => setTujuan("")} className="flex h-11 w-11 shrink-0 items-center justify-center rounded-full text-navy hover:bg-c2">
            <X className="h-5 w-5" aria-hidden />
          </button>
        </div>
      ) : (
        !q && daftar.length > 0 && <PilTujuan key={lingkup} daftar={daftar} provinsi={dalam} onPilih={pilih} />
      )}

      <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
        <TabSegmen
          label="Filter jenjang"
          nilai={jenjang}
          onPilih={setJenjang}
          pilihan={[{ nilai: "", label: "Semua jenjang" }, ...JENJANG.map((j) => ({ nilai: j, label: j })), { nilai: "pascadoktoral", label: "Pascadoktoral" }]}
        />
        {adaFilter && (
          <Tombol varian="hantu" onClick={hapusFilter}>
            <X className="h-4 w-4" aria-hidden /> Hapus filter
          </Tombol>
        )}
      </div>

      {kueri.isPending ? (
        <MemuatKisi />
      ) : kueri.isError ? (
        <GalatState galat={kueri.error} onCoba={() => kueri.refetch()} />
      ) : item.length === 0 ? (
        <KosongState
          ikon={SearchX}
          judul="Tidak ada beasiswa untuk pencarian ini"
          pesan="Ubah kata kunci atau hapus filter untuk melihat lebih banyak."
          aksi={
            <Tombol varian="sekunder" onClick={hapusFilter}>
              Hapus filter
            </Tombol>
          }
        />
      ) : (
        <>
          <p className="mb-3 text-sm text-muted" aria-live="polite">
            {item.length} beasiswa ditampilkan{kueri.hasNextPage ? ", masih ada yang lain" : ""}
          </p>
          <ul className="grid grid-cols-1 gap-3 md:grid-cols-2">
            {item.map((b) => (
              <li key={b.id}>
                <BarisBeasiswa beasiswa={b} />
              </li>
            ))}
          </ul>
          {kueri.hasNextPage && (
            <div className="mt-6 text-center">
              <Tombol varian="sekunder" onClick={() => kueri.fetchNextPage()} disabled={kueri.isFetchingNextPage}>
                {kueri.isFetchingNextPage ? "Memuat" : "Muat lebih banyak"}
              </Tombol>
            </div>
          )}
        </>
      )}
      <div className="mt-10 flex flex-wrap items-center justify-between gap-4 rounded-kartu border border-c4/60 bg-c2 p-5 sm:p-6">
        <p className="max-w-md text-sm font-medium text-navy">Bingung memilih? Tanyakan ke Asisten tentang syarat dan tenggat beasiswa yang tercatat.</p>
        <TautanTombol href="/chat">Buka Asisten</TautanTombol>
      </div>
    </div>
  );
}

function DariParam() {
  const p = useSearchParams();
  const awal = { q: p.get("q") ?? "", negara: p.get("negara") ?? "", jenjang: p.get("jenjang") ?? "", wilayah: LINGKUP.find((l) => l.nilai === p.get("wilayah"))?.nilai ?? "semua" };
  return <Isi key={p.toString()} awal={awal} />;
}

export default function Jelajah() {
  return (
    <Suspense fallback={<MemuatKisi />}>
      <DariParam />
    </Suspense>
  );
}
