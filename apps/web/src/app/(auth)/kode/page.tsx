import { FormKode } from "@/components/FormAkses";
import { PanelAuth } from "@/components/PanelAuth";

export const metadata = { title: "Punya kode | SMART", referrer: "no-referrer" as const };

export default function PunyaKode() {
  return (
    <PanelAuth
      judul="Punya kode"
      deskripsi="Untuk undangan admin instansi atau membuat kata sandi baru."
      sapaan={{ judul: "Satu langkah lagi", teks: "Masukkan kode dari email, lalu buat kata sandimu sendiri." }}
      mimikAwal={{ rasa: "senang" }}
    >
      <FormKode />
    </PanelAuth>
  );
}
