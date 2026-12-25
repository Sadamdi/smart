import { ChevronDown, ExternalLink } from "lucide-react";
import type { ReactNode } from "react";
import { JudulBagian, Kartu } from "@/components/ui";
import { tanggalIndo } from "@/lib/format";
import type { RincianBeasiswa } from "@/lib/types";

const situs = (url: string) => {
  try {
    return new URL(url).hostname.replace(/^www\./, "");
  } catch {
    return url;
  }
};

function Bagian({ judul, jumlah, buka = true, children }: { judul: string; jumlah?: number; buka?: boolean; children: ReactNode }) {
  return (
    <details open={buka} className="group border-t border-c4/60 first:border-t-0">
      <summary className="flex min-h-12 cursor-pointer list-none items-center gap-2 py-3 text-sm font-bold text-navy [&::-webkit-details-marker]:hidden">
        <span className="min-w-0 flex-1 break-words">{judul}</span>
        {jumlah ? <span className="text-xs font-semibold text-muted">{jumlah}</span> : null}
        <ChevronDown className="h-4 w-4 shrink-0 text-muted transition-transform duration-200 group-open:rotate-180 motion-reduce:transition-none" aria-hidden />
      </summary>
      <div className="pb-4 text-sm leading-relaxed text-ink">{children}</div>
    </details>
  );
}

function Butir({ isi, nomor }: { isi: string[]; nomor?: boolean }) {
  const Daftar = nomor ? "ol" : "ul";
  return (
    <Daftar className={`space-y-2 pl-5 ${nomor ? "list-decimal marker:text-muted" : "list-disc marker:text-gold"}`}>
      {isi.map((t, i) => (
        <li key={i} className="break-words pl-1">
          {t}
        </li>
      ))}
    </Daftar>
  );
}

/** Syarat dikelompokkan menurut pengantar aslinya, misalnya "Pelamar tidak dapat mendaftar bila". */
function kelompok(syarat: RincianBeasiswa["syarat"]) {
  const hasil: { judul: string; isi: string[] }[] = [];
  for (const s of syarat) {
    const akhir = hasil.at(-1);
    if (akhir && akhir.judul === s.judul) akhir.isi.push(s.teks);
    else hasil.push({ judul: s.judul, isi: [s.teks] });
  }
  return hasil;
}

export function adaRincian(r?: RincianBeasiswa | null): r is RincianBeasiswa {
  return Boolean(r && (r.kuota || [r.manfaat, r.syarat, r.berkas, r.cara_daftar, r.jadwal, r.kontak, r.catatan, r.lainnya].some((x) => x?.length)));
}

/** Isi laman resmi beasiswa: apa adanya, dengan tautan ke sumbernya. Bagian yang tidak tertulis di laman tidak ditampilkan. */
export function RincianResmi({ rincian: r }: { rincian: RincianBeasiswa }) {
  return (
    <Kartu>
      <JudulBagian>Rincian dari laman resmi</JudulBagian>
      {r.bahasa && r.bahasa !== "id" && (
        <p className="mb-2 text-xs text-muted">Ditampilkan dalam bahasa aslinya agar tidak ada arti yang berubah.</p>
      )}
      {r.kuota && (
        <p className="mb-2 text-sm text-ink">
          <span className="font-bold text-navy">Kuota:</span> {r.kuota}
        </p>
      )}
      {r.manfaat.length > 0 && (
        <Bagian judul="Yang kamu dapat" jumlah={r.manfaat.length}>
          <Butir isi={r.manfaat} />
        </Bagian>
      )}
      {r.syarat.length > 0 && (
        <Bagian judul="Syarat lengkap" jumlah={r.syarat.length}>
          <div className="space-y-4">
            {kelompok(r.syarat).map((k, i) => (
              <div key={i}>
                {k.judul && <p className="mb-1.5 break-words font-semibold text-navy">{k.judul}</p>}
                <Butir isi={k.isi} />
              </div>
            ))}
          </div>
        </Bagian>
      )}
      {r.jadwal.length > 0 && (
        <Bagian judul="Jadwal" jumlah={r.jadwal.length}>
          <ul className="ml-1.5 border-l-2 border-c4">
            {r.jadwal.map((j, i) => (
              <li key={i} className="relative break-words pb-4 pl-5 last:pb-0">
                <span aria-hidden className={`absolute -left-[7px] top-1 h-3 w-3 rounded-full border-2 ${i === 0 ? "border-gold bg-gold" : "border-primary bg-card"}`} />
                {j.waktu && !j.teks.includes(j.waktu) && <p className="font-semibold text-navy">{j.waktu}</p>}
                <p>{j.teks}</p>
              </li>
            ))}
          </ul>
        </Bagian>
      )}
      {r.berkas.length > 0 && (
        <Bagian judul="Dokumen yang diminta" jumlah={r.berkas.length} buka={r.berkas.length <= 12}>
          <Butir isi={r.berkas} />
        </Bagian>
      )}
      {r.cara_daftar.length > 0 && (
        <Bagian judul="Cara mendaftar" jumlah={r.cara_daftar.length}>
          <Butir isi={r.cara_daftar} nomor />
        </Bagian>
      )}
      {r.lainnya.map((l, i) => (
        <Bagian key={i} judul={l.judul} buka={i < 2}>
          <Butir isi={l.butir} />
        </Bagian>
      ))}
      {r.catatan.length > 0 && (
        <Bagian judul="Catatan penting">
          <Butir isi={r.catatan} />
        </Bagian>
      )}
      {r.kontak.length > 0 && (
        <Bagian judul="Kontak penyelenggara">
          <ul className="space-y-1.5">
            {r.kontak.map((k) => (
              <li key={k} className="break-words">
                {/^\S+@\S+$/.test(k) ? (
                  <a href={`mailto:${k}`} className="font-semibold text-primary underline">
                    {k}
                  </a>
                ) : (
                  k
                )}
              </li>
            ))}
          </ul>
        </Bagian>
      )}
      <div className="border-t border-c4/60 pt-3 text-xs text-muted">
        <p>Dibaca {tanggalIndo(r.dibaca_pada)}. Bila ada perbedaan, yang berlaku adalah laman penyelenggara:</p>
        <ul className="mt-1 flex flex-wrap gap-x-4">
          {r.sumber.map((s) => (
            <li key={s}>
              <a href={s} target="_blank" rel="noopener noreferrer" className="inline-flex min-h-11 items-center gap-1 font-semibold text-primary underline">
                {situs(s)} <ExternalLink className="h-3 w-3" aria-hidden />
              </a>
            </li>
          ))}
        </ul>
      </div>
    </Kartu>
  );
}
