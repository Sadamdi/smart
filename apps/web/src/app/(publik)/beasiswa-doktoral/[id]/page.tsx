"use client";
import { ArrowLeft, ExternalLink } from "lucide-react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { Thumbnail } from "@/components/Gambar";
import { KartuAgenda } from "@/components/Portal";
import { RincianResmi, adaRincian } from "@/components/RincianResmi";
import { Tampil } from "@/components/state";
import { JudulBagian, Kartu, Lencana, TautanTombol } from "@/components/ui";
import { LABEL_SYARAT, labelSisa, labelTautan, nilaiBatas, tanggalIndo } from "@/lib/format";
import { useDetailPublik } from "@/lib/portal";

export default function DetailDoktoral() {
  const { id } = useParams<{ id: string }>();
  const detail = useDetailPublik(id);
  return (
    <div className="halaman-masuk mx-auto max-w-6xl px-4 pt-5 sm:px-6">
      <Link href="/beasiswa-doktoral" className="mb-3 inline-flex min-h-11 items-center gap-2 text-sm font-bold text-primary">
        <ArrowLeft className="h-4 w-4" aria-hidden /> Semua beasiswa S3
      </Link>
      <Tampil kueri={detail}>
        {(b) => (
          <div className="grid grid-cols-1 items-start gap-5 lg:grid-cols-[minmax(0,1fr)_21rem]">
            <div className="grid min-w-0 grid-cols-1 gap-5">
              <Kartu>
                <div className="flex items-start gap-4">
                  <Thumbnail beasiswa={b} />
                  <div className="min-w-0">
                    <p className="text-sm text-muted">{b.penyelenggara ?? "Penyelenggara belum tercatat"}</p>
                    <h1 className="mt-0.5 text-balance text-xl font-extrabold leading-tight text-navy sm:text-2xl">{b.nama}</h1>
                    <div className="mt-3 flex flex-wrap gap-2">
                      {b.negara && <Lencana nada="info">{b.negara}</Lencana>}
                      {b.jenjang?.map((j) => <Lencana key={j}>{j}</Lencana>)}
                    </div>
                  </div>
                </div>
                {b.manfaat && !b.rincian?.manfaat?.length && <p className="mt-4 text-sm leading-relaxed text-ink">{b.manfaat}</p>}
              </Kartu>
              {!!b.persyaratan?.length && (
                <Kartu>
                  <JudulBagian>Syarat utama</JudulBagian>
                  <dl className="grid gap-3 sm:grid-cols-2">
                    {b.persyaratan.map((s, i) => (
                      <div key={i}>
                        <dt className="text-xs text-muted">{LABEL_SYARAT[s.jenis] ?? s.jenis}</dt>
                        <dd className="text-sm font-semibold text-navy">{nilaiBatas(s.nilai_batas) || "Lihat laman resmi"}</dd>
                      </div>
                    ))}
                  </dl>
                </Kartu>
              )}
              {adaRincian(b.rincian) && <RincianResmi rincian={b.rincian} />}
            </div>
            <div className="grid gap-5 lg:sticky lg:top-24">
              <Kartu>
                <p className="text-xs text-muted">Tenggat</p>
                <p className="text-lg font-extrabold text-navy">{b.tenggat ? tanggalIndo(b.tenggat) : "Belum diumumkan"}</p>
                {b.tenggat && <p className="text-sm text-ink">{labelSisa(b.tenggat)}</p>}
                <TautanTombol luar href={b.tautan_resmi} className="mt-4 w-full">
                  {labelTautan(b.jenis_tautan).tombol} <ExternalLink className="h-4 w-4" aria-hidden />
                </TautanTombol>
                {labelTautan(b.jenis_tautan).catatan && <p className="mt-2 text-xs text-ink">{labelTautan(b.jenis_tautan).catatan}</p>}
                <p className="mt-3 text-xs text-muted">Pendaftaran dilakukan di laman penyelenggara. Terakhir diperiksa: {tanggalIndo(b.tanggal_diperiksa)}.</p>
              </Kartu>
              <KartuAgenda />
            </div>
          </div>
        )}
      </Tampil>
    </div>
  );
}
