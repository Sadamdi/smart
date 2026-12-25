"use client";
import { useQueryClient } from "@tanstack/react-query";
import { Brain, Laptop, ServerCog } from "lucide-react";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { useVerifikasi } from "@/components/LembarVerifikasi";
import { pesanGalat } from "@/components/state";
import { JudulHalaman, Kartu, Masukan, MasukanSandi, Medan, Tombol } from "@/components/ui";
import { kirim } from "@/lib/api";
import { useAksi, useStatistikMemori } from "@/lib/hooks";
import { bersihkanLuring } from "@/lib/luring";
import { tokenStore } from "@/lib/token";

const PENJELASAN = [
  { ikon: ServerCog, judul: "Terkunci di server", teks: "Profil, percakapan, memori, dokumen, dan foto disimpan terenkripsi. Salinan basis data saja tidak dapat dibaca." },
  { ikon: Laptop, judul: "Terkunci di peramban ini", teks: "Data untuk dipakai tanpa sambungan disegel dengan kunci yang tidak dapat disalin keluar, dan dihapus saat kamu keluar." },
  { ikon: Brain, judul: "Dibaca Asisten seperlunya", teks: "Hanya data yang diperlukan untuk menjawab, tanpa nama dan nomor identitas." },
];

export default function Privasi() {
  const router = useRouter();
  const qc = useQueryClient();
  const memori = useStatistikMemori();
  const saklar = useAksi((aktif: boolean) => kirim("/me/memori/pengaturan", "PUT", { aktif }), ["memori"]);
  const verifikasi = useVerifikasi();
  const [sandi, setSandi] = useState("");
  const [menghapus, setMenghapus] = useState(false);
  const [galatHapus, setGalatHapus] = useState("");
  const [konfirmasi, setKonfirmasi] = useState("");
  const [mengunduh, setMengunduh] = useState(false);
  const [galatEkspor, setGalatEkspor] = useState("");

  async function ekspor() {
    setGalatEkspor("");
    setMengunduh(true);
    try {
      const [akun, percakapan] = await Promise.all([kirim<unknown>("/me/ekspor", "GET"), kirim<unknown>("/chat/ekspor", "GET")]);
      const url = URL.createObjectURL(new Blob([JSON.stringify({ akun: akun.data, percakapan: percakapan.data }, null, 2)], { type: "application/json" }));
      const a = document.createElement("a");
      a.href = url;
      a.download = "data-smart-saya.json";
      a.click();
      URL.revokeObjectURL(url);
    } catch (x) {
      setGalatEkspor(pesanGalat(x).pesan);
    } finally {
      setMengunduh(false);
    }
  }

  return (
    <div className="halaman-masuk mx-auto max-w-3xl space-y-6">
      <JudulHalaman judul="Privasi dan keamanan" deskripsi="Di mana datamu disimpan, siapa yang bisa membacanya, dan cara mengambil atau menghapusnya." />
      <Kartu>
        <ul className="divide-y divide-c4/60">
          {PENJELASAN.map((p) => (
            <li key={p.judul} className="flex gap-4 py-4 first:pt-0 last:pb-0">
              <p.ikon className="mt-0.5 h-6 w-6 shrink-0 text-primary" aria-hidden />
              <div>
                <h2 className="font-bold text-navy">{p.judul}</h2>
                <p className="mt-0.5 text-sm text-ink">{p.teks}</p>
              </div>
            </li>
          ))}
        </ul>
      </Kartu>
      <Kartu>
        <label className="flex min-h-11 items-center justify-between gap-4">
          <span>
            <span className="block font-bold text-navy">Memori Pintar</span>
            <span className="block text-sm text-ink">Asisten mengingat hal penting dari percakapanmu.</span>
          </span>
          <input type="checkbox" role="switch" checked={memori.data?.memori_aktif ?? false} disabled={!memori.data || saklar.isPending} onChange={(e) => saklar.mutate(e.target.checked)} />
        </label>
        {saklar.isError && (
          <p role="alert" className="mt-2 text-sm text-danger">
            {pesanGalat(saklar.error).pesan}
          </p>
        )}
      </Kartu>
      <Kartu>
        <h2 className="mb-1 text-lg font-bold text-navy">Unduh semua dataku</h2>
        <p className="mb-4 text-sm text-ink">Profil, aktivitas, dan percakapan dalam satu berkas JSON.</p>
        <Tombol varian="sekunder" onClick={ekspor} disabled={mengunduh}>
          {mengunduh ? "Menyiapkan" : "Unduh data"}
        </Tombol>
        {galatEkspor && (
          <p role="alert" className="mt-2 text-sm text-danger">
            {galatEkspor}
          </p>
        )}
      </Kartu>
      <Kartu className="border-danger-soft">
        <h2 className="mb-1 text-lg font-bold text-danger">Hapus akun dan data</h2>
        <p className="mb-4 text-sm text-ink">Akun dan seluruh data pribadi dihapus dan tidak dapat dipulihkan. Ketik HAPUS dan kata sandimu, lalu konfirmasi dengan kode dari email.</p>
        <form
          method="post"
          noValidate
          className="max-w-md space-y-4"
          onSubmit={async (e) => {
            e.preventDefault();
            setGalatHapus("");
            setMenghapus(true);
            try {
              await verifikasi.mulai({ tujuan: "hapus_akun", kata_sandi: sandi }, async (bukti) => {
                await kirim("/me/hapus", "POST", bukti);
                tokenStore.hapus();
                await bersihkanLuring();
                qc.clear();
                router.replace("/masuk");
              });
            } catch (x) {
              setGalatHapus(pesanGalat(x).pesan);
            } finally {
              setMenghapus(false);
            }
          }}
        >
          <Medan label="Ketik HAPUS">
            <Masukan value={konfirmasi} autoComplete="off" onChange={(e) => setKonfirmasi(e.target.value)} />
          </Medan>
          <Medan label="Kata sandi">
            <MasukanSandi autoComplete="current-password" value={sandi} onChange={(e) => setSandi(e.target.value)} />
          </Medan>
          <Tombol type="submit" varian="bahaya" disabled={konfirmasi !== "HAPUS" || !sandi || menghapus}>
            Hapus akun
          </Tombol>
        </form>
        {galatHapus && (
          <p role="alert" className="mt-2 text-sm text-danger">
            {galatHapus}
          </p>
        )}
        {verifikasi.lembar}
      </Kartu>
    </div>
  );
}
