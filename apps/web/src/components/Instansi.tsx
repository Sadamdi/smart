"use client";
import { zodResolver } from "@hookform/resolvers/zod";
import { CircleAlert, CircleCheck, Clock } from "lucide-react";
import { useState } from "react";
import { useForm } from "react-hook-form";
import Link from "next/link";
import { ApiError } from "@/lib/api";
import { tanggalIndo } from "@/lib/format";
import {
  galatPerBaris,
  JENIS_INSTANSI,
  LABEL_STATUS,
  muatanPengajuan,
  persen,
  skemaPengajuan,
  type HasilUnggah,
  type IsianPengajuan,
  type JumlahPerNilai,
  type Pengajuan,
} from "@/lib/instansi";
import { BarProgres, Kartu, KotakTeks, Lencana, Masukan, Medan, Pilihan, Tombol } from "./ui";

const pesanDari = (x: unknown, cadangan: string) => (x instanceof ApiError ? x.message : cadangan);

export function FormPengajuan({ kirim, selesai }: { kirim: (muatan: ReturnType<typeof muatanPengajuan>) => Promise<unknown>; selesai?: () => void }) {
  const [galat, setGalat] = useState<string | null>(null);
  const f = useForm<IsianPengajuan>({
    resolver: zodResolver(skemaPengajuan),
    defaultValues: { nama_instansi: "", jenis: "perguruan_tinggi", domain_surel: "", alasan: "" },
  });
  const e = f.formState.errors;

  async function kirimForm(v: IsianPengajuan) {
    setGalat(null);
    try {
      await kirim(muatanPengajuan(v));
      selesai?.();
    } catch (x) {
      setGalat(pesanDari(x, "Pengajuan belum terkirim. Coba lagi."));
    }
  }

  return (
    <form onSubmit={f.handleSubmit(kirimForm)} noValidate>
      <Kartu className="space-y-5">
        <div>
          <h2 className="text-lg font-bold text-navy">Data instansi</h2>
          <p className="mt-1 text-sm text-ink">Admin sistem SMART memeriksa pengajuan ini, misalnya lewat surel resmi atau kontak kampus, sebelum menyetujuinya.</p>
        </div>
        <Medan label="Nama instansi" galat={e.nama_instansi?.message}>
          <Masukan placeholder="Contoh: UIN Maulana Malik Ibrahim Malang" autoComplete="organization" {...f.register("nama_instansi")} />
        </Medan>
        <div className="grid gap-5 sm:grid-cols-2">
          <Medan label="Jenis instansi">
            <Pilihan {...f.register("jenis")}>
              {JENIS_INSTANSI.map((j) => (
                <option key={j.nilai} value={j.nilai}>
                  {j.label}
                </option>
              ))}
            </Pilihan>
          </Medan>
          <Medan label="Domain surel resmi" wajib={false} galat={e.domain_surel?.message} bantuan="Contoh: uin-malang.ac.id. Membantu admin memeriksa pengajuan.">
            <Masukan autoComplete="off" inputMode="url" {...f.register("domain_surel")} />
          </Medan>
        </div>
        <Medan label="Peran Anda di instansi" galat={e.alasan?.message} bantuan="Misalnya jabatan, unit kerja, dan alasan Anda mengelola data dosen.">
          <KotakTeks rows={4} {...f.register("alasan")} />
        </Medan>
        {galat && (
          <p role="alert" className="text-sm text-danger">
            {galat}
          </p>
        )}
        <Tombol type="submit" disabled={f.formState.isSubmitting}>
          {f.formState.isSubmitting ? "Mengirim" : "Kirim pengajuan"}
        </Tombol>
      </Kartu>
    </form>
  );
}

const NADA_STATUS = { menunggu: "waspada", disetujui: "ok", ditolak: "bahaya" } as const;
const IKON_STATUS = { menunggu: Clock, disetujui: CircleCheck, ditolak: CircleAlert } as const;

export function StatusPengajuan({ pengajuan }: { pengajuan: Pengajuan }) {
  const Ikon = IKON_STATUS[pengajuan.status];
  return (
    <Kartu className="space-y-3">
      <div className="flex flex-wrap items-center gap-3">
        <Ikon className="h-6 w-6 text-primary" aria-hidden />
        <h2 className="flex-1 text-lg font-bold text-navy">{pengajuan.instansi.nama}</h2>
        <Lencana nada={NADA_STATUS[pengajuan.status]}>{LABEL_STATUS[pengajuan.status]}</Lencana>
      </div>
      <ol className="grid gap-2 text-sm sm:grid-cols-3">
        {[
          { judul: "Diajukan", isi: tanggalIndo(pengajuan.dibuat_pada), selesai: true },
          { judul: "Diperiksa admin", isi: pengajuan.diputuskan_pada ? tanggalIndo(pengajuan.diputuskan_pada) : "Sedang berjalan", selesai: pengajuan.status !== "menunggu" },
          { judul: "Panel Instansi terbuka", isi: pengajuan.status === "disetujui" ? "Siap dipakai" : pengajuan.status === "ditolak" ? "Belum dapat dibuka" : "Setelah disetujui", selesai: pengajuan.status === "disetujui" },
        ].map((l) => (
          <li key={l.judul} className={`flex items-start gap-2.5 rounded-[14px] p-3 ${l.selesai ? "bg-c2" : "border border-dashed border-line/60"}`}>
            {l.selesai ? <CircleCheck className="mt-0.5 h-5 w-5 shrink-0 text-ok" aria-hidden /> : <Clock className="mt-0.5 h-5 w-5 shrink-0 text-muted" aria-hidden />}
            <span>
              <span className="block font-semibold text-navy">{l.judul}</span>
              <span className="text-xs text-muted">{l.isi}</span>
            </span>
          </li>
        ))}
      </ol>
      {pengajuan.status === "menunggu" && <p className="text-sm text-ink">Admin memeriksa lewat surel resmi atau kontak kampus. Sambil menunggu, semua fitur beasiswa tetap dapat dipakai.</p>}
      {pengajuan.status === "disetujui" && <p className="text-sm text-ok">Akun Anda kini berperan admin instansi. Muat ulang halaman untuk membuka Panel Instansi.</p>}
      {pengajuan.catatan_keputusan && (
        <p className="rounded-kontrol bg-c1 p-3 text-sm text-ink">
          <span className="font-semibold text-navy">Catatan admin: </span>
          {pengajuan.catatan_keputusan}
        </p>
      )}
    </Kartu>
  );
}

export function KartuPengajuanAdmin({ p, putuskan }: { p: Pengajuan; putuskan: (v: { id: string; setujui: boolean; catatan?: string }) => Promise<unknown> }) {
  const [tolak, setTolak] = useState(false);
  const [catatan, setCatatan] = useState("");
  const [galat, setGalat] = useState<string | null>(null);
  const [sibuk, setSibuk] = useState(false);

  async function jalankan(setujui: boolean) {
    if (!setujui && !catatan.trim()) {
      setGalat("Tuliskan alasan penolakan agar pemohon tahu langkah berikutnya.");
      return;
    }
    setGalat(null);
    setSibuk(true);
    try {
      await putuskan({ id: p.id, setujui, catatan: catatan.trim() || undefined });
    } catch (x) {
      setGalat(pesanDari(x, "Keputusan belum tersimpan. Coba lagi."));
    } finally {
      setSibuk(false);
    }
  }

  return (
    <Kartu className="space-y-3">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <h2 className="text-lg font-bold text-navy">{p.instansi.nama}</h2>
          <p className="text-sm text-ink">
            {p.pemohon.nama} · {p.pemohon.email}
          </p>
        </div>
        <Lencana nada={NADA_STATUS[p.status]}>{LABEL_STATUS[p.status]}</Lencana>
      </div>
      <dl className="grid gap-2 text-sm sm:grid-cols-2">
        <div>
          <dt className="text-muted">Domain surel resmi</dt>
          <dd className="font-semibold text-navy">{p.instansi.domain_surel ?? "Tidak diisi"}</dd>
        </div>
        <div>
          <dt className="text-muted">Surel pemohon</dt>
          <dd className={p.domain_surel_cocok ? "font-semibold text-ok" : "font-semibold text-navy"}>
            {p.domain_surel_cocok ? "Memakai domain resmi" : "Tidak memakai domain resmi"}
          </dd>
        </div>
      </dl>
      {p.alasan && <p className="rounded-kontrol bg-c1 p-3 text-sm text-ink">{p.alasan}</p>}
      {p.status === "menunggu" ? (
        <div className="space-y-3">
          {tolak && (
            <Medan label="Alasan penolakan">
              <KotakTeks rows={3} value={catatan} onChange={(e) => setCatatan(e.target.value)} />
            </Medan>
          )}
          {galat && (
            <p role="alert" className="text-sm text-danger">
              {galat}
            </p>
          )}
          <div className="flex flex-wrap gap-2">
            {tolak ? (
              <>
                <Tombol varian="bahaya" disabled={sibuk} onClick={() => jalankan(false)}>
                  Kirim penolakan
                </Tombol>
                <Tombol varian="hantu" disabled={sibuk} onClick={() => setTolak(false)}>
                  Batal
                </Tombol>
              </>
            ) : (
              <>
                <Tombol disabled={sibuk} onClick={() => jalankan(true)}>
                  Setujui
                </Tombol>
                <Tombol varian="sekunder" disabled={sibuk} onClick={() => setTolak(true)}>
                  Tolak
                </Tombol>
              </>
            )}
          </div>
        </div>
      ) : (
        p.catatan_keputusan && <p className="text-sm text-ink">Catatan: {p.catatan_keputusan}</p>
      )}
    </Kartu>
  );
}

export function HasilUnggahPanel({ hasil, simpan, menyimpan }: { hasil: HasilUnggah; simpan: () => void; menyimpan?: boolean }) {
  const kelompok = galatPerBaris(hasil.galat);
  const adaGalat = hasil.galat.length > 0;
  return (
    <div className="space-y-5">
      <Kartu className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h2 className="text-lg font-bold text-navy">{hasil.disimpan ? "Data tersimpan" : "Pratinjau unggahan"}</h2>
          <span className="text-sm text-muted">{hasil.nama_berkas}</span>
        </div>
        <dl className="grid grid-cols-2 gap-3 text-sm sm:grid-cols-4">
          {(
            [
              ["Baris data", hasil.total_baris],
              ["Siap disimpan", hasil.baris_sah],
              ["Dosen baru", hasil.baru],
              ["Diperbarui", hasil.diperbarui],
            ] as const
          ).map(([label, nilai]) => (
            <div key={label} className="rounded-kontrol bg-c1 p-3">
              <dt className="text-muted">{label}</dt>
              <dd className="text-xl font-bold tabular-nums text-navy">{nilai}</dd>
            </div>
          ))}
        </dl>
        {hasil.peringatan.map((w) => (
          <p key={w} className="text-sm text-ink">
            {w}
          </p>
        ))}
        {hasil.disimpan ? (
          <p role="status" className="text-sm text-ok">
            {hasil.baru} dosen baru ditambahkan dan {hasil.diperbarui} data diperbarui.{" "}
            <Link href="/instansi/dosen" className="font-semibold text-primary underline">
              Lihat data dosen
            </Link>
          </p>
        ) : adaGalat ? (
          <p role="alert" className="text-sm text-danger">
            Ada {kelompok.length} baris yang perlu diperbaiki. Perbaiki di spreadsheet, lalu unggah ulang. Belum ada data yang disimpan.
          </p>
        ) : (
          <Tombol onClick={simpan} disabled={menyimpan}>
            {menyimpan ? "Menyimpan" : `Simpan ${hasil.baris_sah} data dosen`}
          </Tombol>
        )}
      </Kartu>

      {adaGalat && (
        <Kartu>
          <h2 className="mb-3 text-lg font-bold text-navy">Baris yang perlu diperbaiki</h2>
          <ul className="divide-y divide-c4/60 text-sm" aria-label="Galat per baris">
            {kelompok.map((k) => (
              <li key={k.baris} className="py-2.5">
                <span className="font-semibold tabular-nums text-navy">Baris {k.baris}</span>
                <ul className="mt-1 list-disc pl-5 text-ink">
                  {k.pesan.map((m) => (
                    <li key={m}>{m}</li>
                  ))}
                </ul>
              </li>
            ))}
          </ul>
        </Kartu>
      )}

      {hasil.pratinjau.length > 0 && (
        <div className="overflow-x-auto rounded-kartu border border-c4/60 bg-card shadow-kartu">
          <table className="w-full min-w-[720px] text-left text-sm">
            <caption className="px-4 pt-3 text-left text-sm font-semibold text-navy">
              Contoh {hasil.pratinjau.length} baris pertama yang sah
            </caption>
            <thead className="bg-c1 text-[11px] uppercase tracking-wide text-muted">
              <tr>
                <th scope="col" className="px-4 py-3">Nama</th>
                <th scope="col" className="px-4 py-3">Identitas</th>
                <th scope="col" className="px-4 py-3">Program studi</th>
                <th scope="col" className="px-4 py-3">Jenjang target</th>
                {!hasil.disimpan && <th scope="col" className="px-4 py-3">Hasil</th>}
              </tr>
            </thead>
            <tbody className="divide-y divide-c4/60">
              {hasil.pratinjau.map((d) => (
                <tr key={`${d.jenis_identitas}-${d.nomor_identitas}`}>
                  <td className="px-4 py-3 font-semibold text-navy">{d.nama}</td>
                  <td className="px-4 py-3 tabular-nums">
                    {d.jenis_identitas.toUpperCase()} {d.nomor_identitas}
                  </td>
                  <td className="px-4 py-3">{d.program_studi ?? "Belum diisi"}</td>
                  <td className="px-4 py-3">{d.jenjang_target ?? "Belum diisi"}</td>
                  {!hasil.disimpan && (
                    <td className="px-4 py-3">
                      <Lencana nada={d.sudah_ada ? "waspada" : "ok"}>{d.sudah_ada ? "Diperbarui" : "Baru"}</Lencana>
                    </td>
                  )}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

export function DaftarJumlah({ judul, data, total }: { judul: string; data: JumlahPerNilai[]; total: number }) {
  return (
    <Kartu className="space-y-3">
      <h2 className="text-base font-bold text-navy">{judul}</h2>
      {data.length === 0 ? (
        <p className="text-sm text-muted">Belum ada data.</p>
      ) : (
        <ul className="space-y-3">
          {data.map((d) => (
            <li key={d.nilai}>
              <div className="mb-1 flex justify-between gap-3 text-sm">
                <span className="truncate text-ink first-letter:uppercase">{d.nilai}</span>
                <span className="font-semibold tabular-nums text-navy">{d.jumlah}</span>
              </div>
              <BarProgres nilai={persen(d.jumlah, total)} label={`${d.nilai}: ${d.jumlah} dari ${total}`} />
            </li>
          ))}
        </ul>
      )}
    </Kartu>
  );
}
