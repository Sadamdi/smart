"use client";
import { Layers, LayoutList, Monitor, Moon, Sun } from "lucide-react";
import { useState } from "react";
import { useVerifikasiEmail } from "@/components/AjakanEmail";
import { KepalaAkun } from "@/components/FotoProfil";
import { GantiEmail, GantiSandi } from "@/components/KeamananAkun";
import { pesanGalat } from "@/components/state";
import { useTema } from "@/components/Tema";
import { JudulHalaman, Kartu, Masukan, Medan, TabSegmen, TautanTombol, Tombol, cx } from "@/components/ui";
import type { PilihanTema } from "@/lib/tema";
import { kirim } from "@/lib/api";
import { kunci, useAksi, useSaya } from "@/lib/hooks";
import { JALUR_AJUKAN } from "@/lib/navigasi";
import { TAMPILAN_REKOMENDASI, aturPreferensi, usePreferensi } from "@/lib/preferensi";
import type { Pengguna } from "@/lib/types";

const OPSI_TEMA: { nilai: PilihanTema; label: string; deskripsi: string; ikon: typeof Sun }[] = [
  { nilai: "sistem", label: "Sistem", deskripsi: "Mengikuti pengaturan perangkat", ikon: Monitor },
  { nilai: "terang", label: "Terang", deskripsi: "Latar terang", ikon: Sun },
  { nilai: "gelap", label: "Gelap", deskripsi: "Latar gelap, nyaman di malam hari", ikon: Moon },
];

function Tampilan() {
  const { pilihan, terpakai, atur } = useTema();
  const bentuk = usePreferensi(TAMPILAN_REKOMENDASI) === "daftar" ? "daftar" : "kartu";
  return (
    <Kartu>
      <h2 className="mb-1 text-lg font-bold text-navy">Tampilan</h2>
      <p className="mb-4 text-sm text-ink">
        Pilih tema aplikasi. Saat ini yang dipakai: <strong className="text-navy">{terpakai === "gelap" ? "gelap" : "terang"}</strong>. Pilihan disimpan di peramban ini.
      </p>
      <div role="radiogroup" aria-label="Tema" className="grid gap-3 sm:grid-cols-3">
        {OPSI_TEMA.map((o) => {
          const aktif = pilihan === o.nilai;
          return (
            <label
              key={o.nilai}
              className={cx(
                "flex min-h-11 cursor-pointer items-start gap-3 rounded-kontrol border p-3.5 transition-colors duration-150 has-[:focus-visible]:outline has-[:focus-visible]:outline-2 has-[:focus-visible]:outline-offset-2 has-[:focus-visible]:outline-primary",
                aktif ? "border-fill bg-c2" : "border-c4 bg-card hover:bg-c1",
              )}
            >
              <input type="radio" name="tema" value={o.nilai} checked={aktif} onChange={() => atur(o.nilai)} className="sr-only" />
              <o.ikon className={cx("mt-0.5 h-5 w-5 shrink-0", aktif ? "text-primary" : "text-muted")} aria-hidden />
              <span>
                <span className="block text-sm font-bold text-navy">{o.label}</span>
                <span className="block text-xs text-muted">{o.deskripsi}</span>
              </span>
            </label>
          );
        })}
      </div>
      <h3 className="mb-1 mt-6 text-sm font-bold text-navy">Bentuk rekomendasi</h3>
      <p className="mb-3 text-sm text-ink">{bentuk === "kartu" ? "Satu per satu: geser kanan untuk menyimpan, kiri untuk melewati." : "Semua sekaligus, urut dari yang paling sesuai profil Anda."}</p>
      <TabSegmen
        label="Bentuk rekomendasi"
        nilai={bentuk}
        onPilih={(v) => aturPreferensi(TAMPILAN_REKOMENDASI, v)}
        className="w-fit"
        pilihan={[
          { nilai: "kartu", label: "Kartu", ikon: Layers },
          { nilai: "daftar", label: "Daftar", ikon: LayoutList },
        ]}
      />
    </Kartu>
  );
}

/** Admin instansi tidak punya halaman profil akademik, jadi foto dan namanya diatur di sini. */
function NamaDanFoto({ saya }: { saya: Pengguna }) {
  const [nama, setNama] = useState(saya.nama);
  const ubah = useAksi((n: string) => kirim("/me/profil", "PUT", { nama: n }), kunci.saya);
  const bersih = nama.trim();
  return (
    <Kartu>
      <h2 className="mb-4 text-lg font-bold text-navy">Nama dan foto</h2>
      <KepalaAkun pengguna={saya} />
      <form
        className="mt-5 max-w-md space-y-4"
        onSubmit={(e) => {
          e.preventDefault();
          ubah.mutate(bersih);
        }}
      >
        <Medan label="Nama lengkap">
          <Masukan autoComplete="name" maxLength={200} value={nama} onChange={(e) => setNama(e.target.value)} />
        </Medan>
        <Tombol type="submit" disabled={ubah.isPending || !bersih || bersih === saya.nama}>
          Simpan nama
        </Tombol>
        {ubah.isSuccess && bersih === saya.nama && (
          <p role="status" className="text-sm text-ok">
            Nama disimpan.
          </p>
        )}
        {ubah.isError && (
          <p role="alert" className="text-sm text-danger">
            {pesanGalat(ubah.error).pesan}
          </p>
        )}
      </form>
    </Kartu>
  );
}

export default function Pengaturan() {
  const saya = useSaya().data;
  const pref = useAksi((v: { email: boolean; push: boolean }) => kirim("/me/preferensi-notifikasi", "PUT", v), kunci.saya);

  const buktiEmail = useVerifikasiEmail();
  const [galatEmail, setGalatEmail] = useState<unknown>(null);

  const email = saya?.preferensi_notifikasi.email ?? false;
  const push = saya?.preferensi_notifikasi.push ?? true;

  return (
    <div className="halaman-masuk space-y-6">
      <JudulHalaman judul="Pengaturan" deskripsi="Tampilan, pengingat, keamanan akun, dan data pribadi Anda." />
      <div className="gap-6 lg:columns-2 2xl:columns-3 [&>*]:mb-6 [&>*]:break-inside-avoid">
      {saya?.peran === "admin_instansi" && <NamaDanFoto saya={saya} />}
      <Tampilan />
      <Kartu>
        <h2 className="mb-1 text-lg font-bold text-navy">Preferensi pengingat</h2>
        <p className="mb-4 text-sm text-ink">Pilih kanal untuk pengingat tenggat beasiswa tersimpan.</p>
        <div className="space-y-3">
          {(
            [
              ["push", "Notifikasi di aplikasi", push],
              ["email", "Email", email],
            ] as const
          ).map(([k, label, nilai]) => (
            <label key={k} className="flex min-h-11 items-center gap-3 text-sm text-navy">
              <input
                type="checkbox"
                className="h-5 w-5 accent-primary"
                checked={nilai}
                disabled={pref.isPending || !saya}
                onChange={(e) => {
                  const baru = { email: k === "email" ? e.target.checked : email, push: k === "push" ? e.target.checked : push };
                  setGalatEmail(null);
                  if (k === "email" && baru.email && !saya?.email_terverifikasi_pada) buktiEmail.verifikasi(() => pref.mutate(baru)).catch(setGalatEmail);
                  else pref.mutate(baru);
                }}
              />
              {label}
            </label>
          ))}
        </div>
        {(pref.isError || galatEmail != null) && (
          <p role="alert" className="mt-2 text-sm text-danger">
            {pesanGalat(galatEmail ?? pref.error).pesan}
          </p>
        )}
        {buktiEmail.lembar}
      </Kartu>

      <GantiEmail />

      <GantiSandi />

      {(saya?.peran === "mahasiswa" || saya?.peran === "dosen") && (
        <Kartu>
          <h2 className="mb-1 text-lg font-bold text-navy">Kelola data dosen instansi</h2>
          <p className="mb-4 text-sm text-ink">Bertugas mengelola data dosen di kampus atau lembaga? Ajukan diri sebagai admin instansi. Admin sistem SMART memeriksa setiap pengajuan.</p>
          <TautanTombol varian="sekunder" href={JALUR_AJUKAN}>
            Ajukan admin instansi
          </TautanTombol>
        </Kartu>
      )}

      <Kartu>
        <h2 className="mb-1 text-lg font-bold text-navy">Privasi dan keamanan</h2>
        <p className="mb-4 text-sm text-ink">Lihat bagaimana datamu dikunci, unduh salinannya, atau hapus akun.</p>
        <TautanTombol varian="sekunder" href="/privasi">
          Buka privasi dan keamanan
        </TautanTombol>
      </Kartu>
      </div>
    </div>
  );
}
