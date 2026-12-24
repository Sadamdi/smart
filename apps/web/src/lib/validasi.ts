export type IsianSyarat = {
  jenis: string;
  nilai: string;
  dapat_dikejar: boolean;
  /** Nilai dari server. Dikirim kembali apa adanya selama admin tidak mengubah isiannya. */
  asli?: { jenis: string; nilai: string; batas: Record<string, unknown> | null };
};
export type IsianValidasi = {
  nama: string;
  penyelenggara: string;
  negara: string;
  jenjang: string[];
  tenggat: string;
  tautan_resmi: string;
  manfaat: string;
  persyaratan: IsianSyarat[];
  berkas: string;
};

export const JENJANG = ["D3", "D4", "S1", "S2", "S3", "pascadoktoral"];
export const labelJenjang = (j: string) => (j === "pascadoktoral" ? "Pascadoktoral" : j);
export const ISIAN_KOSONG: IsianValidasi = { nama: "", penyelenggara: "", negara: "", jenjang: [], tenggat: "", tautan_resmi: "", manfaat: "", persyaratan: [], berkas: "" };

/** Batas wajar tiap syarat berupa angka; sama dengan pemeriksaan di server. */
export const SYARAT_ANGKA: Record<string, { maks: number; bulat: boolean; contoh: string }> = {
  ipk_minimum: { maks: 4, bulat: false, contoh: "3.25" },
  semester_minimum: { maks: 14, bulat: true, contoh: "3" },
  semester_maksimum: { maks: 14, bulat: true, contoh: "7" },
  usia_maksimum: { maks: 100, bulat: true, contoh: "35" },
  penghasilan_maksimum: { maks: 1_000_000_000, bulat: true, contoh: "4000000" },
};
export const CONTOH_SYARAT: Record<string, string> = {
  jenjang: "S1, S2",
  domisili: "Kota Malang, Kabupaten Malang",
  kewarganegaraan: "Indonesia",
};

/** Mengubah nilai batas dari server menjadi teks yang bisa disunting admin. Sertifikat bahasa memakai bentuk "ielts 6.5". */
export function isianSyarat(s: { jenis: string; nilai_batas?: Record<string, unknown> | null; dapat_dikejar: boolean }): IsianSyarat {
  const b = s.nilai_batas ?? null;
  const v = b ? (b.nilai ?? b.teks) : null;
  let nilai = Array.isArray(v) ? v.join(", ") : v == null ? "" : String(v);
  if (s.jenis === "sertifikat_bahasa") nilai = `${b?.jenis ?? "toefl"} ${nilai}`.trim();
  return { jenis: s.jenis, nilai, dapat_dikejar: s.dapat_dikejar, asli: { jenis: s.jenis, nilai, batas: b } };
}

function angka(teks: string, nama: string, maks: number, bulat: boolean) {
  const x = Number(teks.replace(",", "."));
  if (!teks || !Number.isFinite(x) || x <= 0 || x > maks || (bulat && !Number.isInteger(x))) throw new Error(`${nama} harus berupa angka${bulat ? " bulat" : ""} di atas 0 sampai ${maks.toLocaleString("id-ID")}.`);
  return x;
}

/** Mengubah isian menjadi nilai batas untuk server. Melempar Error berpesan Indonesia bila tidak valid. */
export function bacaSyarat(s: IsianSyarat, label: Record<string, string> = {}) {
  const hasil = (nilai_batas: Record<string, unknown> | null) => ({ jenis: s.jenis, nilai_batas, dapat_dikejar: s.dapat_dikejar });
  if (s.asli && s.asli.jenis === s.jenis && s.asli.nilai === s.nilai) return hasil(s.asli.batas);
  const nama = label[s.jenis] ?? s.jenis;
  const teks = s.nilai.trim();
  if (s.jenis === "sertifikat_bahasa") {
    const [tes, skor = ""] = teks.split(/\s+/);
    return hasil({ jenis: tes || "toefl", nilai: angka(skor, "Skor sertifikat bahasa", tes === "ielts" ? 9 : 1000, false) });
  }
  const a = SYARAT_ANGKA[s.jenis];
  if (a) return hasil({ nilai: angka(teks, nama, a.maks, a.bulat) });
  if (!teks) throw new Error(`Isi syarat "${nama}" atau hapus barisnya.`);
  const daftar = teks.split(",").map((x) => x.trim()).filter(Boolean);
  if (s.jenis === "jenjang") {
    const sah = daftar.map((x) => JENJANG.find((j) => j.toLowerCase() === x.toLowerCase()));
    if (sah.some((x) => !x)) throw new Error(`Jenjang hanya boleh ${JENJANG.map(labelJenjang).join(", ")}.`);
    return hasil({ nilai: sah });
  }
  if (s.jenis === "domisili") return hasil({ nilai: daftar });
  if (s.jenis === "kewarganegaraan") return hasil({ nilai: daftar.length > 1 ? daftar : daftar[0] });
  if (s.jenis === "jenis_kampus") return hasil({ nilai: teks });
  return hasil({ teks });
}

export function muatanPerbaikan(i: IsianValidasi, label?: Record<string, string>) {
  if (i.nama.trim().length < 3) throw new Error("Nama beasiswa wajib diisi, paling sedikit 3 huruf.");
  if (!/^https?:\/\/\S+\.\S+/.test(i.tautan_resmi.trim())) throw new Error("Tautan resmi wajib diisi dan diawali https:// atau http://.");
  const teks = (v: string) => (v.trim() === "" ? null : v.trim());
  return {
    nama: i.nama.trim(),
    penyelenggara: teks(i.penyelenggara),
    negara: teks(i.negara),
    jenjang: i.jenjang.length ? i.jenjang : null,
    manfaat: teks(i.manfaat),
    tenggat: teks(i.tenggat),
    tautan_resmi: i.tautan_resmi.trim(),
    persyaratan: i.persyaratan.map((s) => bacaSyarat(s, label)),
    berkas_wajib: i.berkas.split("\n").map((x) => x.trim()).filter(Boolean),
  };
}
