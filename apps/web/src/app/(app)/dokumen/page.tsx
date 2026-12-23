"use client";
import { Eye, FileText, Trash2 } from "lucide-react";
import { useState } from "react";
import { KoreksiHasilBaca } from "@/components/KoreksiHasilBaca";
import { KolomUnggah } from "@/components/KolomUnggah";
import { KosongState, Tampil, pesanGalat } from "@/components/state";
import { ChipFilter, JudulBagian, JudulHalaman, Kartu, Lencana, Metrik, Tombol } from "@/components/ui";
import { api, kirim, unduhBerkas } from "@/lib/api";
import { kunci, useAksi, useDokumen } from "@/lib/hooks";
import { tanggalIndo } from "@/lib/format";
import { pesanTerapkan } from "@/lib/profil";
import type { Dokumen } from "@/lib/types";

type HasilTerapkan = { kolom_terisi: string[]; catatan?: string | null };

const JENIS: Record<string, string> = { cv: "CV", sertifikat: "Sertifikat", pengalaman_organisasi: "Pengalaman organisasi" };
const STATUS: Record<string, string> = { selesai: "Terbaca", gagal: "Gagal dibaca, isi manual", diproses: "Diproses" };
const LABEL_HASIL: Record<string, string> = {
  ipk: "IPK",
  semester: "Semester",
  skor_bahasa: "Skor bahasa",
  pengalaman_organisasi: "Organisasi",
};

function ringkasHasil(h?: Record<string, unknown> | null) {
  if (!h) return [];
  return Object.entries(h)
    .filter(([k]) => k in LABEL_HASIL)
    .map(([k, v]) => [
      LABEL_HASIL[k],
      typeof v === "object" && v !== null && !Array.isArray(v)
        ? Object.entries(v as Record<string, unknown>).map(([a, b]) => `${a.toUpperCase()} ${b}`).join(", ")
        : Array.isArray(v)
          ? v.join("; ")
          : String(v),
    ]);
}

function BarisDokumen({ d }: { d: Dokumen }) {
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
  const terapkan = useAksi(() => kirim<HasilTerapkan>(`/me/dokumen/${d.id}/terapkan-ke-profil`, "POST"), kunci.saya, kunci.dosen, ["rekomendasi"]);
  const ringkas = ringkasHasil(d.hasil_baca);
  const galat = hapus.error ?? simpan.error ?? terapkan.error;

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
              <dt className="text-muted">{k}:</dt>
              <dd className="text-navy">{v}</dd>
            </div>
          ))}
        </dl>
      )}
      {d.status_baca === "gagal" && <p className="mt-2 text-sm text-ink">Isi berkas tidak dapat dibaca otomatis. Anda dapat mengisi hasilnya secara manual.</p>}
      {galatBuka && <p role="alert" className="mt-2 text-sm text-danger">{galatBuka}</p>}
      <div className="mt-3 flex flex-wrap gap-2">
        <Tombol varian="sekunder" onClick={lihatAsli} disabled={membuka || !d.ada_berkas}>
          <Eye className="mr-1 h-4 w-4" aria-hidden />
          {d.ada_berkas ? (membuka ? "Membuka" : "Lihat berkas") : "Berkas tidak tersimpan"}
        </Tombol>
        <Tombol varian="sekunder" onClick={() => setKoreksi(!koreksi)}>
          {koreksi ? "Tutup koreksi" : "Koreksi hasil baca"}
        </Tombol>
        {ringkas.length > 0 && (
          <Tombol
            varian="hantu"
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
      {koreksi && <KoreksiHasilBaca dokumen={d} sibuk={simpan.isPending} onBatal={() => setKoreksi(false)} onSimpan={(h) => simpan.mutate(h, { onSuccess: () => setKoreksi(false) })} />}
    </li>
  );
}

export default function DokumenSaya() {
  const kueri = useDokumen();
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
      <JudulHalaman judul="Dokumen Saya" deskripsi="Unggah CV atau sertifikat. Sistem membaca nilai penting, lalu Anda dapat memeriksa dan menerapkannya ke profil." />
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
        <KolomUnggah onPilih={(f) => unggah.mutate(f)} sibuk={unggah.isPending} />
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
              pesan="Pilih jenis dokumen, lalu unggah CV atau sertifikat di kotak atas. Sistem akan membaca nilai pentingnya untuk mengisi profil lebih cepat."
            />
          }
        >
          {(daftar) => (
            <ul className="divide-y divide-c4 rounded-kartu bg-card shadow-kartu">
              {daftar
                .filter((x) => saring === null || x.jenis === saring)
                .map((x) => (
                  <BarisDokumen key={x.id} d={x} />
                ))}
            </ul>
          )}
        </Tampil>
      </section>
    </div>
  );
}
