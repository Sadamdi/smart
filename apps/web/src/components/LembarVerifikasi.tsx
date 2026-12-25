"use client";
import { MailCheck } from "lucide-react";
import { useCallback, useEffect, useRef, useState } from "react";
import { ApiError } from "@/lib/api";
import { NAMA_TUJUAN, keadaanVerifikasi, mintaVerifikasi, type BuktiVerifikasi, type PermintaanVerifikasi, type Verifikasi } from "@/lib/verifikasi";
import { KotakKode } from "./KotakKode";
import { Lembar } from "./Lembar";
import { pesanGalat } from "./state";
import { Tombol } from "./ui";

const JEDA_PANTAU = 3000;
type Proses = { permintaan: PermintaanVerifikasi; v: Verifikasi; jalankan: (b: BuktiVerifikasi) => Promise<unknown> };

/**
 * Satu pintu untuk semua perubahan yang perlu bukti lewat email. `mulai` meminta kode lalu menampilkan lembarnya;
 * `jalankan` dipanggil dengan buktinya, dari kode yang diketik atau dari persetujuan lewat tautan di email.
 */
export function useVerifikasi() {
  const [proses, setProses] = useState<Proses | null>(null);
  const mulai = async (permintaan: PermintaanVerifikasi, jalankan: Proses["jalankan"]) => {
    const v = await mintaVerifikasi(permintaan);
    if (v.perlu) setProses({ permintaan, v, jalankan });
    else await jalankan({});
    return v.perlu;
  };
  const lembar = proses && <LembarVerifikasi {...proses} tutup={() => setProses(null)} />;
  return { mulai, lembar };
}

export function LembarVerifikasi({ permintaan, v: awal, jalankan, tutup }: Proses & { tutup: () => void }) {
  const [v, setV] = useState(awal);
  const [kode, setKode] = useState("");
  const [sibuk, setSibuk] = useState(false);
  const [galat, setGalat] = useState<string | null>(null);
  const [info, setInfo] = useState<string | null>(null);
  const [jeda, setJeda] = useState(awal.jeda_detik);
  const berjalan = useRef(false);

  const selesaikan = useCallback(
    async (bukti: BuktiVerifikasi) => {
      if (berjalan.current) return;
      berjalan.current = true;
      setSibuk(true);
      setGalat(null);
      try {
        await jalankan(bukti);
        tutup();
      } catch (x) {
        setKode("");
        setGalat(pesanGalat(x).pesan);
        setSibuk(false);
        berjalan.current = false;
      }
    },
    [jalankan, tutup],
  );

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

  return (
    <Lembar judul={NAMA_TUJUAN[permintaan.tujuan]} tutup={tutup} lebar="sm:max-w-md">
      <div className="space-y-5">
        <div className="flex items-start gap-3">
          <span className="flex h-11 w-11 shrink-0 items-center justify-center rounded-full bg-c2 text-primary">
            <MailCheck className="h-6 w-6" aria-hidden />
          </span>
          <p className="text-sm text-ink">
            Kami mengirim email ke <b className="break-words text-navy">{v.dikirim_ke}</b>. Ketik kodenya di sini, atau tekan tombol di email itu dan layar ini lanjut sendiri.
          </p>
        </div>
        <KotakKode nilai={kode} ubah={ketik} galat={!!galat} nonaktif={sibuk} />
        <p role={galat ? "alert" : "status"} className={galat ? "text-sm text-danger" : "text-sm text-ink"}>
          {galat ?? (sibuk ? "Memeriksa" : (info ?? `Berlaku ${Math.round(v.berlaku_detik / 60)} menit. Tidak ada di kotak masuk? Periksa folder spam.`))}
        </p>
        <div className="flex flex-wrap justify-between gap-2">
          <Tombol varian="sekunder" onClick={kirimUlang} disabled={jeda > 0 || sibuk}>
            {jeda > 0 ? `Kirim ulang dalam ${jeda} detik` : "Kirim ulang kode"}
          </Tombol>
          <Tombol varian="sekunder" onClick={tutup} disabled={sibuk}>
            Batal
          </Tombol>
        </div>
      </div>
    </Lembar>
  );
}
