"use client";
import { RefreshCw, Sparkles } from "lucide-react";
import Link from "next/link";
import { useState } from "react";
import { KartuBeasiswa } from "@/components/KartuBeasiswa";
import { TabWilayah, type Wilayah } from "@/components/Skor";
import { KosongState, MemuatKisi, Tampil, pesanGalat } from "@/components/state";
import { JudulHalaman, TabSegmen, Kartu, Tombol, TautanTombol } from "@/components/ui";
import { kirim } from "@/lib/api";
import { kelengkapanProfil } from "@/lib/profil";
import { useAksi, useRekomendasi, useRingkasan, useSaya } from "@/lib/hooks";
import { LABEL_KATEGORI } from "@/lib/format";

const KATEGORI = ["", "memenuhi", "hampir_memenuhi", "belum_memenuhi"] as const;
type Kat = (typeof KATEGORI)[number];
const URUTAN = [
  { nilai: "kecocokan", label: "Paling sesuai" },
  { nilai: "tenggat", label: "Sesuai, tenggat terdekat" },
] as const;
type Urut = (typeof URUTAN)[number]["nilai"];

export default function Rekomendasi() {
  const [kategori, setKategori] = useState<Kat>("");
  const [wilayah, setWilayah] = useState<Wilayah>("dalam");
  const saya = useSaya().data;
  const [urut, setUrut] = useState<Urut>("kecocokan");
  const kueri = useRekomendasi(kategori || undefined, wilayah, urut);
  const ringkasan = useRingkasan(wilayah);
  const hitung = useAksi(() => kirim("/rekomendasi/hitung-ulang", "POST"), ["rekomendasi"]);
  const kel = saya ? kelengkapanProfil(saya) : null;

  const jumlah = (k: Kat) => (k === "" ? undefined : ringkasan.data?.[k as keyof NonNullable<typeof ringkasan.data>]);

  return (
    <div className="halaman-masuk">
      <JudulHalaman
        judul="Rekomendasi Beasiswa"
        deskripsi="Mesin Rekomendasi menilai syarat beasiswa terhadap profil Anda. Hasil ini bantuan memilih, bukan jaminan diterima."
        aksi={
          <Tombol varian="sekunder" onClick={() => hitung.mutate()} disabled={hitung.isPending}>
            <RefreshCw className="h-4 w-4" aria-hidden /> {hitung.isPending ? "Menghitung" : "Hitung ulang"}
          </Tombol>
        }
      />
      {hitung.isError && (
        <p role="alert" className="mb-4 rounded-kontrol bg-danger-soft px-3 py-2 text-sm text-danger-ink">
          {pesanGalat(hitung.error).pesan}
        </p>
      )}
      {saya && (
        <Kartu className="mb-6">
          <p className="text-[11px] font-bold uppercase tracking-wide text-muted">Ringkasan profil</p>
          <p className="mt-1 text-sm text-navy">
            {[saya.program_studi, saya.jenjang, saya.semester ? `Semester ${saya.semester}` : null, saya.ipk ? `IPK ${saya.ipk}` : null]
              .filter(Boolean)
              .join(" | ") || "Profil akademik belum diisi."}
          </p>
          {kel && kel.nilai < 100 && (
            <p className="mt-1 text-xs text-muted">
              Profil terisi {kel.nilai}%. Data yang lebih lengkap membuat penilaian syarat lebih tepat.{" "}
              <Link href="/profil" className="font-semibold text-primary underline">
                Lengkapi
              </Link>
            </p>
          )}
        </Kartu>
      )}
      <TabWilayah nilai={wilayah} onPilih={setWilayah} className="mb-4" />
      <div className="mb-6 flex flex-col gap-3 lg:flex-row lg:items-center lg:justify-between">
        <TabSegmen
          label="Kategori"
          nilai={kategori}
          onPilih={setKategori}
          pilihan={KATEGORI.map((k) => ({ nilai: k, label: k === "" ? "Semua" : LABEL_KATEGORI[k], jumlah: jumlah(k) }))}
        />
        <div className="flex items-center gap-2">
          <span className="text-sm font-semibold text-muted">Urutkan</span>
          <TabSegmen label="Urutan rekomendasi" nilai={urut} onPilih={setUrut} pilihan={URUTAN} />
        </div>
      </div>
      <Tampil
        kueri={kueri}
        memuat={<MemuatKisi jumlah={4} />}
        kosong={
          <KosongState
            ikon={Sparkles}
            judul="Belum ada rekomendasi"
            pesan="Lengkapi profil akademik (jenjang, semester, IPK), lalu hitung ulang rekomendasi."
            aksi={<TautanTombol href="/profil">Lengkapi profil</TautanTombol>}
          />
        }
      >
        {(daftar) => (
          <ul className="grid gap-4 lg:grid-cols-2">
            {daftar.map((r) => (
              <li key={r.beasiswa.id}>
                <KartuBeasiswa beasiswa={r.beasiswa} kelayakan={r} alasan={r.alasan} kurang={r.catatan_kekurangan} />
              </li>
            ))}
          </ul>
        )}
      </Tampil>
      <div className="mt-10 flex flex-wrap items-center justify-between gap-4 rounded-kartu border border-c4/60 bg-c2 p-5 sm:p-6">
        <p className="max-w-md text-sm font-medium text-navy">Ingin penjelasan lebih rinci tentang syarat sebuah beasiswa? Tanyakan ke Chatbot AI.</p>
        <TautanTombol href="/chat">Buka Chatbot AI</TautanTombol>
      </div>
    </div>
  );
}
