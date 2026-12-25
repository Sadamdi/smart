"use client";
import { BelumAdaDataDosen, DaftarButir, HalamanBidang } from "@/components/Portal";
import { useKonten } from "@/lib/portal";

export default function Pemetaan() {
  const k = useKonten().data;
  return (
    <HalamanBidang href="/pemetaan">
      <div className="grid grid-cols-1 items-start gap-5 lg:grid-cols-2">
        <BelumAdaDataDosen />
        <DaftarButir judul="Roadmap studi lanjut" butir={k?.panduan} nomor />
      </div>
    </HalamanBidang>
  );
}
