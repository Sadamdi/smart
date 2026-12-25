"use client";
import { useQueryClient } from "@tanstack/react-query";
import { ArrowRight, BarChart3, Clock, Download, FileText, MessageCircle, MessagesSquare, Paperclip, Pencil, Plus, RotateCcw, SendHorizonal, Square, Star, Trash2, Upload, X } from "lucide-react";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { GelembungChat } from "@/components/GelembungChat";
import { Lembar } from "@/components/Lembar";
import { LembarYakin, type Yakin } from "@/components/LembarYakin";
import { PemandanganLaut } from "@/components/PemandanganLaut";
import { PratinjauLampiran } from "@/components/PratinjauLampiran";
import { SumberJawaban } from "@/components/SumberJawaban";
import { TeksMarkdown } from "@/components/TeksMarkdown";
import { GalatState, MemuatState, pesanGalat } from "@/components/state";
import { JudulHalaman, Kartu, Masukan, Tombol } from "@/components/ui";
import { ApiError, alirSse, api, kirim } from "@/lib/api";
import { useAksi, useRiwayatChat, useSaranChat, useSaya, useSesiChat, useStatistikChat, useStatusChat } from "@/lib/hooks";
import { pisahJawaban } from "@/lib/sumber";
import type { Chat, SesiChat } from "@/lib/types";

const PESAN_MAKS = 2000;
/** Penanda lampiran di akhir pesan: [Lampiran: a.pdf; b.docx]. */
function pisahLampiran(pesan: string): { teks: string; nama: string[] } {
  const m = /\n?\[Lampiran: ([^\]]+)\]\s*$/.exec(pesan);
  if (!m) return { teks: pesan, nama: [] };
  return { teks: pesan.slice(0, m.index).trimEnd(), nama: m[1].split(";").map((x) => x.trim()).filter(Boolean) };
}

const IKON_SARAN = [Clock, FileText, Star];
const SARAN_UMUM = ["Beasiswa apa yang tenggatnya paling dekat?", "Berkas apa yang harus saya siapkan?"];
const SARAN = {
  mahasiswa: [...SARAN_UMUM, "Beasiswa S2 apa yang sesuai dengan IPK saya?"],
  dosen: [...SARAN_UMUM, "Beasiswa S3 apa yang sesuai dengan bidang ilmu saya?"],
  admin_instansi: ["Beasiswa S3 apa yang dibuka untuk dosen?", "Beasiswa apa yang tenggatnya paling dekat?", "Apa syarat umum beasiswa S3 luar negeri?"],
};

export default function Asisten() {
  const qc = useQueryClient();
  const status = useStatusChat();
  const saya = useSaya().data;
  const sesi = useSesiChat();
  /** Pilihan pengguna: null = percakapan baru (bawaan, walau ada riwayat), selain itu id sesi yang dibuka dari daftar. */
  const [pilihan, setPilihan] = useState<string | null>(null);
  const [pesan, setPesan] = useState("");
  const [menunggu, setMenunggu] = useState<string | null>(null);
  const daftarSesi: SesiChat[] = sesi.data ?? [];
  // Sesi yang dibuka diturunkan dari pilihan dan daftar (tanpa efek): sesi yang sudah dihapus tidak boleh tetap menjadi
  // tujuan pesan. Daftar dianggap basi selama masih dimuat ulang.
  const sesiHilang = pilihan !== null && !menunggu && sesi.isSuccess && !sesi.isFetching && !daftarSesi.some((x) => x.id === pilihan);
  const sesiId: string | null = sesiHilang ? null : pilihan;
  const riwayat = useRiwayatChat(sesiId);
  const [galat, setGalat] = useState<unknown>(null);
  const [sementara, setSementara] = useState("");
  const batal = useRef<AbortController | null>(null);
  const dasar = useRef<HTMLDivElement>(null);

  const statistik = useStatistikChat();
  const [lihatStat, setLihatStat] = useState(false);
  /** HP: daftar percakapan dan alatnya ada di lembar, supaya obrolan langsung terlihat. */
  const [laci, setLaci] = useState(false);
  const [lampiran, setLampiran] = useState<{ id: string; nama: string }[]>([]);
  const [mengunggah, setMengunggah] = useState(false);
  const [cadangan, setCadangan] = useState<unknown[] | null>(null);
  const [info, setInfo] = useState("");
  const berkasRef = useRef<HTMLInputElement>(null);
  const pesanRef = useRef<HTMLInputElement>(null);
  const pulihRef = useRef<HTMLInputElement>(null);
  const segar = ["chat"];
  const hapus = useAksi(async () => {
    setCadangan((await api<unknown[]>("/chat/ekspor")).data);
    return kirim("/chat/riwayat", "DELETE");
  }, segar);
  const pulihkan = useAksi((butir: unknown[]) => kirim<{ dipulihkan: number }>("/chat/impor", "POST", { butir }), segar);
  const [yakin, setYakin] = useState<Yakin | null>(null);
  const hapusSatu = useAksi((id: string) => kirim(`/chat/riwayat/${id}`, "DELETE"), segar);

  async function lampirkan(f: File | undefined) {
    if (!f || lampiran.length >= 3) return;
    setMengunggah(true);
    setGalat(null);
    try {
      const fd = new FormData();
      fd.set("jenis", "cv");
      fd.set("berkas", f);
      const d = (await api<{ id: string; nama_berkas: string }>("/me/dokumen", { method: "POST", body: fd })).data;
      setLampiran((l) => [...l, { id: d.id, nama: d.nama_berkas }]);
    } catch (x) {
      setGalat(x);
    } finally {
      setMengunggah(false);
    }
  }

  async function unduhCadangan() {
    const butir = (await api<unknown[]>("/chat/ekspor")).data;
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([JSON.stringify(butir, null, 1)], { type: "application/json" }));
    a.download = "cadangan-chat-smart.json";
    a.click();
    URL.revokeObjectURL(a.href);
  }

  async function pulihDariBerkas(f: File | undefined) {
    if (!f) return;
    try {
      const butir = JSON.parse(await f.text());
      if (!Array.isArray(butir)) throw new Error("bukan daftar");
      const r = await pulihkan.mutateAsync(butir);
      setInfo(`${r.data.dipulihkan} percakapan dipulihkan`);
    } catch {
      setInfo("Berkas cadangan tidak valid");
    }
  }
  const daftar = [...(riwayat.data ?? [])].sort((a, b) => a.waktu.localeCompare(b.waktu));
  const sesiAktif = daftarSesi.find((x) => x.id === sesiId);

  function pilihSesi(id: string) {
    if (menunggu) return;
    setLaci(false);
    setPilihan(id);
    setGalat(null);
    setLampiran([]);
  }

  function sesiBaru() {
    if (menunggu) return;
    setLaci(false);
    setPilihan(null);
    setGalat(null);
    setLampiran([]);
  }

  /** Laci riwayat ditutup dulu supaya hanya ada satu lembar di layar. */
  function tanya(y: Yakin) {
    setLaci(false);
    setYakin(y);
  }

  const gantiNama = (s: SesiChat) =>
    tanya({
      judul: "Ganti nama percakapan",
      aksi: "Simpan nama",
      isian: { label: "Nama percakapan", nilai: s.judul, maks: 120 },
      jalankan: async (judul) => {
        await kirim(`/chat/sesi/${s.id}`, "PATCH", { judul });
        void qc.invalidateQueries({ queryKey: ["chat", "sesi"] });
      },
    });

  function hapusSesi(s: SesiChat) {
    if (menunggu) return;
    tanya({
      judul: "Hapus percakapan",
      pesan: `Percakapan "${s.judul}" beserta isinya akan dihapus dan tidak dapat dikembalikan.`,
      aksi: "Hapus percakapan",
      jalankan: async () => {
        await kirim(`/chat/sesi/${s.id}`, "DELETE");
        if (s.id === sesiId) setPilihan(null);
        void qc.invalidateQueries({ queryKey: ["chat"] });
      },
    });
  }

  useEffect(() => {
    if (daftar.length === 0 && !menunggu) return;
    dasar.current?.scrollIntoView?.({ block: "end" });
  }, [daftar.length, menunggu]);

  /** Mengirim pesan dan menampilkan jawaban bertahap (per potongan); dapat dihentikan, jawaban yang dibatalkan tidak disimpan. */
  async function tanyakan(teksPesan: string) {
    const isi = teksPesan.trim();
    if (!isi || menunggu) return;
    setGalat(null);
    setMenunggu(isi);
    setSementara("");
    setPesan("");
    const kontrol = new AbortController();
    batal.current = kontrol;
    let teks = "";
    let rangka = 0;
    try {
      let tujuan = sesiId;
      if (tujuan === null) {
        // Percakapan baru: sesinya dibuat dulu; judulnya diberi AI dari topik setelah jawaban pertama.
        tujuan = (await kirim<SesiChat>("/chat/sesi", "POST", {})).data.id;
        setPilihan(tujuan);
        await qc.invalidateQueries({ queryKey: ["chat", "sesi"] });
      }
      for await (const k of alirSse("/chat/stream", { pesan: isi, sesi_id: tujuan, dokumen_ids: lampiran.map((l) => l.id) }, kontrol.signal)) {
        const j = JSON.parse(k.data) as Record<string, unknown>;
        if (k.peristiwa === "token") {
          teks += String(j.t ?? "");
          if (!rangka) {
            rangka = requestAnimationFrame(() => {
              rangka = 0;
              setSementara(teks);
            });
          }
        } else if (k.peristiwa === "selesai") {
          setLampiran([]);
          void qc.invalidateQueries({ queryKey: ["chat", "statistik"] });
          void qc.invalidateQueries({ queryKey: ["memori"] });
          qc.setQueryData<Chat[]>(["chat", "riwayat", tujuan], (lama) => [...(lama ?? []), j as unknown as Chat]);
          void qc.invalidateQueries({ queryKey: ["chat", "sesi"] });
        } else if (k.peristiwa === "judul") {
          void qc.invalidateQueries({ queryKey: ["chat", "sesi"] });
        } else if (k.peristiwa === "galat") {
          throw new ApiError("AI", String(j.pesan ?? "Layanan AI sedang tidak tersedia"), 503);
        }
      }
      if (kontrol.signal.aborted) setPesan(isi);
    } catch (x) {
      setGalat(x);
      setPesan(isi);
    } finally {
      if (rangka) cancelAnimationFrame(rangka);
      batal.current = null;
      setMenunggu(null);
      setSementara("");
    }
  }

  function hentikan() {
    batal.current?.abort();
  }

  const tersedia = status.data?.tersedia;
  const kosong = daftar.length === 0 && !menunggu;
  const saranModel = useSaranChat(sesiId, daftar.length > 0 && !menunggu && tersedia !== false);
  const saranLanjutan = (saranModel.data ?? []).slice(0, 4);

  const aksiRiwayat = (
    <>
            <Tombol varian="hantu" onClick={() => {
              setLihatStat((v) => !v);
              setLaci(false);
            }} aria-expanded={lihatStat}>
              <BarChart3 className="h-4 w-4" aria-hidden /> Statistik
            </Tombol>
            <Tombol varian="hantu" onClick={unduhCadangan} disabled={daftarSesi.length === 0}>
              <Download className="h-4 w-4" aria-hidden /> Cadangkan
            </Tombol>
            <Tombol varian="hantu" onClick={() => pulihRef.current?.click()}>
              <Upload className="h-4 w-4" aria-hidden /> Pulihkan
            </Tombol>
            {daftarSesi.length > 0 && (
              <Tombol varian="hantu" onClick={() => tanya({
                judul: "Hapus semua percakapan",
                pesan: `${daftarSesi.length} percakapan beserta isinya akan dihapus dan tidak dapat dikembalikan. Tekan Cadangkan lebih dulu bila masih ingin menyimpannya.`,
                aksi: "Hapus semua",
                jalankan: () => hapus.mutateAsync(),
              })}>
                <Trash2 className="h-4 w-4" aria-hidden /> Hapus riwayat
              </Tombol>
            )}
    </>
  );
  const daftarPercakapan = (
    <>
        <Tombol type="button" onClick={sesiBaru} disabled={!!menunggu} className="w-full">
          <Plus className="h-4 w-4" aria-hidden /> Percakapan baru
        </Tombol>
        <ul className="mt-3 space-y-1 overflow-y-auto md:max-h-[50vh]">
          {daftarSesi.length === 0 && <li className="px-2 py-1 text-xs text-muted">Belum ada percakapan.</li>}
          {daftarSesi.map((s) => (
            <li key={s.id} className={`group flex items-center gap-1 rounded-[12px] ${s.id === sesiId ? "bg-c2" : "hover:bg-c2/60"}`}>
              <button type="button" onClick={() => pilihSesi(s.id)} aria-current={s.id === sesiId ? "true" : undefined} className="min-h-11 min-w-0 flex-1 truncate px-3 py-2 text-left text-sm font-medium text-navy">
                {s.judul}
              </button>
              <button type="button" aria-label={`Ganti nama ${s.judul}`} onClick={() => gantiNama(s)} className="flex h-11 w-9 shrink-0 items-center justify-center text-muted hover:text-ink">
                <Pencil className="h-4 w-4" aria-hidden />
              </button>
              <button type="button" aria-label={`Hapus ${s.judul}`} onClick={() => hapusSesi(s)} className="flex h-11 w-9 shrink-0 items-center justify-center text-muted hover:text-danger">
                <Trash2 className="h-4 w-4" aria-hidden />
              </button>
            </li>
          ))}
        </ul>
    </>
  );

  return (
    <div className="halaman-masuk">
      <JudulHalaman
        judul="Asisten"
        deskripsi="Tanyakan syarat, tenggat, atau berkas beasiswa. Jawaban memakai data beasiswa yang tercatat di SMART."
        aksi={
          <>
            <div className="hidden flex-wrap gap-2 md:flex">{aksiRiwayat}</div>
            <Tombol varian="sekunder" className="md:hidden" onClick={() => setLaci(true)}>
              <MessagesSquare className="h-4 w-4" aria-hidden /> Percakapan
            </Tombol>
          </>
        }
      />
      <input ref={pulihRef} type="file" accept="application/json,.json" hidden aria-label="Berkas cadangan" onChange={(e) => void pulihDariBerkas(e.target.files?.[0])} />
      {cadangan && cadangan.length > 0 && daftar.length === 0 && (
        <p className="mb-3 flex items-center gap-3 rounded-[14px] bg-c2 px-4 py-2 text-sm">
          Riwayat dihapus.
          <Tombol
            varian="hantu"
            onClick={() => {
              pulihkan.mutate(cadangan);
              setCadangan(null);
            }}
          >
            <RotateCcw className="h-4 w-4" aria-hidden /> Urungkan
          </Tombol>
        </p>
      )}
      {info && (
        <p role="status" className="mb-3 text-sm text-ink">
          {info}
        </p>
      )}
      {lihatStat && statistik.data && (
        <Kartu className="mb-4 text-sm">
          <p className="font-bold text-navy">Statistik asisten</p>
          <p className="mt-1 text-xs text-muted">Token adalah perkiraan (karakter dibagi 4), bukan tagihan.</p>
          <dl className="mt-3 grid grid-cols-2 gap-2 sm:grid-cols-4">
            {[
              ["Pertanyaan", statistik.data.jumlah],
              ["Percakapan", statistik.data.jumlah_sesi ?? 0],
              ["Token masuk", statistik.data.token_masuk ?? 0],
              ["Token keluar", statistik.data.token_keluar ?? 0],
            ].map(([l, v]) => (
              <div key={l} className="rounded-[14px] border border-c4 bg-card px-3 py-2">
                <dd className="text-lg font-bold text-navy">{v}</dd>
                <dt className="text-xs text-muted">{l}</dt>
              </div>
            ))}
          </dl>
          {(statistik.data.per_hari ?? []).length > 0 && (
            <div className="mt-3">
              <p className="text-xs font-bold text-navy">7 hari terakhir</p>
              <div className="mt-2 flex h-24 items-end gap-2" role="img" aria-label="Grafik pertanyaan per hari">
                {(statistik.data.per_hari ?? []).map((h) => {
                  const maks = Math.max(1, ...(statistik.data?.per_hari ?? []).map((x) => x.jumlah));
                  return (
                    <div key={h.tanggal} className="flex flex-1 flex-col items-center justify-end gap-1">
                      <span className="text-[10px] text-ink">{h.jumlah}</span>
                      <span
                        className={`w-full rounded-md transition-[height] duration-500 ${h.jumlah ? "bg-primary" : "bg-c4"}`}
                        style={{ height: `${6 + (h.jumlah / maks) * 52}px` }}
                      />
                      <span className="text-[10px] text-muted">{h.tanggal.slice(-2)}</span>
                    </div>
                  );
                })}
              </div>
            </div>
          )}
          {(statistik.data.topik ?? []).length > 0 && (
            <div className="mt-3 flex flex-wrap gap-2">
              {(statistik.data.topik ?? []).map((t) => (
                <span key={t.kata} className="rounded-full border border-c4 bg-c1 px-3 py-1 text-xs font-semibold text-primary">
                  {t.kata} {t.jumlah}
                </span>
              ))}
            </div>
          )}
          {(statistik.data.per_sesi ?? []).length > 0 && (
            <div className="mt-3">
              <p className="text-xs font-bold text-navy">Pemakaian per percakapan</p>
              <ul className="mt-2 space-y-1">
                {(statistik.data.per_sesi ?? []).map((x) => (
                  <li key={x.judul + x.pertanyaan} className="flex items-center justify-between gap-3 rounded-[12px] border border-c4 bg-card px-3 py-2">
                    <span className="min-w-0 truncate font-semibold text-navy">
                      {x.judul} <span className="font-normal text-muted">({x.pertanyaan} pertanyaan)</span>
                    </span>
                    <span className="shrink-0 text-xs text-ink">
                      masuk {x.token_masuk}, keluar {x.token_keluar}
                    </span>
                  </li>
                ))}
              </ul>
            </div>
          )}
          {statistik.data.beasiswa_teratas.length > 0 && (
            <p className="mt-3">Paling sering dirujuk: {statistik.data.beasiswa_teratas.map((b) => `${b.nama} (${b.jumlah})`).join(", ")}</p>
          )}
        </Kartu>
      )}
      {tersedia === false && (
        <p className="mb-4 rounded-[14px] bg-danger-soft px-4 py-3 text-sm text-danger-ink">
          Asisten belum dapat menjawab saat ini. Anda tetap dapat menelusuri beasiswa, melihat rekomendasi, dan mengisi profil secara manual.
        </p>
      )}
      <div className="grid gap-4 md:grid-cols-[15rem_minmax(0,1fr)] xl:grid-cols-[15rem_minmax(0,1fr)_15rem]">
      <aside aria-label="Daftar percakapan" className="hidden h-fit rounded-kartu bg-card p-3 shadow-kartu md:block">
        {daftarPercakapan}
      </aside>
      {laci && (
        <Lembar judul="Percakapan" tutup={() => setLaci(false)}>
          {daftarPercakapan}
          <div className="mt-4 flex flex-wrap gap-1 border-t border-c4/60 pt-3">{aksiRiwayat}</div>
        </Lembar>
      )}
      <Kartu className="flex min-h-[420px] flex-col overflow-hidden !p-0">
        {!kosong && <p className="border-b border-c4/60 px-4 py-3 text-sm font-bold text-navy sm:px-6">{sesiAktif?.judul ?? "Percakapan baru"}</p>}
        <div className="flex-1 space-y-4 overflow-y-auto p-4 sm:p-6" style={{ maxHeight: kosong ? undefined : "60vh" }} aria-live="polite">
          {sesiId !== null && riwayat.isPending ? (
            <MemuatState baris={2} />
          ) : riwayat.isError ? (
            <GalatState galat={riwayat.error} onCoba={() => riwayat.refetch()} />
          ) : kosong ? (
            <>
              <div className="langit relative -mx-4 -mt-4 h-60 overflow-hidden sm:-mx-6 sm:-mt-6 sm:h-72">
                <PemandanganLaut mimik={{ rasa: "senang" }} posisi="bottom-9 left-1/2 w-40 -translate-x-1/2 sm:w-48" />
                <div aria-hidden className="absolute inset-x-0 -bottom-px h-6 rounded-t-[24px] bg-card" />
              </div>
              <div>
                <h2 className="text-2xl font-extrabold text-navy">Mau tanya apa?</h2>
                <p className="mt-1 text-sm text-muted">Nyala menjawab dari data beasiswa di SMART.</p>
              </div>
              <ul className="grid gap-2.5">
                {(SARAN[saya?.peran as keyof typeof SARAN] ?? SARAN.mahasiswa).map((s, i) => {
                  const Ikon = IKON_SARAN[i % IKON_SARAN.length];
                  return (
                    <li key={s}>
                      <button
                        type="button"
                        disabled={tersedia === false}
                        onClick={() => void tanyakan(s)}
                        className="flex min-h-14 w-full items-center gap-3 rounded-[18px] border border-c3 bg-c1 px-4 py-2.5 text-left text-sm font-bold text-navy transition-colors hover:bg-c2 disabled:opacity-60"
                      >
                        <Ikon className="h-5 w-5 shrink-0 text-primary" aria-hidden />
                        <span className="min-w-0 flex-1">{s}</span>
                        <ArrowRight className="h-4 w-4 shrink-0 text-primary" aria-hidden />
                      </button>
                    </li>
                  );
                })}
              </ul>
              {daftarSesi[0] && (
                <button type="button" onClick={() => pilihSesi(daftarSesi[0].id)} className="flex min-h-11 max-w-full items-center gap-2 text-sm font-semibold text-primary hover:underline">
                  <MessageCircle className="h-4 w-4 shrink-0" aria-hidden />
                  <span className="min-w-0 truncate">Lanjutkan: {daftarSesi[0].judul}</span>
                </button>
              )}
            </>
          ) : null}
          {daftar.map((c) => (
            <div key={c.id} className="space-y-2">
              <GelembungChat dari="pengguna">
                {pisahLampiran(c.pesan).nama.length > 0 && (
                  <span className="mb-1 flex flex-wrap gap-1.5">
                    {pisahLampiran(c.pesan).nama.map((n) => (
                      <PratinjauLampiran key={n} nama={n} />
                    ))}
                  </span>
                )}
                {pisahLampiran(c.pesan).teks}
              </GelembungChat>
              <button type="button" aria-label="Hapus pertanyaan ini beserta jawabannya" onClick={() => tanya({
                judul: "Hapus pertanyaan ini",
                pesan: "Pertanyaan dan jawabannya akan dihapus dari percakapan.",
                aksi: "Hapus",
                jalankan: () => hapusSatu.mutateAsync(c.id),
              })} className="ml-auto flex h-11 w-11 items-center justify-center rounded-full text-muted hover:bg-c2 hover:text-danger">
                <Trash2 className="h-4 w-4" aria-hidden />
              </button>
              {c.jawaban && (
                <GelembungChat dari="asisten">
                  <TeksMarkdown teks={pisahJawaban(c.jawaban).teks} />
                  <SumberJawaban dari={pisahJawaban(c.jawaban).dari} rujukan={c.rujukan} />
                </GelembungChat>
              )}
            </div>
          ))}
          {menunggu && (
            <div className="space-y-2">
              <GelembungChat dari="pengguna">{menunggu}</GelembungChat>
              <GelembungChat dari="asisten">{sementara ? <TeksMarkdown teks={pisahJawaban(sementara).teks} /> : "Menyusun jawaban..."}</GelembungChat>
            </div>
          )}
          <div ref={dasar} />
        </div>
        {galat != null && (
          <p role="alert" className="mx-4 mb-3 rounded-kontrol bg-danger-soft sm:mx-6 px-3 py-2 text-sm text-danger-ink">
            {pesanGalat(galat).ai
              ? "Layanan AI sedang tidak tersedia, jadi pesan belum terjawab. Coba lagi nanti atau telusuri beasiswa secara manual."
              : pesanGalat(galat).pesan}
          </p>
        )}
        {lampiran.length > 0 && (
          <ul className="flex flex-wrap gap-2 px-4 pt-3">
            {lampiran.map((l) => (
              <li key={l.id} className="inline-flex items-center gap-1 rounded-full bg-c2 px-3 py-1 text-xs">
                {l.nama}
                <button type="button" aria-label={`Lepas ${l.nama}`} onClick={() => setLampiran((x) => x.filter((y) => y.id !== l.id))}>
                  <X className="h-3 w-3" aria-hidden />
                </button>
              </li>
            ))}
          </ul>
        )}
        {saranLanjutan.length > 0 && !menunggu && (
          <div className="flex gap-2 overflow-x-auto px-4 pt-3" aria-label="Saran pertanyaan lanjutan">
            {saranLanjutan.map((q) => (
              <button
                key={q}
                type="button"
                onClick={() => void tanyakan(q)}
                className="min-h-11 shrink-0 rounded-full border border-c4 bg-card px-4 py-2 text-sm font-medium text-navy transition-colors hover:bg-c2"
              >
                {q}
              </button>
            ))}
          </div>
        )}
        <form
          onSubmit={(e) => {
            e.preventDefault();
            void tanyakan(pesan);
          }}
          className="flex gap-2 border-t border-c4/60 p-4">
          <input
            ref={berkasRef}
            type="file"
            hidden
            aria-label="Lampiran"
            accept=".pdf,.docx,.txt,.png,.jpg,.jpeg"
            onChange={(e) => {
              void lampirkan(e.target.files?.[0]);
              e.target.value = "";
            }}
          />
          <Tombol type="button" varian="hantu" aria-label="Lampirkan berkas" disabled={mengunggah || lampiran.length >= 3 || tersedia === false} onClick={() => berkasRef.current?.click()}>
            <Paperclip className="h-4 w-4" aria-hidden />
          </Tombol>
          <Masukan ref={pesanRef} aria-label="Pesan" placeholder="Tulis pertanyaanmu" className="!rounded-full px-5" maxLength={PESAN_MAKS} value={pesan} onChange={(e) => setPesan(e.target.value)} disabled={tersedia === false} />
          {menunggu ? (
            <Tombol type="button" className="!rounded-full !px-3.5" aria-label="Hentikan" onClick={hentikan}>
              <Square className="h-4 w-4" aria-hidden />
            </Tombol>
          ) : (
            <Tombol type="submit" className="!rounded-full !px-3.5" aria-label="Kirim" disabled={!pesan.trim() || tersedia === false}>
              <SendHorizonal className="h-4 w-4" aria-hidden />
            </Tombol>
          )}
        </form>
      </Kartu>
      <aside aria-label="Pengaturan Asisten" className="h-fit space-y-3 rounded-kartu bg-card p-4 shadow-kartu md:col-span-2 xl:col-span-1">
        <p className="text-sm font-bold text-navy">Pengaturan Asisten</p>
        <div role="status" className="inline-flex items-center gap-2 rounded-full bg-c2 px-3 py-1.5 text-sm">
          <span className={`h-2.5 w-2.5 rounded-full ${status.isPending ? "bg-line" : tersedia ? "bg-ok" : "bg-danger"}`} aria-hidden />
          <span className="text-ink">
            {status.isPending ? "Memeriksa layanan AI" : status.isError ? "Status layanan AI tidak diketahui" : tersedia ? "Layanan AI tersedia" : "Layanan AI sedang tidak tersedia"}
          </span>
        </div>
        <Link href="/memori" className="block rounded-[14px] bg-c1 p-3 text-sm hover:bg-c2">
          <span className="block font-bold text-navy">Memori Pintar</span>
          <span className="block text-xs text-muted">Atur hal yang diingat asisten.</span>
        </Link>
      </aside>
      </div>
      <p className="mt-3 text-xs text-muted">Nama, surel, telepon, dan nomor identitas disamarkan sebelum dikirim ke layanan AI. Berkas yang bisa dilampirkan: PDF, Word (.docx), teks, dan gambar PNG atau JPG; audio dan video belum didukung. Asisten mencatat sendiri hal penting dari percakapan ke Memori Pintar (atur di menu Memori Pintar). Jawaban asisten bukan jaminan diterima pada beasiswa mana pun.</p>
      {yakin && <LembarYakin y={yakin} tutup={() => setYakin(null)} />}
    </div>
  );
}
