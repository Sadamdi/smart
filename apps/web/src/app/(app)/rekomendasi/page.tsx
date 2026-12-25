"use client";
import { Building2, Check, Clock, EllipsisVertical, Globe, Layers, LayoutList, RefreshCw, Sparkles, Star } from "lucide-react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { Suspense, useState, type ComponentType } from "react";
import { KartuBeasiswa } from "@/components/KartuBeasiswa";
import { Lembar } from "@/components/Lembar";
import { TumpukanKartu } from "@/components/TumpukanKartu";
import type { Wilayah } from "@/components/Skor";
import { KosongState, MemuatKisi, Tampil, pesanGalat } from "@/components/state";
import { Kartu, TabSegmen, Tombol, TautanTombol, cx } from "@/components/ui";
import { kirim } from "@/lib/api";
import { kelengkapanDosen } from "@/lib/dosen";
import { kelengkapanProfil } from "@/lib/profil";
import { useAksi, useProfilDosen, useRekomendasi, useRingkasan, useSaya } from "@/lib/hooks";
import { LABEL_KATEGORI } from "@/lib/format";
import { TAMPILAN_REKOMENDASI, aturPreferensi, usePreferensi } from "@/lib/preferensi";

const KATEGORI = ["", "memenuhi", "hampir_memenuhi", "belum_memenuhi"] as const;
type Kat = (typeof KATEGORI)[number];
const URUTAN = [
  { nilai: "kecocokan", label: "Paling sesuai", ikon: Star },
  { nilai: "tenggat", label: "Tenggat terdekat", ikon: Clock },
] as const;
const WILAYAH = [
  { nilai: "dalam", label: "Dalam negeri", ikon: Building2 },
  { nilai: "luar", label: "Luar negeri", ikon: Globe },
] as const;
const TAMPILAN = [
  { nilai: "kartu", label: "Kartu", ikon: Layers },
  { nilai: "daftar", label: "Daftar", ikon: LayoutList },
] as const;
type Urut = (typeof URUTAN)[number]["nilai"];

function Opsi<T extends string>({ judul, nilai, pilihan, onPilih }: { judul: string; nilai: T; pilihan: readonly { nilai: T; label: string; ikon: ComponentType<{ className?: string }> }[]; onPilih: (v: T) => void }) {
  return (
    <fieldset className="mt-4">
      <legend className="mb-2 text-sm font-bold text-muted">{judul}</legend>
      <div className="grid grid-cols-2 gap-2.5">
        {pilihan.map((p) => (
          <button
            key={p.nilai}
            type="button"
            aria-pressed={p.nilai === nilai}
            onClick={() => onPilih(p.nilai)}
            className={cx("flex min-h-14 items-center gap-2 rounded-2xl border-2 px-3 text-left text-sm font-bold text-navy", p.nilai === nilai ? "border-primary bg-c3" : "border-c3 bg-card hover:bg-c1")}
          >
            <p.ikon className="h-5 w-5 shrink-0 text-primary" aria-hidden />
            <span className="min-w-0 flex-1">{p.label}</span>
            {p.nilai === nilai && <Check className="h-4 w-4 shrink-0 text-primary" aria-hidden />}
          </button>
        ))}
      </div>
    </fieldset>
  );
}

/** Lembar di balik titik tiga: wilayah, urutan, tampilan, dan hitung ulang. Pilihan baru berlaku saat Terapkan ditekan. */
function Atur({ wilayah, urut, onTerapkan, onHitung, tutup }: { wilayah: Wilayah; urut: Urut; onTerapkan: (w: Wilayah, u: Urut) => void; onHitung: () => void; tutup: () => void }) {
  const [w, setW] = useState(wilayah);
  const [u, setU] = useState(urut);
  const [t, setT] = useState<"kartu" | "daftar">(usePreferensi(TAMPILAN_REKOMENDASI) === "daftar" ? "daftar" : "kartu");
  return (
    <Lembar judul="Atur rekomendasi" tutup={tutup}>
      <Opsi judul="Wilayah" nilai={w} pilihan={WILAYAH} onPilih={setW} />
      <Opsi judul="Urutkan" nilai={u} pilihan={URUTAN} onPilih={setU} />
      <Opsi judul="Tampilan" nilai={t} pilihan={TAMPILAN} onPilih={setT} />
      <div className="mt-4 space-y-1">
        <button type="button" onClick={onHitung} className="flex min-h-12 w-full items-center gap-3 rounded-2xl px-2 text-left text-sm font-bold text-navy hover:bg-c2">
          <RefreshCw className="h-5 w-5 text-primary" aria-hidden /> Hitung ulang rekomendasi
        </button>
      </div>
      <Tombol
        className="mt-5 w-full"
        onClick={() => {
          aturPreferensi(TAMPILAN_REKOMENDASI, t);
          onTerapkan(w, u);
        }}
      >
        Terapkan
      </Tombol>
    </Lembar>
  );
}

function Isi({ awal }: { awal: Kat }) {
  const [kategori, setKategori] = useState<Kat>(awal);
  const [atur, setAtur] = useState(false);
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

  const r = ringkasan.data;
  const jumlah = (k: Kat) => (k === "" ? r && r.memenuhi + r.hampir_memenuhi + r.belum_memenuhi : ringkasan.data?.[k as keyof NonNullable<typeof ringkasan.data>]);

  return (
    <div className="halaman-masuk">
      <header className="mb-5">
        <div className="flex items-center gap-1">
          <h1 className="text-2xl font-extrabold leading-tight text-navy sm:text-[28px]">Untukmu</h1>
          <button type="button" aria-label="Atur rekomendasi" aria-haspopup="dialog" onClick={() => setAtur(true)} className="flex h-11 w-11 items-center justify-center rounded-full text-primary hover:bg-c2">
            <EllipsisVertical className="h-5 w-5" aria-hidden />
          </button>
        </div>
        <p className="text-sm text-muted" role="status">
          {hitung.isPending ? "Menghitung ulang rekomendasi" : `${wilayah === "luar" ? "Luar negeri" : "Dalam negeri"}, ${urut === "tenggat" ? "tenggat terdekat" : "paling sesuai"}`}
        </p>
      </header>
      {atur && (
        <Atur
          wilayah={wilayah}
          urut={urut}
          tutup={() => setAtur(false)}
          onTerapkan={(w, u) => {
            setWilayah(w);
            setUrut(u);
            setAtur(false);
          }}
          onHitung={() => {
            setAtur(false);
            hitung.mutate();
          }}
        />
      )}
      {hitung.isError && (
        <p role="alert" className="mb-4 rounded-kontrol bg-danger-soft px-3 py-2 text-sm text-danger-ink">
          {pesanGalat(hitung.error).pesan}
        </p>
      )}
      <div className="mb-5">
        <TabSegmen
          label="Kategori"
          nilai={kategori}
          onPilih={setKategori}
          pilihan={KATEGORI.map((k) => ({ nilai: k, label: k === "" ? "Semua" : k === "hampir_memenuhi" ? "Hampir" : LABEL_KATEGORI[k], jumlah: jumlah(k) }))}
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

function DariParam() {
  const k = useSearchParams().get("kategori") ?? "";
  return <Isi key={k} awal={KATEGORI.find((x) => x === k) ?? ""} />;
}

export default function Rekomendasi() {
  return (
    <Suspense fallback={<MemuatKisi jumlah={4} />}>
      <DariParam />
    </Suspense>
  );
}
