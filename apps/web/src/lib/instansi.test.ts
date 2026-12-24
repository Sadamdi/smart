import { describe, expect, it } from "vitest";
import { galatPerBaris, muatanPengajuan, periksaBerkasTabel, persen, isianDosen, muatanDosen, skemaDosen, skemaPengajuan } from "./instansi";

describe("instansi", () => {
  it("mengelompokkan galat per baris dan memakai label kolom", () => {
    const hasil = galatPerBaris([
      { baris: 5, kolom: "email", pesan: "format tidak valid" },
      { baris: 3, kolom: "nidn_atau_nuptk", pesan: "wajib diisi" },
      { baris: 5, kolom: null, pesan: "baris ganda" },
    ]);
    expect(hasil).toEqual([
      { baris: 3, pesan: ["NIDN atau NUPTK: wajib diisi"] },
      { baris: 5, pesan: ["Email: format tidak valid", "baris ganda"] },
    ]);
  });

  it("memeriksa tipe dan ukuran berkas tabel", () => {
    expect(periksaBerkasTabel({ name: "dosen.CSV", size: 100 })).toBeNull();
    expect(periksaBerkasTabel({ name: "dosen.xlsx", size: 100 })).toBeNull();
    expect(periksaBerkasTabel({ name: "dosen.xls", size: 100 })).toMatch(/CSV atau XLSX/);
    expect(periksaBerkasTabel({ name: "dosen", size: 100 })).toMatch(/CSV atau XLSX/);
    expect(periksaBerkasTabel({ name: "dosen.csv", size: 3 * 1024 * 1024 })).toMatch(/2 MB/);
    expect(periksaBerkasTabel({ name: "dosen.csv", size: 0 })).toBe("Berkas kosong.");
  });

  it("memvalidasi pengajuan dan merapikan muatan", () => {
    const sah = skemaPengajuan.safeParse({ nama_instansi: "  UIN Malang ", jenis: "perguruan_tinggi", domain_surel: "@UIN-Malang.ac.id", alasan: "Staf akademik fakultas" });
    expect(sah.success).toBe(true);
    if (sah.success) {
      expect(muatanPengajuan(sah.data)).toEqual({ nama_instansi: "UIN Malang", jenis: "perguruan_tinggi", domain_surel: "uin-malang.ac.id", alasan: "Staf akademik fakultas" });
    }
    const kosong = skemaPengajuan.parse({ nama_instansi: "Lembaga X", jenis: "lembaga", domain_surel: "", alasan: "Mengelola data dosen" });
    expect(muatanPengajuan(kosong).domain_surel).toBeNull();
    expect(skemaPengajuan.safeParse({ nama_instansi: "UIN", jenis: "lembaga", domain_surel: "bukan domain", alasan: "Mengelola data dosen" }).success).toBe(false);
    expect(skemaPengajuan.safeParse({ nama_instansi: "UIN Malang", jenis: "lembaga", domain_surel: "", alasan: "pendek" }).success).toBe(false);
  });

  it("menghitung persen dengan aman", () => {
    expect(persen(1, 3)).toBe(33);
    expect(persen(5, 0)).toBe(0);
  });

  it("merapikan isian satu dosen dan menolak nomor yang panjangnya salah", () => {
    const isi = { ...isianDosen(), nama: " Dr. Contoh ", nidn_atau_nuptk: "0012 345 678", minat_riset: "jaringan, , data " };
    expect(muatanDosen(skemaDosen.parse(isi))).toMatchObject({ nama: "Dr. Contoh", nidn_atau_nuptk: "0012345678", email: null, jenjang_target: null, minat_riset: ["jaringan", "data"] });
    expect(skemaDosen.safeParse({ ...isi, nidn_atau_nuptk: "12345678" }).success).toBe(false);
    expect(skemaDosen.safeParse({ ...isi, email: "salah" }).success).toBe(false);
  });
});
