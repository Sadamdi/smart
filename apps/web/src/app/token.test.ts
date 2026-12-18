import { describe, expect, it } from "vitest";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

type Mode = "terang" | "gelap";
type Token = {
  warna: Record<string, Record<Mode, string>>;
  efek: Record<string, Record<Mode, string>>;
};

const baca = (relatif: string) => readFileSync(fileURLToPath(new URL(relatif, import.meta.url)), "utf8");
const token = JSON.parse(baca("../../../../design/token/smart-token.json")) as Token;
const css = baca("./token.css");
const globals = baca("./globals.css");

// Isi satu blok selektor, sampai kurung tutup pertama.
function blok(pembuka: string): string {
  const awal = css.indexOf(pembuka);
  expect(awal).toBeGreaterThanOrEqual(0);
  return css.slice(awal, css.indexOf("}", awal));
}

describe("token warna tunggal", () => {
  const blokMode: [string, Mode][] = [
    [":root {", "terang"],
    [':root[data-theme="dark"] {', "gelap"],
    [":root:not([data-theme]) {", "gelap"],
  ];

  it.each(blokMode)("blok %s memuat semua token dengan nilai %s", (pembuka, mode) => {
    const isi = blok(pembuka);
    for (const [nama, nilai] of Object.entries({ ...token.warna, ...token.efek })) {
      expect(isi).toContain(`--${nama}: ${nilai[mode]};`);
    }
  });

  it("globals.css memakai berkas token yang dibangkitkan, bukan nilai sendiri", () => {
    expect(globals).toContain('@import "./token.css";');
    expect(globals).not.toMatch(/^\s*--primary:\s*#/m);
  });
});
