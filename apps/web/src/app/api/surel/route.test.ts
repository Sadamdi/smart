// @vitest-environment node
import { createHmac, randomUUID } from "node:crypto";
import { readFileSync } from "node:fs";
import { beforeEach, describe, expect, it, vi } from "vitest";

const kirim = vi.hoisted(() => vi.fn());
vi.mock("nodemailer", () => ({ default: { createTransport: () => ({ sendMail: kirim }) } }));
import { POST } from "./route";

const SURAT = {
  ke: "rina@kampus.ac.id",
  judul: "Undangan admin Kampus <A> & B",
  isi: ["Anda diundang <script>alert(1)</script>"],
  kode: "ABCDE-FGHJK-LMNPQ-RSTUV",
  tautan: "https://smart.test/kode#ABCDE-FGHJK-LMNPQ-RSTUV",
  label: "Terima undangan",
};

function minta(isi: unknown, { kunci = "kunci-uji", umur = 0 } = {}) {
  const badan = JSON.stringify(isi);
  const waktu = String(Math.floor(Date.now() / 1000) - umur);
  const tanda = createHmac("sha256", kunci).update(`${waktu}.${badan}`).digest("hex");
  return POST(new Request("https://smart.test/api/surel", { method: "POST", body: badan, headers: { "X-Waktu": waktu, "X-Tanda": tanda } }));
}

beforeEach(() => {
  kirim.mockReset().mockResolvedValue({});
  vi.stubEnv("SUREL_KUNCI", "kunci-uji");
  vi.stubEnv("SMTP_USER", "smart@example.com");
  vi.stubEnv("SMTP_PASSWORD", randomUUID());
});

describe("pengantar email", () => {
  it("mengirim surat bertanda tangan dan mengamankan isinya", async () => {
    expect((await minta(SURAT)).status).toBe(200);
    const s = kirim.mock.calls[0][0];
    expect([s.to, s.subject]).toEqual([SURAT.ke, SURAT.judul]);
    expect(s.text).toContain(SURAT.tautan);
    expect(s.html).toContain(SURAT.kode);
    expect(s.html).not.toContain("<script>");
  });
  it("menampilkan rincian, tenggat, catatan, dan logo yang ditanam di surat", async () => {
    const lengkap = {
      ...SURAT,
      kode: null,
      pratinjau: "Dua beasiswa segera ditutup",
      rincian: [["Akun", "rina@kampus.ac.id"]],
      tenggat: [{ nama: "Beasiswa <b>Uji</b>", tanggal: "3 Januari 2027", sisa: "Besok" }],
      catatan: { nada: "awas", teks: "Bukan Anda? Abaikan." },
      alasan: "Anda menyalakan pengingat.",
    };
    expect((await minta(lengkap)).status).toBe(200);
    const s = kirim.mock.calls[0][0];
    for (const teks of ["rina@kampus.ac.id", "3 Januari 2027", "Besok", "Bukan Anda? Abaikan.", "Anda menyalakan pengingat."]) {
      expect(s.html).toContain(teks);
      expect(s.text).toContain(teks);
    }
    const [logo] = s.attachments;
    expect(s.html).toContain(`src="cid:${logo.cid}"`);
    expect(logo.contentDisposition).toBe("inline");
    expect(Buffer.from(logo.content, logo.encoding).equals(readFileSync("public/email/logo.png"))).toBe(true);
    expect(s.html).not.toContain("<b>Uji</b>");
    expect(s.html).not.toContain("halaman Punya kode");
    expect((await minta({ ...lengkap, catatan: { nada: "lain", teks: "x" } })).status).toBe(422);
  });
  it("menaruh kode 6 angka di atas tombolnya, tanpa menyebut halaman Punya kode", async () => {
    await minta({ ...SURAT, kode: "012345", jenis_kode: "otp", tautan: "https://smart.test/verifikasi#abc", label: "Periksa dan setujui" });
    const s = kirim.mock.calls[0][0];
    expect(s.html.indexOf("012345")).toBeLessThan(s.html.indexOf("Periksa dan setujui"));
    expect(s.html).not.toContain("Punya kode");
    expect(s.text).toContain("Kode Anda: 012345");
  });

  it("menolak tanda tangan salah, permintaan basi, dan isi yang tidak sah", async () => {
    expect((await minta(SURAT, { kunci: "lain" })).status).toBe(401);
    expect((await minta(SURAT, { umur: 600 })).status).toBe(401);
    expect((await minta({ ...SURAT, tautan: "javascript:alert(1)" })).status).toBe(422);
    expect((await POST(new Request("https://smart.test/api/surel", { method: "POST", body: "{}" }))).status).toBe(401);
    expect(kirim).not.toHaveBeenCalled();
  });
  it("memberi tahu backend bila email mati atau Gmail menolak", async () => {
    kirim.mockRejectedValue(Object.assign(new Error("x"), { code: "EAUTH" }));
    vi.spyOn(console, "error").mockImplementation(() => {});
    expect((await minta(SURAT)).status).toBe(502);
    vi.stubEnv("SMTP_PASSWORD", "");
    expect((await minta(SURAT)).status).toBe(503);
  });
});
