"use client";
import { MailWarning } from "lucide-react";
import { useState } from "react";
import { kunci, useSaya } from "@/lib/hooks";
import { useQueryClient } from "@tanstack/react-query";
import { tandaiEmail } from "@/lib/verifikasi";
import { useVerifikasi } from "./LembarVerifikasi";
import { pesanGalat } from "./state";
import { Tombol } from "./ui";

/** Membuktikan email akun, lalu menyegarkan data akun. Dipakai ajakan di Beranda dan sakelar pengingat email. */
export function useVerifikasiEmail() {
  const qc = useQueryClient();
  const { mulai, lembar } = useVerifikasi();
  const verifikasi = (lanjut?: () => void) =>
    mulai(
      { tujuan: "email_akun" },
      {
        jalankan: async (bukti) => {
          await tandaiEmail(bukti);
          await qc.invalidateQueries({ queryKey: kunci.saya });
          lanjut?.();
        },
      },
    );
  return { verifikasi, lembar };
}

/** Hanya tampil selama email akun belum terbukti. */
export function AjakanEmail() {
  const saya = useSaya().data;
  const { verifikasi, lembar } = useVerifikasiEmail();
  const [sibuk, setSibuk] = useState(false);
  const [galat, setGalat] = useState<string | null>(null);
  if (!saya || saya.email_terverifikasi_pada) return null;
  return (
    <section aria-label="Verifikasi email" className="flex flex-wrap items-center gap-3 rounded-[18px] bg-warn-soft p-4 text-sm text-ink">
      <MailWarning className="h-6 w-6 shrink-0 text-navy" aria-hidden />
      <div className="min-w-0 flex-1 basis-56">
        <p className="font-bold text-navy">Emailmu belum diverifikasi</p>
        <p className="break-words">{galat ?? `Pastikan ${saya.email} benar, supaya akunmu bisa dipulihkan bila lupa kata sandi.`}</p>
      </div>
      <Tombol
        disabled={sibuk}
        onClick={async () => {
          setSibuk(true);
          setGalat(null);
          try {
            await verifikasi();
          } catch (x) {
            setGalat(pesanGalat(x).pesan);
          } finally {
            setSibuk(false);
          }
        }}
      >
        Verifikasi
      </Tombol>
      {lembar}
    </section>
  );
}
