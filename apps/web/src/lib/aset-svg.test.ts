import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";

const akar = join(process.cwd(), "public");
const berkas = readdirSync(akar, { recursive: true, encoding: "utf8" }).filter((f) => f.endsWith(".svg"));

/** Browser membaca SVG di <img> sebagai XML ketat: satu atribut tanpa tanda kutip membuat gambarnya tidak tampil sama sekali. */
describe("SVG di public", () => {
  it.each(berkas)("%s adalah XML yang sah", (f) => {
    const isi = readFileSync(join(akar, f), "utf8");
    const dokumen = new DOMParser().parseFromString(isi, "image/svg+xml");
    expect(dokumen.querySelector("parsererror")).toBeNull();
    expect(isi).not.toMatch(/<[a-z][^>]*\s[\w:-]+=[^'"\s>]/i);
  });
});
