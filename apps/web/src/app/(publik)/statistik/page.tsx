"use client";
import { HalamanBidang, LaporanDosen, RingkasanAngka, SebaranNegara } from "@/components/Portal";

export default function Statistik() {
  return (
    <HalamanBidang href="/statistik">
      <div className="space-y-8">
        <LaporanDosen className="lg:grid-cols-2" />
        <div className="grid grid-cols-1 items-start gap-5 lg:grid-cols-[1.3fr_1fr]">
          <SebaranNegara batas={12} />
          <RingkasanAngka />
        </div>
      </div>
    </HalamanBidang>
  );
}
