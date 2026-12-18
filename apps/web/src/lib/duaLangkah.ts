/** Rahasia base32 dikelompokkan per empat karakter agar mudah diketik manual di aplikasi autentikator. */
export function kelompokkanRahasia(rahasia: string): string {
  return (rahasia.replace(/\s/g, "").match(/.{1,4}/g) ?? []).join(" ");
}

/** Membersihkan isian kode menjadi enam digit, atau null bila belum lengkap. */
export function bersihkanKode(isian: string): string | null {
  const v = isian.replace(/\s/g, "");
  return /^\d{6}$/.test(v) ? v : null;
}

export type StatusDuaLangkah = { wajib: boolean; aktif: boolean; terverifikasi: boolean };
export type MulaiDuaLangkah = { rahasia: string; uri: string };
