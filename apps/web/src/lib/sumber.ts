/** Sumber sudah tampil sebagai tombol di bawah jawaban, jadi daftar sumber yang ditulis model di akhir teks dibuang. */
const BLOK = /(?:^|\n)[ \t>*_#-]*Sumber(?:[ \t]+data)?[ \t]*[*_]*[ \t]*:[^\n]*(?:\n[ \t]*(?:(?:[-*•]|\d+[.)]|https?:\/\/|\[)[^\n]*)?)*(?=\n?\(Dijawab|\s*$)/gi;
const PONSEL = /\s*\(Dijawab model AI di ponsel[^)]*\)\s*$/;

/** Memisahkan isi jawaban dari catatan asalnya. */
export function pisahJawaban(jawaban: string): { teks: string; dari: "server" | "ponsel" } {
  const ponsel = PONSEL.test(jawaban);
  const isi = jawaban.replace(PONSEL, "");
  return { teks: isi.replace(BLOK, "").trim() || isi, dari: ponsel ? "ponsel" : "server" };
}
