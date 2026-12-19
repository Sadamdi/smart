import { describe, expect, it } from "vitest";
import { aktifKah, GRUP_ADMIN, GRUP_DOSEN, GRUP_INSTANSI, GRUP_MAHASISWA, judulHalaman, modeTampilan } from "./navigasi";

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
    expect(judulHalaman("/", "mahasiswa")).toBe("Beranda");
    expect(judulHalaman("/rekomendasi", "mahasiswa")).toBe("Rekomendasi");
    expect(judulHalaman("/admin/sumber", "admin")).toBe("Kelola Sumber");
    expect(judulHalaman("/pengaturan", "mahasiswa")).toBe("Pengaturan");
    expect(judulHalaman("/tidak-ada", "mahasiswa")).toBeNull();
    expect(GRUP_ADMIN[0].butir[0].href).toBe("/admin");
  });

  it("menyusun menu dosen tanpa menu khusus mahasiswa", () => {
    const semua = GRUP_DOSEN.flatMap((g) => g.butir.map((m) => m.href));
    expect(new Set(semua).size).toBe(semua.length);
    expect(semua).toContain("/dosen/profil");
    expect(semua).toContain("/rekomendasi");
    expect(semua).not.toContain("/profil");
    expect(aktifKah("/dosen/profil", "/dosen")).toBe(false);
    expect(judulHalaman("/dosen", "dosen")).toBe("Beranda Dosen");
    expect(judulHalaman("/dosen/profil", "dosen")).toBe("Profil Akademik");
  });

  it("memilih tampilan dan menolak area yang bukan milik peran", () => {
    expect(modeTampilan("/", "mahasiswa")).toEqual({ mode: "mahasiswa" });
    expect(modeTampilan("/", "dosen")).toEqual({ mode: "dosen", alihkan: "/dosen" });
    expect(modeTampilan("/profil", "dosen")).toEqual({ mode: "dosen", alihkan: "/dosen/profil" });
    expect(modeTampilan("/jelajah", "dosen")).toEqual({ mode: "dosen" });
    expect(modeTampilan("/dosen/profil", "mahasiswa")).toEqual({ mode: "mahasiswa", tolak: "dosen" });
    expect(modeTampilan("/admin", "dosen")).toEqual({ mode: "dosen", tolak: "admin" });
    expect(modeTampilan("/admin/sumber", "admin")).toEqual({ mode: "admin" });
    expect(modeTampilan("/dosenku", "mahasiswa")).toEqual({ mode: "mahasiswa" });
  });

  it("membuka panel instansi hanya untuk admin instansi", () => {
    const semua = GRUP_INSTANSI.flatMap((g) => g.butir.map((m) => m.href));
    expect(semua).toEqual(expect.arrayContaining(["/instansi", "/instansi/dosen", "/instansi/unggah"]));
    expect(GRUP_ADMIN.flatMap((g) => g.butir.map((m) => m.href))).toContain("/admin/pengajuan");
    expect(modeTampilan("/", "admin_instansi")).toEqual({ mode: "instansi", alihkan: "/instansi" });
    expect(modeTampilan("/instansi/dosen", "admin_instansi")).toEqual({ mode: "instansi" });
    expect(modeTampilan("/instansi/ajukan", "admin_instansi")).toEqual({ mode: "instansi", alihkan: "/instansi" });
    expect(modeTampilan("/instansi/ajukan", "mahasiswa")).toEqual({ mode: "mahasiswa" });
    expect(modeTampilan("/instansi/ajukan", "dosen")).toEqual({ mode: "dosen" });
    expect(modeTampilan("/instansi", "dosen")).toEqual({ mode: "dosen", tolak: "instansi" });
    expect(modeTampilan("/admin", "admin_instansi")).toEqual({ mode: "instansi", tolak: "admin" });
    expect(judulHalaman("/instansi/ajukan", "mahasiswa")).toBe("Ajukan Admin Instansi");
    expect(judulHalaman("/instansi/unggah", "instansi")).toBe("Unggah Massal");
  });
});
