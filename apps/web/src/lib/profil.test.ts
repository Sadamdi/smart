import { describe, expect, it } from "vitest";
import { BAGIAN_PROFIL, kosongPerBagian } from "./profil";

describe("kosongPerBagian", () => {
  it("menghitung data utama kosong pada bagian yang menanggungnya", () => {
    const hasil = kosongPerBagian(["IPK", "Semester", "Kota domisili"]);
    expect(hasil.akademik).toBe(2);
    expect(hasil.domisili).toBe(1);
    expect(hasil.identitas).toBe(0);
    expect(hasil.bahasa).toBe(0);
  });

  it("setiap bagian memiliki entri walau tidak ada yang kosong", () => {
    const hasil = kosongPerBagian([]);
    expect(Object.keys(hasil)).toEqual(BAGIAN_PROFIL.map((b) => b.id));
    expect(Object.values(hasil).every((n) => n === 0)).toBe(true);
  });
});
