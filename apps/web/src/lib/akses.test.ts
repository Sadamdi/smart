import { describe, expect, it } from "vitest";
import { kodeDariPagar, suratKode, tautanKode, type KodeBaru } from "./akses";
import { isianKoreksi, ringkasHasil, susunHasil } from "./hasilBaca";

const kode: KodeBaru = {
  id: "k1",
  jenis: "undangan_admin_instansi",
  email: "rina@kampus.ac.id",
  nama: null,
  status: "aktif",
  nama_instansi: "Kampus A & B",
  dibuat_pada: null,
  kedaluwarsa_pada: null,
  kode: "ABCDE-FGHJK-LMNPQ-RSTUV",
};

describe("kode akses", () => {
  it("menaruh kode setelah tanda pagar supaya tidak terkirim ke server", () => {
    const t = new URL(tautanKode(kode.kode, "https://smart.test"));
    expect([t.pathname, t.search]).toEqual(["/kode", ""]);
    expect(kodeDariPagar(t.hash)).toBe(kode.kode);
  });
  it("menyusun surat ke email yang diundang saja", () => {
    const u = new URL(suratKode(kode, "https://smart.test/kode#X"));
    expect(decodeURIComponent(u.pathname)).toBe("rina@kampus.ac.id");
    expect(u.searchParams.get("subject")).toContain("Kampus A & B");
    expect(u.searchParams.get("body")).toContain(kode.kode);
  });
});

describe("hasil baca dokumen", () => {
  const lama = { kampus: "Kampus A", ipk: 3.8, skor_bahasa: { toefl: 547 }, keahlian: ["SQL"], alasan_gagal: "buram" };
  it("meringkas dengan label yang bisa dibaca", () => {
    expect(ringkasHasil(lama)).toEqual([
      ["Kampus", "Kampus A"],
      ["IPK", "3.8"],
      ["Skor bahasa", "TOEFL 547"],
      ["Keahlian", "SQL"],
    ]);
    expect(ringkasHasil({ jenis_identitas: "nuptk", nomor_identitas: "1" })).toEqual([["NUPTK", "1"]]);
  });
  it("mengganti, menghapus, dan mempertahankan kolom", () => {
    expect(susunHasil(lama, { ...isianKoreksi(lama), ipk: "3,9", kampus: "", ielts: "6,5" })).toEqual({ ipk: 3.9, skor_bahasa: { toefl: 547, ielts: 6.5 }, keahlian: ["SQL"] });
  });
  it("memakai kolom akademik untuk dosen", () => {
    expect(susunHasil({}, { ...isianKoreksi({}, "dosen"), minat_riset: "data, jaringan", jabatan_fungsional: "Lektor" }, "dosen")).toEqual({ minat_riset: ["data", "jaringan"], jabatan_fungsional: "Lektor" });
  });
});
