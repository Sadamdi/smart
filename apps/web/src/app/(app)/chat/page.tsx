"use client";
import { useQueryClient } from "@tanstack/react-query";
import { BarChart3, Download, MessageCircle, Paperclip, Pencil, Plus, RotateCcw, SendHorizonal, Square, Trash2, Upload, X } from "lucide-react";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { GelembungChat } from "@/components/GelembungChat";
import { PratinjauLampiran } from "@/components/PratinjauLampiran";
import { TeksMarkdown } from "@/components/TeksMarkdown";
import { GalatState, MemuatState, pesanGalat } from "@/components/state";
import { JudulHalaman, Kartu, Masukan, Tombol } from "@/components/ui";
import { ApiError, alirSse, api, kirim } from "@/lib/api";
import { useAksi, useRiwayatChat, useSaranChat, useSaya, useSesiChat, useStatistikChat, useStatusChat } from "@/lib/hooks";
import type { Chat, SesiChat } from "@/lib/types";

const PESAN_MAKS = 2000;
/** Penanda lampiran di akhir pesan: [Lampiran: a.pdf; b.docx]. */
function pisahLampiran(pesan: string): { teks: string; nama: string[] } {
  const m = /\n?\[Lampiran: ([^\]]+)\]\s*$/.exec(pesan);
  if (!m) return { teks: pesan, nama: [] };
  return { teks: pesan.slice(0, m.index).trimEnd(), nama: m[1].split(";").map((x) => x.trim()).filter(Boolean) };
}

const SARAN_UMUM = ["Beasiswa apa yang tenggatnya paling dekat?", "Berkas apa yang harus saya siapkan?"];
const SARAN = {
  mahasiswa: [...SARAN_UMUM, "Beasiswa S2 apa yang sesuai dengan IPK saya?"],
  dosen: [...SARAN_UMUM, "Beasiswa S3 apa yang sesuai dengan bidang ilmu saya?"],
};

export default function Asisten() {
  const qc = useQueryClient();
  const status = useStatusChat();
  const saya = useSaya().data;
  const sesi = useSesiChat();
  /** Pilihan pengguna: undefined = belum memilih (sesi terbaru dibuka), null = percakapan baru, selain itu id sesi. */
  const [pilihan, setPilihan] = useState<string | null | undefined>(undefined);
  const [pesan, setPesan] = useState("");
  const [menunggu, setMenunggu] = useState<string | null>(null);
  const daftarSesi: SesiChat[] = sesi.data ?? [];
  // Sesi yang dibuka diturunkan dari pilihan dan daftar (tanpa efek): sesi yang sudah dihapus tidak boleh tetap menjadi
  // tujuan pesan. Daftar dianggap basi selama masih dimuat ulang.
  const sesiHilang = pilihan != null && !menunggu && sesi.isSuccess && !sesi.isFetching && !daftarSesi.some((x) => x.id === pilihan);
  const sesiId: string | null = pilihan === undefined ? (daftarSesi[0]?.id ?? null) : sesiHilang ? null : pilihan;
  const riwayat = useRiwayatChat(sesiId);
  const [galat, setGalat] = useState<unknown>(null);
  const [sementara, setSementara] = useState("");
  const batal = useRef<AbortController | null>(null);
  const dasar = useRef<HTMLDivElement>(null);

  const statistik = useStatistikChat();
  const [lihatStat, setLihatStat] = useState(false);
  const [lampiran, setLampiran] = useState<{ id: string; nama: string }[]>([]);
  const [mengunggah, setMengunggah] = useState(false);
  const [cadangan, setCadangan] = useState<unknown[] | null>(null);
  const [info, setInfo] = useState("");
  const berkasRef = useRef<HTMLInputElement>(null);
  const pulihRef = useRef<HTMLInputElement>(null);
  const segar = ["chat"];
  const hapus = useAksi(async () => {
    setCadangan((await api<unknown[]>("/chat/ekspor")).data);
    return kirim("/chat/riwayat", "DELETE");
  }, segar);
  const pulihkan = useAksi((butir: unknown[]) => kirim<{ dipulihkan: number }>("/chat/impor", "POST", { butir }), segar);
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
    setPilihan(id);
    setGalat(null);
    setLampiran([]);
  }

  function sesiBaru() {
    if (menunggu) return;
    setPilihan(null);
    setGalat(null);
    setLampiran([]);
  }

  async function gantiNama(s: SesiChat) {
    const baru = window.prompt("Nama percakapan", s.judul)?.trim();
    if (!baru) return;
    await kirim(`/chat/sesi/${s.id}`, "PATCH", { judul: baru });
    void qc.invalidateQueries({ queryKey: ["chat", "sesi"] });
  }

  async function hapusSesi(s: SesiChat) {
    if (menunggu || !window.confirm(`Hapus percakapan "${s.judul}" beserta isinya?`)) return;
    await kirim(`/chat/sesi/${s.id}`, "DELETE");
    if (s.id === sesiId) setPilihan(null);
    void qc.invalidateQueries({ queryKey: ["chat"] });
  }

  useEffect(() => {
    dasar.current?.scrollIntoView?.({ block: "end" });
  }, [daftar.length, menunggu]);

  /** Mengirim pesan dan menampilkan jawaban bertahap (per potongan); dapat dihentikan, jawaban yang dibatalkan tidak disimpan. */
  async function kirimPesan(e: React.FormEvent) {
    e.preventDefault();
    const isi = pesan.trim();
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
  const saranModel = useSaranChat(sesiId, daftar.length > 0 && !menunggu && tersedia !== false);
  const saranLanjutan = (saranModel.data ?? []).slice(0, 4);

  return (
    <div className="halaman-masuk">
      <JudulHalaman
        judul="Asisten"
        deskripsi="Tanyakan syarat, tenggat, atau berkas beasiswa. Jawaban memakai data beasiswa yang tercatat di SMART."
        aksi={
          <div className="flex flex-wrap gap-2">
            <Tombol varian="hantu" onClick={() => setLihatStat((v) => !v)} aria-expanded={lihatStat}>
              <BarChart3 className="h-4 w-4" aria-hidden /> Statistik
            </Tombol>
            <Tombol varian="hantu" onClick={unduhCadangan} disabled={daftar.length === 0}>
              <Download className="h-4 w-4" aria-hidden /> Cadangkan
            </Tombol>
            <Tombol varian="hantu" onClick={() => pulihRef.current?.click()}>
              <Upload className="h-4 w-4" aria-hidden /> Pulihkan
            </Tombol>
            {daftar.length > 0 && (
              <Tombol varian="hantu" onClick={() => hapus.mutate()} disabled={hapus.isPending}>
                <Trash2 className="h-4 w-4" aria-hidden /> Hapus riwayat
              </Tombol>
            )}
          </div>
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
      <aside aria-label="Daftar percakapan" className="h-fit rounded-kartu border border-c4/60 bg-card p-3 shadow-kartu">
        <Tombol type="button" onClick={sesiBaru} disabled={!!menunggu} className="w-full">
          <Plus className="h-4 w-4" aria-hidden /> Percakapan baru
        </Tombol>
        <ul className="mt-3 max-h-[50vh] space-y-1 overflow-y-auto">
          {daftarSesi.length === 0 && <li className="px-2 py-1 text-xs text-muted">Belum ada percakapan.</li>}
          {daftarSesi.map((s) => (
            <li key={s.id} className={`group flex items-center gap-1 rounded-[12px] ${s.id === sesiId ? "bg-c2" : "hover:bg-c2/60"}`}>
              <button type="button" onClick={() => pilihSesi(s.id)} aria-current={s.id === sesiId ? "true" : undefined} className="min-h-11 flex-1 truncate px-3 py-2 text-left text-sm font-medium text-navy">
                {s.judul}
              </button>
              <button type="button" aria-label={`Ganti nama ${s.judul}`} onClick={() => void gantiNama(s)} className="p-1.5 text-muted hover:text-ink">
                <Pencil className="h-3.5 w-3.5" aria-hidden />
              </button>
              <button type="button" aria-label={`Hapus ${s.judul}`} onClick={() => void hapusSesi(s)} className="p-1.5 text-muted hover:text-danger">
                <Trash2 className="h-3.5 w-3.5" aria-hidden />
              </button>
            </li>
          ))}
        </ul>
      </aside>
      <Kartu className="flex min-h-[420px] flex-col overflow-hidden !p-0">
        <p className="border-b border-c4/60 px-4 py-2 text-sm font-bold text-navy sm:px-6">{sesiAktif?.judul ?? "Percakapan baru"}</p>
        <div className="flex-1 space-y-4 overflow-y-auto p-4 sm:p-6" style={{ maxHeight: "60vh" }} aria-live="polite">
          {sesiId !== null && riwayat.isPending ? (
            <MemuatState baris={2} />
          ) : riwayat.isError ? (
            <GalatState galat={riwayat.error} onCoba={() => riwayat.refetch()} />
          ) : daftar.length === 0 && !menunggu ? (
            <div className="flex flex-col items-center py-8 text-center">
              <span className="mb-3 flex h-14 w-14 items-center justify-center rounded-full bg-c2 text-primary">
                <MessageCircle className="h-7 w-7" aria-hidden />
              </span>
              <p className="text-base font-bold text-navy">Belum ada percakapan</p>
              <p className="mt-1 max-w-sm text-sm text-ink">Mulai dengan bertanya. Pilih salah satu saran di bawah atau tulis pertanyaan sendiri.</p>
              <div className="mt-4 flex flex-wrap justify-center gap-2">
                {SARAN[saya?.peran === "dosen" ? "dosen" : "mahasiswa"].map((s) => (
                  <button
                    key={s}
                    type="button"
                    disabled={tersedia === false}
                    onClick={() => setPesan(s)}
                    className="min-h-11 rounded-full border border-c4 bg-card px-4 py-2 text-sm font-medium text-navy transition-colors hover:bg-c2 disabled:opacity-60"
                  >
                    {s}
                  </button>
                ))}
              </div>
            </div>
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
              <button type="button" aria-label="Hapus percakapan ini" onClick={() => hapusSatu.mutate(c.id)} className="ml-auto block text-xs text-muted underline">
                Hapus
              </button>
              {c.jawaban && (
                <GelembungChat dari="asisten">
                  <TeksMarkdown teks={c.jawaban} />
                  <span className="mt-2 block text-xs text-muted">Dijawab layanan AI server</span>
                  {c.rujukan.length > 0 && (
                    <span className="mt-2 block border-t border-c4 pt-2 text-xs">
                      Sumber data beasiswa SMART:{" "}
                      {c.rujukan.map((r, i) => (
                        <span key={r.id}>
                          {i > 0 && ", "}
                          <Link href={`/beasiswa/${r.id}`} className="font-semibold text-primary underline">
                            {r.nama}
                          </Link>
                        </span>
                      ))}
                    </span>
                  )}
                </GelembungChat>
              )}
            </div>
          ))}
          {menunggu && (
            <div className="space-y-2">
              <GelembungChat dari="pengguna">{menunggu}</GelembungChat>
              <GelembungChat dari="asisten">{sementara ? <TeksMarkdown teks={sementara} /> : "Menyusun jawaban..."}</GelembungChat>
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
                onClick={() => setPesan(q)}
                className="min-h-11 shrink-0 rounded-full border border-c4 bg-card px-4 py-2 text-sm font-medium text-navy transition-colors hover:bg-c2"
              >
                {q}
              </button>
            ))}
          </div>
        )}
        <form onSubmit={kirimPesan} className="flex gap-2 border-t border-c4/60 p-4">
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
          <Masukan aria-label="Pesan" placeholder="Tulis pertanyaan" maxLength={PESAN_MAKS} value={pesan} onChange={(e) => setPesan(e.target.value)} disabled={tersedia === false} />
          {menunggu ? (
            <Tombol type="button" aria-label="Hentikan" onClick={hentikan}>
              <Square className="h-4 w-4" aria-hidden />
            </Tombol>
          ) : (
            <Tombol type="submit" aria-label="Kirim" disabled={!pesan.trim() || tersedia === false}>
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
    </div>
  );
}
