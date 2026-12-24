"use client";
import { ChevronDown, Search, SearchX, X } from "lucide-react";
import { useSearchParams } from "next/navigation";
import { Suspense, useEffect, useState } from "react";
import { BarisBeasiswa } from "@/components/BarisBeasiswa";
import { Bendera } from "@/components/Bendera";
import { BolaDunia } from "@/components/BolaDunia";
import { TabWilayah, type Wilayah } from "@/components/Skor";
import { GalatState, KosongState, MemuatKisi } from "@/components/state";
import { JudulHalaman, Masukan, TabSegmen, Tombol, TautanTombol } from "@/components/ui";
import { labelSisa, sisaHari } from "@/lib/format";
import { useJelajah, useNegara } from "@/lib/hooks";
import type { NegaraTujuan } from "@/lib/types";

const JENJANG = ["D3", "D4", "S1", "S2", "S3"];
/** Ubin negara yang tampil sebelum "Semua negara" ditekan. */
const UBIN_AWAL = 11;

function UbinNegara({ daftar, onPilih }: { daftar: NegaraTujuan[]; onPilih: (n: string) => void }) {
  const [semua, setSemua] = useState(false);
  const tampil = semua ? daftar : daftar.slice(0, UBIN_AWAL);
  return (
    <section aria-labelledby="judul-negara" className="min-w-0">
      <h2 id="judul-negara" className="mb-3 text-lg font-bold text-navy">
        Mau ke negara mana?
      </h2>
      <ul className="grid grid-cols-2 gap-2.5 sm:grid-cols-3 lg:grid-cols-2 xl:grid-cols-3">
        {tampil.map((n) => (
          <li key={n.negara}>
            <button type="button" onClick={() => onPilih(n.negara)} className="flex min-h-16 w-full items-center gap-3 rounded-[18px] bg-card px-3 py-2 text-left shadow-kartu transition-shadow hover:shadow-md">
              <Bendera negara={n.negara} className="w-10" />
              <span className="min-w-0">
                <span className="block truncate text-sm font-bold text-navy">{n.negara}</span>
                <span className="block text-xs text-muted">{n.jumlah} beasiswa</span>
              </span>
            </button>
          </li>
        ))}
        {!semua && daftar.length > UBIN_AWAL && (
          <li>
            <button type="button" onClick={() => setSemua(true)} className="flex min-h-16 w-full items-center justify-center gap-2 rounded-[18px] bg-c2 px-3 text-sm font-bold text-primary hover:bg-c3">
              Semua negara ({daftar.length}) <ChevronDown className="h-4 w-4" aria-hidden />
            </button>
          </li>
        )}
      </ul>
    </section>
  );
}

function Isi({ awal }: { awal: { q: string; negara: string; jenjang: string } }) {
  const [teks, setTeks] = useState(awal.q);
  const [q, setQ] = useState(awal.q);
  const [jenjang, setJenjang] = useState(awal.jenjang);
  const [wilayah, setWilayah] = useState<Wilayah>(awal.negara ? "luar" : "dalam");
  const [negara, setNegara] = useState(awal.negara);
  const daftarNegara = useNegara().data?.filter((n) => n.luar_negeri) ?? [];

  useEffect(() => {
    const t = setTimeout(() => setQ(teks.trim()), 350);
    return () => clearTimeout(t);
  }, [teks]);

  const adaFilter = teks.trim() !== "" || negara !== "" || jenjang !== "";
  const hapusFilter = () => {
    setTeks("");
    setNegara("");
    setJenjang("");
  };
  // Kata kunci mencari di semua wilayah; hasilnya tidak boleh hilang hanya karena tab yang sedang terbuka.
  const kueri = useJelajah({ q, jenjang, negara, wilayah: q ? undefined : wilayah });
  const item = kueri.data?.pages.flatMap((p) => p.item) ?? [];
  const terpilih = daftarNegara.find((n) => n.negara === negara);
  const terdekat = item.map((b) => b.tenggat).filter((t): t is string => !!t && (sisaHari(t) ?? -1) >= 0).sort()[0];

  return (
    <div className="halaman-masuk">
      <JudulHalaman judul="Jelajah Beasiswa" deskripsi="Telusuri beasiswa yang sedang dibuka dari sumber resmi." />
      <div className="mb-5 space-y-3">
        <div className="relative">
          <Search className="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-muted" aria-hidden />
          <Masukan aria-label="Cari nama, kampus, atau negara" placeholder="Cari nama, kampus, atau negara" className="pl-10" value={teks} onChange={(e) => setTeks(e.target.value)} />
        </div>
        {!q && (
          <TabWilayah
            nilai={wilayah}
            onPilih={(w) => {
              setWilayah(w);
              setNegara("");
            }}
          />
        )}
        <div className="flex flex-wrap items-center justify-between gap-3">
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
      </div>

      {negara ? (
        <div className="mb-6 flex items-center gap-4 rounded-kartu bg-card p-4 shadow-kartu">
          <Bendera negara={negara} className="w-16" />
          <div className="min-w-0 flex-1">
            <h2 className="text-lg font-bold text-navy">{negara}</h2>
            <p className="text-sm text-muted">
              {terpilih ? `${terpilih.jumlah} beasiswa` : ""}
              {terdekat ? `${terpilih ? ", " : ""}tenggat terdekat ${labelSisa(terdekat).toLowerCase()}` : ""}
            </p>
          </div>
          <button type="button" aria-label={`Tutup ${negara}, tampilkan semua negara`} onClick={() => setNegara("")} className="flex h-11 w-11 shrink-0 items-center justify-center rounded-full text-navy hover:bg-c2">
            <X className="h-5 w-5" aria-hidden />
          </button>
        </div>
      ) : (
        wilayah === "luar" &&
        !q &&
        daftarNegara.length > 0 && (
          <div className="mb-6 grid items-start gap-6 lg:grid-cols-[minmax(0,26rem)_minmax(0,1fr)]">
            <BolaDunia daftar={daftarNegara} onPilih={setNegara} />
            <UbinNegara daftar={daftarNegara} onPilih={setNegara} />
          </div>
        )
      )}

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
  const awal = { q: p.get("q") ?? "", negara: p.get("negara") ?? "", jenjang: p.get("jenjang") ?? "" };
  return <Isi key={p.toString()} awal={awal} />;
}

export default function Jelajah() {
  return (
    <Suspense fallback={<MemuatKisi />}>
      <DariParam />
    </Suspense>
  );
}
