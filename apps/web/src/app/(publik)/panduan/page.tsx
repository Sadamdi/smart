"use client";
import { DaftarButir, HalamanBidang, KartuAgenda, TanyaJawab } from "@/components/Portal";
import { useKonten } from "@/lib/portal";

export default function Panduan() {
  const k = useKonten().data;
  return (
    <HalamanBidang href="/panduan">
      <div className="grid grid-cols-1 items-start gap-5 lg:grid-cols-2">
        <DaftarButir judul="Panduan dan prosedur" butir={k?.panduan} nomor />
        <div className="grid grid-cols-1 gap-5">
          <TanyaJawab />
          <KartuAgenda />
        </div>
      </div>
    </HalamanBidang>
  );
}
