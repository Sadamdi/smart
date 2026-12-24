import { FormLupaSandi } from "@/components/FormAkses";
import { PanelAuth } from "@/components/PanelAuth";

export const metadata = { title: "Lupa kata sandi | SMART" };

export default function LupaSandi() {
  return (
    <PanelAuth
      judul="Lupa kata sandi"
      deskripsi="Tulis email akunmu. Kode untuk membuat kata sandi baru dikirim ke email itu."
      sapaan={{ judul: "Tenang, bisa diatur ulang", teks: "Data dan beasiswa tersimpanmu tetap ada." }}
      mimikAwal={{ rasa: "bingung" }}
    >
      <FormLupaSandi />
    </PanelAuth>
  );
}
