"use client";
import { useQueryClient } from "@tanstack/react-query";
import { ExternalLink } from "lucide-react";
import { useParams, useRouter } from "next/navigation";
import { useState } from "react";
import { IsianBeasiswa } from "@/components/IsianBeasiswa";
import { Tampil, pesanGalat } from "@/components/state";
import { Kartu, KotakTeks, Medan, Tombol } from "@/components/ui";
import { STATUS_BEASISWA } from "@/lib/admin";
import { kirim } from "@/lib/api";
import { LABEL_SYARAT, tanggalIndo } from "@/lib/format";
import { useAksi, useDetailAdmin } from "@/lib/hooks";
import { JENJANG, isianSyarat, muatanPerbaikan, type IsianValidasi } from "@/lib/validasi";
import type { DetailAdmin } from "@/lib/types";

function Formulir({ d }: { d: DetailAdmin }) {
  const router = useRouter();
  const qc = useQueryClient();
  const [i, setI] = useState<IsianValidasi>({
    nama: d.nama,
    penyelenggara: d.penyelenggara ?? "",
    negara: d.negara ?? "",
    jenjang: (d.jenjang ?? []).filter((j) => JENJANG.includes(j)),
    tenggat: d.tenggat ?? "",
    tautan_resmi: d.tautan_resmi,
    manfaat: d.manfaat ?? "",
    persyaratan: (d.persyaratan ?? []).map(isianSyarat),
    berkas: (d.berkas_wajib ?? []).map((b) => b.nama_berkas).join("\n"),
  });
  const [alasan, setAlasan] = useState("");
  const [galatLokal, setGalatLokal] = useState<string | null>(null);
  const [info, setInfo] = useState<string | null>(null);

  const selesai = () => {
    qc.invalidateQueries({ queryKey: ["admin"] });
    router.push("/admin/antrean");
  };
  const simpan = useAksi((m: ReturnType<typeof muatanPerbaikan>) => kirim(`/admin/beasiswa/${d.id}`, "PUT", m), ["admin", "beasiswa", d.id]);
  const terbit = useAksi(() => kirim(`/admin/beasiswa/${d.id}/terbitkan`, "POST"));
  const tolak = useAksi(() => kirim(`/admin/beasiswa/${d.id}/tolak`, "POST", { alasan }));
  const validasiAi = useAksi(() => kirim(`/admin/beasiswa/${d.id}/validasi-ai`, "POST"));

  function siapkan() {
    setGalatLokal(null);
    setInfo(null);
    try {
      return muatanPerbaikan(i, LABEL_SYARAT);
    } catch (e) {
      setGalatLokal(e instanceof Error ? e.message : "Isian tidak valid");
      return null;
    }
  }
  const galat = simpan.error ?? terbit.error ?? tolak.error ?? validasiAi.error;

  return (
    <div className="grid gap-6 lg:grid-cols-3">
      <div className="space-y-6 lg:col-span-2">
        <IsianBeasiswa i={i} ubah={setI} judul="Nilai terbaca sistem" />
      </div>

      <div className="space-y-6">
        <Kartu>
          <h2 className="mb-2 text-lg font-bold text-navy">Sumber asal</h2>
          <p className="text-sm text-ink">
            Status: <span className="font-semibold text-navy">{STATUS_BEASISWA[d.status] ?? d.status}</span>
          </p>
          <p className="text-xs text-muted">Terakhir diperiksa sumber: {tanggalIndo(d.tanggal_diperiksa)}</p>
          {d.alasan_ditandai && <p className="mt-3 rounded-[14px] bg-danger-soft px-3 py-2 text-sm text-danger-ink">{d.alasan_ditandai}</p>}
          <a href={d.tautan_resmi} target="_blank" rel="noopener noreferrer" className="mt-3 inline-flex items-center gap-1.5 text-sm font-semibold text-primary underline">
            Bandingkan dengan laman asal <ExternalLink className="h-4 w-4" aria-hidden />
          </a>
        </Kartu>

        <Kartu>
          <h2 className="mb-3 text-lg font-bold text-navy">Keputusan</h2>
          <div className="space-y-2">
            <Tombol
              varian="sekunder"
              className="w-full"
              disabled={simpan.isPending}
              onClick={() => {
                const m = siapkan();
                if (m) simpan.mutate(m, { onSuccess: () => setInfo("Perubahan disimpan.") });
              }}
            >
              Simpan perubahan
            </Tombol>
            <Tombol
              varian="sekunder"
              className="w-full"
              disabled={validasiAi.isPending}
              onClick={() => validasiAi.mutate(undefined, { onSuccess: selesai })}
            >
              {validasiAi.isPending ? "AI sedang membaca laman resmi..." : "Validasi dengan AI (otomatis)"}
            </Tombol>
            <Tombol
              className="w-full"
              disabled={terbit.isPending || simpan.isPending}
              onClick={() => {
                const m = siapkan();
                if (!m) return;
                simpan.mutate(m, { onSuccess: () => terbit.mutate(undefined, { onSuccess: selesai }) });
              }}
            >
              Simpan dan terbitkan
            </Tombol>
          </div>
          <div className="mt-5 border-t border-c4/60 pt-4">
            <Medan label="Alasan penolakan">
              <KotakTeks rows={3} value={alasan} onChange={(e) => setAlasan(e.target.value)} />
            </Medan>
            <Tombol varian="bahaya" className="mt-2 w-full" disabled={!alasan.trim() || tolak.isPending} onClick={() => tolak.mutate(undefined, { onSuccess: selesai })}>
              Tolak
            </Tombol>
          </div>
          {info && (
            <p role="status" className="mt-3 text-sm text-ok">
              {info}
            </p>
          )}
          {(galatLokal || galat) && (
            <p role="alert" className="mt-3 text-sm text-danger">
              {galatLokal ?? pesanGalat(galat).pesan}
            </p>
          )}
        </Kartu>
      </div>
    </div>
  );
}

export default function DetailValidasi() {
  const { id } = useParams<{ id: string }>();
  const kueri = useDetailAdmin(id);
  return (
    <div>
      <h1 className="mb-6 text-[28px] font-bold text-navy">Detail Validasi</h1>
      <Tampil kueri={kueri}>{(d) => <Formulir key={d.id + d.status} d={d} />}</Tampil>
    </div>
  );
}
