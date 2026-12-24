"use client";
import { Eye, FileText, LockKeyhole, RefreshCw, Trash2 } from "lucide-react";
import { useState } from "react";
import { KoreksiHasilBaca } from "@/components/KoreksiHasilBaca";
import { KolomUnggah } from "@/components/KolomUnggah";
import { KosongState, Tampil, pesanGalat } from "@/components/state";
import { ChipFilter, JudulBagian, JudulHalaman, Kartu, Lencana, Metrik, Tombol } from "@/components/ui";
import { api, kirim, unduhBerkas } from "@/lib/api";
import { ringkasHasil } from "@/lib/hasilBaca";
import { kunci, useAksi, useDokumen, usePenyimpanan, useSaya } from "@/lib/hooks";
import { tanggalIndo } from "@/lib/format";
import { pesanTerapkan } from "@/lib/profil";
import type { Dokumen } from "@/lib/types";

const ukuran = (b: number) => (b < 1024 * 1024 ? `${Math.round(b / 1024)} KB` : `${(b / 1024 / 1024).toLocaleString("id-ID", { maximumFractionDigits: 1 })} MB`);

/** Pemakaian ruang, supaya batasnya terlihat sebelum unggahan ditolak. Yang dibersihkan hanya lampiran chat dan memori tak terpakai. */
function RuangDokumen() {
  const r = usePenyimpanan().data;
  const [info, setInfo] = useState<string | null>(null);
  const bersihkan = useAksi(() => kirim<{ dokumen_dihapus: number; memori_dihapus: number }>("/me/dokumen/penyimpanan/bersihkan", "POST"), kunci.dokumen, ["memori"]);
  if (!r) return null;
  return (
    <Kartu>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="min-w-0 flex-1 basis-60">
          <p className="text-sm font-semibold text-navy">
            Ruang terpakai {ukuran(r.terpakai_byte)} dari {ukuran(r.maks_byte)}
          </p>
          <div role="progressbar" aria-label="Ruang dokumen terpakai" aria-valuemin={0} aria-valuemax={100} aria-valuenow={Math.min(r.persen, 100)} className="mt-2 h-2 overflow-hidden rounded-full bg-c3">
            <div className={`h-full rounded-full ${r.persen >= 80 ? "bg-danger-fill" : "bg-fill"}`} style={{ width: `${Math.min(r.persen, 100)}%` }} />
          </div>
          <p className="mt-2 text-xs text-muted">
            {r.dokumen_profil} dokumen profil dan {r.dokumen_chat} lampiran chat. Dokumen profil tidak pernah dihapus otomatis.
          </p>
        </div>
        <Tombol
          varian="sekunder"
          disabled={bersihkan.isPending}
          onClick={() =>
            bersihkan.mutate(undefined, {
              onSuccess: ({ data: h }) => setInfo(h.dokumen_dihapus || h.memori_dihapus ? `Dibersihkan: ${h.dokumen_dihapus} lampiran chat dan ${h.memori_dihapus} butir memori.` : "Tidak ada yang perlu dibersihkan."),
              onError: (e) => setInfo(pesanGalat(e).pesan),
            })
          }
        >
          Bersihkan
        </Tombol>
      </div>
      {info && (
        <p role="status" className="mt-3 text-sm text-ink">
          {info}
        </p>
      )}
    </Kartu>
  );
}

type HasilTerapkan = { kolom_terisi: string[]; catatan?: string | null };

const JENIS: Record<string, string> = { cv: "CV", transkrip: "Transkrip nilai", sertifikat: "Sertifikat", pengalaman_organisasi: "Pengalaman organisasi" };
const STATUS: Record<string, string> = { selesai: "Terbaca", gagal: "Belum terbaca", diproses: "Diproses" };
function BarisDokumen({ d, peran }: { d: Dokumen; peran?: string }) {
  const [koreksi, setKoreksi] = useState(false);
  const [info, setInfo] = useState<string | null>(null);
  const [membuka, setMembuka] = useState(false);
  const [galatBuka, setGalatBuka] = useState<string | null>(null);
  const [yakinHapus, setYakinHapus] = useState(false);
  const lihatAsli = async () => {
    setMembuka(true);
    setGalatBuka(null);
    // Jendela dibuka saat klik (sebelum menunggu unduhan) agar tidak diblokir peramban.
    const bisaTampil = /\.(pdf|png|jpe?g|webp|gif|txt)$/i.test(d.nama_berkas);
    const jendela = bisaTampil ? window.open("", "_blank") : null;
    try {
      const url = URL.createObjectURL(await unduhBerkas(`/me/dokumen/${d.id}/berkas`));
      if (jendela) {
        jendela.opener = null;
        jendela.location.href = url;
      } else {
        const a = document.createElement("a");
        a.href = url;
        a.download = d.nama_berkas;
        a.click();
      }
      setTimeout(() => URL.revokeObjectURL(url), 60000);
    } catch (e) {
      jendela?.close();
      setGalatBuka(e instanceof Error ? e.message : "Gagal membuka berkas.");
    } finally {
      setMembuka(false);
    }
  };
  const hapus = useAksi(() => kirim(`/me/dokumen/${d.id}`, "DELETE"), kunci.dokumen);
  const simpan = useAksi((hasil: Record<string, unknown>) => kirim(`/me/dokumen/${d.id}/hasil-baca`, "PUT", { hasil_baca: hasil }), kunci.dokumen);
  const bacaUlang = useAksi(() => kirim(`/me/dokumen/${d.id}/baca-ulang`, "POST"), kunci.dokumen);
  const terapkan = useAksi(() => kirim<HasilTerapkan>(`/me/dokumen/${d.id}/terapkan-ke-profil`, "POST"), kunci.saya, kunci.dosen, ["rekomendasi"]);
  const ringkas = ringkasHasil(d.hasil_baca);
  const galat = hapus.error ?? simpan.error ?? terapkan.error ?? bacaUlang.error;

  return (
    <li className="p-5">
      <div className="flex flex-wrap items-start gap-3">
        <span className="flex h-11 w-11 items-center justify-center rounded-[14px] bg-c2 text-primary">
          <FileText className="h-5 w-5" aria-hidden />
        </span>
        <div className="min-w-0 flex-1">
          <p className="truncate font-bold text-navy">{d.nama_berkas}</p>
          <p className="mt-0.5 flex flex-wrap items-center gap-x-2 gap-y-1 text-xs text-muted">
            {JENIS[d.jenis] ?? d.jenis} <span aria-hidden>·</span> diunggah {tanggalIndo(d.tanggal_unggah)}
            <Lencana nada={d.status_baca === "selesai" ? "ok" : d.status_baca === "gagal" ? "bahaya" : "waspada"}>{STATUS[d.status_baca] ?? d.status_baca}</Lencana>
          </p>
        </div>
        <button type="button" aria-label={`Hapus ${d.nama_berkas}`} onClick={() => setYakinHapus(true)} disabled={hapus.isPending} className="flex h-11 w-11 items-center justify-center rounded-full text-muted hover:bg-danger-soft hover:text-danger">
          <Trash2 className="h-4 w-4" />
        </button>
      </div>
      {yakinHapus && (
        <div role="alertdialog" aria-label={`Hapus ${d.nama_berkas}?`} className="mt-3 flex flex-wrap items-center gap-2 rounded-[14px] bg-danger-soft px-4 py-3 text-sm text-danger-ink">
          <span className="min-w-0 flex-1">Hapus berkas ini? Data profil yang sudah terisi dari berkas ini tidak ikut terhapus.</span>
          <Tombol varian="hantu" onClick={() => setYakinHapus(false)}>
            Batal
          </Tombol>
          <Tombol onClick={() => hapus.mutate(undefined, { onSettled: () => setYakinHapus(false) })} disabled={hapus.isPending}>
            Hapus
          </Tombol>
        </div>
      )}
      {ringkas.length > 0 && (
        <dl className="mt-3 grid gap-x-6 gap-y-1 text-sm sm:grid-cols-2">
          {ringkas.map(([k, v]) => (
            <div key={k} className="flex gap-2">
              <dt className="shrink-0 text-muted">{k}</dt>
              <dd className="min-w-0 break-words font-semibold text-navy">{v}</dd>
            </div>
          ))}
        </dl>
      )}
      {d.status_baca === "gagal" && <p className="mt-3 rounded-[14px] bg-danger-soft px-4 py-3 text-sm text-danger-ink">{String(d.hasil_baca?.alasan_gagal ?? "Isi berkas tidak dapat dibaca otomatis.")} Datanya juga bisa diisi sendiri lewat Isi manual.</p>}
      {galatBuka && <p role="alert" className="mt-2 text-sm text-danger">{galatBuka}</p>}
      <div className="mt-3 flex flex-wrap gap-2">
        <Tombol varian="sekunder" onClick={lihatAsli} disabled={membuka || !d.ada_berkas}>
          <Eye className="h-4 w-4" aria-hidden />
          {d.ada_berkas ? (membuka ? "Membuka" : "Lihat berkas") : "Berkas tidak tersimpan"}
        </Tombol>
        <Tombol varian="sekunder" onClick={() => setKoreksi(!koreksi)}>
          {koreksi ? "Tutup" : ringkas.length ? "Koreksi" : "Isi manual"}
        </Tombol>
        {d.ada_berkas && ringkas.length === 0 && (
          <Tombol varian="sekunder" disabled={bacaUlang.isPending} onClick={() => bacaUlang.mutate(undefined)}>
            <RefreshCw className="h-4 w-4" aria-hidden /> {bacaUlang.isPending ? "Membaca" : "Baca ulang"}
          </Tombol>
        )}
        {ringkas.length > 0 && (
          <Tombol
            disabled={terapkan.isPending}
            onClick={() =>
              terapkan.mutate(undefined, {
                onSuccess: (r) => {
                  const { kolom_terisi, catatan } = (r as { data: HasilTerapkan }).data;
                  setInfo(pesanTerapkan(kolom_terisi, catatan));
                },
              })
            }
          >
            Terapkan ke profil
          </Tombol>
        )}
      </div>
      {info && (
        <p role="status" className="mt-2 text-sm text-ok">
          {info}
        </p>
      )}
      {galat && (
        <p role="alert" className="mt-2 text-sm text-danger">
          {pesanGalat(galat).pesan}
        </p>
      )}
      {koreksi && <KoreksiHasilBaca dokumen={d} peran={peran} sibuk={simpan.isPending} onBatal={() => setKoreksi(false)} onSimpan={(h) => simpan.mutate(h, { onSuccess: () => setKoreksi(false) })} />}
    </li>
  );
}

export default function DokumenSaya() {
  const kueri = useDokumen();
  const peran = useSaya().data?.peran;
  const [jenis, setJenis] = useState("cv");
  const [saring, setSaring] = useState<string | null>(null);
  const unggah = useAksi(
    async (f: File) => {
      const fd = new FormData();
      fd.set("jenis", jenis);
      fd.set("berkas", f);
      return api("/me/dokumen", { method: "POST", body: fd });
    },
    kunci.dokumen,
  );
  const d = kueri.data ?? [];

  return (
    <div className="halaman-masuk space-y-6">
      <JudulHalaman judul="Dokumen Saya" deskripsi={peran === "dosen" ? "Unggah CV atau berkas pendukung. SMART membacanya untuk mengisi profil akademik." : "Unggah CV, transkrip, atau sertifikat. SMART membacanya untuk mengisi profil."} />
      <Kartu>
        <JudulBagian>Unggah dokumen</JudulBagian>
        <p id="label-jenis" className="mb-2 text-sm font-semibold text-navy">
          Jenis dokumen
        </p>
        <div role="group" aria-labelledby="label-jenis" className="mb-4 flex flex-wrap gap-2">
          {Object.entries(JENIS).map(([k, v]) => (
            <ChipFilter key={k} aktif={jenis === k} onClick={() => setJenis(k)}>
              {v}
            </ChipFilter>
          ))}
        </div>
        <KolomUnggah onPilih={(f) => unggah.mutate(f)} sibuk={unggah.isPending} teksSibuk="Membaca, bisa sampai satu menit" />
        <p className="mt-3 flex items-start gap-2 text-xs text-muted">
          <LockKeyhole className="mt-0.5 h-4 w-4 shrink-0 text-ok" aria-hidden />
          <span>
            Berkas disimpan terkunci dan hanya bisa dibuka akunmu. Untuk PDF, DOCX, dan TXT, nomor identitas, email, dan telepon disamarkan sebelum dibaca AI. Foto dan hasil pindaian dibaca AI apa adanya, jadi tutup dulu bagian yang tidak ingin dibagikan.
          </span>
        </p>
        {unggah.isError && (
          <p role="alert" className="mt-2 text-sm text-danger">
            {pesanGalat(unggah.error).pesan}
          </p>
        )}
      </Kartu>
      <div className="grid grid-cols-3 gap-3 sm:gap-4">
        <Metrik label="Total" nilai={kueri.data ? d.length : "-"} memuat={kueri.isPending} />
        <Metrik label="Terbaca" nilai={kueri.data ? d.filter((x) => x.status_baca === "selesai").length : "-"} nada="utama" memuat={kueri.isPending} />
        <Metrik label="Isi manual" nilai={kueri.data ? d.filter((x) => x.status_baca === "gagal").length : "-"} memuat={kueri.isPending} />
      </div>
      <RuangDokumen />
      <section>
        <JudulBagian>Berkas tersimpan</JudulBagian>
        {d.length > 0 && (
          <div role="group" aria-label="Saring jenis" className="mb-4 flex flex-wrap gap-2">
            <ChipFilter aktif={saring === null} onClick={() => setSaring(null)}>
              Semua ({d.length})
            </ChipFilter>
            {Object.entries(JENIS)
              .filter(([k]) => d.some((x) => x.jenis === k))
              .map(([k, v]) => (
                <ChipFilter key={k} aktif={saring === k} onClick={() => setSaring(k)}>
                  {v} ({d.filter((x) => x.jenis === k).length})
                </ChipFilter>
              ))}
          </div>
        )}
        <Tampil
          kueri={kueri}
          kosong={
            <KosongState
              ikon={FileText}
              judul="Belum ada dokumen"
              pesan="Pilih jenis dokumen, lalu unggah berkasnya di kotak atas. Isinya dipakai untuk mengisi profil lebih cepat."
            />
          }
        >
          {(daftar) => (
            <ul className="divide-y divide-c4 rounded-kartu bg-card shadow-kartu">
              {daftar
                .filter((x) => saring === null || x.jenis === saring)
                .map((x) => (
                  <BarisDokumen key={x.id} d={x} peran={peran} />
                ))}
            </ul>
          )}
        </Tampil>
      </section>
    </div>
  );
}
