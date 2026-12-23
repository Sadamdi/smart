"use client";
import { Layers, LayoutList, RefreshCw, Sparkles } from "lucide-react";
import Link from "next/link";
import { useState } from "react";
import { KartuBeasiswa } from "@/components/KartuBeasiswa";
import { TumpukanKartu } from "@/components/TumpukanKartu";
import { TabWilayah, type Wilayah } from "@/components/Skor";
import { KosongState, MemuatKisi, Tampil, pesanGalat } from "@/components/state";
import { JudulHalaman, Kartu, Pilihan, TabSegmen, Tombol, TautanTombol } from "@/components/ui";
import { kirim } from "@/lib/api";
import { kelengkapanDosen } from "@/lib/dosen";
import { kelengkapanProfil } from "@/lib/profil";
import { useAksi, useProfilDosen, useRekomendasi, useRingkasan, useSaya } from "@/lib/hooks";
import { LABEL_KATEGORI } from "@/lib/format";
import { TAMPILAN_REKOMENDASI, aturPreferensi, usePreferensi } from "@/lib/preferensi";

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
  const tampilan = usePreferensi(TAMPILAN_REKOMENDASI) === "daftar" ? "daftar" : "kartu";
  const kueri = useRekomendasi(kategori || undefined, wilayah, urut);
  const ringkasan = useRingkasan(wilayah);
  const hitung = useAksi(() => kirim("/rekomendasi/hitung-ulang", "POST"), ["rekomendasi"]);
  const dosen = saya?.peran === "dosen";
  const profilDosen = useProfilDosen(dosen);
  const kel = !saya ? null : dosen ? kelengkapanDosen(profilDosen.data) : kelengkapanProfil(saya);
  const tautanProfil = dosen ? "/dosen/profil" : "/profil";
  const ringkasProfil = dosen
    ? [
        profilDosen.data?.bidang_ilmu,
        profilDosen.data?.pendidikan_terakhir ? `Lulusan ${profilDosen.data.pendidikan_terakhir}` : null,
        profilDosen.data?.jenjang_target ? `Menuju ${profilDosen.data.jenjang_target === "pascadoktoral" ? "Pascadoktoral" : profilDosen.data.jenjang_target}` : null,
        profilDosen.data?.ipk_terakhir ? `IPK ${profilDosen.data.ipk_terakhir}` : null,
      ]
    : [saya?.program_studi, saya?.jenjang, saya?.semester ? `Semester ${saya.semester}` : null, saya?.ipk ? `IPK ${saya.ipk}` : null];

  const jumlah = (k: Kat) => (k === "" ? undefined : ringkasan.data?.[k as keyof NonNullable<typeof ringkasan.data>]);

  return (
    <div className="halaman-masuk">
      <JudulHalaman
        judul="Rekomendasi Beasiswa"
        deskripsi="Bantuan memilih, bukan jaminan diterima."
        aksi={
          <TabSegmen
            label="Tampilan"
            nilai={tampilan}
            onPilih={(v) => aturPreferensi(TAMPILAN_REKOMENDASI, v)}
            pilihan={[
              { nilai: "kartu", label: "Kartu", ikon: Layers },
              { nilai: "daftar", label: "Daftar", ikon: LayoutList },
            ]}
          />
        }
      />
      {hitung.isError && (
        <p role="alert" className="mb-4 rounded-kontrol bg-danger-soft px-3 py-2 text-sm text-danger-ink">
          {pesanGalat(hitung.error).pesan}
        </p>
      )}
      <div className="mb-3 flex flex-wrap items-center justify-between gap-3">
        <TabWilayah nilai={wilayah} onPilih={setWilayah} />
        <label className="flex items-center gap-2 text-sm font-semibold text-muted">
          <span className="shrink-0">Urutkan</span>
          <Pilihan aria-label="Urutan rekomendasi" value={urut} onChange={(e) => setUrut(e.target.value as Urut)}>
            {URUTAN.map((x) => (
              <option key={x.nilai} value={x.nilai}>
                {x.label}
              </option>
            ))}
          </Pilihan>
        </label>
      </div>
      <div className="mb-5">
        <TabSegmen
          label="Kategori"
          nilai={kategori}
          onPilih={setKategori}
          pilihan={KATEGORI.map((k) => ({ nilai: k, label: k === "" ? "Semua" : LABEL_KATEGORI[k], jumlah: jumlah(k) }))}
        />
      </div>
      <Tampil
        kueri={kueri}
        memuat={<MemuatKisi jumlah={4} />}
        kosong={
          <KosongState
            ikon={Sparkles}
            judul="Belum ada rekomendasi"
            pesan={
              dosen
                ? "Lengkapi profil akademik (pendidikan terakhir, jenjang target, bidang ilmu), lalu hitung ulang rekomendasi."
                : "Lengkapi profil akademik (jenjang, semester, IPK), lalu hitung ulang rekomendasi."
            }
            aksi={<TautanTombol href={tautanProfil}>Lengkapi profil</TautanTombol>}
          />
        }
      >
        {(daftar) =>
          tampilan === "kartu" ? (
            <TumpukanKartu key={`${kategori}-${wilayah}-${urut}`} daftar={daftar} />
          ) : (
            <ul className="grid grid-cols-1 gap-4 lg:grid-cols-2">
              {daftar.map((r) => (
                <li key={r.beasiswa.id}>
                  <KartuBeasiswa beasiswa={r.beasiswa} kelayakan={r} alasan={r.alasan} kurang={r.catatan_kekurangan} />
                </li>
              ))}
            </ul>
          )
        }
      </Tampil>
      {saya && (
        <Kartu className="mt-10">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <p className="text-sm font-bold text-navy">Dinilai dari profil Anda</p>
              <p className="mt-1 text-sm text-ink">{ringkasProfil.filter(Boolean).join(" | ") || "Profil akademik belum diisi."}</p>
              {kel && kel.nilai < 100 && (
                <p className="mt-1 text-xs text-muted">
                  Profil terisi {kel.nilai}%. Data yang lebih lengkap membuat penilaian syarat lebih tepat.{" "}
                  <Link href={tautanProfil} className="font-semibold text-primary underline">
                    Lengkapi
                  </Link>
                </p>
              )}
            </div>
            <Tombol varian="sekunder" onClick={() => hitung.mutate()} disabled={hitung.isPending}>
              <RefreshCw className="h-4 w-4" aria-hidden /> {hitung.isPending ? "Menghitung" : "Hitung ulang"}
            </Tombol>
          </div>
        </Kartu>
      )}
      <div className="mt-4 flex flex-wrap items-center justify-between gap-4 rounded-kartu border border-c4/60 bg-c2 p-5 sm:p-6">
        <p className="max-w-md text-sm font-medium text-navy">Ingin penjelasan lebih rinci tentang syarat sebuah beasiswa? Tanyakan ke Asisten.</p>
        <TautanTombol href="/chat">Buka Asisten</TautanTombol>
      </div>
    </div>
  );
}
