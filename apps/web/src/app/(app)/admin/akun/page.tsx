"use client";
import { KeyRound } from "lucide-react";
import { useState } from "react";
import { BantuanAdmin } from "@/components/BantuanAdmin";
import { LembarKode } from "@/components/KelolaAkses";
import { KosongState, pesanGalat, Tampil } from "@/components/state";
import { JudulHalaman, Lencana, Tombol } from "@/components/ui";
import type { KodeAkses, KodeBaru } from "@/lib/akses";
import { tanggalIndo } from "@/lib/format";
import { aksiAkses, kunci, useAksi, useLupaSandi } from "@/lib/hooks";

const STATUS: Partial<Record<KodeAkses["status"], ["waspada" | "ok" | "bahaya", string]>> = {
  diminta: ["waspada", "Perlu kode"],
  aktif: ["ok", "Kode sudah dibuat"],
  kedaluwarsa: ["bahaya", "Kode kedaluwarsa"],
};

export default function BantuanAkun() {
  const kueri = useLupaSandi();
  const [kode, setKode] = useState<KodeBaru | null>(null);
  const terbitkan = useAksi(aksiAkses.terbitkan, kunci.lupaSandi);
  const tolak = useAksi(aksiAkses.cabutKode, kunci.lupaSandi);
  const galat = terbitkan.error ?? tolak.error;

  return (
    <div className="halaman-masuk space-y-5">
      <JudulHalaman judul="Lupa Kata Sandi" deskripsi="Permintaan dari pengguna yang tidak bisa masuk." />
      <BantuanAdmin judul="Cara menjawab dengan aman">
        <p>Kode biasanya terkirim otomatis ke email pemohon. Yang bertanda Perlu kode belum terkirim: tekan Buat kode, lalu kirim kodenya ke email yang tertera. Jangan kirim ke email atau nomor lain walaupun pemohon memintanya, karena hanya pemilik email itu yang berhak.</p>
        <p>Kode berlaku 24 jam dan sekali pakai. Setelah dipakai, semua sesi lama akun itu berakhir. Akun admin sistem tidak dapat diatur ulang dari sini.</p>
      </BantuanAdmin>
      {galat && (
        <p role="alert" className="text-sm text-danger">
          {pesanGalat(galat).pesan}
        </p>
      )}
      <Tampil kueri={kueri} kosong={<KosongState ikon={KeyRound} judul="Tidak ada permintaan" pesan="Permintaan dari halaman Lupa kata sandi akan tampil di sini." />}>
        {(daftar) => (
          <ul className="divide-y divide-c4 rounded-kartu bg-card shadow-kartu">
            {daftar.map((k) => {
              const [nada, label] = STATUS[k.status] ?? ["waspada", k.status];
              return (
                <li key={k.id} className="flex flex-wrap items-center gap-3 p-5">
                  <div className="min-w-0 flex-1 basis-56">
                    <p className="truncate font-bold text-navy">{k.nama ?? k.email}</p>
                    <p className="truncate text-sm text-ink">{k.email}</p>
                    <p className="mt-1 flex flex-wrap items-center gap-2 text-xs text-muted">
                      Diminta {tanggalIndo(k.dibuat_pada)} <Lencana nada={nada}>{label}</Lencana>
                    </p>
                  </div>
                  <div className="flex gap-2">
                    <Tombol varian={k.status === "aktif" ? "sekunder" : "utama"} disabled={terbitkan.isPending} onClick={() => terbitkan.mutate(k.id, { onSuccess: setKode })}>
                      {k.status === "diminta" ? "Buat kode" : "Buat ulang kode"}
                    </Tombol>
                    <Tombol varian="hantu" aria-label={`Tutup permintaan ${k.email}`} disabled={tolak.isPending} onClick={() => tolak.mutate(k.id)}>
                      Tutup
                    </Tombol>
                  </div>
                </li>
              );
            })}
          </ul>
        )}
      </Tampil>
      {kode && <LembarKode k={kode} tutup={() => setKode(null)} />}
    </div>
  );
}
