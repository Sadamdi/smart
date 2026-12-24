"use client";
import { AlertTriangle, CheckCircle2, CloudOff, RefreshCw } from "lucide-react";
import { useState, useSyncExternalStore } from "react";
import { labelKolom } from "@/lib/gabung";
import { bacaKeadaan, batalkan, bisaDibatalkan, keadaanServer, langganan, putuskanBentrok, sambungkan, waktuPukul, type Bentrok } from "@/lib/luring";
import { Lembar } from "./Lembar";
import { pesanGalat } from "./state";
import { Tombol, cx } from "./ui";

const useLuring = () => useSyncExternalStore(langganan, bacaKeadaan, keadaanServer);

const GAYA = {
  luring: { ikon: CloudOff, kelas: "bg-warn-soft text-ink" },
  mengirim: { ikon: RefreshCw, kelas: "bg-info-soft text-info-ink" },
  selesai: { ikon: CheckCircle2, kelas: "bg-ok-soft text-ok" },
  bentrok: { ikon: AlertTriangle, kelas: "bg-warn-soft text-ink" },
} as const;

/** Satu baris di atas isi halaman: hanya muncul saat sambungan atau data perlu diketahui pengguna. */
export function PitaSinkron() {
  const k = useLuring();
  const [buka, setBuka] = useState<"menunggu" | "bentrok" | null>(null);
  const gaya = k.status === "diam" ? null : GAYA[k.status];
  const n = k.antrean.length;
  return (
    <>
      <div aria-live="polite">
        {gaya && (
          <div className={cx("halaman-masuk mb-4 flex min-h-11 items-center gap-2.5 rounded-kontrol px-4 py-1.5 text-sm font-semibold", gaya.kelas)}>
            <gaya.ikon className={cx("h-4 w-4 shrink-0", k.status === "mengirim" && "animate-spin")} aria-hidden />
            <span className="min-w-0 flex-1">{k.teks}</span>
            {k.status === "luring" && (
              <button type="button" onClick={() => setBuka("menunggu")} className="min-h-11 shrink-0 px-2 font-extrabold underline">
                {n ? `${n} menunggu` : "Rincian"}
              </button>
            )}
            {k.status === "bentrok" && (
              <button type="button" onClick={() => setBuka("bentrok")} className="min-h-11 shrink-0 px-2 font-extrabold underline">
                Periksa
              </button>
            )}
          </div>
        )}
      </div>
      {buka === "menunggu" && <LembarMenunggu tutup={() => setBuka(null)} />}
      {buka === "bentrok" && k.bentrok.length > 0 && <LembarBentrok tutup={() => setBuka(null)} />}
    </>
  );
}

function LembarMenunggu({ tutup }: { tutup: () => void }) {
  const { antrean } = useLuring();
  const [mencoba, setMencoba] = useState(false);
  const [hasil, setHasil] = useState("");
  async function coba() {
    setMencoba(true);
    setHasil("");
    if (await sambungkan()) return tutup();
    setMencoba(false);
    setHasil("Server belum terjangkau. Dicoba lagi otomatis.");
  }
  return (
    <Lembar judul={antrean.length ? "Menunggu dikirim" : "Bekerja tanpa sambungan"} tutup={tutup}>
      <p className="text-sm text-muted">
        {antrean.length
          ? "Tersimpan di peramban ini dan dikirim otomatis saat tersambung."
          : "Kamu tetap bisa mencari, menyimpan beasiswa, dan mengubah profil. Asisten, unggah berkas, dan beasiswa baru menunggu sambungan."}
      </p>
      <ul className="my-4 space-y-2">
        {antrean.map((p) => (
          <li key={p.id} className="flex items-center gap-3 rounded-[14px] bg-c1 px-4 py-2.5">
            <span className="min-w-0 flex-1">
              <span className="block text-sm font-bold text-navy">{p.judul}</span>
              <span className="block text-xs text-muted">{waktuPukul(p.waktu)}</span>
            </span>
            {bisaDibatalkan(p) && (
              <button type="button" onClick={() => batalkan(p)} className="min-h-11 px-2 text-sm font-bold text-primary">
                Batalkan
              </button>
            )}
          </li>
        ))}
      </ul>
      <p role="status" className="mb-3 text-sm text-muted empty:hidden">
        {hasil}
      </p>
      <Tombol onClick={coba} disabled={mencoba} className="w-full">
        <RefreshCw className="h-4 w-4" aria-hidden /> {mencoba ? "Menyambungkan" : "Coba sambungkan"}
      </Tombol>
    </Lembar>
  );
}

function tulis(v: unknown): string {
  if (v === null || v === undefined || v === "" || (Array.isArray(v) && !v.length)) return "Kosong";
  if (Array.isArray(v)) return v.join(", ").replaceAll("_", " ");
  if (typeof v === "object") return Object.entries(v).map(([k, x]) => `${labelKolom(k)} ${x}`).join(", ");
  return String(v).replaceAll("_", " ").replace(/^(\d+)\.(\d+)$/, "$1,$2");
}

function LembarBentrok({ tutup }: { tutup: () => void }) {
  const { bentrok } = useLuring();
  const [sibuk, setSibuk] = useState(false);
  const [galat, setGalat] = useState<unknown>(null);
  async function pilih(b: Bentrok, milikku: boolean) {
    setSibuk(true);
    setGalat(null);
    try {
      await putuskanBentrok(b, milikku);
      if (bentrok.length === 1) tutup();
    } catch (e) {
      setGalat(e);
    } finally {
      setSibuk(false);
    }
  }
  return (
    <Lembar judul="Pilih data yang benar" tutup={tutup}>
      <p className="text-sm text-muted">Data ini diubah di peramban ini saat luring dan juga diubah dari perangkat lain. Belum ada yang ditimpa.</p>
      {bentrok.map((b) => (
        <fieldset key={b.id} disabled={sibuk} className="mt-5">
          <legend className="mb-2 font-bold text-navy first-letter:uppercase">{labelKolom(b.kolom)}</legend>
          <div className="grid gap-2 sm:grid-cols-2">
            {(
              [
                [`Di peramban ini, ${waktuPukul(b.waktu).toLowerCase()}`, b.milikku, true],
                ["Di server", b.server, false],
              ] as const
            ).map(([label, nilai, milikku]) => (
              <button key={label} type="button" onClick={() => pilih(b, milikku)} className="rounded-[14px] border-2 border-c4 bg-c1 p-4 text-left hover:border-primary disabled:opacity-60">
                <span className="block text-xs text-muted">{label}</span>
                <span className="mt-1 block break-words font-bold text-navy">{tulis(nilai)}</span>
                <span className="mt-2 block text-sm font-bold text-primary">Pakai yang ini</span>
              </button>
            ))}
          </div>
        </fieldset>
      ))}
      {galat != null && (
        <p role="alert" className="mt-3 text-sm text-danger">
          {pesanGalat(galat).pesan}
        </p>
      )}
    </Lembar>
  );
}
