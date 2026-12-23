"use client";
import { zodResolver } from "@hookform/resolvers/zod";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { useForm, useWatch } from "react-hook-form";
import { z } from "zod";
import { ApiError } from "@/lib/api";
import { daftar, type PeranDaftar } from "@/lib/auth";
import { useSiap } from "@/lib/siap";
import { cx, Medan, Masukan, MasukanSandi, Tombol } from "./ui";

const PILIHAN_PERAN: { nilai: PeranDaftar; label: string; keterangan: string }[] = [
  { nilai: "mahasiswa", label: "Mahasiswa atau umum", keterangan: "Cari beasiswa S1 sampai S3 sesuai profil Anda." },
  { nilai: "dosen", label: "Dosen", keterangan: "Cari beasiswa studi lanjut dan riset dengan NIDN atau NUPTK." },
];

export const skemaDaftar = z
  .object({
    nama: z.string().trim().min(1, "Nama wajib diisi").max(200),
    email: z.string().min(1, "Email wajib diisi").email("Format email tidak valid"),
    kata_sandi: z.string().min(8, "Kata sandi minimal 8 karakter").max(128),
    ulang: z.string(),
    peran: z.enum(["mahasiswa", "dosen"]),
  })
  .refine((v) => v.kata_sandi === v.ulang, { path: ["ulang"], message: "Kata sandi tidak sama" });
type Nilai = z.infer<typeof skemaDaftar>;

export function FormDaftar() {
  const router = useRouter();
  const siap = useSiap();
  const [galat, setGalat] = useState<string | null>(null);
  const f = useForm<Nilai>({ resolver: zodResolver(skemaDaftar), defaultValues: { peran: "mahasiswa" } });
  const peran = useWatch({ control: f.control, name: "peran" });
  const e = f.formState.errors;

  async function kirimForm(v: Nilai) {
    setGalat(null);
    try {
      await daftar(v.nama, v.email, v.kata_sandi, v.peran);
      router.replace(v.peran === "dosen" ? "/dosen/profil" : "/profil");
    } catch (x) {
      setGalat(x instanceof ApiError ? x.message : "Pendaftaran gagal. Coba lagi.");
    }
  }

  return (
    <form method="post" onSubmit={f.handleSubmit(kirimForm)} className="space-y-5" noValidate>
      <fieldset>
        <legend className="mb-1.5 text-[11px] font-bold uppercase tracking-wide text-muted">Daftar sebagai</legend>
        <div className="grid gap-2 sm:grid-cols-2">
          {PILIHAN_PERAN.map((p) => (
            <label
              key={p.nilai}
              className={cx(
                "flex min-h-11 cursor-pointer gap-3 rounded-kontrol border px-3.5 py-3 transition-colors duration-150",
                peran === p.nilai ? "border-primary bg-c3" : "border-line bg-card hover:bg-c1",
              )}
            >
              <input type="radio" value={p.nilai} className="mt-0.5 h-5 w-5 shrink-0 accent-primary" {...f.register("peran")} />
              <span>
                <span className="block text-sm font-bold text-navy">{p.label}</span>
                <span className="block text-xs text-ink">{p.keterangan}</span>
              </span>
            </label>
          ))}
        </div>
      </fieldset>
      <Medan label="Nama lengkap" galat={e.nama?.message}>
        <Masukan autoComplete="name" {...f.register("nama")} />
      </Medan>
      <Medan label="Email" galat={e.email?.message}>
        <Masukan type="email" autoComplete="email" placeholder="nama@kampus.ac.id" {...f.register("email")} />
      </Medan>
      <Medan label="Kata sandi" galat={e.kata_sandi?.message}>
        <MasukanSandi autoComplete="new-password" {...f.register("kata_sandi")} />
      </Medan>
      <Medan label="Ulangi kata sandi" galat={e.ulang?.message}>
        <MasukanSandi autoComplete="new-password" {...f.register("ulang")} />
      </Medan>
      {galat && (
        <p role="alert" className="rounded-lg bg-danger-soft px-3 py-2 text-sm text-danger-ink">
          {galat}
        </p>
      )}
      <Tombol type="submit" className="w-full" disabled={!siap || f.formState.isSubmitting}>
        {f.formState.isSubmitting ? "Memproses" : "Buat akun"}
      </Tombol>
      <p className="text-center text-sm text-ink">
        Sudah punya akun?{" "}
        <Link href="/masuk" className="font-semibold text-primary underline">
          Masuk
        </Link>
      </p>
    </form>
  );
}
