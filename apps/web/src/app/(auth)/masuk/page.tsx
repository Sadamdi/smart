import { FormMasuk } from "@/components/FormMasuk";
import { PanelAuth } from "@/components/PanelAuth";

export const metadata = { title: "Masuk | SMART" };

export default function Masuk() {
  return (
    <PanelAuth
      judul="Masuk"
      deskripsi="Gunakan email yang kamu daftarkan."
      sapaan={{ judul: "Halo lagi!", teks: "Masuk untuk melihat tenggat dan rekomendasimu." }}
      mimikAwal={{ rasa: "senang" }}
    >
      <FormMasuk />
    </PanelAuth>
  );
}
