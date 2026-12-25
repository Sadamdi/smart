"use client";
import { DaftarButir, HalamanBidang } from "@/components/Portal";
import { useKonten } from "@/lib/portal";

export default function Kemitraan() {
  const k = useKonten().data;
  return (
    <HalamanBidang href="/kemitraan">
      <div className="grid grid-cols-1 items-start gap-5 lg:grid-cols-2">
        <DaftarButir judul="Skema kerja sama" butir={k?.skema} />
        <DaftarButir judul="Universitas mitra" butir={k?.mitra} kosong="Daftar universitas mitra dan prosedur pengajuannya menunggu data dari pengelola." />
      </div>
    </HalamanBidang>
  );
}
