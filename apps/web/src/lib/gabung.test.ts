import { describe, expect, it } from "vitest";
import { gabungTigaArah, samaNilai } from "./gabung";

describe("gabungTigaArah", () => {
  it("menggabung sendiri kolom yang hanya berubah di satu sisi", () => {
    const g = gabungTigaArah({ ipk: "3.50", semester: 5, kampus: "A" }, { ipk: 3.6, semester: 5, kampus: "A" }, { ipk: "3.50", semester: 6, kampus: "A" });
    expect(g.hasil).toEqual({ ipk: 3.6, semester: 6, kampus: "A" });
    expect(g.bentrok).toEqual([]);
  });
  it("tidak menimpa kolom yang berubah di dua sisi", () => {
    const g = gabungTigaArah({ ipk: "3.50" }, { ipk: 3.6 }, { ipk: "3.70" });
    expect(g.hasil).toEqual({ ipk: "3.70" });
    expect(g.bentrok).toEqual([{ kolom: "ipk", milikku: 3.6, server: "3.70" }]);
  });
  it("masuk ke isi peta, jadi TOEFL dan IELTS diputuskan terpisah", () => {
    const g = gabungTigaArah({ skor_bahasa: { toefl: 500 } }, { skor_bahasa: { toefl: 550 } }, { skor_bahasa: { toefl: 500, ielts: 6 } });
    expect(g.hasil).toEqual({ skor_bahasa: { toefl: 550, ielts: 6 } });
    expect(g.bentrok).toEqual([]);
  });
  it("menganggap 3.80 sama dengan 3.8 dan kosong sama dengan null", () => {
    expect(samaNilai("3.80", 3.8)).toBe(true);
    expect(samaNilai("", null)).toBe(true);
    expect(samaNilai([], undefined)).toBe(true);
    expect(samaNilai(0, null)).toBe(false);
  });
});
