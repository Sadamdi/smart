"use client";
import { BerandaBeasiswa } from "@/components/BerandaBeasiswa";
import { useSaya } from "@/lib/hooks";
import { kelengkapanProfil } from "@/lib/profil";

export default function Beranda() {
  const saya = useSaya().data;
  if (!saya) return null;
  return (
    <BerandaBeasiswa
      nama={saya.nama}
      deskripsi="Berikut ringkasan beasiswa dan tenggat terdekat untukmu."
      kelengkapan={kelengkapanProfil(saya)}
      tautanProfil="/profil"
      pesanLengkapi="Lengkapi profil akademik agar Mesin Rekomendasi dapat memeriksa syarat beasiswa."
    />
  );
}
