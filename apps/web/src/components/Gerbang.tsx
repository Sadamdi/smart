"use client";
import { usePathname, useRouter } from "next/navigation";
import { useQueryClient } from "@tanstack/react-query";
import { useEffect } from "react";
import { AppShell } from "./AppShell";
import { GerbangDuaLangkah } from "./DuaLangkah";
import { MemuatHalaman } from "./Ilustrasi";
import { GalatState } from "./state";
import { TautanTombol } from "./ui";
import { ApiError } from "@/lib/api";
import { useSaya } from "@/lib/hooks";
import { siapkanKerangka } from "@/lib/kerangka";
import { mulaiLuring, saatTersinkron } from "@/lib/luring";
import { BERANDA, modeTampilan } from "@/lib/navigasi";
import { tokenStore } from "@/lib/token";

const PESAN_TOLAK = {
  admin: { judul: "Halaman khusus admin", isi: "Akun ini tidak memiliki peran admin." },
  dosen: { judul: "Halaman khusus dosen", isi: "Portal ini untuk akun yang mendaftar sebagai dosen." },
  instansi: {
    judul: "Halaman khusus admin instansi",
    isi: "Halaman ini untuk admin instansi yang sudah disetujui. Anda dapat mengajukan diri dari halaman Pengaturan.",
  },
} as const;

export function Gerbang({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const path = usePathname();
  const saya = useSaya();
  const tampilan = saya.data ? modeTampilan(path, saya.data.peran) : null;
  const alihkan = tampilan?.alihkan;

  useEffect(() => {
    if (!tokenStore.ada()) router.replace("/masuk");
  }, [router]);

  const qc = useQueryClient();
  const sudahMasuk = Boolean(saya.data);
  useEffect(() => {
    if (!sudahMasuk) return;
    saatTersinkron(() => void qc.invalidateQueries());
    const selesai = mulaiLuring();
    siapkanKerangka();
    return () => {
      saatTersinkron(null);
      void selesai.then((f) => f());
    };
  }, [sudahMasuk, qc]);

  useEffect(() => {
    if (alihkan) router.replace(alihkan);
  }, [alihkan, router]);

  if (saya.isError && !(saya.error instanceof ApiError && saya.error.status === 401)) {
    return (
      <div className="mx-auto max-w-lg px-4 py-16">
        <GalatState galat={saya.error} onCoba={() => saya.refetch()} />
      </div>
    );
  }
  if (!saya.data || !tampilan || alihkan) {
    return (
      <div className="mx-auto max-w-lg px-4 py-16">
        <MemuatHalaman />
      </div>
    );
  }
  if (tampilan.tolak) {
    const pesan = PESAN_TOLAK[tampilan.tolak];
    return (
      <AppShell pengguna={saya.data} mode={tampilan.mode}>
        <div role="alert" className="rounded-kartu bg-card p-10 text-center shadow-kartu">
          <p className="text-lg font-semibold text-navy">{pesan.judul}</p>
          <p className="mt-1 text-sm text-ink">{pesan.isi}</p>
          <TautanTombol href={BERANDA[tampilan.mode]} className="mt-4">
            Kembali ke beranda
          </TautanTombol>
        </div>
      </AppShell>
    );
  }
  return (
    <AppShell pengguna={saya.data} mode={tampilan.mode}>
      {tampilan.mode === "admin" ? <GerbangDuaLangkah>{children}</GerbangDuaLangkah> : children}
    </AppShell>
  );
}
