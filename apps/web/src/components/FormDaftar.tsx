"use client";
import { zodResolver } from "@hookform/resolvers/zod";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { BriefcaseBusiness, Circle, CircleCheck, GraduationCap, type LucideIcon } from "lucide-react";
import { useState } from "react";
import { useForm, useWatch } from "react-hook-form";
import { z } from "zod";
import { ApiError } from "@/lib/api";
import { daftar, type PeranDaftar } from "@/lib/auth";
import { useSiap } from "@/lib/siap";
import { mintaVerifikasi, tandaiEmail, type Verifikasi } from "@/lib/verifikasi";
import { LangkahKode } from "./LembarVerifikasi";
import { useKepala, useMimik } from "./PanelAuth";
import { cx, Medan, Masukan, MasukanSandi, Tombol } from "./ui";

const PILIHAN_PERAN: { nilai: PeranDaftar; label: string; keterangan: string; ikon: LucideIcon }[] = [
  { nilai: "mahasiswa", label: "Mahasiswa atau umum", keterangan: "S1 sampai S3", ikon: GraduationCap },
  { nilai: "dosen", label: "Dosen", keterangan: "Studi lanjut dan riset", ikon: BriefcaseBusiness },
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
  const kepala = useKepala();
  const [galat, setGalat] = useState<string | null>(null);
  const [verifikasi, setVerifikasi] = useState<Verifikasi | null>(null);
  const f = useForm<Nilai>({ resolver: zodResolver(skemaDaftar), defaultValues: { peran: "mahasiswa" } });
  const peran = useWatch({ control: f.control, name: "peran" });
  const cukup = (useWatch({ control: f.control, name: "kata_sandi" }) ?? "").length >= 8;
  const diam = { rasa: peran === "dosen" ? "senang" : "girang", kacamata: peran === "dosen" } as const;
  const { rasa, pengamat } = useMimik(diam);
  const e = f.formState.errors;

  const lanjut = (p: PeranDaftar) => router.replace(p === "dosen" ? "/dosen/profil" : "/profil");

  async function kirimForm(v: Nilai) {
    setGalat(null);
    try {
      await daftar(v.nama, v.email, v.kata_sandi, v.peran);
      rasa({ rasa: "girang" });
      // Verifikasi hanya disarankan. Bila kodenya gagal dikirim, pendaftar langsung masuk dan diingatkan di Beranda.
      const v2 = await mintaVerifikasi({ tujuan: "email_akun" }).catch(() => null);
      if (v2?.perlu) {
        kepala({ judul: "Akunmu sudah jadi", deskripsi: "Verifikasi emailmu sekarang supaya akun bisa dipulihkan. Boleh juga nanti." });
        setVerifikasi(v2);
      } else lanjut(v.peran);
    } catch (x) {
      setGalat(x instanceof ApiError ? x.message : "Pendaftaran gagal. Coba lagi.");
      rasa({ rasa: "bingung" });
    }
  }

  if (verifikasi)
    return (
      <section aria-label="Verifikasi email" className="space-y-5">
        <LangkahKode
          permintaan={{ tujuan: "email_akun" }}
          awal={verifikasi}
          batal={() => lanjut(peran)}
          teksBatal="Nanti saja"
          terbukti={async (b) => {
            await tandaiEmail(b);
            lanjut(peran);
          }}
        />
      </section>
    );

  return (
    <form method="post" onSubmit={f.handleSubmit(kirimForm)} {...pengamat} onChange={() => setGalat(null)} className="space-y-4" noValidate>
      <fieldset>
        <legend className="mb-1.5 text-xs font-semibold text-muted">Daftar sebagai</legend>
        <div className="grid grid-cols-2 gap-3">
          {PILIHAN_PERAN.map((p) => (
            <label
              key={p.nilai}
              className={cx(
                "relative cursor-pointer rounded-[18px] border-2 p-3.5 transition-colors duration-150 has-focus-visible:outline-2 has-focus-visible:outline-offset-2 has-focus-visible:outline-primary",
                peran === p.nilai ? "border-primary bg-c3" : "border-outline bg-card hover:bg-c1",
              )}
            >
              <input
                type="radio"
                value={p.nilai}
                className="sr-only"
                {...f.register("peran", { onChange: (ev) => rasa({ rasa: ev.target.value === "dosen" ? "senang" : "girang", kacamata: ev.target.value === "dosen" }) })}
              />
              <p.ikon className="mb-2 h-6 w-6 text-primary" aria-hidden />
              <CircleCheck className={cx("absolute right-3 top-3.5 h-5 w-5 text-primary transition-[opacity,transform] duration-150", peran === p.nilai ? "opacity-100" : "scale-50 opacity-0")} aria-hidden />
              <span className="block text-sm font-bold text-navy">{p.label}</span>
              <span className="block text-xs text-ink">{p.keterangan}</span>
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
      <Medan
        label="Kata sandi"
        galat={e.kata_sandi?.message}
        bantuan={
          <span className={cx("flex items-center gap-1.5", cukup && "font-semibold text-ok")}>
            {cukup ? <CircleCheck className="h-4 w-4" aria-hidden /> : <Circle className="h-4 w-4" aria-hidden />}
            Minimal 8 karakter
          </span>
        }
      >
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
