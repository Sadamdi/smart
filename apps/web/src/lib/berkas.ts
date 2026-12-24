/** Menyimpan isi ke perangkat lewat unduhan peramban. */
export function simpanBerkas(isi: Blob, nama: string) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(isi);
  a.download = nama;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 60_000);
}
