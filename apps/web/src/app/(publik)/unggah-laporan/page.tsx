import type { Metadata } from "next";
import { UnggahLaporan } from "@/components/UnggahLaporan";

export const metadata: Metadata = { title: "Unggah laporan", robots: { index: false } };

export default function Halaman() {
  return (
    <div className="halaman-masuk mx-auto w-full max-w-3xl px-4 pt-8 sm:px-6">
      <UnggahLaporan />
    </div>
  );
}
