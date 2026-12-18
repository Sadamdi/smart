import { describe, expect, it } from "vitest";
import { aktifKah, GRUP_ADMIN, GRUP_MAHASISWA, judulHalaman } from "./navigasi";

describe("navigasi", () => {
  it("mengelompokkan menu mahasiswa tanpa tautan ganda", () => {
    expect(GRUP_MAHASISWA.map((g) => g.judul)).toEqual(["Utama", "Beasiswa", "Persiapan", "Bantuan", "Akun"]);
    const semua = GRUP_MAHASISWA.flatMap((g) => g.butir.map((m) => m.href));
    expect(new Set(semua).size).toBe(semua.length);
    expect(semua).toContain("/rekomendasi");
    for (const g of GRUP_MAHASISWA) expect(g.butir.length).toBeGreaterThan(0);
  });

  it("menandai akar hanya pada jalur yang sama persis", () => {
    expect(aktifKah("/", "/")).toBe(true);
    expect(aktifKah("/jelajah", "/")).toBe(false);
    expect(aktifKah("/admin/antrean", "/admin")).toBe(false);
    expect(aktifKah("/beasiswa/abc", "/beasiswa")).toBe(true);
    expect(aktifKah("/jelajahi", "/jelajah")).toBe(false);
  });

  it("memberi judul halaman untuk jejak navigasi", () => {
    expect(judulHalaman("/", false)).toBe("Beranda");
    expect(judulHalaman("/rekomendasi", false)).toBe("Rekomendasi");
    expect(judulHalaman("/admin/sumber", true)).toBe("Kelola Sumber");
    expect(judulHalaman("/pengaturan", false)).toBe("Pengaturan");
    expect(judulHalaman("/tidak-ada", false)).toBeNull();
    expect(GRUP_ADMIN[0].butir[0].href).toBe("/admin");
  });
});
