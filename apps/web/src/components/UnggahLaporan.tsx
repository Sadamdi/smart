"use client";
import { FileSpreadsheet, Trash2 } from "lucide-react";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { waktuIndo } from "@/lib/format";
import { EKSTENSI_TABEL, periksaBerkasTabel } from "@/lib/instansi";
import { KUNCI_MASUK, bacaLaporanMasuk, useLaporanMasuk, usePeriksaLaporan, useUbahLaporan, type HasilPeriksa, type LaporanMasuk } from "@/lib/portal";
import { KolomUnggah } from "./KolomUnggah";
import { LembarYakin } from "./LembarYakin";
import { GalatState, MemuatState, pesanGalat } from "./state";
import { JudulBagian, JudulHalaman, Kartu, Masukan, MasukanSandi, Medan, TautanTombol, Tombol } from "./ui";

const GRAFIK_MAKS = 12;
const angka = (n: number) => n.toLocaleString("id-ID");

function Galat({ galat }: { galat: unknown }) {
  return (
    <p role="alert" className="text-sm text-danger">
      {pesanGalat(galat).pesan}
    </p>
  );
}

export function UnggahLaporan() {
  const [kode, setKode] = useState("");
  const [isian, setIsian] = useState("");
  const qc = useQueryClient();
  const buka = useMutation({
    mutationFn: bacaLaporanMasuk,
    onSuccess: (data, k) => {
      qc.setQueryData(KUNCI_MASUK, data);
      setKode(k);
    },
  });
  if (kode) return <Pengelola kode={kode} />;
  return (
    <>
      <JudulHalaman judul="Unggah laporan" deskripsi="Khusus pengelola. Pengunjung lain bisa langsung melihat Dashboard tanpa kode." />
      <Kartu>
        <form
          className="space-y-4"
          onSubmit={(e) => {
            e.preventDefault();
            if (isian.trim()) buka.mutate(isian.trim());
          }}
        >
          <Medan label="Kode pengelola">
            <MasukanSandi value={isian} onChange={(e) => setIsian(e.target.value)} autoComplete="current-password" autoFocus />
          </Medan>
          {buka.isError && <Galat galat={buka.error} />}
          <div className="flex flex-wrap gap-2">
            <Tombol type="submit" disabled={buka.isPending || !isian.trim()}>
              {buka.isPending ? "Memeriksa" : "Lanjut"}
            </Tombol>
            <TautanTombol varian="hantu" href="/statistik">
              Lihat Dashboard
            </TautanTombol>
          </div>
        </form>
      </Kartu>
    </>
  );
}

function Pengelola({ kode }: { kode: string }) {
  const [berkas, setBerkas] = useState<File | null>(null);
  const masuk = useLaporanMasuk(kode);
  const periksa = usePeriksaLaporan(kode);
  const { simpan, hapus } = useUbahLaporan(kode);
  const [dihapus, setDihapus] = useState<LaporanMasuk | null>(null);

  function pilih(f: File) {
    setBerkas(f);
    simpan.reset();
    periksa.mutate(f);
  }

  return (
    <div className="space-y-5">
      <JudulHalaman judul="Unggah laporan" deskripsi="Satu baris Excel dihitung sebagai satu dosen. Kolomnya bebas, dan Anda yang memilih mana yang tampil di Dashboard." />
      <Kartu className="space-y-3">
        <KolomUnggah
          onPilih={pilih}
          sibuk={periksa.isPending || simpan.isPending}
          teksSibuk="Memeriksa"
          ekstensi={EKSTENSI_TABEL}
          periksa={periksaBerkasTabel}
          petunjuk="Excel (XLSX) atau CSV, lembar pertama, paling besar 2 MB dan 5.000 baris. Berkasnya tidak disimpan, hanya jumlahnya."
        />
        {periksa.isError && <Galat galat={periksa.error} />}
        {simpan.isSuccess && (
          <div role="status" className="flex flex-wrap items-center justify-between gap-3 rounded-kontrol bg-ok-soft px-4 py-3">
            <p className="text-sm font-semibold text-ok">
              {simpan.data.nama} tersimpan, {angka(simpan.data.jumlah_baris)} dosen.
            </p>
            <TautanTombol varian="sekunder" href="/statistik">
              Lihat Dashboard
            </TautanTombol>
          </div>
        )}
      </Kartu>
      {berkas && periksa.data && !simpan.isSuccess && (
        <PilihKolom
          key={berkas.name + berkas.lastModified}
          hasil={periksa.data}
          namaAwal={berkas.name.replace(/\.[^.]+$/, "")}
          ada={masuk.data ?? []}
          menyimpan={simpan.isPending}
          galat={simpan.error}
          simpan={(nama, kolom) => simpan.mutate({ berkas, nama, kolom })}
        />
      )}
      <Kartu>
        <JudulBagian>Laporan yang sudah masuk</JudulBagian>
        {masuk.isPending ? (
          <MemuatState baris={1} />
        ) : masuk.isError ? (
          <GalatState galat={masuk.error} onCoba={() => masuk.refetch()} />
        ) : !masuk.data.length ? (
          <p className="text-sm text-ink">Belum ada. Dashboard terisi setelah laporan pertama disimpan.</p>
        ) : (
          <ul>
            {masuk.data.map((x) => (
              <li key={x.id} className="flex items-center gap-3 border-b border-c3 py-3 last:border-b-0">
                <FileSpreadsheet className="h-6 w-6 shrink-0 text-primary" aria-hidden />
                <div className="min-w-0 flex-1">
                  <p className="break-words text-sm font-bold text-navy">{x.nama}</p>
                  <p className="text-xs text-muted">
                    {angka(x.jumlah_baris)} dosen, {waktuIndo(x.diunggah_pada)}
                  </p>
                </div>
                <button type="button" aria-label={`Hapus ${x.nama}`} onClick={() => setDihapus(x)} className="flex h-11 w-11 shrink-0 items-center justify-center rounded-full text-danger hover:bg-danger-soft">
                  <Trash2 className="h-5 w-5" aria-hidden />
                </button>
              </li>
            ))}
          </ul>
        )}
      </Kartu>
      {dihapus && (
        <LembarYakin
          y={{ judul: "Hapus laporan?", pesan: `Angka dari ${dihapus.nama} keluar dari Dashboard. Untuk mengembalikannya, unggah lagi berkasnya.`, aksi: "Hapus", jalankan: () => hapus.mutateAsync(dihapus.id) }}
          tutup={() => setDihapus(null)}
        />
      )}
    </div>
  );
}

export function PilihKolom({
  hasil,
  namaAwal,
  ada,
  menyimpan,
  galat,
  simpan,
}: {
  hasil: HasilPeriksa;
  namaAwal: string;
  ada: LaporanMasuk[];
  menyimpan: boolean;
  galat: unknown;
  simpan: (nama: string, kolom: string[]) => void;
}) {
  const boleh = hasil.kolom.filter((k) => !k.larangan);
  const ditolak = hasil.kolom.filter((k) => k.larangan);
  const [nama, setNama] = useState(namaAwal);
  const [pilihan, setPilihan] = useState(() => boleh.filter((k) => k.disarankan).slice(0, GRAFIK_MAKS).map((k) => k.judul));
  const rapi = nama.trim().replace(/\s+/g, " ");
  const kembar = ada.some((x) => x.nama.toLowerCase() === rapi.toLowerCase());
  const penuh = pilihan.length >= GRAFIK_MAKS;

  return (
    <Kartu className="space-y-5">
      <h2 className="text-lg font-bold text-navy sm:text-xl">{angka(hasil.jumlah_baris)} dosen terbaca</h2>
      {boleh.length ? (
        <fieldset>
          <legend className="mb-2 text-sm font-bold text-navy">Kolom yang menjadi grafik di Dashboard</legend>
          {boleh.map((k) => {
            const dipilih = pilihan.includes(k.judul);
            return (
              <label key={k.judul} className="flex cursor-pointer items-start gap-3 border-t border-c3 py-3">
                <input
                  type="checkbox"
                  checked={dipilih}
                  disabled={!dipilih && penuh}
                  onChange={() => setPilihan((p) => (dipilih ? p.filter((j) => j !== k.judul) : [...p, k.judul]))}
                  className="mt-0.5 h-5 w-5 shrink-0 accent-[var(--primary)]"
                />
                <span className="min-w-0">
                  <span className="block break-words text-sm font-semibold text-navy">{k.judul}</span>
                  <span className="mt-0.5 block break-words text-sm text-ink">
                    {k.contoh.map((c) => `${c.nilai} (${angka(c.jumlah)})`).join(", ")}
                    {k.ragam > k.contoh.length && ", dan lainnya"}
                  </span>
                </span>
              </label>
            );
          })}
        </fieldset>
      ) : (
        <p className="text-sm text-ink">Tidak ada kolom yang bisa dijadikan grafik. Pastikan judul kolom berada tepat di atas datanya.</p>
      )}
      {ditolak.length > 0 && (
        <div className="rounded-kontrol bg-c1 px-4 py-3 text-sm text-ink">
          <p className="font-bold text-navy">Tidak akan ditampilkan</p>
          <ul className="mt-1 space-y-0.5">
            {ditolak.map((k) => (
              <li key={k.judul} className="break-words">
                {k.judul}: {k.larangan!.toLowerCase()}
              </li>
            ))}
          </ul>
        </div>
      )}
      <Medan
        label="Nama laporan"
        bantuan={
          kembar ? "Laporan dengan nama ini sudah ada dan akan diganti." : ada.length ? `Angkanya ditambahkan ke ${ada.length} laporan yang sudah masuk. Untuk mengganti laporan lama, pakai nama yang sama.` : "Contoh: nama kampus atau periode laporan."
        }
      >
        <Masukan value={nama} maxLength={80} onChange={(e) => setNama(e.target.value)} />
      </Medan>
      {!!galat && <Galat galat={galat} />}
      <Tombol disabled={menyimpan || !rapi || !pilihan.length} onClick={() => simpan(rapi, pilihan)}>
        {menyimpan ? "Menyimpan" : kembar ? "Ganti laporan" : "Simpan ke Dashboard"}
      </Tombol>
    </Kartu>
  );
}
