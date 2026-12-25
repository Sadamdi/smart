"use client";
import { Search, SearchX, X } from "lucide-react";
import { useSearchParams } from "next/navigation";
import { Suspense, useEffect, useMemo, useState } from "react";
import { BarisBeasiswa } from "@/components/BarisBeasiswa";
import { BolaDunia, type Lingkup } from "@/components/BolaDunia";
import { HalamanBidang } from "@/components/Portal";
import { GalatState, KosongState, MemuatKisi } from "@/components/state";
import { Masukan, Pilihan, TabSegmen, Tombol } from "@/components/ui";
import { useBeasiswaS3, useRingkasan } from "@/lib/portal";

const LINGKUP: { nilai: Lingkup; label: string }[] = [
  { nilai: "semua", label: "Semua" },
  { nilai: "dalam", label: "Dalam negeri" },
  { nilai: "luar", label: "Luar negeri" },
];

/** Negara dari alamat, mis. tautan di Dashboard. Dipisah agar sisa halaman tetap dirender di server. */
function NegaraDariAlamat({ onBaca }: { onBaca: (negara: string) => void }) {
  const negara = useSearchParams().get("negara") ?? "";
  useEffect(() => {
    if (negara) onBaca(negara);
  }, [negara, onBaca]);
  return null;
}

export default function BeasiswaDoktoral() {
  const [negara, setNegara] = useState("");
  const [lingkup, setLingkup] = useState<Lingkup>("semua");
  const [teks, setTeks] = useState("");
  const [q, setQ] = useState("");
  const ringkas = useRingkasan().data;
  const tujuan = useMemo(() => ringkas?.negara ?? [], [ringkas]);
  const kueri = useBeasiswaS3({ q, negara, wilayah: negara || lingkup === "semua" ? "" : lingkup });
  const item = kueri.data?.pages.flatMap((p) => p.item) ?? [];

  useEffect(() => {
    const t = setTimeout(() => setQ(teks.trim()), 350);
    return () => clearTimeout(t);
  }, [teks]);

  const hapus = () => {
    setNegara("");
    setLingkup("semua");
    setTeks("");
  };
  return (
    <HalamanBidang href="/beasiswa-doktoral">
      <Suspense>
        <NegaraDariAlamat onBaca={setNegara} />
      </Suspense>
      <div className="grid grid-cols-1 items-start gap-6 lg:grid-cols-[22rem_minmax(0,1fr)]">
        <section aria-label="Pilih negara" className="samudra rounded-hero p-4 text-white lg:sticky lg:top-24">
          <h2 className="text-lg font-bold">{negara || "Pilih negara tujuan"}</h2>
          <p className="text-sm text-[var(--on-hero-muted)]">Putar bola dunia, lalu tekan titiknya.</p>
          <div className="mx-auto max-w-72 lg:max-w-none">
            <BolaDunia daftar={tujuan} onPilih={setNegara} lingkup="semua" terpilih={negara} />
          </div>
        </section>
        <div className="min-w-0">
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-[minmax(0,1fr)_14rem]">
            <label className="relative">
              <span className="sr-only">Cari beasiswa</span>
              <Search className="pointer-events-none absolute left-3.5 top-1/2 h-5 w-5 -translate-y-1/2 text-muted" aria-hidden />
              <Masukan type="search" value={teks} onChange={(e) => setTeks(e.target.value)} placeholder="Nama beasiswa atau penyelenggara" className="pl-11" />
            </label>
            <Pilihan aria-label="Negara" value={negara} onChange={(e) => setNegara(e.target.value)}>
              <option value="">Semua negara</option>
              {tujuan.map((n) => (
                <option key={n.negara} value={n.negara}>{`${n.negara} (${n.jumlah})`}</option>
              ))}
            </Pilihan>
          </div>
          <div className="my-4 flex flex-wrap items-center justify-between gap-3">
            <TabSegmen
              label="Wilayah"
              nilai={negara ? (negara === "Indonesia" ? "dalam" : "luar") : lingkup}
              pilihan={LINGKUP}
              onPilih={(l) => {
                setNegara("");
                setLingkup(l);
              }}
            />
            {(negara || q) && (
              <Tombol varian="hantu" onClick={hapus}>
                <X className="h-4 w-4" aria-hidden /> Hapus pilihan
              </Tombol>
            )}
          </div>
          {kueri.isPending ? (
            <MemuatKisi jumlah={6} />
          ) : kueri.isError ? (
            <GalatState galat={kueri.error} onCoba={() => kueri.refetch()} />
          ) : item.length === 0 ? (
            <KosongState ikon={SearchX} judul="Tidak ada yang sesuai" pesan="Coba kata kunci lain atau pilih semua negara." aksi={<Tombol onClick={hapus}>Tampilkan semua</Tombol>} />
          ) : (
            <>
              <div className="grid grid-cols-1 gap-3 md:grid-cols-2">{item.map((b) => <BarisBeasiswa key={b.id} beasiswa={b} akar="/beasiswa-doktoral" />)}</div>
              {kueri.hasNextPage && (
                <Tombol varian="sekunder" className="mx-auto mt-5 flex" disabled={kueri.isFetchingNextPage} onClick={() => kueri.fetchNextPage()}>
                  {kueri.isFetchingNextPage ? "Memuat" : "Tampilkan lebih banyak"}
                </Tombol>
              )}
            </>
          )}
        </div>
      </div>
    </HalamanBidang>
  );
}
