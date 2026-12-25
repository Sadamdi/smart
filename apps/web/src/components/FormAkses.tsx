"use client";
import { zodResolver } from "@hookform/resolvers/zod";
import { Building2, KeyRound, MailCheck } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState, type ReactNode } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { aturUlangSandi, kodeDariPagar, mintaAturUlang, periksaKode, terimaDenganAkunBaru, terimaDenganAkunLama, tukarKodeSandi, type IsiKode } from "@/lib/akses";
import { ApiError } from "@/lib/api";
import { tanggalIndo } from "@/lib/format";
import { useSiap } from "@/lib/siap";
import { KotakKode } from "./KotakKode";
import { useMimik } from "./PanelAuth";
import { Masukan, MasukanSandi, Medan, Tombol } from "./ui";

const pesanDari = (x: unknown) => (x instanceof ApiError ? x.message : "Belum berhasil. Coba lagi.");
const TAUT = "inline-flex min-h-11 items-center font-semibold text-primary underline";

function Galat({ children }: { children: ReactNode }) {
  return (
    <p role="alert" className="rounded-lg bg-danger-soft px-3 py-2 text-sm text-danger-ink">
      {children}
    </p>
  );
}

const skemaEmail = z.object({ email: z.string().min(1, "Email wajib diisi").email("Format email tidak valid") });

export function FormLupaSandi() {
  const siap = useSiap();
  const [terkirim, setTerkirim] = useState<{ email: string; otomatis: boolean } | null>(null);
  const [galat, setGalat] = useState<string | null>(null);
  const { rasa, pengamat } = useMimik({ rasa: "bingung" });
  const f = useForm<z.infer<typeof skemaEmail>>({ resolver: zodResolver(skemaEmail) });

  if (terkirim?.otomatis) return <KodeSandi email={terkirim.email} ganti={() => setTerkirim(null)} />;
  if (terkirim)
    return (
      <div className="space-y-5" role="status">
        <span className="flex h-14 w-14 items-center justify-center rounded-full bg-ok-soft text-ok">
          <MailCheck className="h-7 w-7" aria-hidden />
        </span>
        <div className="space-y-2 text-sm text-ink">
          <p className="text-lg font-bold text-navy">Permintaan tercatat</p>
          <p>
            Bila <b className="break-all text-navy">{terkirim.email}</b> terdaftar,{" "}
            admin SMART mengirim kodenya ke email itu. Ini dikerjakan orang, jadi bisa memakan waktu sampai satu hari kerja.
          </p>
          <p>Periksa juga folder spam. SMART tidak pernah meminta kata sandimu.</p>
        </div>
        <Link href="/kode" className="flex min-h-11 w-full items-center justify-center rounded-kontrol aksi px-5 text-sm font-semibold  hover:brightness-105">
          Saya sudah punya kode
        </Link>
        <p className="text-center text-sm">
          <Link href="/masuk" className={TAUT}>
            Kembali ke halaman masuk
          </Link>
        </p>
      </div>
    );

  return (
    <form
      method="post"
      noValidate
      className="space-y-5"
      {...pengamat}
      onSubmit={f.handleSubmit(async ({ email }) => {
        setGalat(null);
        try {
          const otomatis = await mintaAturUlang(email);
          rasa({ rasa: "girang" });
          setTerkirim({ email, otomatis });
        } catch (x) {
          setGalat(pesanDari(x));
        }
      })}
    >
      <Medan label="Email akun" galat={f.formState.errors.email?.message}>
        <Masukan type="email" autoComplete="email" placeholder="nama@kampus.ac.id" {...f.register("email")} />
      </Medan>
      {galat && <Galat>{galat}</Galat>}
      <Tombol type="submit" className="w-full" disabled={!siap || f.formState.isSubmitting}>
        {f.formState.isSubmitting ? "Mengirim" : "Minta kode"}
      </Tombol>
      <p className="flex flex-wrap justify-center gap-x-6 text-sm">
        <Link href="/kode" className={TAUT}>
          Sudah punya kode
        </Link>
        <Link href="/masuk" className={TAUT}>
          Kembali masuk
        </Link>
      </p>
    </form>
  );
}

const skemaSandiKode = z
  .object({ kata_sandi: z.string().min(8, "Kata sandi minimal 8 karakter").max(128), ulang: z.string() })
  .refine((v) => v.kata_sandi === v.ulang, { path: ["ulang"], message: "Kata sandi tidak sama" });
const JEDA_ULANG = 45;

/** Kode 6 angka dulu. Bila benar, barulah kolom kata sandi baru muncul. Tautan di email melewati langkah kode ini. */
function KodeSandi({ email, ganti }: { email: string; ganti: () => void }) {
  const [kode, setKode] = useState("");
  const [tiket, setTiket] = useState<string | null>(null);
  const [sibuk, setSibuk] = useState(false);
  const [galat, setGalat] = useState<string | null>(null);
  const [info, setInfo] = useState<string | null>(null);
  const [jeda, setJeda] = useState(JEDA_ULANG);
  const { rasa } = useMimik({ rasa: "senang" });
  useEffect(() => {
    if (jeda <= 0) return;
    const t = setTimeout(() => setJeda((j) => j - 1), 1000);
    return () => clearTimeout(t);
  }, [jeda]);
  if (tiket) return <SandiBaru email={email} tiket={tiket} />;

  async function ketik(k: string) {
    setKode(k);
    setGalat(null);
    if (k.length < 6) return;
    setSibuk(true);
    try {
      setTiket(await tukarKodeSandi(email, k));
      rasa({ rasa: "girang" });
    } catch (x) {
      setKode("");
      setGalat(pesanDari(x));
      rasa({ rasa: "bingung" });
    } finally {
      setSibuk(false);
    }
  }

  return (
    <div className="space-y-5">
      <p className="text-sm text-ink">
        Bila <b className="break-all text-navy">{email}</b> terdaftar, kode 6 angka segera sampai di sana. Ketik kodenya, atau tekan tombol di email itu untuk langsung membuat kata sandi baru.
      </p>
      <KotakKode nilai={kode} galat={!!galat} nonaktif={sibuk} ubah={(k) => void ketik(k)} />
      {galat ? (
        <Galat>{galat}</Galat>
      ) : (
        <p role="status" className="text-sm text-ink">
          {sibuk ? "Memeriksa" : (info ?? "Berlaku 30 menit. Tidak ada di kotak masuk? Periksa folder spam.")}
        </p>
      )}
      <p className="flex flex-wrap justify-center gap-x-6 text-sm">
        <button
          type="button"
          disabled={jeda > 0 || sibuk}
          className={`${TAUT} disabled:text-muted disabled:no-underline`}
          onClick={async () => {
            setGalat(null);
            setInfo(null);
            setJeda(JEDA_ULANG);
            try {
              await mintaAturUlang(email);
              setKode("");
              setInfo("Kode baru dikirim. Kode sebelumnya tidak berlaku lagi.");
            } catch (x) {
              setGalat(pesanDari(x));
            }
          }}
        >
          {jeda > 0 ? `Kirim ulang dalam ${jeda} detik` : "Kirim ulang kode"}
        </button>
        <button type="button" className={TAUT} onClick={ganti}>
          Ganti email
        </button>
      </p>
    </div>
  );
}

function SandiBaru({ email, tiket }: { email: string; tiket: string }) {
  const router = useRouter();
  const [galat, setGalat] = useState<string | null>(null);
  const { rasa, pengamat } = useMimik({ rasa: "senang" });
  const f = useForm<z.infer<typeof skemaSandiKode>>({ resolver: zodResolver(skemaSandiKode), defaultValues: { kata_sandi: "", ulang: "" } });
  const e = f.formState.errors;
  return (
    <form
      method="post"
      noValidate
      className="space-y-4"
      {...pengamat}
      onSubmit={f.handleSubmit(async (v) => {
        setGalat(null);
        try {
          await aturUlangSandi(tiket, v.kata_sandi);
          rasa({ rasa: "girang" });
          router.replace("/");
        } catch (x) {
          setGalat(pesanDari(x));
          rasa({ rasa: "bingung" });
        }
      })}
    >
      <p role="status" className="flex items-start gap-2 text-sm text-ink">
        <MailCheck className="h-5 w-5 shrink-0 text-ok" aria-hidden />
        <span>
          Kodenya benar. Buat kata sandi baru untuk <b className="break-all text-navy">{email}</b>.
        </span>
      </p>
      <Medan label="Kata sandi baru" galat={e.kata_sandi?.message} bantuan="Minimal 8 karakter">
        <MasukanSandi autoComplete="new-password" autoFocus {...f.register("kata_sandi")} />
      </Medan>
      <Medan label="Ulangi kata sandi" galat={e.ulang?.message}>
        <MasukanSandi autoComplete="new-password" {...f.register("ulang")} />
      </Medan>
      {galat && <Galat>{galat}</Galat>}
      <Tombol type="submit" className="w-full" disabled={f.formState.isSubmitting}>
        {f.formState.isSubmitting ? "Menyimpan" : "Simpan kata sandi"}
      </Tombol>
    </form>
  );
}

/** Kode bisa diketik atau datang dari tautan (setelah tanda pagar). Langkah berikutnya mengikuti jenis kodenya. */
export function FormKode() {
  const siap = useSiap();
  const [kode, setKode] = useState("");
  const [isi, setIsi] = useState<IsiKode | null>(null);
  const [galat, setGalat] = useState<string | null>(null);
  const [sibuk, setSibuk] = useState(false);

  async function periksa(k: string) {
    if (!k.trim()) {
      setGalat("Kode wajib diisi.");
      return;
    }
    setGalat(null);
    setSibuk(true);
    try {
      setIsi(await periksaKode(k));
      setKode(k);
    } catch (x) {
      setGalat(x instanceof ApiError && x.code === "VALIDATION" ? "Kode belum lengkap. Contoh bentuknya: ABCDE-FGHJK-LMNPQ-RSTUV." : pesanDari(x));
    } finally {
      setSibuk(false);
    }
  }

  useEffect(() => {
    // Dibaca di dalam penunda: efek yang dijalankan dua kali tidak boleh menghapus kodenya sebelum dipakai.
    const t = setTimeout(() => {
      const dari = kodeDariPagar(window.location.hash);
      if (!dari) return;
      window.history.replaceState(null, "", window.location.pathname); // kode tidak tertinggal di riwayat peramban
      setKode(dari);
      void periksa(dari);
    });
    return () => clearTimeout(t);
  }, []);

  if (isi) return <LangkahKode kode={kode} isi={isi} ulang={() => setIsi(null)} />;
  return (
    <form
      method="post"
      noValidate
      className="space-y-5"
      onSubmit={(e) => {
        e.preventDefault();
        void periksa(kode);
      }}
    >
      <Medan label="Kode" bantuan="Ada di email dari SMART. Huruf besar atau kecil sama saja.">
        <Masukan name="kode" value={kode} onChange={(e) => setKode(e.target.value)} autoComplete="one-time-code" autoCapitalize="characters" spellCheck={false} placeholder="ABCDE-FGHJK-LMNPQ-RSTUV" className="font-semibold tracking-wide" />
      </Medan>
      {galat && <Galat>{galat}</Galat>}
      <Tombol type="submit" className="w-full" disabled={!siap || sibuk}>
        {sibuk ? "Memeriksa" : "Lanjut"}
      </Tombol>
      <p className="flex flex-wrap justify-center gap-x-6 text-sm">
        <Link href="/lupa-sandi" className={TAUT}>
          Belum punya kode
        </Link>
        <Link href="/masuk" className={TAUT}>
          Kembali masuk
        </Link>
      </p>
    </form>
  );
}

const skemaBaru = z
  .object({ nama: z.string(), kata_sandi: z.string().min(8, "Kata sandi minimal 8 karakter").max(128), ulang: z.string() })
  .refine((v) => v.kata_sandi === v.ulang, { path: ["ulang"], message: "Kata sandi tidak sama" });
type NilaiBaru = z.infer<typeof skemaBaru>;

function LangkahKode({ kode, isi, ulang }: { kode: string; isi: IsiKode; ulang: () => void }) {
  const router = useRouter();
  const undangan = isi.jenis === "undangan_admin_instansi";
  const akunLama = undangan && isi.sudah_punya_akun;
  const [galat, setGalat] = useState<string | null>(null);
  const { rasa, pengamat } = useMimik({ rasa: "senang" });
  const f = useForm<NilaiBaru>({
    resolver: akunLama ? undefined : zodResolver(skemaBaru),
    defaultValues: { nama: "", kata_sandi: "", ulang: "" },
  });
  const e = f.formState.errors;
  const Ikon = undangan ? Building2 : KeyRound;

  async function kirimForm(v: NilaiBaru) {
    setGalat(null);
    if (undangan && !akunLama && !v.nama.trim()) {
      f.setError("nama", { message: "Nama wajib diisi" });
      return;
    }
    try {
      if (!undangan) await aturUlangSandi(kode, v.kata_sandi);
      else if (akunLama) await terimaDenganAkunLama(kode, isi.email, v.kata_sandi);
      else await terimaDenganAkunBaru(kode, v.nama.trim(), v.kata_sandi);
      rasa({ rasa: "girang" });
      router.replace(undangan ? "/instansi" : "/");
    } catch (x) {
      setGalat(pesanDari(x));
      rasa({ rasa: "bingung" });
    }
  }

  return (
    <form method="post" noValidate className="space-y-4" onSubmit={f.handleSubmit(kirimForm)} {...pengamat} onChange={() => setGalat(null)}>
      <div className="flex items-start gap-3 rounded-[18px] bg-c2 p-4">
        <Ikon className="mt-0.5 h-6 w-6 shrink-0 text-primary" aria-hidden />
        <div className="min-w-0 text-sm text-ink">
          <p className="text-base font-bold text-navy">{undangan ? `Admin ${isi.nama_instansi}` : "Buat kata sandi baru"}</p>
          <p className="break-all">{isi.email}</p>
          <p className="text-xs text-muted">Berlaku sampai {tanggalIndo(isi.kedaluwarsa_pada)}</p>
        </div>
      </div>
      {undangan && <p className="text-sm text-ink">Sebagai admin instansi, Anda mengunggah dan mengelola data dosen instansi ini. Instansi lain tidak dapat melihatnya.</p>}
      {akunLama ? (
        <Medan label="Kata sandi akun Anda" bantuan="Email ini sudah punya akun SMART. Masuk untuk menerima undangan.">
          <MasukanSandi autoComplete="current-password" {...f.register("kata_sandi")} />
        </Medan>
      ) : (
        <>
          {undangan && (
            <Medan label="Nama lengkap" galat={e.nama?.message}>
              <Masukan autoComplete="name" {...f.register("nama")} />
            </Medan>
          )}
          <Medan label="Kata sandi baru" galat={e.kata_sandi?.message} bantuan="Minimal 8 karakter">
            <MasukanSandi autoComplete="new-password" {...f.register("kata_sandi")} />
          </Medan>
          <Medan label="Ulangi kata sandi" galat={e.ulang?.message}>
            <MasukanSandi autoComplete="new-password" {...f.register("ulang")} />
          </Medan>
        </>
      )}
      {galat && <Galat>{galat}</Galat>}
      <Tombol type="submit" className="w-full" disabled={f.formState.isSubmitting}>
        {f.formState.isSubmitting ? "Memproses" : undangan ? (akunLama ? "Masuk dan terima undangan" : "Terima undangan") : "Simpan kata sandi"}
      </Tombol>
      <p className="text-center text-sm">
        {akunLama && (
          <Link href="/lupa-sandi" className={`${TAUT} mr-6`}>
            Lupa kata sandi
          </Link>
        )}
        <button type="button" onClick={ulang} className={TAUT}>
          Pakai kode lain
        </button>
      </p>
    </form>
  );
}
