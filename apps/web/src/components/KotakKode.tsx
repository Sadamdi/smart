"use client";
import { useEffect, useId, useRef, useState } from "react";
import { cx } from "./ui";

/**
 * Isian kode 6 angka. Yang terlihat enam kotak, tetapi masukannya tetap satu, jadi tempel, isi otomatis dari pesan, dan
 * pembaca layar bekerja seperti kolom biasa.
 */
export function KotakKode({ nilai, ubah, galat = false, nonaktif = false, label = "Kode 6 angka" }: { nilai: string; ubah: (v: string) => void; galat?: boolean; nonaktif?: boolean; label?: string }) {
  const id = useId();
  const ref = useRef<HTMLInputElement>(null);
  const [fokus, setFokus] = useState(false);
  // <dialog> memindahkan fokus ke tombol pertamanya, jadi kolom ini mengambilnya kembali sesudah lembar terbuka.
  useEffect(() => {
    const t = setTimeout(() => ref.current?.focus());
    return () => clearTimeout(t);
  }, []);
  return (
    <div>
      <label htmlFor={id} className="mb-1.5 block text-sm font-semibold text-navy">
        {label}
      </label>
      <div className="relative">
        <div aria-hidden className={cx("flex gap-2", nonaktif && "opacity-60", galat && "geleng")}>
          {Array.from({ length: 6 }, (_, i) => (
            <span
              key={i}
              className={cx(
                "flex h-14 min-w-0 flex-1 items-center justify-center rounded-kontrol border-2 text-2xl font-bold tabular-nums text-navy transition-colors duration-150",
                i === 2 && "mr-2",
                galat ? "border-danger bg-danger-soft" : fokus && i === Math.min(nilai.length, 5) ? "border-fill bg-card" : nilai[i] ? "border-c4 bg-c2" : "border-c4 bg-card",
              )}
            >
              {nilai[i] ?? ""}
            </span>
          ))}
        </div>
        <input
          ref={ref}
          id={id}
          name="kode"
          inputMode="numeric"
          autoComplete="one-time-code"
          aria-invalid={galat}
          disabled={nonaktif}
          value={nilai}
          onFocus={() => setFokus(true)}
          onBlur={() => setFokus(false)}
          onSelect={() => ref.current?.setSelectionRange(nilai.length, nilai.length)}
          onChange={(e) => ubah(e.target.value.replace(/\D/g, "").slice(0, 6))}
          className="absolute inset-0 h-full w-full cursor-text bg-transparent text-transparent caret-transparent outline-none focus-visible:outline-none!"
        />
      </div>
    </div>
  );
}
