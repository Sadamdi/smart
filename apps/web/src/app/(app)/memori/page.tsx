"use client";
import { Award, Briefcase, Copy, Download, FileText, Heart, Info, Plus, StickyNote, Trash2, Trophy, User, Users, Wrench } from "lucide-react";
import { useState } from "react";
import { LembarYakin } from "@/components/LembarYakin";
import { GalatState, MemuatState } from "@/components/state";
import { JudulHalaman, Kartu, Masukan, Pilihan, Tombol } from "@/components/ui";
import { kirim } from "@/lib/api";
import { tanggalIndo } from "@/lib/format";
import { useAksi, useMemori, useStatistikMemori } from "@/lib/hooks";
import type { ButirMemori } from "@/lib/types";

const JENIS = ["keahlian", "prestasi", "organisasi", "sertifikat", "pengalaman", "minat", "kepribadian", "lainnya"];
const KUNCI = [["memori"]] as const;
const IKON: Record<string, typeof Wrench> = { keahlian: Wrench, prestasi: Trophy, organisasi: Users, sertifikat: Award, pengalaman: Briefcase, minat: Heart, kepribadian: User };
const judulJenis = (j: string) => j.charAt(0).toUpperCase() + j.slice(1);
const asal = (b: ButirMemori) => (b.sumber === "chat" ? "otomatis dari percakapan" : b.sumber === "padat" ? "dipadatkan otomatis" : !b.sumber || b.sumber === "manual" ? "ditulis sendiri" : "otomatis dari dokumen");

/** Seluruh memori sebagai satu dokumen markdown, dikelompokkan per jenis. */
function dokumenMemori(daftar: ButirMemori[]) {
  const jenis = [...new Set(daftar.map((b) => b.jenis))];
  return `# Memori Pintar\n${jenis.map((j) => `\n## ${judulJenis(j)}\n\n${daftar.filter((b) => b.jenis === j).map((b) => `- ${b.isi} (${asal(b)}${b.aktif ? "" : ", tidak dipakai"})`).join("\n")}\n`).join("")}`;
}

function Butir({ b, utama }: { b: ButirMemori; utama: boolean }) {
  const [sunting, setSunting] = useState(false);
  const [isi, setIsi] = useState(b.isi);
  const [rinci, setRinci] = useState(false);
  const ubah = useAksi((v: { isi?: string; aktif?: boolean }) => kirim(`/me/memori/${b.id}`, "PATCH", v), ...KUNCI);
  const hapus = useAksi(() => kirim(`/me/memori/${b.id}`, "DELETE"), ...KUNCI);
  const Ikon = IKON[b.jenis] ?? StickyNote;
  return (
    <li className={`rounded-[18px] bg-card p-3 shadow-kartu ${utama && b.aktif ? "" : "opacity-55"}`}>
      <div className="flex items-center gap-3">
        <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-[13px] bg-c3 text-primary">
          <Ikon className="h-5 w-5" aria-hidden />
        </span>
        <div className="min-w-0 flex-1">
          <p className="text-xs text-muted">{judulJenis(b.jenis)}, {asal(b)}</p>
          {sunting ? (
            <div className="mt-1 flex gap-2">
              <Masukan aria-label="Isi memori" value={isi} maxLength={480} onChange={(e) => setIsi(e.target.value)} />
              <Tombol
                onClick={() => {
                  ubah.mutate({ isi });
                  setSunting(false);
                }}
              >
                Simpan
              </Tombol>
            </div>
          ) : (
            <button type="button" className="text-left text-sm font-bold text-navy" onClick={() => setSunting(true)} aria-label="Sunting memori">
              {b.isi}
            </button>
          )}
        </div>
        <label className="flex items-center gap-2 text-xs">
          <input type="checkbox" role="switch" checked={b.aktif} onChange={(e) => ubah.mutate({ aktif: e.target.checked })} aria-label={`Pakai memori: ${b.isi}`} />
          Pakai
        </label>
        <button type="button" aria-label="Rincian memori" aria-expanded={rinci} onClick={() => setRinci((v) => !v)} className="flex h-9 w-9 items-center justify-center rounded-full text-muted hover:bg-c2">
          <Info className="h-4 w-4" aria-hidden />
        </button>
        <button type="button" aria-label="Hapus memori" onClick={() => hapus.mutate()} className="flex h-9 w-9 items-center justify-center rounded-full text-muted hover:bg-c2">
          <Trash2 className="h-4 w-4" aria-hidden />
        </button>
      </div>
      {rinci && (
        <div className="mt-3 rounded-[14px] bg-c1 p-3 text-xs">
          <p className="text-muted">Dibuat {tanggalIndo(b.dibuat_pada)}. Data asli yang disimpan:</p>
          <pre className="mt-2 max-h-60 overflow-auto whitespace-pre-wrap break-words text-navy">{JSON.stringify(b, null, 2)}</pre>
        </div>
      )}
    </li>
  );
}

export default function MemoriAI() {
  const daftar = useMemori();
  const stat = useStatistikMemori();
  const [jenis, setJenis] = useState("lainnya");
  const [baru, setBaru] = useState("");
  const tambah = useAksi((v: { jenis: string; isi: string }) => kirim("/me/memori", "POST", v), ...KUNCI);
  const saklar = useAksi((aktif: boolean) => kirim("/me/memori/pengaturan", "PUT", { aktif }), ...KUNCI);
  const hapusSemua = useAksi(() => kirim("/me/memori", "DELETE"), ...KUNCI);
  const utama = stat.data?.memori_aktif ?? true;
  const [saring, setSaring] = useState<string | null>(null);
  const [dokumen, setDokumen] = useState(false);
  const [yakin, setYakin] = useState(false);
  const semua = daftar.data ?? [];
  const jenisAda = [...new Set(semua.map((b) => b.jenis))];
  const dipilih = saring && jenisAda.includes(saring) ? saring : null;
  const teks = dokumenMemori(semua);
  const unduh = () => {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([teks], { type: "text/markdown" }));
    a.download = "memori-pintar.md";
    a.click();
    URL.revokeObjectURL(a.href);
  };

  return (
    <div className="halaman-masuk">
      <JudulHalaman
        judul="Memori Pintar"
        deskripsi="Hal yang dipelajari asisten dari dokumen dan percakapan Anda. Disimpan terenkripsi di server dan hanya Anda yang dapat melihatnya."
        aksi={
          (daftar.data?.length ?? 0) > 0 ? (
            <Tombol varian="hantu" onClick={() => setYakin(true)}>
              <Trash2 className="h-4 w-4" aria-hidden /> Hapus semua
            </Tombol>
          ) : undefined
        }
      />
      <div className="grid items-start gap-4 lg:grid-cols-[minmax(0,1fr)_18rem]">
      <div className="space-y-3 lg:col-start-2 lg:row-start-1">
        <Kartu className="!rounded-[24px] !bg-c3">
          <div className="flex items-center gap-3">
            <label className="flex-1">
              <span className="block text-lg font-bold text-navy">Pakai memori</span>
              <span className="block text-sm text-ink">{utama ? "Jawaban lebih personal, sedikit lebih lambat." : "Mati: jawaban umum dan lebih cepat."}</span>
              <input type="checkbox" role="switch" className="mt-3 block" checked={utama} onChange={(e) => saklar.mutate(e.target.checked)} aria-label="Pakai memori saat menjawab" />
            </label>
            <img src="/gambar/tunas.svg" alt="" className="w-24 shrink-0" />
          </div>
        </Kartu>
        {stat.data && (
          <Kartu>
            <div role="progressbar" aria-label="Memori yang dipakai" aria-valuemin={0} aria-valuemax={stat.data.jumlah} aria-valuenow={stat.data.jumlah_dipakai} className="h-2 overflow-hidden rounded-full bg-c3">
              <div className="h-full rounded-full bg-fill" style={{ width: `${stat.data.jumlah ? (100 * stat.data.jumlah_dipakai) / stat.data.jumlah : 0}%` }} />
            </div>
            <p className="mt-2 text-sm font-semibold text-ink">
              Dipakai {stat.data.jumlah_dipakai} dari {stat.data.jumlah} butir, menambah sekitar {stat.data.perkiraan_token} token pada tiap pertanyaan.
            </p>
            <p className="mt-2 text-xs text-muted">Diisi dari percakapan dan dokumen Anda. Dipakai asisten di server maupun model di ponsel.</p>
          </Kartu>
        )}
        {semua.length > 0 && (
          <Tombol varian="hantu" onClick={() => setDokumen((v) => !v)} aria-expanded={dokumen}>
            <FileText className="h-4 w-4" aria-hidden /> Lihat sebagai dokumen
          </Tombol>
        )}
      </div>
      <div className="min-w-0 lg:col-start-1 lg:row-start-1">
      <form
        className="mb-4 flex flex-wrap gap-2"
        onSubmit={(e) => {
          e.preventDefault();
          if (!baru.trim()) return;
          tambah.mutate({ jenis, isi: baru.trim() });
          setBaru("");
        }}
      >
        <Pilihan aria-label="Jenis memori" value={jenis} onChange={(e) => setJenis(e.target.value)}>
          {JENIS.map((j) => (
            <option key={j}>{j}</option>
          ))}
        </Pilihan>
        <div className="min-w-[200px] flex-1">
          <Masukan aria-label="Memori baru" placeholder="Contoh: Aktif sebagai relawan mengajar 2 tahun" maxLength={480} value={baru} onChange={(e) => setBaru(e.target.value)} />
        </div>
        <Tombol type="submit" disabled={!baru.trim()}>
          <Plus className="h-4 w-4" aria-hidden /> Tambah
        </Tombol>
      </form>
      {dokumen && semua.length > 0 && (
        <Kartu className="mb-4">
          <pre className="max-h-80 overflow-auto whitespace-pre-wrap break-words text-sm text-ink">{teks}</pre>
          <div className="mt-3 flex flex-wrap gap-2">
            <Tombol varian="hantu" onClick={() => navigator.clipboard.writeText(teks)}>
              <Copy className="h-4 w-4" aria-hidden /> Salin
            </Tombol>
            <Tombol varian="hantu" onClick={unduh}>
              <Download className="h-4 w-4" aria-hidden /> Unduh .md
            </Tombol>
          </div>
        </Kartu>
      )}
      {jenisAda.length > 1 && (
        <div className="mb-3 flex flex-wrap gap-2" role="group" aria-label="Saring jenis memori">
          {[null, ...jenisAda].map((j) => (
            <button key={j ?? "semua"} type="button" aria-pressed={dipilih === j} onClick={() => setSaring(j)} className={`rounded-full border px-3.5 py-1.5 text-sm ${dipilih === j ? "border-fill bg-fill font-bold text-white" : "border-c4 bg-card text-ink"}`}>
              {j ? judulJenis(j) : "Semua"} {semua.filter((b) => !j || b.jenis === j).length}
            </button>
          ))}
        </div>
      )}
      {daftar.isPending ? (
        <MemuatState baris={3} />
      ) : daftar.isError ? (
        <GalatState galat={daftar.error} onCoba={() => daftar.refetch()} />
      ) : daftar.data.length === 0 ? (
        <p className="text-sm text-ink">Belum ada memori. Lampirkan CV atau sertifikat di Asisten, atau unggah di Dokumen Saya.</p>
      ) : (
        <ul className="space-y-2">
          {daftar.data.filter((b) => !dipilih || b.jenis === dipilih).map((b) => (
            <Butir key={b.id} b={b} utama={utama} />
          ))}
        </ul>
      )}
      </div>
      </div>
      {yakin && (
        <LembarYakin
          y={{
            judul: "Hapus semua memori",
            pesan: `${semua.length} butir memori akan dihapus dan tidak dapat dikembalikan. Untuk berhenti memakainya tanpa menghapus, matikan saklar Pakai memori.`,
            aksi: "Hapus semua",
            jalankan: () => hapusSemua.mutateAsync(),
          }}
          tutup={() => setYakin(false)}
        />
      )}
    </div>
  );
}
