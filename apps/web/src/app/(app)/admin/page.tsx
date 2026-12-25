"use client";
import { ArrowRight, CircleCheck, Clock, Database, Globe, ListChecks, UserCheck, Users } from "lucide-react";
import Link from "next/link";
import { BantuanAdmin } from "@/components/BantuanAdmin";
import { DeretPintasan, KepalaSenja } from "@/components/KepalaSenja";
import { KosongState, Tampil } from "@/components/state";
import { Kartu, TautanTombol } from "@/components/ui";
import { useAntrean, useLaporan } from "@/lib/hooks";
import { tanggalIndo } from "@/lib/format";
import { daftarTindakan } from "@/lib/admin";

export default function AdminDashboard() {
  const laporan = useLaporan();
  const antrean = useAntrean();
  return (
    <div className="halaman-masuk space-y-8">
      <KepalaSenja
        sapaan="Panel admin"
        judul="Jaga data beasiswa tetap akurat"
        keterangan={laporan.data ? `${laporan.data.beasiswa_per_status.menunggu_validasi ?? 0} beasiswa menunggu diperiksa.` : "Memuat ringkasan."}
        mimik={{ rasa: "lirik", panjang: 8 }}
        angka={[
          { ikon: CircleCheck, angka: laporan.data?.beasiswa_per_status.terbit ?? "...", label: "Terbit" },
          { ikon: Clock, angka: laporan.data?.beasiswa_per_status.menunggu_validasi ?? "...", label: "Antre", href: "/admin/antrean" },
          { ikon: Users, angka: laporan.data ? laporan.data.jumlah_mahasiswa + (laporan.data.jumlah_dosen ?? 0) : "...", label: "Pengguna" },
          { ikon: Database, angka: laporan.data?.jumlah_sumber ?? "...", label: "Sumber", href: "/admin/sumber" },
        ]}
      />
      <DeretPintasan
        butir={[
          { href: "/admin/antrean", label: "Antrean", ikon: ListChecks },
          { href: "/admin/sumber", label: "Sumber", ikon: Globe },
          { href: "/admin/pengajuan", label: "Pengajuan peran", ikon: UserCheck },
        ]}
      />
      <Tampil
        kueri={laporan}
      >
        {(l) => {
          const tindakan = daftarTindakan(l);
          return (
            <div className="space-y-6">
              <div className="grid items-start gap-6 lg:grid-cols-[minmax(0,2fr)_minmax(0,1fr)]">
              <Kartu>
                <h2 className="mb-3 text-lg font-bold text-navy">Perlu tindakan</h2>
                {tindakan.length === 0 ? (
                  <p className="flex items-center gap-2 text-sm text-ink">
                    <CircleCheck className="h-5 w-5 text-ok" aria-hidden /> Tidak ada yang perlu dikerjakan.
                  </p>
                ) : (
                  <ul className="divide-y divide-c4/60">
                    {tindakan.map((t) => (
                      <li key={t.teks}>
                        <Link href={t.href} className="flex min-h-12 items-center justify-between gap-3 py-2 text-sm font-semibold text-navy hover:underline">
                          {t.teks}
                          <span className="inline-flex shrink-0 items-center gap-1 text-primary">
                            {t.aksi} <ArrowRight className="h-4 w-4" aria-hidden />
                          </span>
                        </Link>
                      </li>
                    ))}
                  </ul>
                )}
              </Kartu>
                <Kartu>
                  <h2 className="mb-3 text-lg font-bold text-navy">Beasiswa per status</h2>
                  <ul className="space-y-3">
                    {Object.entries(l.beasiswa_per_status).map(([nama, jumlah]) => {
                      const total = Object.values(l.beasiswa_per_status).reduce<number>((t, n) => t + (n ?? 0), 0);
                      return (
                        <li key={nama} className="text-sm text-ink">
                          <span className="capitalize">{nama.replaceAll("_", " ")}</span>, {jumlah}
                          <div aria-hidden className="mt-1 h-2 overflow-hidden rounded-full bg-c4">
                            <div className="h-full rounded-full bg-fill" style={{ width: `${total ? ((jumlah ?? 0) / total) * 100 : 0}%` }} />
                          </div>
                        </li>
                      );
                    })}
                  </ul>
                </Kartu>
              </div>
            </div>
          );
        }}
      </Tampil>
      <Kartu>
        <h2 className="mb-4 flex items-center gap-2 text-lg font-bold text-navy">
          <ListChecks className="h-5 w-5 text-primary" aria-hidden /> Antrean terbaru
        </h2>
        <Tampil kueri={antrean} baris={2} kosong={<KosongState ikon={Database} judul="Antrean kosong" pesan="Tidak ada beasiswa yang menunggu validasi. Pantau sumber untuk menemukan beasiswa baru." aksi={<TautanTombol href="/admin/sumber" varian="sekunder">Kelola sumber</TautanTombol>} />}>
          {(daftar) => (
            <ul className="divide-y divide-c4/60">
              {daftar.slice(0, 5).map((a) => (
                <li key={a.id} className="flex flex-wrap items-center justify-between gap-2 py-3 text-sm">
                  <Link href={`/admin/antrean/${a.id}`} className="inline-flex min-h-11 items-center font-semibold text-navy hover:underline">
                    {a.nama}
                  </Link>
                  <span className="text-muted">
                    {a.nama_sumber} | tenggat {tanggalIndo(a.tenggat)}
                  </span>
                </li>
              ))}
            </ul>
          )}
        </Tampil>
      </Kartu>
      <BantuanAdmin judul="Alur kerja admin">
        <ol className="list-decimal space-y-1 pl-5">
          <li><b>Pantau sumber.</b> Di Kelola Sumber, tekan Pantau sekarang. Sistem membaca laman resmi dan menyimpan beasiswa yang ditemukan.</li>
          <li><b>Periksa antrean.</b> Beasiswa baru masuk ke Antrean Validasi. Buka, perbaiki data bila perlu, lalu Terbitkan atau Tolak. Validasi AI dapat membantu menerbitkan yang terbukti di laman resmi.</li>
          <li><b>Mahasiswa melihat hasilnya.</b> Hanya beasiswa berstatus terbit yang tampil di aplikasi.</li>
        </ol>
        <p>Laman yang menolak robot (kode 401, 403, atau dilarang robots.txt) otomatis ditolak dan tidak dicoba lagi. Tidak perlu diperiksa ulang.</p>
      </BantuanAdmin>
    </div>
  );
}
