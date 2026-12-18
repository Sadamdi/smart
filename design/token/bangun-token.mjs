// Membangkitkan token warna web dan mobile dari design/token/smart-token.json.
//
//   node design/token/bangun-token.mjs            menulis ulang kedua berkas keluaran
//   node design/token/bangun-token.mjs --periksa  hanya memeriksa; keluar dengan kode 1 bila berbeda
//
// Tanpa dependensi selain Node. Keluaran:
//   apps/web/src/app/token.css
//   apps/mobile/lib/core/theme/token_warna.g.dart
import { readFileSync, writeFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const akar = resolve(dirname(fileURLToPath(import.meta.url)), "..", "..");
const sumber = resolve(akar, "design/token/smart-token.json");
const keluaranCss = resolve(akar, "apps/web/src/app/token.css");
const keluaranDart = resolve(akar, "apps/mobile/lib/core/theme/token_warna.g.dart");

const KEPALA = "Dibangkitkan dari design/token/smart-token.json oleh design/token/bangun-token.mjs. Jangan disunting langsung.";

export function bacaToken(berkas = sumber) {
  const data = JSON.parse(readFileSync(berkas, "utf8"));
  for (const [nama, nilai] of Object.entries(data.warna)) {
    for (const mode of ["terang", "gelap"]) {
      if (!/^#[0-9a-f]{6}$/.test(nilai[mode] ?? "")) {
        throw new Error(`Warna ${nama} mode ${mode} harus heksadesimal enam digit huruf kecil, ditemukan ${nilai[mode]}`);
      }
    }
  }
  return data;
}

function barisCss(data, mode, indentasi) {
  const baris = [];
  for (const [nama, nilai] of Object.entries(data.warna)) {
    const catatan = nilai.catatan ? ` /* ${nilai.catatan} */` : "";
    baris.push(`${indentasi}--${nama}: ${nilai[mode]};${catatan}`);
  }
  for (const [nama, nilai] of Object.entries(data.efek)) {
    // Nama variabel lama dipertahankan agar kelas Tailwind yang ada tetap berlaku.
    baris.push(`${indentasi}--${nama}: ${nilai[mode]};`);
  }
  return baris.join("\n");
}

export function buatCss(data) {
  return `/* ${KEPALA} */

/*
 * Terang adalah dasar; gelap dipasang lewat atribut data-theme (diatur skrip pra-render di layout)
 * atau, bila skrip belum jalan, lewat prefers-color-scheme.
 */
:root {
  color-scheme: light;
${barisCss(data, "terang", "  ")}
}

:root[data-theme="dark"] {
  color-scheme: dark;
${barisCss(data, "gelap", "  ")}
}

/* Cadangan tanpa JavaScript: ikuti tema perangkat. */
@media (prefers-color-scheme: dark) {
  :root:not([data-theme]) {
    color-scheme: dark;
${barisCss(data, "gelap", "    ")}
  }
}
`;
}

function namaDart(nama) {
  return nama.replace(/-([a-z0-9])/g, (_, h) => h.toUpperCase());
}

function warnaDart(hex) {
  return `Color(0xFF${hex.slice(1).toUpperCase()})`;
}

export function buatDart(data) {
  const kelas = (judul, mode, ket) => {
    const isi = Object.entries(data.warna)
      .map(([nama, nilai]) => {
        const catatan = nilai.catatan ? `  /// ${nilai.catatan[0].toUpperCase()}${nilai.catatan.slice(1)}.\n` : "";
        return `${catatan}  static const ${namaDart(nama)} = ${warnaDart(nilai[mode])};`;
      })
      .join("\n");
    return `/// ${ket}\nclass ${judul} {\n  ${judul}._();\n\n${isi}\n}`;
  };
  return `// ${KEPALA}

import 'package:flutter/painting.dart';

${kelas("TokenTerang", "terang", "Token warna mode terang.")}

${kelas("TokenGelap", "gelap", "Token warna mode gelap.")}
`;
}

function jalankan() {
  const periksa = process.argv.includes("--periksa");
  const data = bacaToken();
  const target = [
    [keluaranCss, buatCss(data)],
    [keluaranDart, buatDart(data)],
  ];
  let beda = 0;
  for (const [berkas, isi] of target) {
    let lama = null;
    try {
      lama = readFileSync(berkas, "utf8");
    } catch {
      /* berkas belum ada */
    }
    if (lama === isi) continue;
    beda += 1;
    if (periksa) {
      console.error(`Belum sesuai token: ${berkas.slice(akar.length + 1)}`);
    } else {
      writeFileSync(berkas, isi);
      console.log(`Ditulis: ${berkas.slice(akar.length + 1)}`);
    }
  }
  if (periksa && beda > 0) {
    console.error("Jalankan: node design/token/bangun-token.mjs");
    process.exit(1);
  }
  if (beda === 0) console.log("Token sudah sesuai.");
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  jalankan();
}
