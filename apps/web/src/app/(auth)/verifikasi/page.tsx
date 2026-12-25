import { FormTautan } from "@/components/FormTautan";
import { PanelAuth } from "@/components/PanelAuth";

export const metadata = { title: "Verifikasi | SMART", referrer: "no-referrer" as const };

export default function HalamanVerifikasi() {
  return (
    <PanelAuth
      judul="Benar ini kamu?"
      deskripsi="Periksa permintaannya sebelum menyetujui."
      sapaan={{ judul: "Benar ini kamu?", teks: "Setujui hanya bila kamu sendiri yang memintanya." }}
      mimikAwal={{ rasa: "senang" }}
    >
      <FormTautan />
    </PanelAuth>
  );
}
