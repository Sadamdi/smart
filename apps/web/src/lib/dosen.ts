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
export const MAKS_NEGARA = 5;
export const STATUS_KEPEGAWAIAN = [
  { nilai: "tetap_pns", label: "Dosen tetap PNS" },
  { nilai: "tetap_non_pns", label: "Dosen tetap non PNS" },
  { nilai: "pppk", label: "Dosen PPPK" },
  { nilai: "tidak_tetap", label: "Dosen tidak tetap" },
] as const;
export const JENIS_KAMPUS = [
  { nilai: "negeri", label: "Negeri" },
  { nilai: "swasta", label: "Swasta" },
] as const;
export const TUJUAN_STUDI = [
  { nilai: "dalam_negeri", label: "Dalam negeri" },
  { nilai: "luar_negeri", label: "Luar negeri" },
  { nilai: "keduanya", label: "Keduanya" },
] as const;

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

/** ID penulis OpenAlex dalam bentuk A123 dari ID atau tautan openalex.org, null bila tidak sah. Sama dengan backend. */
export function openalexBaku(teks: string): string | null {
  const m = /^(?:https?:\/\/(?:api\.)?openalex\.org\/(?:authors\/)?)?(A\d{4,12})\/?$/i.exec(teks.trim());
  return m ? m[1].toUpperCase() : null;
}

/** Host yang diterima untuk setiap tautan profil riset. Isinya tidak diambil, hanya disimpan dan ditampilkan. */
export const TAUTAN_RISET = {
  tautan_scopus: { label: "Scopus", host: ["scopus.com"], contoh: "https://www.scopus.com/authid/detail.uri?authorId=..." },
  tautan_scholar: { label: "Google Scholar", host: ["scholar.google.com", "scholar.google.co.id"], contoh: "https://scholar.google.com/citations?user=..." },
  tautan_sinta: { label: "SINTA", host: ["sinta.kemdiktisaintek.go.id", "sinta.kemdikbud.go.id"], contoh: "https://sinta.kemdiktisaintek.go.id/authors/profile/..." },
} as const;
export type KolomTautan = keyof typeof TAUTAN_RISET;

/** Tautan harus https dan berada di situs yang sesuai, sama dengan pemeriksaan di backend. */
export function tautanSah(kolom: KolomTautan, url: string): boolean {
  try {
    const u = new URL(url.trim());
    const host = u.hostname.toLowerCase();
    return u.protocol === "https:" && TAUTAN_RISET[kolom].host.some((h) => host === h || host.endsWith(`.${h}`));
  } catch {
    return false;
  }
}

/** Memecah isian berpisah koma atau baris baru menjadi daftar tanpa butir ganda. */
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
    openalex_id: z.string().trim(),
    tautan_scopus: z.string().trim(),
    tautan_scholar: z.string().trim(),
    tautan_sinta: z.string().trim(),
    tanggal_lahir: z.string(),
    status_kepegawaian: z.string(),
    tahun_mulai_mengabdi: z.string().trim(),
    jenis_kampus: z.string(),
    ipk_terakhir: z.string().trim(),
    toefl: z.string().trim(),
    ielts: z.string().trim(),
    tujuan_studi: z.string(),
    negara_tujuan: z.string(),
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
    if (v.openalex_id && !openalexBaku(v.openalex_id)) {
      ctx.addIssue({ code: "custom", path: ["openalex_id"], message: "ID OpenAlex tidak sah. Contoh: A5023888391" });
    }
    for (const kolom of Object.keys(TAUTAN_RISET) as KolomTautan[]) {
      if (v[kolom] && !tautanSah(kolom, v[kolom])) {
        const label = TAUTAN_RISET[kolom].label;
        ctx.addIssue({ code: "custom", path: [kolom], message: `Tautan ${label} harus alamat https di situs ${label}` });
      }
    }
    const tahunIni = new Date().getFullYear();
    const tahun = angka(v.tahun_mulai_mengabdi);
    if (tahun !== null && (!Number.isInteger(tahun) || tahun < 1950 || tahun > tahunIni)) {
      ctx.addIssue({ code: "custom", path: ["tahun_mulai_mengabdi"], message: `Tahun mulai mengabdi antara 1950 dan ${tahunIni}` });
    }
    const ipk = angka(v.ipk_terakhir);
    if (ipk !== null && (Number.isNaN(ipk) || ipk < 0 || ipk > 4)) {
      ctx.addIssue({ code: "custom", path: ["ipk_terakhir"], message: "IPK antara 0 dan 4" });
    }
    const toefl = angka(v.toefl);
    if (toefl !== null && (Number.isNaN(toefl) || toefl < 0 || toefl > 677)) {
      ctx.addIssue({ code: "custom", path: ["toefl"], message: "Skor TOEFL antara 0 dan 677" });
    }
    const ielts = angka(v.ielts);
    if (ielts !== null && (Number.isNaN(ielts) || ielts < 0 || ielts > 9)) {
      ctx.addIssue({ code: "custom", path: ["ielts"], message: "Skor IELTS antara 0 dan 9" });
    }
    if (v.tanggal_lahir) {
      const lahir = new Date(v.tanggal_lahir);
      if (Number.isNaN(lahir.getTime()) || lahir.getFullYear() < 1930 || lahir > new Date()) {
        ctx.addIssue({ code: "custom", path: ["tanggal_lahir"], message: "Tanggal lahir tidak masuk akal" });
      }
    }
    if (pecahMinat(v.negara_tujuan).length > MAKS_NEGARA) {
      ctx.addIssue({ code: "custom", path: ["negara_tujuan"], message: `Negara tujuan paling banyak ${MAKS_NEGARA}` });
    }
  });
export type IsianProfilDosen = z.infer<typeof skemaProfilDosen>;

const kosongJadiNull = (v: string) => (v.trim() === "" ? null : v.trim());
function angka(v: string): number | null {
  return v.trim() === "" ? null : Number(v.trim().replace(",", "."));
}
const teks = (v: unknown) => (v == null ? "" : String(v));

/** Mengubah isian formulir menjadi muatan PUT /me/dosen. */
export function muatanProfilDosen(v: IsianProfilDosen) {
  const minat = pecahMinat(v.minat_riset);
  const negara = pecahMinat(v.negara_tujuan);
  const bahasa: Record<string, number> = {};
  const toefl = angka(v.toefl);
  const ielts = angka(v.ielts);
  if (toefl !== null) bahasa.toefl = toefl;
  if (ielts !== null) bahasa.ielts = ielts;
  return {
    jenis_identitas: v.jenis_identitas,
    nomor_identitas: v.nomor_identitas.replace(/\s/g, ""),
    jabatan_fungsional: kosongJadiNull(v.jabatan_fungsional),
    pendidikan_terakhir: kosongJadiNull(v.pendidikan_terakhir),
    bidang_ilmu: kosongJadiNull(v.bidang_ilmu),
    minat_riset: minat.length ? minat : null,
    jenjang_target: kosongJadiNull(v.jenjang_target),
    orcid: v.orcid ? v.orcid.trim().toUpperCase() : null,
    openalex_id: v.openalex_id ? openalexBaku(v.openalex_id) : null,
    tautan_scopus: kosongJadiNull(v.tautan_scopus),
    tautan_scholar: kosongJadiNull(v.tautan_scholar),
    tautan_sinta: kosongJadiNull(v.tautan_sinta),
    tanggal_lahir: kosongJadiNull(v.tanggal_lahir),
    status_kepegawaian: kosongJadiNull(v.status_kepegawaian),
    tahun_mulai_mengabdi: angka(v.tahun_mulai_mengabdi),
    jenis_kampus: kosongJadiNull(v.jenis_kampus),
    ipk_terakhir: angka(v.ipk_terakhir),
    skor_bahasa: Object.keys(bahasa).length ? bahasa : null,
    tujuan_studi: kosongJadiNull(v.tujuan_studi),
    // negara tujuan hanya berarti bila tujuan studi mencakup luar negeri
    negara_tujuan: v.tujuan_studi !== "dalam_negeri" && negara.length ? negara : null,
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
    openalex_id: p?.openalex_id ?? "",
    tautan_scopus: p?.tautan_scopus ?? "",
    tautan_scholar: p?.tautan_scholar ?? "",
    tautan_sinta: p?.tautan_sinta ?? "",
    tanggal_lahir: p?.tanggal_lahir ?? "",
    status_kepegawaian: p?.status_kepegawaian ?? "",
    tahun_mulai_mengabdi: teks(p?.tahun_mulai_mengabdi),
    jenis_kampus: p?.jenis_kampus ?? "",
    ipk_terakhir: teks(p?.ipk_terakhir),
    toefl: teks(p?.skor_bahasa?.toefl),
    ielts: teks(p?.skor_bahasa?.ielts),
    tujuan_studi: p?.tujuan_studi ?? "",
    negara_tujuan: (p?.negara_tujuan ?? []).join(", "),
  };
}

/** Kolom yang dipakai untuk rekomendasi dosen, dengan label untuk ditampilkan bila masih kosong. */
const KOLOM_PENTING: { kunci: keyof ProfilDosen; label: string }[] = [
  { kunci: "nomor_identitas", label: "NIDN atau NUPTK" },
  { kunci: "bidang_ilmu", label: "Bidang ilmu" },
  { kunci: "minat_riset", label: "Minat riset" },
  { kunci: "jenjang_target", label: "Jenjang target" },
  { kunci: "pendidikan_terakhir", label: "Pendidikan terakhir" },
  { kunci: "tanggal_lahir", label: "Tanggal lahir" },
  { kunci: "status_kepegawaian", label: "Status kepegawaian" },
  { kunci: "ipk_terakhir", label: "IPK terakhir" },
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
