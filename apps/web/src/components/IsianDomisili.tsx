import { useWatch, type FieldValues, type UseFormReturn } from "react-hook-form";
import { useWilayah } from "@/lib/hooks";
import { NEGARA_ASAL, type KolomDomisili } from "@/lib/profil";
import { Masukan, Medan, Pilihan } from "./ui";

/** Negara, provinsi (hanya Indonesia), dan kota. Dipakai profil mahasiswa dan data diri dosen. */
export function IsianDomisili<T extends FieldValues & KolomDomisili>({ formulir }: { formulir: UseFormReturn<T> }) {
  // T selalu memuat ketiga kolom domisili; bentuk sempit ini membuat nama kolomnya dikenal react-hook-form.
  const f = formulir as unknown as UseFormReturn<KolomDomisili>;
  const wilayah = useWilayah().data;
  const negara = useWatch({ control: f.control, name: "negara_domisili" });
  const daftarNegara = wilayah?.negara ?? [NEGARA_ASAL];
  const kotakNegara = !negara || daftarNegara.includes(negara) ? daftarNegara : [negara, ...daftarNegara];
  return (
    <div className="grid gap-4 sm:grid-cols-3">
      <Medan label="Negara" wajib>
        <Pilihan
          {...f.register("negara_domisili", {
            onChange: (ev) => {
              if (ev.target.value !== NEGARA_ASAL) f.setValue("provinsi_domisili", "", { shouldDirty: true });
            },
          })}
        >
          {kotakNegara.map((n) => (
            <option key={n}>{n}</option>
          ))}
        </Pilihan>
      </Medan>
      {negara === NEGARA_ASAL && (
        <Medan label="Provinsi" wajib>
          <Pilihan {...f.register("provinsi_domisili")}>
            <option value="">Pilih provinsi</option>
            {(wilayah?.provinsi ?? []).map((p) => (
              <option key={p}>{p}</option>
            ))}
          </Pilihan>
        </Medan>
      )}
      <Medan label="Kota atau kabupaten" wajib bantuan="Contoh: Malang.">
        <Masukan {...f.register("kota_domisili")} />
      </Medan>
    </div>
  );
}
