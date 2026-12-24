import { describe, expect, it } from "vitest";
import { labelSisa, labelTautan, sisaHari, tanggalIndo } from "./format";
import { galatProfil, isianDariPengguna, kelengkapanProfil, muatanProfil } from "./profil";
import { isianSyarat, muatanPerbaikan } from "./validasi";
import type { Pengguna } from "./types";

const pengguna: Pengguna = { id: "1", email: "a@b.id", peran: "mahasiswa", nama: "Uji Coba", preferensi_notifikasi: {} };

describe("format", () => {
  it("tombol tautan jujur tentang tujuannya", () => {
    expect(labelTautan("beasiswa")).toEqual({ tombol: "Buka laman resmi", catatan: null });
    expect(labelTautan(undefined).tombol).toBe("Buka laman resmi");
    expect(labelTautan("informasi").tombol).toBe("Buka laman informasi");
    expect(labelTautan("situs").catatan).toContain("belum ditemukan");
  });
  it("memformat tanggal Indonesia", () => {
    expect(tanggalIndo("2026-12-08")).toBe("8 Desember 2026");
    expect(tanggalIndo(null)).toBe("-");
  });
  it("menghitung sisa hari", () => {
    const hariIni = new Date(2026, 10, 3);
    expect(sisaHari("2026-11-10", hariIni)).toBe(7);
    expect(sisaHari("2026-11-01", hariIni)).toBe(-2);
    expect(labelSisa(undefined)).toBe("Cek laman resmi");
  });
});

describe("profil", () => {
  it("menghitung kelengkapan dan kolom kosong", () => {
    const k = kelengkapanProfil(pengguna);
    expect(k.nilai).toBe(0);
    expect(k.kosong).toContain("IPK");
    const sebagian = kelengkapanProfil({ ...pengguna, ipk: "3.50", kampus: "UIN", minat: ["riset"] });
    expect(sebagian.nilai).toBeGreaterThan(0);
    expect(sebagian.kosong).not.toContain("IPK");
  });
  it("menyusun muatan: kolom kosong menjadi null, angka menjadi number", () => {
    const i = { ...isianDariPengguna(pengguna), ipk: "3,5", semester: "5", minat: "riset, teknologi", toefl: "550" };
    const m = muatanProfil(i);
    expect(m.ipk).toBe(3.5);
    expect(m.semester).toBe(5);
    expect(m.minat).toEqual(["riset", "teknologi"]);
    expect(m.skor_bahasa).toEqual({ toefl: 550 });
    expect(m.kampus).toBeNull();
  });
});

describe("domisili terstruktur", () => {
  it("negara bawaan Indonesia dan provinsi dikirim hanya untuk Indonesia", () => {
    const dasar = isianDariPengguna(pengguna);
    expect(dasar.negara_domisili).toBe("Indonesia");
    const id = muatanProfil({ ...dasar, provinsi_domisili: "Jawa Timur", kota_domisili: "Malang" });
    expect([id.negara_domisili, id.provinsi_domisili, id.kota_domisili]).toEqual(["Indonesia", "Jawa Timur", "Malang"]);
    const luar = muatanProfil({ ...dasar, negara_domisili: "Malaysia", provinsi_domisili: "Jawa Timur", kota_domisili: "Kuala Lumpur" });
    expect([luar.negara_domisili, luar.provinsi_domisili]).toEqual(["Malaysia", null]);
  });
  it("memvalidasi rentang dengan pesan Indonesia", () => {
    const dasar = isianDariPengguna(pengguna);
    expect(galatProfil(dasar)).toEqual({});
    const g = galatProfil({ ...dasar, ipk: "4,5", semester: "0", ielts: "10", nama: " " });
    expect(g.ipk).toMatch(/IPK/);
    expect(g.semester).toMatch(/Semester/);
    expect(g.ielts).toMatch(/IELTS/);
    expect(g.nama).toMatch(/wajib/);
  });
});

describe("validasi admin", () => {
  const dasar = { nama: "Beasiswa", penyelenggara: "", negara: "", jenjang: ["S1"], tenggat: "2026-12-01", tautan_resmi: "https://x.id", manfaat: "", persyaratan: [], berkas: "KTP\n\nCV" };
  it("menyusun muatan perbaikan", () => {
    const m = muatanPerbaikan(dasar);
    expect(m.berkas_wajib).toEqual(["KTP", "CV"]);
    expect(m.penyelenggara).toBeNull();
  });
  const syarat = (jenis: string, nilai: string) => muatanPerbaikan({ ...dasar, persyaratan: [{ jenis, nilai, dapat_dikejar: false }] }).persyaratan[0].nilai_batas;
  it("mengubah isian syarat menjadi bentuk yang dibaca mesin rekomendasi", () => {
    expect(syarat("ipk_minimum", "3,25")).toEqual({ nilai: 3.25 });
    expect(syarat("jenjang", "s1, S2")).toEqual({ nilai: ["S1", "S2"] });
    expect(syarat("domisili", "Malang")).toEqual({ nilai: ["Malang"] });
    expect(syarat("sertifikat_bahasa", "ielts 6.5")).toEqual({ jenis: "ielts", nilai: 6.5 });
    expect(syarat("lainnya", "Aktif organisasi")).toEqual({ teks: "Aktif organisasi" });
  });
  it("menolak isian syarat yang salah dengan pesan yang bisa ditindaklanjuti", () => {
    expect(() => syarat("ipk_minimum", "tiga")).toThrow(/angka/);
    expect(() => syarat("ipk_minimum", "5")).toThrow(/sampai 4/);
    expect(() => syarat("semester_minimum", "2.5")).toThrow(/bulat/);
    expect(() => syarat("jenjang", "S9")).toThrow(/Jenjang hanya boleh/);
    expect(() => syarat("domisili", " ")).toThrow(/hapus barisnya/);
  });
  it("syarat dari server yang tidak disentuh dikirim kembali apa adanya", () => {
    const batas = { nilai: ["Canada", "Israel, Gaza"], catatan: "asli" };
    const isi = isianSyarat({ jenis: "kewarganegaraan", nilai_batas: batas, dapat_dikejar: true });
    expect(muatanPerbaikan({ ...dasar, persyaratan: [isi] }).persyaratan[0]).toEqual({ jenis: "kewarganegaraan", nilai_batas: batas, dapat_dikejar: true });
    expect(isianSyarat({ jenis: "sertifikat_bahasa", nilai_batas: { jenis: "toefl", nilai: 500 }, dapat_dikejar: true }).nilai).toBe("toefl 500");
  });
  it("mewajibkan nama", () => {
    expect(() => muatanPerbaikan({ ...dasar, nama: " " })).toThrow(/Nama/);
  });
});
