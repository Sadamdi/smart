import { z } from "zod";
import { LOGO_CID } from "./surat-logo";

/** Isi surat yang disusun backend. Tampilannya ditentukan di sini. */
export const skemaSurat = z.object({
  ke: z.email().max(254),
  judul: z.string().min(1).max(300),
  isi: z.array(z.string().max(2000)).min(1).max(12),
  kode: z.string().max(40).nullish(),
  /** otp: kode 6 angka yang diketik di layar yang memintanya. Tanpa nilai: kode panjang untuk halaman Punya kode. */
  jenis_kode: z.enum(["otp"]).nullish(),
  tautan: z.url({ protocol: /^https?$/ }).max(300).nullish(),
  label: z.string().max(60).nullish(),
  /** Baris yang tampil di kotak masuk sebelum surat dibuka. */
  pratinjau: z.string().max(200).nullish(),
  rincian: z.array(z.tuple([z.string().max(60), z.string().max(1000)])).max(6).nullish(),
  tenggat: z.array(z.object({ nama: z.string().max(400), tanggal: z.string().max(40), sisa: z.string().max(40) })).max(8).nullish(),
  catatan: z.object({ teks: z.string().max(1000), nada: z.enum(["info", "awas", "bahaya"]) }).nullish(),
  /** Mengapa penerima mendapat surat ini. */
  alasan: z.string().max(300).nullish(),
});
export type Surat = z.infer<typeof skemaSurat>;

const aman = (t: string) => t.replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
const KAKI = "SMART tidak pernah meminta kata sandi atau kode Anda lewat chat, telepon, maupun balasan email.";
const NAMA_PANJANG = "Sistem Pemantauan dan Rekomendasi Beasiswa";

/** Warna mengikuti token tema terang. Ditulis langsung karena aplikasi email tidak mengenal variabel CSS. */
const W = { navy: "#0b1f44", hero: "#0b2a66", isi: "#33415f", redup: "#54637f", biru: "#1f5fd1", latar: "#f5f8ff", garis: "#c6d2ea", kotak: "#e4ecff" };
const NADA = {
  info: { latar: "#cfdfff", huruf: "#0b3a8a" },
  awas: { latar: "#ffefd0", huruf: "#6b4600" },
  bahaya: { latar: "#ffdad6", huruf: "#8c1212" },
};
const HURUF = "'Plus Jakarta Sans','Segoe UI',Roboto,Helvetica,Arial,sans-serif";

/** Versi gelap untuk aplikasi email yang mendukungnya; yang lain memakai warna terang di atas. */
const GELAP = `@media (prefers-color-scheme:dark){.latar{background:#0b1428!important}.kartu{background:#14203b!important}.judul{color:#e9efff!important}.isi{color:#c5d0e8!important}.redup{color:#96a6c8!important}.tautan{color:#8ab0ff!important}.kotak{background:#1b2b4d!important;color:#e9efff!important}.garis{border-color:#34476e!important}.info{background:#24396b!important;color:#bcd4ff!important}.awas{background:#33270f!important;color:#ffd27a!important}.bahaya{background:#3b1b1f!important;color:#ffb4ab!important}}`;

export function suratTeks(s: Surat): string {
  const bagian = ["Halo,", ...s.isi];
  if (s.tenggat?.length) bagian.push(s.tenggat.map((t) => `- ${t.nama}\n  ${t.tanggal} (${t.sisa})`).join("\n"));
  const otp = s.kode && s.jenis_kode === "otp";
  if (otp) bagian.push(`Kode Anda: ${s.kode}`);
  if (s.tautan) bagian.push(`${s.label ?? "Buka SMART"}:\n${s.tautan}`);
  if (s.kode && !otp) bagian.push(`Atau masukkan kode ini di halaman Punya kode:\n${s.kode}`);
  if (s.rincian?.length) bagian.push(s.rincian.map(([k, v]) => `${k}: ${v}`).join("\n"));
  if (s.catatan) bagian.push(s.catatan.teks);
  if (s.alasan) bagian.push(s.alasan);
  return [...bagian, KAKI, `SMART, ${NAMA_PANJANG}`].join("\n\n");
}

/** Tabel dan gaya sebaris, karena aplikasi email mengabaikan sebagian besar lembar gaya. Logonya lampiran sebaris (cid). */
export function suratHtml(s: Surat): string {
  const tabel = `role="presentation" cellpadding="0" cellspacing="0" border="0"`;
  const paragraf = s.isi.map((t) => `<p class="isi" style="margin:0 0 14px;font-size:16px;line-height:1.6;color:${W.isi}">${aman(t)}</p>`).join("");

  const otp = s.jenis_kode === "otp";
  const tenggat = s.tenggat?.length
    ? `<table ${tabel} width="100%" style="margin:6px 0 22px">${s.tenggat
        .map(
          (t) =>
            `<tr><td class="garis" style="padding:14px 12px 14px 0;border-top:1px solid ${W.garis};vertical-align:top"><div class="judul" style="font-size:16px;line-height:1.4;font-weight:700;color:${W.navy}">${aman(t.nama)}</div><div class="redup" style="margin-top:2px;font-size:14px;line-height:1.5;color:${W.redup}">Ditutup ${aman(t.tanggal)}</div></td><td class="garis" align="right" style="padding:14px 0;border-top:1px solid ${W.garis};vertical-align:top;white-space:nowrap;font-size:14px;line-height:1.6;font-weight:700;color:${W.navy}"><span class="judul">${aman(t.sisa)}</span></td></tr>`,
        )
        .join("")}</table>`
    : "";

  const tombol = s.tautan
    ? `<table ${tabel} style="margin:10px 0 ${otp ? 26 : 14}px"><tr><td bgcolor="${W.biru}" style="border-radius:14px;background:${W.biru}"><a href="${aman(s.tautan)}" style="display:inline-block;padding:15px 28px;border-radius:14px;color:#ffffff;font-size:16px;line-height:1.2;font-weight:700;text-decoration:none">${aman(s.label ?? "Buka SMART")}</a></td></tr></table>${otp ? "" : `<p class="redup" style="margin:0 0 22px;font-size:13px;line-height:1.6;color:${W.redup}">Tombol tidak bisa ditekan? Salin alamat ini ke peramban:<br><a class="tautan" href="${aman(s.tautan)}" style="color:${W.biru};word-break:break-all">${aman(s.tautan)}</a></p>`}`
    : "";

  const kode = s.kode
    ? `<table ${tabel} width="100%" style="margin:0 0 22px"><tr><td class="kotak" align="center" style="padding:18px 12px;border-radius:14px;background:${W.kotak};color:${W.navy}"><div class="redup" style="margin-bottom:6px;font-size:14px;line-height:1.5;color:${W.redup}">${otp ? "Kode Anda" : "Atau masukkan kode ini di halaman Punya kode"}</div><div style="font-family:Consolas,Menlo,'Courier New',monospace;font-size:${otp ? "34px;letter-spacing:8px;padding-left:8px" : "19px"};line-height:1.4;font-weight:700">${aman(s.kode)}</div></td></tr></table>`
    : "";

  const rincian = s.rincian?.length
    ? `<table ${tabel} width="100%" style="margin:0 0 22px">${s.rincian
        .map(
          ([k, v]) =>
            `<tr><td class="redup garis" width="34%" style="padding:10px 12px 10px 0;border-top:1px solid ${W.garis};vertical-align:top;font-size:14px;line-height:1.5;color:${W.redup}">${aman(k)}</td><td class="isi garis" style="padding:10px 0;border-top:1px solid ${W.garis};font-size:14px;line-height:1.5;color:${W.isi};word-break:break-word">${aman(v)}</td></tr>`,
        )
        .join("")}</table>`
    : "";

  const nada = s.catatan ? NADA[s.catatan.nada] : null;
  const catatan =
    s.catatan && nada
      ? `<table ${tabel} width="100%" style="margin:0 0 22px"><tr><td class="${s.catatan.nada}" style="padding:14px 16px;border-radius:14px;background:${nada.latar};color:${nada.huruf};font-size:14px;line-height:1.6">${aman(s.catatan.teks)}</td></tr></table>`
      : "";

  return `<!doctype html><html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light dark"><meta name="supported-color-schemes" content="light dark"><title>${aman(s.judul)}</title><style>${GELAP}</style></head><body class="latar" style="margin:0;padding:0;background:${W.latar};font-family:${HURUF}"><div style="display:none;max-height:0;overflow:hidden;opacity:0">${aman(s.pratinjau ?? s.isi[0])}</div><table ${tabel} class="latar" width="100%" style="background:${W.latar}"><tr><td align="center" style="padding:24px 12px"><table ${tabel} class="kartu" width="100%" style="max-width:560px;background:#ffffff;border-radius:20px;overflow:hidden"><tr><td bgcolor="${W.hero}" style="padding:20px 28px;background:${W.hero}"><table ${tabel} width="100%"><tr><td width="52" style="vertical-align:middle"><img src="cid:${LOGO_CID}" width="52" height="52" alt="" style="display:block;border:0;border-radius:14px"></td><td style="padding-left:14px;vertical-align:middle"><div style="font-size:22px;line-height:1.2;font-weight:800;color:#ffffff">SMART</div><div style="margin-top:2px;font-size:13px;line-height:1.4;color:#c6d6f8">${NAMA_PANJANG}</div></td></tr></table></td></tr><tr><td style="padding:30px 28px 8px"><h1 class="judul" style="margin:0 0 14px;font-size:24px;line-height:1.3;font-weight:800;color:${W.navy}">${aman(s.judul)}</h1>${paragraf}${tenggat}${otp ? kode + tombol : tombol + kode}${rincian}${catatan}</td></tr><tr><td class="garis" style="padding:18px 28px 26px;border-top:1px solid ${W.garis}"><p class="redup" style="margin:0;font-size:13px;line-height:1.6;color:${W.redup}">${s.alasan ? `${aman(s.alasan)} ` : ""}${KAKI}</p></td></tr></table></td></tr></table></body></html>`;
}
