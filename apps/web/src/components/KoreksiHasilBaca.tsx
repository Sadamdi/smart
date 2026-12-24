"use client";
import { useState } from "react";
import { isianKoreksi, kolomKoreksi, susunHasil } from "@/lib/hasilBaca";
import type { Dokumen } from "@/lib/types";
import { Masukan, Medan, Pilihan, Tombol } from "./ui";

export function KoreksiHasilBaca({
  dokumen,
  peran,
  onSimpan,
  sibuk,
  onBatal,
}: {
  dokumen: Dokumen;
  peran?: string;
  onSimpan: (hasil: Record<string, unknown>) => void;
  sibuk?: boolean;
  onBatal: () => void;
}) {
  const lama = dokumen.hasil_baca ?? {};
  const [f, setF] = useState(() => isianKoreksi(lama, peran));
  const ubah = (k: string) => (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => setF({ ...f, [k]: e.target.value });

  return (
    <form
      className="mt-4 space-y-4 rounded-[14px] bg-c1 p-4"
      onSubmit={(e) => {
        e.preventDefault();
        onSimpan(susunHasil(lama, f, peran));
      }}
    >
      <p className="text-sm text-ink">Perbaiki yang keliru. Kosongkan kolom yang tidak ada di dokumen.</p>
      <div className="grid gap-4 sm:grid-cols-2">
        {kolomKoreksi(peran).map((k) => (
          <Medan key={k.kunci} label={k.label}>
            {k.pilihan ? (
              <Pilihan value={f[k.kunci]} onChange={ubah(k.kunci)}>
                <option value="">Tidak ada</option>
                {/* nilai dari dokumen yang tidak ada di pilihan tetap ditampilkan, tidak diam-diam hilang */}
                {[...new Set([...k.pilihan, f[k.kunci]].filter(Boolean))].map((p) => (
                  <option key={p}>{p}</option>
                ))}
              </Pilihan>
            ) : (
              <Masukan inputMode={k.jenis === "angka" ? "decimal" : undefined} value={f[k.kunci]} onChange={ubah(k.kunci)} />
            )}
          </Medan>
        ))}
      </div>
      <div className="flex gap-2">
        <Tombol type="submit" disabled={sibuk}>
          {sibuk ? "Menyimpan" : "Simpan koreksi"}
        </Tombol>
        <Tombol varian="hantu" onClick={onBatal}>
          Batal
        </Tombol>
      </div>
    </form>
  );
}
