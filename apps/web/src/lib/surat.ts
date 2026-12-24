import { z } from "zod";

/** Isi surat yang disusun backend. Tampilannya ditentukan di sini. */
export const skemaSurat = z.object({
  ke: z.email().max(254),
  judul: z.string().min(1).max(300),
  isi: z.array(z.string().max(2000)).min(1).max(12),
  kode: z.string().max(40).nullish(),
  tautan: z.url({ protocol: /^https?$/ }).max(300).nullish(),
  label: z.string().max(60).nullish(),
});
export type Surat = z.infer<typeof skemaSurat>;

const aman = (t: string) => t.replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
const KAKI = "Email ini dikirim otomatis oleh SMART, Sistem Pemantauan dan Rekomendasi Beasiswa. SMART tidak pernah meminta kata sandi Anda.";

export function suratTeks(s: Surat): string {
  const bagian = ["Halo,", ...s.isi];
  if (s.tautan) bagian.push(`${s.label ?? "Buka SMART"}:\n${s.tautan}`);
  if (s.kode) bagian.push(`Atau masukkan kode ini di halaman Punya kode:\n${s.kode}`);
  return [...bagian, KAKI].join("\n\n");
}

/** Tabel dan gaya sebaris, karena aplikasi email mengabaikan lembar gaya. Warnanya mengikuti token tema terang. */
export function suratHtml(s: Surat): string {
  const p = (t: string) => `<p style="margin:0 0 16px;font-size:16px;line-height:1.6;color:#33415f">${aman(t)}</p>`;
  const tombol = s.tautan
    ? `<p style="margin:8px 0 24px"><a href="${aman(s.tautan)}" style="display:inline-block;padding:14px 24px;border-radius:14px;background:#1f5fd1;color:#ffffff;font-size:16px;font-weight:700;text-decoration:none">${aman(s.label ?? "Buka SMART")}</a></p>`
    : "";
  const kode = s.kode
    ? `<p style="margin:0 0 8px;font-size:14px;color:#54637f">Atau masukkan kode ini di halaman Punya kode:</p><p style="margin:0 0 24px;padding:16px;border-radius:14px;background:#e4ecff;color:#0b1f44;font-size:20px;font-weight:700;letter-spacing:1px;text-align:center">${aman(s.kode)}</p>`
    : "";
  return `<!doctype html><html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>${aman(s.judul)}</title></head><body style="margin:0;background:#f5f8ff;font-family:'Plus Jakarta Sans',Segoe UI,Roboto,Arial,sans-serif"><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td align="center" style="padding:24px 12px"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:520px;background:#ffffff;border-radius:20px;overflow:hidden"><tr><td style="padding:20px 28px;background:#0b1f44;color:#ffffff;font-size:22px;font-weight:800">SMART</td></tr><tr><td style="padding:28px"><h1 style="margin:0 0 16px;font-size:22px;line-height:1.3;color:#0b1f44">${aman(s.judul)}</h1>${s.isi.map(p).join("")}${tombol}${kode}<p style="margin:0;padding-top:16px;border-top:1px solid #c6d2ea;font-size:13px;line-height:1.5;color:#54637f">${KAKI}</p></td></tr></table></td></tr></table></body></html>`;
}
