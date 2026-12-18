"use client";
import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { ApiError } from "@/lib/api";
import {
  isianDariProfil,
  JABATAN_FUNGSIONAL,
  JENJANG_TARGET,
  MAKS_MINAT,
  muatanProfilDosen,
  PANJANG_IDENTITAS,
  PENDIDIKAN_TERAKHIR,
  pecahMinat,
  skemaProfilDosen,
  type IsianProfilDosen,
} from "@/lib/dosen";
import type { ProfilDosen } from "@/lib/types";
import { Kartu, Lencana, Masukan, Medan, Pilihan, TabSegmen, Tombol } from "./ui";

export function FormProfilDosen({
  profil,
  simpan,
  selesai,
}: {
  profil: ProfilDosen | null | undefined;
  simpan: (muatan: ReturnType<typeof muatanProfilDosen>) => Promise<unknown>;
  selesai?: () => void;
}) {
  const [galat, setGalat] = useState<string | null>(null);
  const [tersimpanPada, setTersimpanPada] = useState<string | null>(null);
  const f = useForm<IsianProfilDosen>({ resolver: zodResolver(skemaProfilDosen), defaultValues: isianDariProfil(profil) });
  const e = f.formState.errors;
  const jenis = f.watch("jenis_identitas");
  const minat = pecahMinat(f.watch("minat_riset") ?? "");

  async function kirimForm(v: IsianProfilDosen) {
    setGalat(null);
    setTersimpanPada(null);
    try {
      await simpan(muatanProfilDosen(v));
      setTersimpanPada(new Date().toLocaleTimeString("id-ID", { hour: "2-digit", minute: "2-digit" }));
      selesai?.();
    } catch (x) {
      setGalat(x instanceof ApiError ? x.message : "Profil belum tersimpan. Coba lagi.");
    }
  }

  return (
    <form onSubmit={f.handleSubmit(kirimForm)} className="space-y-5" noValidate>
      <Kartu className="space-y-5">
        <div>
          <h2 className="text-lg font-bold text-navy">Identitas dosen</h2>
          <p className="mt-1 text-sm text-ink">Pilih jenis nomor yang Anda miliki. NUPTK dipakai bila belum memiliki NIDN.</p>
        </div>
        <TabSegmen
          label="Jenis identitas"
          nilai={jenis}
          onPilih={(v) => f.setValue("jenis_identitas", v, { shouldValidate: f.formState.isSubmitted })}
          pilihan={[
            { nilai: "nidn", label: "NIDN" },
            { nilai: "nuptk", label: "NUPTK" },
          ]}
        />
        <Medan
          label={jenis === "nidn" ? "NIDN" : "NUPTK"}
          galat={e.nomor_identitas?.message}
          bantuan={`${PANJANG_IDENTITAS[jenis]} digit angka, tanpa titik atau spasi.`}
        >
          <Masukan inputMode="numeric" autoComplete="off" maxLength={PANJANG_IDENTITAS[jenis] + 4} {...f.register("nomor_identitas")} />
        </Medan>
        <div className="grid gap-5 sm:grid-cols-2">
          <Medan label="Jabatan fungsional" wajib={false}>
            <Pilihan {...f.register("jabatan_fungsional")}>
              <option value="">Belum dipilih</option>
              {JABATAN_FUNGSIONAL.map((j) => (
                <option key={j} value={j}>
                  {j}
                </option>
              ))}
            </Pilihan>
          </Medan>
          <Medan label="Pendidikan terakhir" wajib>
            <Pilihan {...f.register("pendidikan_terakhir")}>
              <option value="">Belum dipilih</option>
              {PENDIDIKAN_TERAKHIR.map((j) => (
                <option key={j} value={j}>
                  {j}
                </option>
              ))}
            </Pilihan>
          </Medan>
        </div>
      </Kartu>

      <Kartu className="space-y-5">
        <div>
          <h2 className="text-lg font-bold text-navy">Rencana studi dan riset</h2>
          <p className="mt-1 text-sm text-ink">Bagian ini menentukan beasiswa yang paling sesuai untuk Anda.</p>
        </div>
        <div className="grid gap-5 sm:grid-cols-2">
          <Medan label="Bidang ilmu" wajib galat={e.bidang_ilmu?.message}>
            <Masukan placeholder="Contoh: Informatika" {...f.register("bidang_ilmu")} />
          </Medan>
          <Medan label="Jenjang target" wajib>
            <Pilihan {...f.register("jenjang_target")}>
              <option value="">Belum dipilih</option>
              {JENJANG_TARGET.map((j) => (
                <option key={j.nilai} value={j.nilai}>
                  {j.label}
                </option>
              ))}
            </Pilihan>
          </Medan>
        </div>
        <Medan
          label="Minat riset"
          wajib
          galat={e.minat_riset?.message}
          bantuan={`Pisahkan dengan koma, paling banyak ${MAKS_MINAT} butir.`}
        >
          <Masukan placeholder="Contoh: sistem rekomendasi, pemrosesan bahasa alami" {...f.register("minat_riset")} />
        </Medan>
        {minat.length > 0 && (
          <ul aria-label="Minat riset terbaca" className="flex flex-wrap gap-2">
            {minat.map((m) => (
              <li key={m}>
                <Lencana nada="info">{m}</Lencana>
              </li>
            ))}
          </ul>
        )}
        <Medan label="ORCID" wajib={false} galat={e.orcid?.message} bantuan="Format 0000-0000-0000-000X. Dapat dilihat di laman orcid.org milik Anda.">
          <Masukan autoComplete="off" placeholder="0000-0000-0000-0000" {...f.register("orcid")} />
        </Medan>
      </Kartu>

      {galat && (
        <p role="alert" className="rounded-lg bg-danger-soft px-3 py-2 text-sm text-danger-ink">
          {galat}
        </p>
      )}
      <div className="flex flex-wrap items-center gap-3">
        <Tombol type="submit" disabled={f.formState.isSubmitting}>
          {f.formState.isSubmitting ? "Menyimpan" : "Simpan profil akademik"}
        </Tombol>
        {tersimpanPada && (
          <span role="status" className="text-sm text-ok">
            Tersimpan pukul {tersimpanPada}.
          </span>
        )}
      </div>
    </form>
  );
}
