"use client";
import { Globe, Search, SearchX, X } from "lucide-react";
import { useSearchParams } from "next/navigation";
import { Suspense, useEffect, useState } from "react";
import { KartuBeasiswa } from "@/components/KartuBeasiswa";
import { TabWilayah, type Wilayah } from "@/components/Skor";
import { GalatState, KosongState, MemuatKisi } from "@/components/state";
import { JudulHalaman, Masukan, TabSegmen, Tombol, TautanTombol } from "@/components/ui";
import { useJelajah } from "@/lib/hooks";

const JENJANG = ["D3", "D4", "S1", "S2", "S3"];

function Isi({ awal }: { awal: string }) {
  const [teks, setTeks] = useState(awal);
  const [q, setQ] = useState(awal);
  const [jenjang, setJenjang] = useState("");
  const [wilayah, setWilayah] = useState<Wilayah>("dalam");
  const [negara, setNegara] = useState("");
  const [negaraTerapan, setNegaraTerapan] = useState("");

  useEffect(() => {
    const t = setTimeout(() => setQ(teks.trim()), 350);
    return () => clearTimeout(t);
  }, [teks]);
  useEffect(() => {
    const t = setTimeout(() => setNegaraTerapan(negara.trim()), 350);
    return () => clearTimeout(t);
  }, [negara]);

  const adaFilter = teks.trim() !== "" || negara.trim() !== "" || jenjang !== "";
  const hapusFilter = () => {
    setTeks("");
    setNegara("");
    setJenjang("");
  };

  const kueri = useJelajah({ q, jenjang, negara: negaraTerapan, wilayah });
  const item = kueri.data?.pages.flatMap((p) => p.item) ?? [];

  return (
    <div>
      <JudulHalaman judul="Jelajah Beasiswa" deskripsi="Telusuri beasiswa yang sedang dibuka dari sumber resmi." />
      <div className="mb-5 space-y-3">
        <TabWilayah nilai={wilayah} onPilih={setWilayah} />
        <div className="flex flex-col gap-3 sm:flex-row">
          <div className="relative flex-1">
            <Search className="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-muted" aria-hidden />
            <Masukan aria-label="Cari nama atau penyelenggara" placeholder="Cari nama atau penyelenggara" className="pl-10" value={teks} onChange={(e) => setTeks(e.target.value)} />
          </div>
          <div className="relative sm:w-56">
            <Globe className="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-muted" aria-hidden />
            <Masukan aria-label="Negara tujuan" placeholder="Negara" className="pl-10" value={negara} onChange={(e) => setNegara(e.target.value)} />
          </div>
        </div>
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
          <ul className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
            {item.map((b) => (
              <li key={b.id}>
                <KartuBeasiswa beasiswa={b} />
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
  const q = useSearchParams().get("q") ?? "";
  return <Isi key={q} awal={q} />;
}

export default function Jelajah() {
  return (
    <Suspense fallback={<MemuatKisi />}>
      <DariParam />
    </Suspense>
  );
}
