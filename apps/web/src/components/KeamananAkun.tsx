"use client";
import { zodResolver } from "@hookform/resolvers/zod";
import { useQueryClient } from "@tanstack/react-query";
import { BadgeCheck } from "lucide-react";
import { useState, type ReactNode } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { kirim } from "@/lib/api";
import { useSaya } from "@/lib/hooks";
import { tokenStore } from "@/lib/token";
import type { TokenOut } from "@/lib/types";
import type { BuktiVerifikasi } from "@/lib/verifikasi";
import { AjakanEmail } from "./AjakanEmail";
import { useVerifikasi } from "./LembarVerifikasi";
import { pesanGalat } from "./state";
import { Kartu, Masukan, MasukanSandi, Medan, Tombol } from "./ui";

/** Kartu dengan satu tombol. Formulirnya baru terbuka di lembar sesudah pemilik akun terbukti. */
function KartuUbah({ judul, children, mulai, info, lembar }: { judul: string; children: ReactNode; mulai: () => Promise<void>; info: string | null; lembar: ReactNode }) {
  const [sibuk, setSibuk] = useState(false);
  const [galat, setGalat] = useState<string | null>(null);
  return (
    <Kartu>
      <h2 className="mb-1 text-lg font-bold text-navy">{judul}</h2>
      {children}
      <Tombol
        className="mt-4"
        disabled={sibuk}
        onClick={async () => {
          setSibuk(true);
          setGalat(null);
          try {
            await mulai();
          } catch (x) {
            setGalat(pesanGalat(x).pesan);
          } finally {
            setSibuk(false);
          }
        }}
      >
        {sibuk ? "Mengirim kode" : judul}
      </Tombol>
      {(galat ?? info) && (
        <p role={galat ? "alert" : "status"} className={galat ? "mt-3 text-sm text-danger" : "mt-3 text-sm text-ok"}>
          {galat ?? info}
        </p>
      )}
      {lembar}
    </Kartu>
  );
}

const sandiAkun = z.string().optional();
const skemaSandi = z
  .object({ akun: sandiAkun, baru: z.string().min(8, "Kata sandi baru minimal 8 karakter").max(128), ulang: z.string() })
  .refine((v) => v.baru === v.ulang, { path: ["ulang"], message: "Kata sandi tidak sama" });

function FormSandiBaru({ bukti, selesai }: { bukti: BuktiVerifikasi | null; selesai: () => void }) {
  const f = useForm<z.infer<typeof skemaSandi>>({ resolver: zodResolver(skemaSandi) });
  const [galat, setGalat] = useState<string | null>(null);
  const e = f.formState.errors;
  return (
    <form
      method="post"
      noValidate
      className="space-y-4"
      onSubmit={f.handleSubmit(async (v) => {
        setGalat(null);
        try {
          const r = await kirim<TokenOut>("/auth/ganti-kata-sandi", "POST", { kata_sandi_baru: v.baru, ...(bukti ?? { kata_sandi: v.akun }) });
          tokenStore.simpan(r.data);
          selesai();
        } catch (x) {
          setGalat(pesanGalat(x).pesan);
        }
      })}
    >
      {!bukti && (
        <Medan label="Kata sandi saat ini">
          <MasukanSandi autoComplete="current-password" {...f.register("akun")} />
        </Medan>
      )}
      <Medan label="Kata sandi baru" galat={e.baru?.message} bantuan="Minimal 8 karakter">
        <MasukanSandi autoComplete="new-password" {...f.register("baru")} />
      </Medan>
      <Medan label="Ulangi kata sandi baru" galat={e.ulang?.message}>
        <MasukanSandi autoComplete="new-password" {...f.register("ulang")} />
      </Medan>
      <Galat>{galat}</Galat>
      <Tombol type="submit" className="w-full" disabled={f.formState.isSubmitting}>
        Simpan kata sandi baru
      </Tombol>
    </form>
  );
}

const skemaEmail = z.object({ akun: sandiAkun, email: z.string().trim().min(1, "Email wajib diisi").email("Format email tidak valid") });

function FormEmailBaru({ bukti, lama, lanjut }: { bukti: BuktiVerifikasi | null; lama: string; lanjut: (email: string, sandi?: string) => Promise<void> }) {
  const f = useForm<z.infer<typeof skemaEmail>>({ resolver: zodResolver(skemaEmail) });
  const [galat, setGalat] = useState<string | null>(null);
  return (
    <form
      method="post"
      noValidate
      className="space-y-4"
      onSubmit={f.handleSubmit(async (v) => {
        setGalat(null);
        try {
          await lanjut(v.email, v.akun);
        } catch (x) {
          setGalat(pesanGalat(x).pesan);
        }
      })}
    >
      {!bukti && (
        <p className="text-sm text-ink">
          <b className="break-all text-navy">{lama}</b> belum pernah diverifikasi, jadi buktikan dengan kata sandi akunmu.
        </p>
      )}
      <Medan label="Email baru" galat={f.formState.errors.email?.message} bantuan="Kode terakhir dikirim ke alamat ini.">
        <Masukan type="email" autoComplete="email" {...f.register("email")} />
      </Medan>
      {!bukti && (
        <Medan label="Kata sandi akun">
          <MasukanSandi autoComplete="current-password" {...f.register("akun")} />
        </Medan>
      )}
      <Galat>{galat}</Galat>
      <Tombol type="submit" className="w-full" disabled={f.formState.isSubmitting}>
        Lanjut
      </Tombol>
    </form>
  );
}

const Galat = ({ children }: { children: ReactNode }) =>
  children && (
    <p role="alert" className="text-sm text-danger">
      {children}
    </p>
  );

export function GantiSandi() {
  const verifikasi = useVerifikasi();
  const saya = useSaya().data;
  const [info, setInfo] = useState<string | null>(null);
  const formulir = (bukti: BuktiVerifikasi | null) => (
    <FormSandiBaru
      bukti={bukti}
      selesai={() => {
        verifikasi.tutup();
        setInfo("Kata sandi diganti. Sesi di perangkat lain berakhir.");
      }}
    />
  );
  return (
    <KartuUbah
      judul="Ganti kata sandi"
      info={info}
      lembar={verifikasi.lembar}
      mulai={() => {
        setInfo(null);
        return verifikasi.mulai({ tujuan: "ganti_sandi" }, { formulir });
      }}
    >
      <p className="text-sm text-ink">
        Kode dikirim ke <strong className="break-all text-navy">{saya?.email ?? "email akunmu"}</strong>. Sesudah itu kamu membuat kata sandi baru.
      </p>
    </KartuUbah>
  );
}

export function GantiEmail() {
  const verifikasi = useVerifikasi();
  const qc = useQueryClient();
  const saya = useSaya().data;
  const [info, setInfo] = useState<string | null>(null);
  const formulir = (bukti: BuktiVerifikasi | null) => (
    <FormEmailBaru
      bukti={bukti}
      lama={saya?.email ?? "Email ini"}
      lanjut={(email_baru, sandi) =>
        verifikasi.mulai(
          { tujuan: "ganti_email", email_baru, ...(bukti ? { izin_id: bukti.verifikasi_id } : { kata_sandi: sandi }) },
          {
            jalankan: async (b) => {
              const r = await kirim<TokenOut>("/auth/ganti-email", "POST", { email_baru, ...b });
              tokenStore.simpan(r.data);
              await qc.invalidateQueries();
              setInfo("Email diganti. Sesi di perangkat lain berakhir.");
            },
          },
          sandi,
        )
      }
    />
  );
  return (
    <KartuUbah
      judul="Ganti email"
      info={info}
      lembar={verifikasi.lembar}
      mulai={async () => {
        setInfo(null);
        if (saya?.email_terverifikasi_pada) await verifikasi.mulai({ tujuan: "ganti_email" }, { formulir });
        else verifikasi.tanpaKode({ tujuan: "ganti_email" }, formulir);
      }}
    >
      <p className="flex flex-wrap items-center gap-x-2 text-sm text-ink">
        <strong className="break-all text-navy">{saya?.email ?? "-"}</strong>
        {saya?.email_terverifikasi_pada && (
          <span className="inline-flex items-center gap-1 text-ok">
            <BadgeCheck className="h-4 w-4" aria-hidden />
            Terverifikasi
          </span>
        )}
      </p>
      {saya?.email_terverifikasi_pada && <p className="mt-1 text-sm text-ink">Kode dikirim ke email ini dulu, lalu kamu menulis email yang baru.</p>}
      <div className="mt-4 empty:hidden">
        <AjakanEmail />
      </div>
    </KartuUbah>
  );
}
