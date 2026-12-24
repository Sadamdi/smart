"use client";
import { X } from "lucide-react";
import { useEffect, useRef, type ReactNode } from "react";
import { cx } from "./ui";

/**
 * Dialog bersama: lembar dari bawah di HP, kartu di tengah di layar lebar. Memakai <dialog> bawaan peramban, jadi fokus
 * terkunci di dalamnya, Esc menutup, dan fokus kembali ke tombol pembukanya.
 */
export function Lembar({ judul, tutup, children, lebar = "sm:max-w-lg", atas = false }: { judul: string; tutup: () => void; children: ReactNode; lebar?: string; atas?: boolean }) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const d = ref.current;
    if (!d || d.open) return;
    if (d.showModal) d.showModal();
    else d.setAttribute("open", "");
  }, []);
  return (
    <dialog
      ref={ref}
      aria-label={judul}
      onClose={tutup}
      onCancel={(e) => {
        e.preventDefault();
        tutup();
      }}
      onClick={(e) => e.target === e.currentTarget && tutup()}
      className={cx(
        "lembar m-0 mt-auto max-h-[92dvh] w-full max-w-none overflow-hidden rounded-t-[24px] bg-card p-0 text-ink shadow-xl backdrop:bg-scrim sm:mx-auto sm:rounded-[24px]",
        atas ? "sm:mb-auto sm:mt-[10vh] sm:max-h-[78vh]" : "sm:my-auto",
        `sm:w-[calc(100%-2rem)]`,
        lebar,
      )}
    >
      {atas ? (
        children
      ) : (
        <div className="max-h-[92dvh] overflow-y-auto p-5 sm:p-6">
          <div className="mb-3 flex items-start justify-between gap-3">
            <h2 className="text-xl font-extrabold text-navy">{judul}</h2>
            <button type="button" aria-label="Tutup" onClick={tutup} className="-mr-2 -mt-2 flex h-11 w-11 shrink-0 items-center justify-center rounded-full text-navy hover:bg-c2">
              <X className="h-5 w-5" aria-hidden />
            </button>
          </div>
          {children}
        </div>
      )}
    </dialog>
  );
}
