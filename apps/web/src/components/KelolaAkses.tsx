"use client";
import { zodResolver } from "@hookform/resolvers/zod";
import { Check, Copy, Mail } from "lucide-react";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { suratKode, tautanKode, type InstansiKelola, type KodeBaru, type MuatanUndangan } from "@/lib/akses";
import { tanggalIndo } from "@/lib/format";
import { JENIS_INSTANSI, skemaPengajuan } from "@/lib/instansi";
import { Lembar } from "./Lembar";
import { pesanGalat } from "./state";
import { Kartu, KotakTeks, Lencana, Masukan, Medan, Pilihan, Tombol } from "./ui";

/** Kode hanya tampil sekali. Bila emailnya tidak terkirim otomatis, jalan mengirimnya harus langsung terlihat. */
export function LembarKode({ k, tutup }: { k: KodeBaru; tutup: () => void }) {
  const [salin, setSalin] = useState<"kode" | "tautan" | "gagal" | null>(null);
  const tautan = tautanKode(k.kode);
  const salinkan = (apa: "kode" | "tautan") =>
    navigator.clipboard.writeText(apa === "kode" ? k.kode : tautan).then(
      () => setSalin(apa),
      () => setSalin("gagal"),
    );
  const apa = k.jenis === "undangan_admin_instansi" ? "Undangan" : "Kode";
  const kirimSendiri = (
      <div className="space-y-4 text-sm text-ink">
        <p className="select-all rounded-[18px] bg-c2 px-4 py-5 text-center text-lg font-extrabold tracking-wide text-navy sm:text-2xl">{k.kode}</p>
        <a href={suratKode(k, tautan)} className="flex min-h-11 items-center justify-center gap-2 rounded-kontrol bg-fill px-5 text-sm font-semibold text-white hover:bg-fill-hover">
          <Mail className="h-4 w-4" aria-hidden /> Tulis email ke penerima
        </a>
        <div className="grid grid-cols-2 gap-2">
          {(["tautan", "kode"] as const).map((yang) => (
            <Tombol key={yang} varian="sekunder" onClick={() => salinkan(yang)}>
              {salin === yang ? <Check className="h-4 w-4" aria-hidden /> : <Copy className="h-4 w-4" aria-hidden />}
              {salin === yang ? "Tersalin" : `Salin ${yang}`}
            </Tombol>
          ))}
        </div>
        <p role="status" className={salin === "gagal" ? "text-danger" : "sr-only"}>
          {salin === "gagal" ? "Peramban menolak menyalin. Pilih kodenya lalu salin manual." : salin ? `${salin} tersalin` : ""}
        </p>
        <p className="text-xs text-muted">Kode ini hanya ditampilkan sekali dan berlaku sampai {tanggalIndo(k.kedaluwarsa_pada)}. Bila hilang, buat yang baru; yang lama otomatis tidak berlaku.</p>
      </div>
  );
  return (
    <Lembar judul={k.terkirim ? `${apa} terkirim` : `${apa} siap dikirim`} tutup={tutup}>
      <div className="space-y-4 text-sm text-ink">
        <p>
          {k.terkirim ? "SMART sudah mengirimnya ke" : "Kirim hanya ke"} <b className="break-all text-navy">{k.email}</b>. Penerima membuat kata sandinya sendiri.
        </p>
        {k.terkirim ? (
          <>
            <Tombol className="w-full" onClick={tutup}>
              Selesai
            </Tombol>
            <details>
              <summary className="flex min-h-11 cursor-pointer items-center font-semibold text-primary">Emailnya tidak sampai? Kirim sendiri</summary>
              <div className="pt-2">{kirimSendiri}</div>
            </details>
          </>
        ) : (
          kirimSendiri
        )}
      </div>
    </Lembar>
  );
}

const skemaUndangan = skemaPengajuan
  .omit({ alasan: true })
  .extend({ email: z.string().min(1, "Email wajib diisi").email("Format email tidak valid") });
type IsianUndangan = z.infer<typeof skemaUndangan>;

export function LembarUndang({ instansi, daftar, undang, tutup }: { instansi?: InstansiKelola; daftar: InstansiKelola[]; undang: (v: MuatanUndangan) => Promise<unknown>; tutup: () => void }) {
  const [galat, setGalat] = useState<string | null>(null);
  const f = useForm<IsianUndangan>({
    resolver: zodResolver(skemaUndangan),
    defaultValues: {
      email: "",
      nama_instansi: instansi?.nama ?? "",
      jenis: (instansi?.jenis as IsianUndangan["jenis"]) ?? "perguruan_tinggi",
      domain_surel: instansi?.domain_surel ?? "",
    },
  });
  const e = f.formState.errors;
  return (
    <Lembar judul={instansi ? `Undang admin ${instansi.nama}` : "Undang admin instansi"} tutup={tutup}>
      <form
        noValidate
        className="space-y-4"
        onSubmit={f.handleSubmit(async (v) => {
          setGalat(null);
          try {
            await undang({ ...v, domain_surel: v.domain_surel.trim().replace(/^@/, "").toLowerCase() || null });
          } catch (x) {
            setGalat(pesanGalat(x).pesan);
          }
        })}
      >
        <Medan label="Email calon admin" galat={e.email?.message} bantuan="Pakai email resmi kampus bila ada. Undangan hanya berlaku untuk email ini.">
          <Masukan type="email" autoComplete="off" {...f.register("email")} />
        </Medan>
        {!instansi && (
          <>
            <Medan label="Nama instansi" galat={e.nama_instansi?.message} bantuan="Pilih yang sudah ada atau tulis nama baru.">
              <Masukan list="daftar-instansi" autoComplete="off" {...f.register("nama_instansi")} />
            </Medan>
            <datalist id="daftar-instansi">
              {daftar.map((i) => (
                <option key={i.id} value={i.nama} />
              ))}
            </datalist>
            <div className="grid gap-4 sm:grid-cols-2">
              <Medan label="Jenis instansi">
                <Pilihan {...f.register("jenis")}>
                  {JENIS_INSTANSI.map((j) => (
                    <option key={j.nilai} value={j.nilai}>
                      {j.label}
                    </option>
                  ))}
                </Pilihan>
              </Medan>
              <Medan label="Domain email resmi" wajib={false} galat={e.domain_surel?.message}>
                <Masukan autoComplete="off" placeholder="kampus.ac.id" {...f.register("domain_surel")} />
              </Medan>
            </div>
          </>
        )}
        {galat && (
          <p role="alert" className="text-sm text-danger">
            {galat}
          </p>
        )}
        <Tombol type="submit" className="w-full" disabled={f.formState.isSubmitting}>
          {f.formState.isSubmitting ? "Membuat" : "Buat undangan"}
        </Tombol>
      </form>
    </Lembar>
  );
}

export function LembarCabutAdmin({ nama, cabut, tutup }: { nama: string; cabut: (v: { alasan: string; peran_baru: string }) => Promise<unknown>; tutup: () => void }) {
  const [alasan, setAlasan] = useState("");
  const [peran, setPeran] = useState("dosen");
  const [galat, setGalat] = useState<string | null>(null);
  const [sibuk, setSibuk] = useState(false);
  return (
    <Lembar judul={`Cabut peran ${nama}?`} tutup={tutup}>
      <form
        className="space-y-4"
        onSubmit={async (e) => {
          e.preventDefault();
          if (alasan.trim().length < 5) {
            setGalat("Tuliskan alasannya, minimal 5 karakter. Alasan tercatat di jejak audit.");
            return;
          }
          setSibuk(true);
          try {
            await cabut({ alasan: alasan.trim(), peran_baru: peran });
          } catch (x) {
            setGalat(pesanGalat(x).pesan);
            setSibuk(false);
          }
        }}
      >
        <p className="text-sm text-ink">Akunnya tidak dihapus, tetapi sesi yang sedang berjalan langsung berakhir. Data dosen instansi tetap tersimpan untuk admin berikutnya.</p>
        <Medan label="Alasan">
          <KotakTeks rows={3} value={alasan} onChange={(e) => setAlasan(e.target.value)} />
        </Medan>
        <Medan label="Peran sesudahnya">
          <Pilihan value={peran} onChange={(e) => setPeran(e.target.value)}>
            <option value="dosen">Dosen</option>
            <option value="mahasiswa">Mahasiswa atau umum</option>
          </Pilihan>
        </Medan>
        {galat && (
          <p role="alert" className="text-sm text-danger">
            {galat}
          </p>
        )}
        <div className="flex gap-2">
          <Tombol type="submit" varian="bahaya" disabled={sibuk}>
            Cabut peran
          </Tombol>
          <Tombol varian="hantu" onClick={tutup}>
            Batal
          </Tombol>
        </div>
      </form>
    </Lembar>
  );
}

const STATUS_INSTANSI = { terverifikasi: ["ok", "Terverifikasi"], menunggu: ["waspada", "Belum diperiksa"], ditolak: ["bahaya", "Ditolak"] } as const;

export function KartuInstansi({ i, undang, cabutAdmin, cabutUndangan }: { i: InstansiKelola; undang: () => void; cabutAdmin: (a: { id: string; nama: string }) => void; cabutUndangan: (id: string) => void }) {
  const [nada, label] = STATUS_INSTANSI[i.status as keyof typeof STATUS_INSTANSI] ?? STATUS_INSTANSI.menunggu;
  return (
    <Kartu className="flex flex-col gap-4">
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <h2 className="text-lg font-bold leading-snug text-navy">{i.nama}</h2>
          <p className="text-sm text-muted">
            {JENIS_INSTANSI.find((j) => j.nilai === i.jenis)?.label ?? i.jenis}, {i.jumlah_dosen} dosen
          </p>
        </div>
        <Lencana nada={nada}>{label}</Lencana>
      </div>
      <ul className="divide-y divide-c4/60 border-y border-c4/60 text-sm">
        {i.admin.map((a) => (
          <li key={a.id} className="flex items-center gap-3 py-2">
            <div className="min-w-0 flex-1">
              <p className="truncate font-semibold text-navy">{a.nama}</p>
              <p className="truncate text-xs text-muted">{a.email}</p>
            </div>
            <Tombol varian="hantu" className="shrink-0 !px-3 text-danger" aria-label={`Cabut peran ${a.nama}`} onClick={() => cabutAdmin(a)}>
              Cabut
            </Tombol>
          </li>
        ))}
        {i.undangan.map((u) => (
          <li key={u.id} className="flex items-center gap-3 py-2">
            <div className="min-w-0 flex-1">
              <p className="truncate font-semibold text-navy">{u.email}</p>
              <p className="text-xs text-muted">{u.status === "aktif" ? `Undangan berlaku sampai ${tanggalIndo(u.kedaluwarsa_pada)}` : "Undangan kedaluwarsa"}</p>
            </div>
            <Tombol varian="hantu" className="shrink-0 !px-3" aria-label={`Batalkan undangan ${u.email}`} onClick={() => cabutUndangan(u.id)}>
              Batalkan
            </Tombol>
          </li>
        ))}
        {i.admin.length + i.undangan.length === 0 && <li className="py-3 text-muted">Belum ada admin.</li>}
      </ul>
      <Tombol varian="sekunder" className="mt-auto self-start" onClick={undang}>
        Undang admin
      </Tombol>
    </Kartu>
  );
}
