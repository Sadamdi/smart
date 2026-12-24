"use client";
import { zodResolver } from "@hookform/resolvers/zod";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { ApiError } from "@/lib/api";
import { masuk } from "@/lib/auth";
import { useSiap } from "@/lib/siap";
import { useMimik } from "./PanelAuth";
import { Medan, Masukan, MasukanSandi, Tombol } from "./ui";

export const skemaMasuk = z.object({
  email: z.string().min(1, "Email wajib diisi").email("Format email tidak valid"),
  kata_sandi: z.string().min(1, "Kata sandi wajib diisi"),
});
type Nilai = z.infer<typeof skemaMasuk>;

export function FormMasuk({ onSelesai }: { onSelesai?: () => void }) {
  const router = useRouter();
  const siap = useSiap();
  const [galat, setGalat] = useState<string | null>(null);
  const { rasa, pengamat } = useMimik({ rasa: "senang" });
  const f = useForm<Nilai>({ resolver: zodResolver(skemaMasuk) });

  async function kirimForm(v: Nilai) {
    setGalat(null);
    try {
      await masuk(v.email, v.kata_sandi);
      rasa({ rasa: "girang" });
      onSelesai?.();
      router.replace("/");
    } catch (e) {
      setGalat(e instanceof ApiError ? e.message : "Gagal masuk. Coba lagi.");
      rasa({ rasa: "bingung" });
    }
  }

  return (
    <form method="post" onSubmit={f.handleSubmit(kirimForm)} {...pengamat} onChange={() => setGalat(null)} className="space-y-5" noValidate>
      <Medan label="Email" galat={f.formState.errors.email?.message}>
        <Masukan type="email" autoComplete="email" placeholder="nama@kampus.ac.id" {...f.register("email")} />
      </Medan>
      <Medan label="Kata sandi" galat={f.formState.errors.kata_sandi?.message}>
        <MasukanSandi autoComplete="current-password" {...f.register("kata_sandi")} />
      </Medan>
      {galat && (
        <p role="alert" className="rounded-lg bg-danger-soft px-3 py-2 text-sm text-danger-ink">
          {galat}
        </p>
      )}
      <p className="!mt-1 flex justify-between text-sm">
        <Link href="/lupa-sandi" className="inline-flex min-h-11 items-center font-semibold text-primary hover:underline">
          Lupa kata sandi
        </Link>
        <Link href="/kode" className="inline-flex min-h-11 items-center font-semibold text-primary hover:underline">
          Punya kode
        </Link>
      </p>
      <Tombol type="submit" className="!mt-2 w-full" disabled={!siap || f.formState.isSubmitting}>
        {f.formState.isSubmitting ? "Memproses" : "Masuk"}
      </Tombol>
      <p className="text-center text-sm text-ink">
        Belum punya akun?{" "}
        <Link href="/daftar" className="font-semibold text-primary underline">
          Daftar
        </Link>
      </p>
    </form>
  );
}
