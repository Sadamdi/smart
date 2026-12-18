import { z } from "zod";
import type { ProfilDosen } from "./types";

/** Panjang nomor identitas dosen. NIDN 10 digit, NUPTK 16 digit. */
export const PANJANG_IDENTITAS = { nidn: 10, nuptk: 16 } as const;
export type JenisIdentitas = keyof typeof PANJANG_IDENTITAS;

export const JABATAN_FUNGSIONAL = ["Tenaga Pengajar", "Asisten Ahli", "Lektor", "Lektor Kepala", "Profesor"] as const;
export const PENDIDIKAN_TERAKHIR = ["S1", "S2", "S3"] as const;
export const JENJANG_TARGET = [
  { nilai: "S2", label: "S2" },
  { nilai: "S3", label: "S3" },
  { nilai: "pascadoktoral", label: "Pascadoktoral" },
] as const;
export const MAKS_MINAT = 10;

/** Format 0000-0000-0000-000X dengan digit pemeriksa ISO 7064 MOD 11-2, sama dengan pemeriksaan di backend. */
export function orcidSah(orcid: string): boolean {
  const v = orcid.trim().toUpperCase();
  if (!/^\d{4}-\d{4}-\d{4}-\d{3}[\dX]$/.test(v)) return false;
  const angka = v.replaceAll("-", "");
  let total = 0;
  for (const c of angka.slice(0, -1)) total = (total + Number(c)) * 2;
  const sisa = (12 - (total % 11)) % 11;
  return angka.at(-1) === (sisa === 10 ? "X" : String(sisa));
}

/** Memecah isian minat riset (dipisah koma atau baris baru) menjadi daftar tanpa butir ganda. */
export function pecahMinat(teks: string): string[] {
  const hasil: string[] = [];
  const sudah = new Set<string>();
  for (const b of teks.split(/[,\n]/)) {
    const v = b.trim().replace(/\s+/g, " ");
    if (!v || sudah.has(v.toLowerCase())) continue;
    sudah.add(v.toLowerCase());
    hasil.push(v);
  }
  return hasil;
}

export const skemaProfilDosen = z
  .object({
    jenis_identitas: z.enum(["nidn", "nuptk"]),
    nomor_identitas: z.string().trim().min(1, "Nomor identitas wajib diisi"),
    jabatan_fungsional: z.string(),
    pendidikan_terakhir: z.string(),
    bidang_ilmu: z.string().trim().max(120, "Bidang ilmu paling panjang 120 karakter"),
    minat_riset: z.string(),
    jenjang_target: z.string(),
    orcid: z.string().trim(),
  })
  .superRefine((v, ctx) => {
    const nomor = v.nomor_identitas.replace(/\s/g, "");
    const panjang = PANJANG_IDENTITAS[v.jenis_identitas];
    if (nomor && (!/^\d+$/.test(nomor) || nomor.length !== panjang)) {
      ctx.addIssue({ code: "custom", path: ["nomor_identitas"], message: `${v.jenis_identitas.toUpperCase()} harus terdiri dari ${panjang} digit angka` });
    }
    const minat = pecahMinat(v.minat_riset);
    if (minat.length > MAKS_MINAT) {
      ctx.addIssue({ code: "custom", path: ["minat_riset"], message: `Minat riset paling banyak ${MAKS_MINAT} butir` });
    }
    if (minat.some((m) => m.length > 80)) {
      ctx.addIssue({ code: "custom", path: ["minat_riset"], message: "Setiap minat riset paling panjang 80 karakter" });
    }
    if (v.orcid && !orcidSah(v.orcid)) {
      ctx.addIssue({ code: "custom", path: ["orcid"], message: "ORCID tidak sah. Gunakan format 0000-0000-0000-000X" });
    }
  });
export type IsianProfilDosen = z.infer<typeof skemaProfilDosen>;

const kosongJadiNull = (v: string) => (v.trim() === "" ? null : v.trim());

/** Mengubah isian formulir menjadi muatan PUT /me/dosen. */
export function muatanProfilDosen(v: IsianProfilDosen) {
  const minat = pecahMinat(v.minat_riset);
  return {
    jenis_identitas: v.jenis_identitas,
    nomor_identitas: v.nomor_identitas.replace(/\s/g, ""),
    jabatan_fungsional: kosongJadiNull(v.jabatan_fungsional),
    pendidikan_terakhir: kosongJadiNull(v.pendidikan_terakhir),
    bidang_ilmu: kosongJadiNull(v.bidang_ilmu),
    minat_riset: minat.length ? minat : null,
    jenjang_target: kosongJadiNull(v.jenjang_target),
    orcid: v.orcid ? v.orcid.trim().toUpperCase() : null,
  };
}

/** Nilai awal formulir dari profil yang tersimpan. */
export function isianDariProfil(p: ProfilDosen | null | undefined): IsianProfilDosen {
  return {
    jenis_identitas: p?.jenis_identitas === "nuptk" ? "nuptk" : "nidn",
    nomor_identitas: p?.nomor_identitas ?? "",
    jabatan_fungsional: p?.jabatan_fungsional ?? "",
    pendidikan_terakhir: p?.pendidikan_terakhir ?? "",
    bidang_ilmu: p?.bidang_ilmu ?? "",
    minat_riset: (p?.minat_riset ?? []).join(", "),
    jenjang_target: p?.jenjang_target ?? "",
    orcid: p?.orcid ?? "",
  };
}

/** Kolom yang dipakai untuk rekomendasi dosen, dengan label untuk ditampilkan bila masih kosong. */
const KOLOM_PENTING: { kunci: keyof ProfilDosen; label: string }[] = [
  { kunci: "nomor_identitas", label: "NIDN atau NUPTK" },
  { kunci: "bidang_ilmu", label: "Bidang ilmu" },
  { kunci: "minat_riset", label: "Minat riset" },
  { kunci: "jenjang_target", label: "Jenjang target" },
  { kunci: "pendidikan_terakhir", label: "Pendidikan terakhir" },
];

/** Kelengkapan profil dosen sebagai bilangan 0-100 dan daftar kolom yang masih kosong. */
export function kelengkapanDosen(p: ProfilDosen | null | undefined) {
  const kurang = KOLOM_PENTING.filter(({ kunci }) => {
    const v = p?.[kunci];
    return v == null || v === "" || (Array.isArray(v) && v.length === 0);
  }).map((k) => k.label);
  const nilai = Math.round(((KOLOM_PENTING.length - kurang.length) / KOLOM_PENTING.length) * 100);
  return { nilai, kurang };
}
