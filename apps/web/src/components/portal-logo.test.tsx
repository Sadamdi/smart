import { expect, it } from "vitest";
import { readFileSync } from "node:fs";

// Tema pilihan pengguna boleh berbeda dari tema perangkat, jadi varian dark: bawaan Tailwind (mengikuti perangkat) tidak dipakai.
it("logo portal mengikuti tema pilihan pengguna, bukan tema perangkat", () => {
  const isi = readFileSync("src/components/Portal.tsx", "utf8");
  expect(isi).not.toMatch(/[\s"]dark:/);
  expect(isi).toMatch(/tulisan\.svg"[^>]*tulisan-terang/);
  expect(isi).toMatch(/tulisan-putih\.svg"[^>]*tulisan-gelap/);
});
