"use client";
import { CircleCheck, ShieldAlert, ShieldCheck } from "lucide-react";
import Link from "next/link";
import { useEffect, useState } from "react";
import { ApiError } from "@/lib/api";
import { waktuIndo } from "@/lib/format";
import { NAMA_TUJUAN, periksaTautan, putuskanTautan, type IsiTautan } from "@/lib/verifikasi";
import { useMimik } from "./PanelAuth";
import { Tombol } from "./ui";

const AKIBAT = {
  email_akun: "Alamat ini dipakai untuk masuk, pengingat, dan pemulihan akun.",
  ganti_sandi: "Perangkat yang meminta bisa membuat kata sandi baru untuk akun ini.",
  ganti_email: "Perangkat yang meminta bisa memindahkan akun ini ke alamat email lain.",
  hapus_akun: "Akun dan seluruh datanya dihapus permanen.",
} as const;
const TOMBOL = "aksi flex min-h-11 w-full items-center justify-center rounded-kontrol px-5 text-sm font-semibold hover:brightness-105";

/** Persetujuan dari tautan email. Membuka halaman ini belum menyetujui apa pun; keputusannya selalu satu tekan tombol. */
export function FormTautan() {
  const [rahasia, setRahasia] = useState("");
  const [isi, setIsi] = useState<IsiTautan | null>(null);
  const [galat, setGalat] = useState<string | null>(null);
  const [sibuk, setSibuk] = useState(false);
  const { rasa } = useMimik({ rasa: "senang" });

  useEffect(() => {
    // Dibaca di dalam penunda: efek yang dijalankan dua kali tidak boleh menghapus rahasianya sebelum dipakai.
    const t = setTimeout(async () => {
      const dari = window.location.hash.slice(1);
      window.history.replaceState(null, "", window.location.pathname); // rahasia tidak tertinggal di riwayat peramban
      try {
        if (!/^[0-9a-f]{64}$/.test(dari)) throw new Error();
        setIsi(await periksaTautan(dari));
        setRahasia(dari);
      } catch (x) {
        setGalat(x instanceof ApiError && x.status !== 404 ? x.message : "Tautan ini tidak lengkap atau tidak berlaku lagi. Minta kode baru dari SMART.");
      }
    });
    return () => clearTimeout(t);
  }, []);

  async function putuskan(setuju: boolean) {
    setSibuk(true);
    setGalat(null);
    try {
      const hasil = await putuskanTautan(rahasia, setuju);
      rasa({ rasa: setuju ? "girang" : "bingung" });
      setIsi(hasil);
    } catch (x) {
      setGalat(x instanceof ApiError ? x.message : "Belum berhasil. Coba lagi.");
    } finally {
      setSibuk(false);
    }
  }

  if (!isi)
    return galat ? (
      <div className="space-y-5">
        <p role="alert" className="rounded-lg bg-danger-soft px-3 py-2 text-sm text-danger-ink">
          {galat}
        </p>
        <Link href="/" className={TOMBOL}>
          Buka SMART
        </Link>
      </div>
    ) : (
      <p role="status" className="text-sm text-ink">
        Memeriksa tautan
      </p>
    );

  if (isi.status !== "menunggu") {
    const beres = isi.status === "disetujui" || isi.status === "dipakai";
    const Ikon = beres ? CircleCheck : ShieldAlert;
    const [judul, teks] =
      isi.status === "ditolak"
        ? isi.tujuan === "email_akun" || isi.alamat_baru
          ? ["Tidak jadi dipakai", "Alamat ini tidak ditandai sebagai milik akun tersebut."]
          : ["Permintaan dibatalkan", "Semua sesi akun ini sudah diakhiri. Ada yang sempat masuk ke akunmu, jadi segera buat kata sandi baru."]
        : beres
          ? isi.tujuan === "email_akun"
            ? ["Email terverifikasi", "Kamu boleh menutup halaman ini dan kembali ke SMART."]
            : ["Disetujui", "Kembali ke perangkat tempat kamu memintanya. Layarnya lanjut sendiri di sana."]
          : ["Sudah kedaluwarsa", "Minta kode baru dari SMART."];
    return (
      <div className="space-y-5" role="status">
        <span className={`flex h-14 w-14 items-center justify-center rounded-full ${beres ? "bg-ok-soft text-ok" : "bg-danger-soft text-danger"}`}>
          <Ikon className="h-7 w-7" aria-hidden />
        </span>
        <div>
          <p className="text-lg font-bold text-navy">{judul}</p>
          <p className="mt-1 text-sm text-ink">{teks}</p>
        </div>
        {isi.status === "ditolak" && isi.tujuan !== "email_akun" && !isi.alamat_baru ? (
          <Link href="/lupa-sandi" className={TOMBOL}>
            Buat kata sandi baru
          </Link>
        ) : (
          <Link href="/" className={TOMBOL}>
            Buka SMART
          </Link>
        )}
      </div>
    );
  }

  return (
    <div className="space-y-5">
      <div className="flex items-start gap-3 rounded-[18px] bg-c2 p-4">
        <ShieldCheck className="mt-0.5 h-6 w-6 shrink-0 text-primary" aria-hidden />
        <div className="min-w-0 text-sm text-ink">
          <p className="text-base font-bold text-navy">{isi.alamat_baru ? "Konfirmasi email baru" : NAMA_TUJUAN[isi.tujuan]}</p>
          <p className="break-all">{isi.email}</p>
          <p className="text-muted">Diminta {waktuIndo(isi.diminta_pada)}</p>
        </div>
      </div>
      <p className="text-sm text-ink">{isi.alamat_baru ? "Alamat ini menjadi email akun yang baru." : AKIBAT[isi.tujuan]}</p>
      {galat && (
        <p role="alert" className="rounded-lg bg-danger-soft px-3 py-2 text-sm text-danger-ink">
          {galat}
        </p>
      )}
      <div className="space-y-3">
        <Tombol className="w-full" varian={isi.tujuan === "hapus_akun" ? "bahaya" : "utama"} disabled={sibuk} onClick={() => putuskan(true)}>
          {isi.tujuan === "hapus_akun" ? "Ya, hapus akun saya" : "Ya, ini saya"}
        </Tombol>
        <Tombol className="w-full" varian="sekunder" disabled={sibuk} onClick={() => putuskan(false)}>
          Bukan saya
        </Tombol>
      </div>
      {isi.tujuan !== "email_akun" && !isi.alamat_baru && <p className="text-xs text-muted">Memilih Bukan saya membatalkan permintaan dan mengeluarkan akun dari semua perangkat.</p>}
    </div>
  );
}
