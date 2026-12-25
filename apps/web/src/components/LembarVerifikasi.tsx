"use client";
import { MailCheck } from "lucide-react";
import { useCallback, useEffect, useRef, useState, type ReactNode } from "react";
import { ApiError } from "@/lib/api";
import { NAMA_TUJUAN, keadaanVerifikasi, konfirmasiKode, mintaVerifikasi, type BuktiVerifikasi, type PermintaanVerifikasi, type Verifikasi } from "@/lib/verifikasi";
import { KotakKode } from "./KotakKode";
import { Lembar } from "./Lembar";
import { pesanGalat } from "./state";
import { MasukanSandi, Medan, Tombol } from "./ui";

const JEDA_PANTAU = 3000;
/**
 * Yang terjadi sesudah pemilik akun terbukti: langsung dikerjakan, atau formulir perubahannya dibuka di lembar yang sama.
 * `formulir` menerima null bila buktinya harus kata sandi, jadi formulirnya memuat kolom kata sandi sendiri.
 */
type Lalu = { jalankan: (b: BuktiVerifikasi) => Promise<unknown> } | { formulir: (b: BuktiVerifikasi | null) => ReactNode };
type Proses = { urutan: number; permintaan: PermintaanVerifikasi; v: Verifikasi | null; lalu: Lalu };

/** Satu pintu untuk semua perubahan yang perlu bukti lewat email. Memanggil `mulai` lagi mengganti isi lembarnya. */
export function useVerifikasi() {
  const [proses, setProses] = useState<Proses | null>(null);
  const urutan = useRef(0);
  const tutup = useCallback(() => setProses(null), []);
  const buka = (permintaan: PermintaanVerifikasi, v: Verifikasi | null, lalu: Lalu) => setProses({ urutan: ++urutan.current, permintaan, v, lalu });
  /** `sandi`: kata sandi yang sudah diketik, dipakai sebagai bukti bila server tidak mengirim kode. */
  const mulai = async (permintaan: PermintaanVerifikasi, lalu: Lalu, sandi?: string) => {
    const v = await mintaVerifikasi(permintaan);
    if (!v.perlu && "jalankan" in lalu && (sandi || permintaan.tujuan === "email_akun")) {
      await lalu.jalankan(sandi ? { kata_sandi: sandi } : {});
      tutup();
    } else buka(permintaan, v.perlu ? v : null, lalu);
  };
  /** Tanpa kode: untuk alamat lama yang belum pernah terbukti, jadi surat ke sana bisa sampai ke orang lain. */
  const tanpaKode = (permintaan: PermintaanVerifikasi, formulir: (b: null) => ReactNode) => buka(permintaan, null, { formulir: () => formulir(null) });
  const lembar = proses && <LembarVerifikasi key={proses.urutan} {...proses} tutup={tutup} />;
  return { mulai, tanpaKode, tutup, lembar };
}

function LembarVerifikasi({ permintaan, v, lalu, tutup }: Proses & { tutup: () => void }) {
  const [bukti, setBukti] = useState<BuktiVerifikasi | null>(null);
  const buatFormulir = "formulir" in lalu ? lalu.formulir : null;
  const terbukti = async (b: BuktiVerifikasi) => {
    if ("jalankan" in lalu) {
      await lalu.jalankan(b);
      tutup();
      return;
    }
    if (b.verifikasi_id && b.kode) await konfirmasiKode(b.verifikasi_id, b.kode);
    setBukti({ verifikasi_id: b.verifikasi_id });
  };
  return (
    <Lembar judul={permintaan.email_baru ? "Konfirmasi email baru" : NAMA_TUJUAN[permintaan.tujuan]} tutup={tutup} lebar="sm:max-w-md">
      {buatFormulir && (bukti || !v) ? buatFormulir(bukti) : v ? <LangkahKode permintaan={permintaan} awal={v} terbukti={terbukti} batal={tutup} /> : <LangkahSandi terbukti={terbukti} batal={tutup} />}
    </Lembar>
  );
}

function LangkahSandi({ terbukti, batal }: { terbukti: (b: BuktiVerifikasi) => Promise<void>; batal: () => void }) {
  const [sandi, setSandi] = useState("");
  const [galat, setGalat] = useState<string>();
  const [sibuk, setSibuk] = useState(false);
  return (
    <form
      method="post"
      className="space-y-5"
      onSubmit={async (e) => {
        e.preventDefault();
        setSibuk(true);
        setGalat(undefined);
        try {
          await terbukti({ kata_sandi: sandi });
        } catch (x) {
          setGalat(pesanGalat(x).pesan);
          setSibuk(false);
        }
      }}
    >
      <Medan label="Kata sandi akun" galat={galat}>
        <MasukanSandi autoComplete="current-password" value={sandi} onChange={(e) => setSandi(e.target.value)} />
      </Medan>
      <div className="flex justify-end gap-2">
        <Tombol varian="sekunder" onClick={batal} disabled={sibuk}>
          Batal
        </Tombol>
        <Tombol type="submit" disabled={!sandi || sibuk}>
          Lanjut
        </Tombol>
      </div>
    </form>
  );
}

const PENJELASAN = (p: PermintaanVerifikasi) =>
  p.email_baru
    ? "Satu langkah lagi: pastikan alamat barunya benar."
    : p.tujuan === "ganti_email"
      ? "Demi keamanan, kode dikirim ke email lamamu dulu. Sesudah itu kamu bisa menulis email baru."
      : p.tujuan === "ganti_sandi"
        ? "Sesudah kodenya benar, kamu langsung bisa membuat kata sandi baru."
        : null;

/** Isian kode yang juga memantau persetujuan lewat tautan di email. `terbukti` boleh melempar galat untuk ditampilkan. */
export function LangkahKode({
  permintaan,
  awal,
  terbukti,
  batal,
  teksBatal = "Batal",
}: {
  permintaan: PermintaanVerifikasi;
  awal: Verifikasi;
  terbukti: (b: BuktiVerifikasi) => Promise<unknown>;
  batal: () => void;
  teksBatal?: string;
}) {
  const [v, setV] = useState(awal);
  const [kode, setKode] = useState("");
  const [sibuk, setSibuk] = useState(false);
  const [galat, setGalat] = useState<string | null>(null);
  const [info, setInfo] = useState<string | null>(null);
  const [jeda, setJeda] = useState(awal.jeda_detik);
  const berjalan = useRef(false);
  const panggil = useRef(terbukti);
  useEffect(() => {
    panggil.current = terbukti;
  });

  const selesaikan = useCallback(async (bukti: BuktiVerifikasi) => {
    if (berjalan.current) return;
    berjalan.current = true;
    setSibuk(true);
    setGalat(null);
    try {
      await panggil.current(bukti);
    } catch (x) {
      setKode("");
      setGalat(pesanGalat(x).pesan);
      setSibuk(false);
      berjalan.current = false;
    }
  }, []);

  useEffect(() => {
    if (jeda <= 0) return;
    const t = setTimeout(() => setJeda((j) => j - 1), 1000);
    return () => clearTimeout(t);
  }, [jeda]);

  useEffect(() => {
    if (!v.id) return;
    const id = v.id;
    const t = setInterval(async () => {
      if (berjalan.current || document.hidden) return;
      try {
        const s = await keadaanVerifikasi(id);
        if (s === "disetujui" || (s === "dipakai" && permintaan.tujuan === "email_akun")) {
          clearInterval(t);
          setInfo("Disetujui lewat email.");
          await selesaikan({ verifikasi_id: id });
        } else if (s === "ditolak" || s === "kedaluwarsa") {
          clearInterval(t);
          setGalat(s === "ditolak" ? "Permintaan ini dibatalkan dari email." : "Kodenya sudah kedaluwarsa. Minta kode baru.");
        }
      } catch {
        // sambungan putus sebentar; kode tetap bisa diketik
      }
    }, JEDA_PANTAU);
    return () => clearInterval(t);
  }, [v.id, permintaan.tujuan, selesaikan]);

  function ketik(isi: string) {
    setKode(isi);
    setGalat(null);
    if (isi.length === 6 && v.id) void selesaikan({ verifikasi_id: v.id, kode: isi });
  }

  async function kirimUlang() {
    setGalat(null);
    setInfo(null);
    setKode("");
    try {
      const baru = await mintaVerifikasi(permintaan);
      setV(baru);
      setJeda(baru.jeda_detik);
      setInfo("Kode baru dikirim. Kode sebelumnya tidak berlaku lagi.");
    } catch (x) {
      setGalat(pesanGalat(x).pesan);
      if (x instanceof ApiError && x.status === 429) setJeda(30);
    }
  }

  const penjelasan = PENJELASAN(permintaan);
  return (
    <div className="space-y-5">
      <div className="flex items-start gap-3">
        <span className="flex h-11 w-11 shrink-0 items-center justify-center rounded-full bg-c2 text-primary">
          <MailCheck className="h-6 w-6" aria-hidden />
        </span>
        <div className="min-w-0 space-y-1 text-sm text-ink">
          {penjelasan && <p>{penjelasan}</p>}
          <p>
            Ketik kode yang dikirim ke <b className="break-words text-navy">{v.dikirim_ke}</b>, atau tekan tombol di email itu dan layar ini lanjut sendiri.
          </p>
        </div>
      </div>
      <KotakKode nilai={kode} ubah={ketik} galat={!!galat} nonaktif={sibuk} />
      <p role={galat ? "alert" : "status"} className={galat ? "text-sm text-danger" : "text-sm text-ink"}>
        {galat ?? (sibuk ? "Memeriksa" : (info ?? `Berlaku ${Math.round(v.berlaku_detik / 60)} menit. Tidak ada di kotak masuk? Periksa folder spam.`))}
      </p>
      <div className="flex flex-wrap justify-between gap-2">
        <Tombol varian="sekunder" onClick={kirimUlang} disabled={jeda > 0 || sibuk}>
          {jeda > 0 ? `Kirim ulang dalam ${jeda} detik` : "Kirim ulang kode"}
        </Tombol>
        <Tombol varian="sekunder" onClick={batal} disabled={sibuk}>
          {teksBatal}
        </Tombol>
      </div>
    </div>
  );
}
