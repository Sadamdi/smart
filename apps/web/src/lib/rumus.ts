/** Menyiapkan rumus LaTeX dalam jawaban AI untuk remark-math. Aturannya sama dengan aplikasi ponsel: satu tanda dolar
 *  hanya dianggap rumus bila isinya memuat perintah LaTeX (\, ^, atau {), sehingga "US$ 500" tetap teks biasa. */
const POLA =
  /(```[\s\S]*?```|`[^`\n]*`)|\$\$([\s\S]+?)\$\$|\\\[([\s\S]+?)\\\]|\\\(([\s\S]+?)\\\)|\$(?!\s)([^$\n]*?[\\^{][^$\n]*?)(?<!\s)\$|(?<!\\)\$/g;

// "%" di LaTeX berarti komentar, padahal model menulis "15%".
const isi = (teks: string) => teks.trim().replace(/(?<!\\)%/g, "\\%");

export function rapikanRumus(teks: string): string {
  return teks.replace(POLA, (_utuh, kode?: string, blokA?: string, blokB?: string, barisA?: string, barisB?: string) => {
    if (kode !== undefined) return kode;
    const blok = blokA ?? blokB;
    if (blok !== undefined) return `$$${isi(blok)}$$`;
    const baris = barisA ?? barisB;
    if (baris !== undefined) return `$${isi(baris)}$`;
    return "\\$"; // dolar biasa, bukan rumus
  });
}
