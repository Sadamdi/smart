"use client";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { kirim } from "@/lib/api";
import { kunci, useAksi } from "@/lib/hooks";
import { usePerbaruiRekomendasi } from "@/lib/perbarui";
import { dataDiriDariPengguna, muatanDataDiri, type IsianDataDiri } from "@/lib/profil";
import type { Pengguna } from "@/lib/types";
import { IsianDomisili } from "./IsianDomisili";
import { pesanGalat } from "./state";
import { Kartu, Masukan, Medan, Tombol } from "./ui";

/** Data diri dosen. Kolomnya sama dengan profil mahasiswa dan dipakai untuk syarat kewarganegaraan, domisili, dan kampus. */
export function KartuDataDiri({ saya }: { saya: Pengguna }) {
  const f = useForm<IsianDataDiri>({ values: dataDiriDariPengguna(saya), resetOptions: { keepDirtyValues: true } });
  const [tersimpanPada, setTersimpanPada] = useState<string | null>(null);
  const simpan = useAksi((v: IsianDataDiri) => kirim("/me/profil", "PUT", muatanDataDiri(v)), kunci.saya);
  const perbarui = usePerbaruiRekomendasi();

  async function kirimForm(v: IsianDataDiri) {
    setTersimpanPada(null);
    try {
      await simpan.mutateAsync(v);
    } catch {
      return; // galat ditampilkan dari simpan.error
    }
    f.reset(v);
    void perbarui();
    setTersimpanPada(new Date().toLocaleTimeString("id-ID", { hour: "2-digit", minute: "2-digit" }));
  }

  return (
    <form onSubmit={f.handleSubmit(kirimForm)} noValidate aria-label="Data diri">
      <Kartu className="space-y-5">
        <div>
          <h2 className="text-lg font-bold text-navy">Data diri</h2>
          <p className="mt-1 text-sm text-ink">
            Dipakai memeriksa syarat kewarganegaraan, domisili, dan kampus pada beasiswa. Nama tidak dikirim ke layanan AI.
          </p>
        </div>
        <div className="grid gap-4 sm:grid-cols-2">
          <Medan label="Nama lengkap" galat={f.formState.errors.nama?.message}>
            <Masukan {...f.register("nama", { validate: (v) => v.trim() !== "" || "Nama lengkap wajib diisi." })} />
          </Medan>
          <Medan label="Kampus" wajib={false}>
            <Masukan {...f.register("kampus")} />
          </Medan>
          <Medan label="Kewarganegaraan" wajib bantuan="Contoh: Indonesia.">
            <Masukan {...f.register("kewarganegaraan")} />
          </Medan>
        </div>
        <IsianDomisili formulir={f} />
        {simpan.error != null && (
          <p role="alert" className="rounded-lg bg-danger-soft px-3 py-2 text-sm text-danger-ink">
            {pesanGalat(simpan.error).pesan}
          </p>
        )}
        <div className="flex flex-wrap items-center gap-3">
          <Tombol type="submit" disabled={f.formState.isSubmitting}>
            {f.formState.isSubmitting ? "Menyimpan" : "Simpan data diri"}
          </Tombol>
          {tersimpanPada && (
            <span role="status" className="text-sm text-ok">
              Tersimpan pukul {tersimpanPada}.
            </span>
          )}
        </div>
      </Kartu>
    </form>
  );
}
