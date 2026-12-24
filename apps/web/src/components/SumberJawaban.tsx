"use client";
import { BookOpenText, ChevronRight } from "lucide-react";
import Link from "next/link";
import { useState } from "react";
import { Lembar } from "./Lembar";

/** Satu-satunya tempat sumber jawaban: asal jawaban dan tombol berisi daftar beasiswa yang dipakai. */
export function SumberJawaban({ dari, rujukan }: { dari: "server" | "ponsel"; rujukan: { id: string; nama: string }[] }) {
  const [buka, setBuka] = useState(false);
  return (
    <div className="mt-2 flex flex-wrap items-center gap-x-3 gap-y-1.5 text-xs text-muted">
      {rujukan.length > 0 && (
        <button type="button" onClick={() => setBuka(true)} className="inline-flex min-h-9 items-center gap-1.5 rounded-full border border-c4 bg-card px-3 font-bold text-primary hover:bg-c1">
          <BookOpenText className="h-3.5 w-3.5" aria-hidden /> {rujukan.length} sumber
        </button>
      )}
      <span>{dari === "ponsel" ? "Dijawab model di ponsel" : "Dijawab server"}</span>
      {buka && (
        <Lembar judul="Sumber jawaban" tutup={() => setBuka(false)}>
          <p className="text-sm text-muted">Data beasiswa SMART yang dipakai. Tautan laman resmi ada di halaman detailnya.</p>
          <ul className="mt-4 space-y-2">
            {rujukan.map((r) => (
              <li key={r.id}>
                <Link href={`/beasiswa/${r.id}`} className="flex min-h-14 items-center gap-3 rounded-[14px] bg-c1 px-4 py-2.5 text-sm font-bold text-navy hover:bg-c2">
                  <span className="min-w-0 flex-1">{r.nama}</span>
                  <ChevronRight className="h-4 w-4 shrink-0 text-primary" aria-hidden />
                </Link>
              </li>
            ))}
          </ul>
        </Lembar>
      )}
    </div>
  );
}
