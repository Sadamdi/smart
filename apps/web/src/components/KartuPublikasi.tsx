"use client";
import { BookOpen, ExternalLink } from "lucide-react";
import { useState } from "react";
import { ApiError } from "@/lib/api";
import { TAUTAN_RISET, type KolomTautan } from "@/lib/dosen";
import type { ProfilDosen } from "@/lib/types";
import { JudulBagian, Kartu, KotakIkon, Lencana, Tombol } from "./ui";

function waktu(iso: string) {
  return new Date(iso).toLocaleString("id-ID", { day: "numeric", month: "long", year: "numeric", hour: "2-digit", minute: "2-digit" });
}

/** Ringkasan publikasi dari OpenAlex beserta tombol untuk mengambilnya. Tautan Scopus, Scholar, dan SINTA hanya ditampilkan. */
export function KartuPublikasi({ profil, ambil }: { profil: ProfilDosen; ambil: () => Promise<unknown> }) {
  const [galat, setGalat] = useState<string | null>(null);
  const [memuat, setMemuat] = useState(false);
  const pub = profil.publikasi;
  const terhubung = Boolean(profil.orcid || profil.openalex_id);
  const tautan = (Object.keys(TAUTAN_RISET) as KolomTautan[]).filter((k) => profil[k]);

  async function tekan() {
    setGalat(null);
    setMemuat(true);
    try {
      await ambil();
    } catch (x) {
      setGalat(x instanceof ApiError ? x.message : "Data publikasi belum dapat diambil. Coba lagi.");
    } finally {
      setMemuat(false);
    }
  }

  return (
    <Kartu className="space-y-4">
      <JudulBagian
        aksi={
          terhubung ? (
            <Tombol varian="sekunder" onClick={tekan} disabled={memuat}>
              {memuat ? "Mengambil" : pub ? "Perbarui data" : "Ambil data publikasi"}
            </Tombol>
          ) : undefined
        }
      >
        Publikasi
      </JudulBagian>
      {!terhubung ? (
        <div className="flex items-start gap-3">
          <KotakIkon>
            <BookOpen className="h-6 w-6" aria-hidden />
          </KotakIkon>
          <p className="text-sm text-ink">
            Isi ORCID atau ID OpenAlex di profil akademik agar topik riset dan jumlah karya Anda ikut dipakai untuk rekomendasi.
          </p>
        </div>
      ) : !pub ? (
        <p className="text-sm text-ink">Belum ada data. Tekan tombol untuk mengambil ringkasan publikasi dari OpenAlex.</p>
      ) : (
        <>
          <dl className="grid grid-cols-3 gap-3 text-center">
            <div className="rounded-lg bg-c1 p-3">
              <dt className="text-xs text-muted">Karya</dt>
              <dd className="text-xl font-bold tabular-nums text-navy">{pub.jumlah_karya}</dd>
            </div>
            <div className="rounded-lg bg-c1 p-3">
              <dt className="text-xs text-muted">Sitasi</dt>
              <dd className="text-xl font-bold tabular-nums text-navy">{pub.jumlah_sitasi}</dd>
            </div>
            <div className="rounded-lg bg-c1 p-3">
              <dt className="text-xs text-muted">Indeks h</dt>
              <dd className="text-xl font-bold tabular-nums text-navy">{pub.h_index ?? "-"}</dd>
            </div>
          </dl>
          {pub.topik.length > 0 && (
            <ul aria-label="Topik riset" className="flex flex-wrap gap-2">
              {pub.topik.map((t) => (
                <li key={t.nama}>
                  <Lencana nada="info">{t.nama}</Lencana>
                </li>
              ))}
            </ul>
          )}
          {pub.negara_mitra.length > 0 && (
            <p className="text-sm text-ink">
              Kolaborasi dengan peneliti dari {pub.negara_mitra.join(", ")} pada {pub.karya_kolaborasi_internasional} karya.
            </p>
          )}
          {pub.karya_terbaru.length > 0 && (
            <div>
              <h3 className="text-sm font-semibold text-navy">Karya terbaru</h3>
              <ul className="mt-2 space-y-2 text-sm">
                {pub.karya_terbaru.map((k) => (
                  <li key={`${k.judul}-${k.tahun}`} className="text-ink">
                    <span className="text-navy">{k.judul}</span>
                    {k.tahun ? <span className="text-muted"> ({k.tahun})</span> : null}
                  </li>
                ))}
              </ul>
            </div>
          )}
          {profil.publikasi_diperbarui && (
            <p className="text-xs text-muted">Sumber OpenAlex, diperbarui {waktu(profil.publikasi_diperbarui)}.</p>
          )}
        </>
      )}
      {tautan.length > 0 && (
        <ul aria-label="Profil riset" className="flex flex-wrap gap-3 text-sm">
          {tautan.map((k) => (
            <li key={k}>
              <a href={profil[k] ?? undefined} target="_blank" rel="noopener noreferrer" className="inline-flex min-h-11 items-center gap-1 font-semibold text-info-ink underline">
                {TAUTAN_RISET[k].label}
                <ExternalLink className="h-4 w-4" aria-hidden />
              </a>
            </li>
          ))}
        </ul>
      )}
      {galat && (
        <p role="alert" className="rounded-lg bg-danger-soft px-3 py-2 text-sm text-danger-ink">
          {galat}
        </p>
      )}
    </Kartu>
  );
}
