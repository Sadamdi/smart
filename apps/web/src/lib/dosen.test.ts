import { describe, expect, it } from "vitest";
import { isianDariProfil, kelengkapanDosen, muatanProfilDosen, openalexBaku, orcidSah, pecahMinat, skemaProfilDosen, tautanSah } from "./dosen";

const dasar = {
  jenis_identitas: "nidn" as const,
  nomor_identitas: "0012345678",
  jabatan_fungsional: "",
  pendidikan_terakhir: "S2",
  bidang_ilmu: "Informatika",
  minat_riset: "sistem rekomendasi, pemrosesan bahasa alami",
  jenjang_target: "S3",
  orcid: "",
  openalex_id: "",
  tautan_scopus: "",
  tautan_scholar: "",
  tautan_sinta: "",
  tanggal_lahir: "",
  status_kepegawaian: "",
  tahun_mulai_mengabdi: "",
  jenis_kampus: "",
  ipk_terakhir: "",
  toefl: "",
  ielts: "",
  tujuan_studi: "",
  negara_tujuan: "",
};

describe("orcidSah", () => {
  it("menerima ORCID dengan digit pemeriksa yang benar", () => {
    expect(orcidSah("0000-0002-1825-0097")).toBe(true);
    expect(orcidSah("0000-0002-1825-002x")).toBe(true);
  });
  it("menolak digit pemeriksa salah atau format lain", () => {
    expect(orcidSah("0000-0002-1825-0098")).toBe(false);
    expect(orcidSah("0000000218250097")).toBe(false);
    expect(orcidSah("")).toBe(false);
  });
});

describe("pecahMinat", () => {
  it("memisah koma dan baris baru serta membuang butir ganda", () => {
    expect(pecahMinat("NLP,  sistem   rekomendasi\nnlp, , visi komputer")).toEqual(["NLP", "sistem rekomendasi", "visi komputer"]);
  });
});

describe("skemaProfilDosen", () => {
  it("menerima isian yang sah", () => {
    expect(skemaProfilDosen.safeParse(dasar).success).toBe(true);
  });
  it("memeriksa panjang nomor sesuai jenis identitas", () => {
    const r = skemaProfilDosen.safeParse({ ...dasar, jenis_identitas: "nuptk" });
    expect(r.success).toBe(false);
    expect(r.error?.issues[0].message).toBe("NUPTK harus terdiri dari 16 digit angka");
    expect(skemaProfilDosen.safeParse({ ...dasar, jenis_identitas: "nuptk", nomor_identitas: "1234 5678 9012 3456" }).success).toBe(true);
  });
  it("membatasi minat riset dan memeriksa ORCID", () => {
    const sebelas = Array.from({ length: 11 }, (_, i) => `minat ${i}`).join(",");
    expect(skemaProfilDosen.safeParse({ ...dasar, minat_riset: sebelas }).success).toBe(false);
    expect(skemaProfilDosen.safeParse({ ...dasar, orcid: "0000-0002-1825-0098" }).success).toBe(false);
  });
});

describe("muatanProfilDosen", () => {
  it("mengubah kolom kosong menjadi null dan merapikan nomor", () => {
    expect(muatanProfilDosen({ ...dasar, nomor_identitas: "00 1234 5678", orcid: "0000-0002-1825-002x" })).toEqual({
      jenis_identitas: "nidn",
      nomor_identitas: "0012345678",
      jabatan_fungsional: null,
      pendidikan_terakhir: "S2",
      bidang_ilmu: "Informatika",
      minat_riset: ["sistem rekomendasi", "pemrosesan bahasa alami"],
      jenjang_target: "S3",
      orcid: "0000-0002-1825-002X",
      openalex_id: null,
      tautan_scopus: null,
      tautan_scholar: null,
      tautan_sinta: null,
      tanggal_lahir: null,
      status_kepegawaian: null,
      tahun_mulai_mengabdi: null,
      jenis_kampus: null,
      ipk_terakhir: null,
      skor_bahasa: null,
      tujuan_studi: null,
      negara_tujuan: null,
    });
  });
  it("mengirim kolom syarat beasiswa sebagai angka dan daftar", () => {
    const m = muatanProfilDosen({
      ...dasar,
      tanggal_lahir: "1990-05-17",
      status_kepegawaian: "tetap_non_pns",
      tahun_mulai_mengabdi: "2018",
      ipk_terakhir: "3,70",
      toefl: "550",
      ielts: "",
      tujuan_studi: "luar_negeri",
      negara_tujuan: "Jepang, Belanda, jepang",
    });
    expect(m).toMatchObject({
      tanggal_lahir: "1990-05-17",
      status_kepegawaian: "tetap_non_pns",
      tahun_mulai_mengabdi: 2018,
      ipk_terakhir: 3.7,
      skor_bahasa: { toefl: 550 },
      negara_tujuan: ["Jepang", "Belanda"],
    });
    expect(muatanProfilDosen({ ...dasar, tujuan_studi: "dalam_negeri", negara_tujuan: "Jepang" }).negara_tujuan).toBeNull();
  });
  it("menolak tahun mengabdi, IPK, dan skor bahasa di luar rentang", () => {
    const r = skemaProfilDosen.safeParse({ ...dasar, tahun_mulai_mengabdi: "3000", ipk_terakhir: "4,5", toefl: "800", ielts: "10" });
    expect(r.success).toBe(false);
    const jalur = r.success ? [] : r.error.issues.map((i) => i.path[0]);
    expect(jalur).toEqual(expect.arrayContaining(["tahun_mulai_mengabdi", "ipk_terakhir", "toefl", "ielts"]));
  });
  it("mengisi formulir dari profil tersimpan", () => {
    const isian = isianDariProfil({ id: "p", jenis_identitas: "nuptk", nomor_identitas: "1234567890123456", minat_riset: ["a", "b"], asal: "mandiri" });
    expect(isian.jenis_identitas).toBe("nuptk");
    expect(isian.minat_riset).toBe("a, b");
    expect(isianDariProfil(null).jenis_identitas).toBe("nidn");
  });
});

describe("kelengkapanDosen", () => {
  it("menghitung kolom penting yang masih kosong", () => {
    expect(kelengkapanDosen(null)).toEqual({
      nilai: 0,
      kurang: ["NIDN atau NUPTK", "Bidang ilmu", "Minat riset", "Jenjang target", "Pendidikan terakhir", "Tanggal lahir", "Status kepegawaian", "IPK terakhir"],
    });
    const k = kelengkapanDosen({ id: "p", jenis_identitas: "nidn", nomor_identitas: "0012345678", bidang_ilmu: "Informatika", minat_riset: [], asal: "mandiri" });
    expect(k).toEqual({ nilai: 25, kurang: ["Minat riset", "Jenjang target", "Pendidikan terakhir", "Tanggal lahir", "Status kepegawaian", "IPK terakhir"] });
  });
});

describe("publikasi dan profil riset", () => {
  it("membakukan ID OpenAlex dari ID atau tautan", () => {
    expect(openalexBaku("A5023888391")).toBe("A5023888391");
    expect(openalexBaku("https://openalex.org/authors/a5023888391")).toBe("A5023888391");
    expect(openalexBaku("bukan id")).toBeNull();
  });

  it("menerima tautan https di situs yang sesuai saja", () => {
    expect(tautanSah("tautan_scopus", "https://www.scopus.com/authid/detail.uri?authorId=1")).toBe(true);
    expect(tautanSah("tautan_scholar", "https://scholar.google.co.id/citations?user=abc")).toBe(true);
    expect(tautanSah("tautan_sinta", "https://sinta.kemdiktisaintek.go.id/authors/profile/1")).toBe(true);
    expect(tautanSah("tautan_scopus", "http://www.scopus.com/x")).toBe(false);
    expect(tautanSah("tautan_scholar", "https://scholar.google.com.evil.example/x")).toBe(false);
    expect(tautanSah("tautan_sinta", "bukan tautan")).toBe(false);
  });

  it("menolak tautan yang salah situs dan mengirim ID OpenAlex baku", () => {
    const salah = skemaProfilDosen.safeParse({ ...dasar, tautan_scopus: "https://contoh.com/x" });
    expect(salah.success).toBe(false);
    const v = skemaProfilDosen.parse({ ...dasar, openalex_id: "https://openalex.org/A5023888391", tautan_sinta: "https://sinta.kemdiktisaintek.go.id/authors/profile/1" });
    const m = muatanProfilDosen(v);
    expect(m.openalex_id).toBe("A5023888391");
    expect(m.tautan_sinta).toBe("https://sinta.kemdiktisaintek.go.id/authors/profile/1");
    expect(m.tautan_scopus).toBeNull();
  });
});
