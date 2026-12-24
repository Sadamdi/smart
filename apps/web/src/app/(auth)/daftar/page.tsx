import { FormDaftar } from "@/components/FormDaftar";
import { PanelAuth } from "@/components/PanelAuth";

export const metadata = { title: "Daftar | SMART" };

export default function Daftar() {
  return (
    <PanelAuth judul="Buat akun" deskripsi="Pilih peranmu, lalu isi data masuk." mimikAwal={{ rasa: "girang" }}>
      <FormDaftar />
    </PanelAuth>
  );
}
