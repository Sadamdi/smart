import { createHmac, timingSafeEqual } from "node:crypto";
import nodemailer from "nodemailer";
import { skemaSurat, suratHtml, suratTeks } from "@/lib/surat";
import { LOGO_CID, LOGO_PNG } from "@/lib/surat-logo";

/**
 * Pengantar email. Backend tidak dapat membuka port SMTP, jadi ia menyusun suratnya dan menitipkannya ke sini.
 * Hanya permintaan bertanda tangan SUREL_KUNCI dan berumur paling lama lima menit yang dilayani.
 */
export const maxDuration = 20;

const UMUR_MAKS_DETIK = 300;
const tolak = (status: number) => Response.json({ terkirim: false }, { status });

function sah(kunci: string, waktu: string, badan: string, tanda: string): boolean {
  if (!/^\d{1,12}$/.test(waktu) || Math.abs(Date.now() / 1000 - Number(waktu)) > UMUR_MAKS_DETIK) return false;
  const benar = createHmac("sha256", kunci).update(`${waktu}.${badan}`).digest();
  const diterima = Buffer.from(tanda, "hex");
  return diterima.length === benar.length && timingSafeEqual(diterima, benar);
}

export async function POST(permintaan: Request) {
  const { SUREL_KUNCI, SMTP_USER, SMTP_PASSWORD } = process.env;
  if (!SUREL_KUNCI || !SMTP_USER || !SMTP_PASSWORD) return tolak(503);
  const badan = await permintaan.text();
  if (!sah(SUREL_KUNCI, permintaan.headers.get("x-waktu") ?? "", badan, permintaan.headers.get("x-tanda") ?? "")) return tolak(401);

  const surat = skemaSurat.safeParse(JSON.parse(badan));
  if (!surat.success) return tolak(422);
  try {
    await nodemailer
      .createTransport({
        host: "smtp.gmail.com",
        port: 465,
        secure: true,
        auth: { user: SMTP_USER, pass: SMTP_PASSWORD },
        connectionTimeout: 8_000,
        socketTimeout: 10_000,
      })
      .sendMail({
        from: { name: "SMART Beasiswa", address: SMTP_USER },
        to: surat.data.ke,
        subject: surat.data.judul,
        text: suratTeks(surat.data),
        html: suratHtml(surat.data),
        attachments: [
          { filename: "logo.png", content: LOGO_PNG, encoding: "base64", contentType: "image/png", cid: LOGO_CID, contentDisposition: "inline" },
        ],
      });
  } catch (x) {
    // hanya jenis galatnya; pesan aslinya bisa memuat alamat penerima
    console.error("email tidak terkirim:", (x as { code?: string }).code ?? "tidak diketahui");
    return tolak(502);
  }
  return Response.json({ terkirim: true });
}
