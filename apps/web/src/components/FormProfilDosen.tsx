"use client";
import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react";
import { useForm, useWatch } from "react-hook-form";
import { ApiError } from "@/lib/api";
import {
  isianDariProfil,
  JABATAN_FUNGSIONAL,
  JENIS_KAMPUS,
  JENJANG_TARGET,
  MAKS_MINAT,
  MAKS_NEGARA,
  muatanProfilDosen,
  PANJANG_IDENTITAS,
  PENDIDIKAN_TERAKHIR,
  pecahMinat,
  skemaProfilDosen,
  STATUS_KEPEGAWAIAN,
  TAUTAN_RISET,
  TUJUAN_STUDI,
  type IsianProfilDosen,
  type KolomTautan,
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
  // Profil dapat berubah saat formulir terbuka, misalnya IPK terisi dari dokumen: isian yang belum disentuh mengikuti
  // data terbaru agar tidak tertimpa nilai lama saat disimpan.
  const f = useForm<IsianProfilDosen>({ resolver: zodResolver(skemaProfilDosen), values: isianDariProfil(profil), resetOptions: { keepDirtyValues: true } });
  const e = f.formState.errors;
  const jenis = useWatch({ control: f.control, name: "jenis_identitas" });
  const minat = pecahMinat(useWatch({ control: f.control, name: "minat_riset" }) ?? "");
  const tujuan = useWatch({ control: f.control, name: "tujuan_studi" });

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
      </Kartu>

      <Kartu className="space-y-5">
        <div>
          <h2 className="text-lg font-bold text-navy">Publikasi dan profil riset</h2>
          <p className="mt-1 text-sm text-ink">
            Data publikasi diambil dari OpenAlex, katalog karya ilmiah terbuka, memakai ORCID atau ID OpenAlex Anda. Topik dan jumlah karya dipakai untuk
            mencari beasiswa riset yang sesuai. Tautan Scopus, Google Scholar, dan SINTA hanya disimpan dan ditampilkan, isinya tidak diambil.
          </p>
        </div>
        <div className="grid gap-5 sm:grid-cols-2">
          <Medan label="ORCID" wajib={false} galat={e.orcid?.message} bantuan="Format 0000-0000-0000-000X. Dapat dilihat di laman orcid.org milik Anda.">
            <Masukan autoComplete="off" placeholder="0000-0000-0000-0000" {...f.register("orcid")} />
          </Medan>
          <Medan
            label="ID OpenAlex"
            wajib={false}
            galat={e.openalex_id?.message}
            bantuan="Opsional. Cari nama Anda di openalex.org lalu salin ID penulis yang diawali huruf A atau tautannya."
          >
            <Masukan autoComplete="off" placeholder="Contoh: A5023888391" {...f.register("openalex_id")} />
          </Medan>
        </div>
        {(Object.keys(TAUTAN_RISET) as KolomTautan[]).map((kolom) => (
          <Medan key={kolom} label={`Tautan ${TAUTAN_RISET[kolom].label}`} wajib={false} galat={e[kolom]?.message}>
            <Masukan type="url" inputMode="url" autoComplete="off" placeholder={TAUTAN_RISET[kolom].contoh} {...f.register(kolom)} />
          </Medan>
        ))}
      </Kartu>

      <Kartu className="space-y-5">
        <div>
          <h2 className="text-lg font-bold text-navy">Syarat beasiswa</h2>
          <p className="mt-1 text-sm text-ink">
            Banyak beasiswa dosen membatasi usia, status kepegawaian, masa kerja, IPK, dan skor bahasa. Isian ini dipakai untuk memeriksa syarat
            tersebut. Kolom yang kosong ditandai sebagai belum dapat dipastikan.
          </p>
        </div>
        <div className="grid gap-5 sm:grid-cols-2">
          <Medan label="Tanggal lahir" wajib={false} galat={e.tanggal_lahir?.message}>
            <Masukan type="date" {...f.register("tanggal_lahir")} />
          </Medan>
          <Medan label="Status kepegawaian" wajib={false}>
            <Pilihan {...f.register("status_kepegawaian")}>
              <option value="">Belum dipilih</option>
              {STATUS_KEPEGAWAIAN.map((j) => (
                <option key={j.nilai} value={j.nilai}>
                  {j.label}
                </option>
              ))}
            </Pilihan>
          </Medan>
          <Medan label="Tahun mulai mengabdi" wajib={false} galat={e.tahun_mulai_mengabdi?.message} bantuan="Dipakai untuk syarat masa kerja minimum.">
            <Masukan inputMode="numeric" placeholder="Contoh: 2018" maxLength={4} {...f.register("tahun_mulai_mengabdi")} />
          </Medan>
          <Medan label="Jenis kampus asal" wajib={false}>
            <Pilihan {...f.register("jenis_kampus")}>
              <option value="">Belum dipilih</option>
              {JENIS_KAMPUS.map((j) => (
                <option key={j.nilai} value={j.nilai}>
                  {j.label}
                </option>
              ))}
            </Pilihan>
          </Medan>
          <Medan label="IPK terakhir" wajib={false} galat={e.ipk_terakhir?.message} bantuan="IPK pada jenjang pendidikan terakhir.">
            <Masukan inputMode="decimal" placeholder="Contoh: 3,70" {...f.register("ipk_terakhir")} />
          </Medan>
          <div className="grid grid-cols-2 gap-3">
            <Medan label="Skor TOEFL" wajib={false} galat={e.toefl?.message}>
              <Masukan inputMode="numeric" placeholder="Contoh: 550" {...f.register("toefl")} />
            </Medan>
            <Medan label="Skor IELTS" wajib={false} galat={e.ielts?.message}>
              <Masukan inputMode="decimal" placeholder="Contoh: 6,5" {...f.register("ielts")} />
            </Medan>
          </div>
          <Medan label="Tujuan studi" wajib={false} bantuan="Beasiswa di luar tujuan tetap tampil, tetapi diletakkan lebih bawah.">
            <Pilihan {...f.register("tujuan_studi")}>
              <option value="">Belum dipilih</option>
              {TUJUAN_STUDI.map((j) => (
                <option key={j.nilai} value={j.nilai}>
                  {j.label}
                </option>
              ))}
            </Pilihan>
          </Medan>
          {tujuan !== "dalam_negeri" && (
            <Medan
              label="Negara tujuan"
              wajib={false}
              galat={e.negara_tujuan?.message}
              bantuan={`Pisahkan dengan koma, paling banyak ${MAKS_NEGARA} negara.`}
            >
              <Masukan placeholder="Contoh: Jepang, Belanda" {...f.register("negara_tujuan")} />
            </Medan>
          )}
        </div>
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
