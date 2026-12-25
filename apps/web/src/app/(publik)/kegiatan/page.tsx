"use client";
import { DaftarButir, HalamanBidang, KartuAgenda } from "@/components/Portal";
import { useKonten } from "@/lib/portal";

export default function Kegiatan() {
  const k = useKonten().data;
  return (
    <HalamanBidang href="/kegiatan">
      <div className="grid grid-cols-1 items-start gap-5 lg:grid-cols-[1.3fr_1fr]">
        <KartuAgenda judul="Jadwal kegiatan" />
        <div className="grid grid-cols-1 gap-5">
          <DaftarButir judul="Bentuk kegiatan" butir={k?.mentoring} />
          <DaftarButir id="arsip" judul="Arsip rekaman dan materi" butir={k?.arsip} kosong="Rekaman dan materi tampil di sini setelah kegiatan berlangsung." />
        </div>
      </div>
    </HalamanBidang>
  );
}
