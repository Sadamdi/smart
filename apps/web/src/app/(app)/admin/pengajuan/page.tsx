"use client";
import { UserCheck } from "lucide-react";
import { useState } from "react";
import { BantuanAdmin } from "@/components/BantuanAdmin";
import { KartuPengajuanAdmin } from "@/components/Instansi";
import { KosongState, Tampil } from "@/components/state";
import { JudulHalaman, TabSegmen } from "@/components/ui";
import { aksiInstansi, useAksi, usePengajuanAdmin } from "@/lib/hooks";

type Saring = "menunggu" | "disetujui" | "ditolak" | "semua";

export default function PengajuanPeran() {
  const [status, setStatus] = useState<Saring>("menunggu");
  const kueri = usePengajuanAdmin(status);
  const putuskan = useAksi(aksiInstansi.putuskan, ["admin", "pengajuan-peran"]);

  return (
    <div className="halaman-masuk space-y-5">
      <JudulHalaman judul="Pengajuan Peran" deskripsi="Periksa pengajuan admin instansi sebelum menyetujuinya." />
      <BantuanAdmin>
        <p>Periksa bahwa pemohon benar bekerja di instansi tersebut, misalnya lewat surel resmi atau kontak kampus. Penanda domain surel hanya petunjuk, bukan bukti.</p>
        <p>Setelah disetujui, akun pemohon berperan admin instansi dan hanya dapat melihat data dosen instansinya sendiri. Penolakan wajib disertai alasan.</p>
      </BantuanAdmin>
      <TabSegmen
        label="Saring status"
        nilai={status}
        onPilih={setStatus}
        pilihan={[
          { nilai: "menunggu", label: "Menunggu" },
          { nilai: "disetujui", label: "Disetujui" },
          { nilai: "ditolak", label: "Ditolak" },
          { nilai: "semua", label: "Semua" },
        ]}
      />
      <Tampil kueri={kueri} kosong={<KosongState ikon={UserCheck} judul="Tidak ada pengajuan" pesan="Pengajuan baru akan tampil di sini." />}>
        {(daftar) => (
          <div className="space-y-4">
            {daftar.map((p) => (
              <KartuPengajuanAdmin key={p.id} p={p} putuskan={(v) => putuskan.mutateAsync(v)} />
            ))}
          </div>
        )}
      </Tampil>
    </div>
  );
}
