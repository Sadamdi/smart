import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { antara, balik, type BerkasPeta, bujurTerdekat, kelompokkan, keRuang, negaraDi, proyeksi, siapkanPeta, sumbu } from "./globe";

const peta = siapkanPeta(JSON.parse(readFileSync("public/peta/dunia.json", "utf8")) as BerkasPeta);

describe("bola dunia", () => {
  it("menaruh pusat pandangan tepat di tengah dan bisa dibalik", () => {
    const s = sumbu({ bujur: 139, lintang: 36 });
    const [x, y, z] = proyeksi(s, keRuang(139, 36));
    expect([x, y, z].map((v) => Math.round(v * 1e6) / 1e6 + 0)).toEqual([0, 0, 1]);
    const [a, b] = proyeksi(s, keRuang(112, -7));
    const kembali = balik(s, a, b)!;
    expect(kembali[0]).toBeCloseTo(112, 5);
    expect(kembali[1]).toBeCloseTo(-7, 5);
    expect(balik(s, 0.9, 0.9)).toBeNull();
  });

  it("timur ada di kanan dan utara di atas", () => {
    const s = sumbu({ bujur: 0, lintang: 0 });
    expect(proyeksi(s, keRuang(20, 0))[0]).toBeGreaterThan(0);
    expect(proyeksi(s, keRuang(0, 20))[1]).toBeGreaterThan(0);
    expect(proyeksi(s, keRuang(180, 0))[2]).toBeLessThan(0);
  });

  it.each([
    [10, 51, "de"],
    [-100, 40, "us"],
    [134, -25, "au"],
    [100, 62, "ru"],
    [-172, 66, "ru"],
    [-30, 30, null],
  ] as const)("mengenali negara di %d, %d", (x, y, kode) => {
    expect(negaraDi(peta, x, y)).toBe(kode);
  });

  it("punya titik tengah untuk negara kecil", () => {
    for (const k of ["sg", "hk", "mo", "bn", "lu", "mt", "tw", "id", "de", "vn"]) expect(peta.pusat[k], k).toBeDefined();
  });

  it("menggabung angka yang berdekatan tanpa menghilangkan jumlahnya", () => {
    const p = [
      { kode: "nl", jumlah: 24, x: 100, y: 100 },
      { kode: "be", jumlah: 28, x: 105, y: 108 },
      { kode: "jp", jumlah: 21, x: 300, y: 90 },
    ];
    const hasil = kelompokkan(p, 30);
    expect(hasil.map((k) => [k.kode, k.jumlah])).toEqual([
      [["be", "nl"], 52],
      [["jp"], 21],
    ]);
    expect(kelompokkan(p, 5)).toHaveLength(3);
  });

  it("berputar lewat arah terdekat dan busur berujung di tujuan", () => {
    expect(bujurTerdekat(170, -170)).toBe(190);
    expect(bujurTerdekat(-10, 20)).toBe(20);
    expect(bujurTerdekat(500, 130)).toBe(490);
    const [a, b] = [keRuang(114, 0), keRuang(139, 36)];
    antara(a, b, 1).forEach((v, i) => expect(v).toBeCloseTo(b[i], 6));
  });
});
