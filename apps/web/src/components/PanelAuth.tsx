"use client";
import { createContext, useContext, useState, type FocusEvent, type FormEvent, type MouseEvent, type ReactNode } from "react";
import type { MimikNyala } from "./Nyala";
import { PemandanganLaut } from "./PemandanganLaut";
import { PeragaManfaat } from "./PeragaManfaat";

const KonteksMimik = createContext<(ubah: (m: MimikNyala) => MimikNyala) => void>(() => undefined);

const KonteksKepala = createContext<(k: { judul: string; deskripsi: string }) => void>(() => undefined);
/** Mengganti judul layar saat langkahnya berubah, misalnya sesudah akun jadi. */
export const useKepala = () => useContext(KonteksKepala);

const kolomSandi = (el: EventTarget | null) => el instanceof HTMLInputElement && ["kata_sandi", "ulang"].includes(el.name);

/**
 * Menyambungkan formulir ke Nyala: ia melirik ke tulisan, memejam saat kata sandi tersembunyi, dan mengintip saat kata
 * sandi ditampilkan. Pasang `pengamat` pada <form>, lalu panggil `rasa` untuk hasil kiriman.
 */
export function useMimik(diam: MimikNyala) {
  const ubah = useContext(KonteksMimik);
  const lihat = (el: EventTarget) => {
    if (el instanceof HTMLInputElement && el.type !== "radio") {
      const { type, value } = el;
      ubah((m) => ({ ...m, rasa: type === "password" ? "tutup" : "lirik", panjang: value.length }));
    }
  };
  return {
    rasa: (m: Partial<MimikNyala>) => ubah((l) => ({ ...l, ...m })),
    pengamat: {
      onFocus: (e: FocusEvent) => lihat(e.target),
      onInput: (e: FormEvent) => lihat(e.target),
      onBlur: (e: FocusEvent) => {
        // Berpindah ke tombol tampilkan karakter masih termasuk mengisi kata sandi.
        if (kolomSandi(e.target) && e.relatedTarget instanceof HTMLElement && e.relatedTarget.hasAttribute("aria-pressed")) return;
        ubah((m) => (m.rasa === "bingung" ? m : { ...m, rasa: diam.rasa }));
      },
      onClick: (e: MouseEvent) => {
        const t = (e.target as Element).closest("button[aria-pressed]");
        if (t) ubah((m) => ({ ...m, rasa: t.getAttribute("aria-pressed") === "true" ? "tutup" : "lirik", panjang: 8 }));
      },
    },
  };
}

/** Kerangka layar masuk dan daftar. HP: pemandangan di atas formulir. Layar lebar: pemandangan setinggi layar di kiri. */
export function PanelAuth({
  judul,
  deskripsi,
  sapaan,
  mimikAwal,
  children,
}: {
  judul: string;
  deskripsi: string;
  /** Sapaan besar di panel kiri. Tanpa sapaan, panel memperagakan manfaat SMART untuk pendaftar baru. */
  sapaan?: { judul: string; teks: string };
  mimikAwal: MimikNyala;
  children: ReactNode;
}) {
  const [mimik, setMimik] = useState(mimikAwal);
  const [kepala, setKepala] = useState({ judul, deskripsi });
  return (
    <KonteksKepala.Provider value={setKepala}>
    <KonteksMimik.Provider value={setMimik}>
      <div className={`grid min-h-dvh bg-surface ${sapaan ? "max-lg:grid-rows-[minmax(15rem,1fr)_auto]" : "max-lg:grid-rows-[15rem_1fr]"} lg:grid-cols-[minmax(0,47fr)_minmax(0,53fr)]`}>
        <div className="laut-wadah langit relative px-6 pt-6 text-white lg:hidden">
          <PemandanganLaut mimik={mimik} tepi posisi={sapaan ? "laut-sapa" : "bottom-9 right-6 w-32 sm:right-[12%] sm:w-36"} />
          <div className="relative">
            <Merek className="h-8" />
            <h1 className="mt-4 text-[28px] font-bold leading-tight">{sapaan?.judul ?? kepala.judul}</h1>
            <p className="mt-1 max-w-[12rem] text-sm text-[var(--on-hero-muted)] sm:max-w-xs">{sapaan?.teks ?? kepala.deskripsi}</p>
          </div>
        </div>
        <aside className="sticky top-0 hidden h-dvh min-h-[620px] flex-col langit overflow-hidden px-12 pb-7 pt-11 text-white lg:flex xl:px-14">
          <PemandanganLaut mimik={mimik} posisi={sapaan ? "bottom-[120px] left-1/2 w-[min(300px,40vh)] -translate-x-1/2" : "bottom-[120px] right-[6%] w-[min(250px,30vh)]"} />
          <div className="relative mb-9">
            <Merek className="h-11" />
          </div>
          <div className="relative min-h-0 flex-1">
            {sapaan ? (
              <>
                <h2 className="text-[34px] font-bold leading-tight xl:text-[40px]">{sapaan.judul}</h2>
                <p className="mt-3 max-w-md text-base text-[var(--on-hero-muted)]">{sapaan.teks}</p>
              </>
            ) : (
              <PeragaManfaat />
            )}
          </div>
          <p className="relative mt-3 text-sm text-[var(--on-hero-muted)]">Rekomendasi membantu memilih, bukan jaminan diterima.</p>
        </aside>
        <main className="flex justify-center px-6 pb-10 pt-4 lg:items-center lg:py-10">
          <div className="halaman-masuk w-full max-w-[25rem]">
            <div className="mb-6 hidden lg:block">
              <h1 className="text-[30px] font-bold leading-tight text-navy">{kepala.judul}</h1>
              <p className="mt-1 text-sm text-ink">{kepala.deskripsi}</p>
            </div>
            {children}
          </div>
        </main>
      </div>
    </KonteksMimik.Provider>
    </KonteksKepala.Provider>
  );
}

function Merek({ className }: { className: string }) {
  // eslint-disable-next-line @next/next/no-img-element
  return <img src="/tulisan-putih.svg" alt="SMART" className={className} />;
}
