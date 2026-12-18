import { describe, expect, it } from "vitest";
import { bersihkanKode, kelompokkanRahasia } from "./duaLangkah";

describe("duaLangkah", () => {
  it("mengelompokkan rahasia per empat karakter", () => {
    expect(kelompokkanRahasia("ABCDEFGHIJKLMN")).toBe("ABCD EFGH IJKL MN");
  });
  it("menerima enam digit dengan atau tanpa spasi", () => {
    expect(bersihkanKode("123 456")).toBe("123456");
    expect(bersihkanKode("12345")).toBeNull();
    expect(bersihkanKode("12345a")).toBeNull();
  });
});
