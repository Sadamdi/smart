"use client";
import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { JABATAN_FUNGSIONAL, JENJANG_TARGET, PENDIDIKAN_TERAKHIR } from "@/lib/dosen";
import { isianDosen, muatanDosen, skemaDosen, type DosenInstansi, type IsianDosen } from "@/lib/instansi";
import type { z } from "zod";
import { Lembar } from "./Lembar";
import { pesanGalat } from "./state";
import { Masukan, Medan, Pilihan, Tombol } from "./ui";

/** Tambah atau perbaiki satu dosen tanpa menyiapkan berkas. */
export function LembarDosen({ dosen, simpan, tutup }: { dosen?: DosenInstansi; simpan: (isi: unknown) => Promise<unknown>; tutup: () => void }) {
  const [galat, setGalat] = useState<string | null>(null);
  const f = useForm<IsianDosen, unknown, z.output<typeof skemaDosen>>({ resolver: zodResolver(skemaDosen), defaultValues: isianDosen(dosen) });
  const e = f.formState.errors;
  return (
    <Lembar judul={dosen ? "Ubah data dosen" : "Tambah dosen"} tutup={tutup} lebar="sm:max-w-2xl">
      <form
        noValidate
        className="space-y-4"
        onSubmit={f.handleSubmit(async (v) => {
          setGalat(null);
          try {
            await simpan(muatanDosen(v));
            tutup();
          } catch (x) {
            setGalat(pesanGalat(x).pesan);
          }
        })}
      >
        <div className="grid gap-4 sm:grid-cols-2">
          <Medan label="Nama lengkap dan gelar" galat={e.nama?.message}>
            <Masukan autoComplete="off" {...f.register("nama")} />
          </Medan>
          <Medan label="NIDN atau NUPTK" galat={e.nidn_atau_nuptk?.message} bantuan="NIDN 10 digit atau NUPTK 16 digit">
            <Masukan inputMode="numeric" autoComplete="off" {...f.register("nidn_atau_nuptk")} />
          </Medan>
          <Medan label="Email" wajib={false} galat={e.email?.message}>
            <Masukan type="email" autoComplete="off" {...f.register("email")} />
          </Medan>
          <Medan label="Program studi" wajib={false}>
            <Masukan autoComplete="off" {...f.register("program_studi")} />
          </Medan>
          <Medan label="Jabatan fungsional" wajib={false}>
            <Pilihan {...f.register("jabatan_fungsional")}>
              <option value="">Belum diisi</option>
              {JABATAN_FUNGSIONAL.map((j) => (
                <option key={j}>{j}</option>
              ))}
            </Pilihan>
          </Medan>
          <Medan label="Pendidikan terakhir" wajib={false}>
            <Pilihan {...f.register("pendidikan_terakhir")}>
              <option value="">Belum diisi</option>
              {PENDIDIKAN_TERAKHIR.map((j) => (
                <option key={j}>{j}</option>
              ))}
            </Pilihan>
          </Medan>
          <Medan label="Bidang ilmu" wajib={false}>
            <Masukan autoComplete="off" {...f.register("bidang_ilmu")} />
          </Medan>
          <Medan label="Jenjang target" wajib={false}>
            <Pilihan {...f.register("jenjang_target")}>
              <option value="">Belum diisi</option>
              {JENJANG_TARGET.map((j) => (
                <option key={j.nilai} value={j.nilai}>
                  {j.label}
                </option>
              ))}
            </Pilihan>
          </Medan>
        </div>
        <Medan label="Minat riset" wajib={false} bantuan="Pisahkan dengan koma">
          <Masukan autoComplete="off" {...f.register("minat_riset")} />
        </Medan>
        {galat && (
          <p role="alert" className="text-sm text-danger">
            {galat}
          </p>
        )}
        <div className="flex gap-2">
          <Tombol type="submit" disabled={f.formState.isSubmitting}>
            {f.formState.isSubmitting ? "Menyimpan" : "Simpan"}
          </Tombol>
          <Tombol varian="hantu" onClick={tutup}>
            Batal
          </Tombol>
        </div>
      </form>
    </Lembar>
  );
}
