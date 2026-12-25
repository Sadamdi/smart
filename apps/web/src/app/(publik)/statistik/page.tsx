"use client";
import { BelumAdaDataDosen, HalamanBidang, RingkasanAngka, SebaranNegara } from "@/components/Portal";

export default function Statistik() {
  return (
    <HalamanBidang href="/statistik">
      <div className="grid grid-cols-1 items-start gap-5 lg:grid-cols-[1.3fr_1fr]">
        <SebaranNegara batas={12} />
        <div className="grid grid-cols-1 gap-5">
          <RingkasanAngka />
          <BelumAdaDataDosen />
        </div>
      </div>
    </HalamanBidang>
  );
}
