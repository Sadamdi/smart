"use client";
import { useQueryClient } from "@tanstack/react-query";
import { ShieldCheck, Smartphone } from "lucide-react";
import { useState, type ReactNode } from "react";
import { ApiError } from "@/lib/api";
import { bersihkanKode, kelompokkanRahasia, type MulaiDuaLangkah } from "@/lib/duaLangkah";
import { aksiDuaLangkah, kunci, useStatusDuaLangkah } from "@/lib/hooks";
import { tokenStore } from "@/lib/token";
import type { TokenOut } from "@/lib/types";
import { MemuatHalaman } from "./Ilustrasi";
import { GalatState } from "./state";
import { Kartu, KotakIkon, Masukan, Medan, Tombol } from "./ui";

const pesan = (x: unknown, cadangan: string) => (x instanceof ApiError ? x.message : cadangan);

/** Kolom kode enam digit beserta tombol kirim. */
export function FormKode({ tombol, kirim }: { tombol: string; kirim: (kode: string) => Promise<void> }) {
  const [isian, setIsian] = useState("");
  const [galat, setGalat] = useState<string | null>(null);
  const [proses, setProses] = useState(false);

  async function kirimForm(e: React.FormEvent) {
    e.preventDefault();
    const kode = bersihkanKode(isian);
    if (!kode) {
      setGalat("Masukkan 6 digit kode dari aplikasi autentikator");
      return;
    }
    setGalat(null);
    setProses(true);
    try {
      await kirim(kode);
    } catch (x) {
      setGalat(pesan(x, "Kode belum dapat diperiksa. Coba lagi."));
      setIsian("");
    } finally {
      setProses(false);
    }
  }

  return (
    <form method="post" onSubmit={kirimForm} className="space-y-4" noValidate>
      <Medan label="Kode verifikasi" galat={galat ?? undefined}>
        <Masukan
          inputMode="numeric"
          autoComplete="one-time-code"
          maxLength={7}
          placeholder="123456"
          value={isian}
          onChange={(e) => setIsian(e.target.value)}
          className="max-w-48 text-center text-lg tracking-[0.3em] tabular-nums"
        />
      </Medan>
      <Tombol type="submit" disabled={proses}>
        {proses ? "Memeriksa" : tombol}
      </Tombol>
    </form>
  );
}

function Bingkai({ ikon, judul, keterangan, children }: { ikon: ReactNode; judul: string; keterangan: string; children: ReactNode }) {
  return (
    <div className="mx-auto max-w-xl">
      <Kartu className="space-y-5">
        <div className="flex items-start gap-4">
          <KotakIkon>{ikon}</KotakIkon>
          <div>
            <h1 className="text-xl font-bold text-navy">{judul}</h1>
            <p className="mt-1 text-sm text-ink">{keterangan}</p>
          </div>
        </div>
        {children}
      </Kartu>
    </div>
  );
}

/** Langkah pertama kali: buat rahasia, tambahkan ke aplikasi autentikator, lalu aktifkan dengan kode pertama. */
export function AktifkanDuaLangkah({
  mulai,
  aktifkan,
  selesai,
}: {
  mulai: () => Promise<MulaiDuaLangkah>;
  aktifkan: (kode: string) => Promise<TokenOut>;
  selesai: (t: TokenOut) => void | Promise<void>;
}) {
  const [data, setData] = useState<MulaiDuaLangkah | null>(null);
  const [galat, setGalat] = useState<string | null>(null);
  const [proses, setProses] = useState(false);

  async function buatRahasia() {
    setGalat(null);
    setProses(true);
    try {
      setData(await mulai());
    } catch (x) {
      setGalat(pesan(x, "Rahasia belum dapat dibuat. Coba lagi."));
    } finally {
      setProses(false);
    }
  }

  return (
    <Bingkai
      ikon={<ShieldCheck className="h-6 w-6" aria-hidden />}
      judul="Aktifkan verifikasi dua langkah"
      keterangan="Panel admin hanya terbuka setelah Anda memasukkan kode dari aplikasi autentikator di ponsel, misalnya Google Authenticator, Microsoft Authenticator, atau Aegis."
    >
      {!data ? (
        <div className="space-y-3">
          <Tombol onClick={buatRahasia} disabled={proses}>
            {proses ? "Menyiapkan" : "Mulai pengaturan"}
          </Tombol>
          {galat && (
            <p role="alert" className="rounded-lg bg-danger-soft px-3 py-2 text-sm text-danger-ink">
              {galat}
            </p>
          )}
        </div>
      ) : (
        <ol className="space-y-5 text-sm text-ink">
          <li className="space-y-2">
            <p className="font-semibold text-navy">1. Tambahkan akun di aplikasi autentikator</p>
            <p>Pilih tambah akun, lalu masukkan kunci ini secara manual dengan jenis berbasis waktu.</p>
            <p data-testid="kunci-rahasia" className="select-all rounded-kontrol bg-c2 px-3 py-2 font-mono text-base tracking-wider text-navy">
              {kelompokkanRahasia(data.rahasia)}
            </p>
            <a href={data.uri} className="inline-flex min-h-11 items-center gap-2 font-semibold text-primary underline">
              <Smartphone className="h-4 w-4" aria-hidden /> Buka di aplikasi autentikator (dari ponsel ini)
            </a>
          </li>
          <li className="space-y-2">
            <p className="font-semibold text-navy">2. Masukkan kode yang muncul</p>
            <FormKode tombol="Aktifkan" kirim={async (kode) => selesai(await aktifkan(kode))} />
          </li>
        </ol>
      )}
    </Bingkai>
  );
}

export function VerifikasiDuaLangkah({
  verifikasi,
  selesai,
}: {
  verifikasi: (kode: string) => Promise<TokenOut>;
  selesai: (t: TokenOut) => void | Promise<void>;
}) {
  return (
    <Bingkai
      ikon={<ShieldCheck className="h-6 w-6" aria-hidden />}
      judul="Verifikasi dua langkah"
      keterangan="Buka aplikasi autentikator lalu masukkan kode 6 digit untuk SMART. Verifikasi berlaku 12 jam di perangkat ini."
    >
      <FormKode tombol="Verifikasi" kirim={async (kode) => selesai(await verifikasi(kode))} />
    </Bingkai>
  );
}

/** Menahan halaman admin sampai sesi lolos verifikasi dua langkah. */
export function GerbangDuaLangkah({ children }: { children: ReactNode }) {
  const qc = useQueryClient();
  const status = useStatusDuaLangkah();

  async function selesai(t: TokenOut) {
    tokenStore.simpan(t);
    await qc.invalidateQueries({ queryKey: kunci.duaLangkah });
  }

  if (status.isError) return <GalatState galat={status.error} onCoba={() => status.refetch()} />;
  if (status.isPending) return <MemuatHalaman />;
  if (!status.data.wajib || status.data.terverifikasi) return <>{children}</>;
  return status.data.aktif ? (
    <VerifikasiDuaLangkah verifikasi={aksiDuaLangkah.verifikasi} selesai={selesai} />
  ) : (
    <AktifkanDuaLangkah mulai={aksiDuaLangkah.mulai} aktifkan={aksiDuaLangkah.aktifkan} selesai={selesai} />
  );
}
