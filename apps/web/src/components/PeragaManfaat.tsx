"use client";
import { AlarmClock, CircleAlert, CircleCheck } from "lucide-react";
import { useEffect, useState } from "react";
import { cx } from "./ui";

const ADEGAN = [
  { judul: "Beasiswa resmi dari banyak negara", teks: "Nyala memantau laman penyelenggara, jadi kamu tidak perlu membukanya satu per satu.", isi: <Negara /> },
  { judul: "Jelas kenapa sesuai untukmu", teks: "Setiap syarat diperiksa dengan profilmu. Yang masih kurang juga ditunjukkan.", isi: <Syarat /> },
  { judul: "Ingat tenggat sebelum terlewat", teks: "Simpan beasiswa, lalu SMART mengingatkan berkas dan batas waktunya.", isi: <Tenggat /> },
];
const LAMA = 5200;

/** Tiga peragaan manfaat. Berganti sendiri sampai adegan terakhir lalu berhenti; pengguna bisa memilih lewat titik. */
export function PeragaManfaat() {
  const [ke, setKe] = useState(0);
  const [jeda, setJeda] = useState(false);
  const [dipilih, setDipilih] = useState(false);

  useEffect(() => {
    if (jeda || dipilih || ke === ADEGAN.length - 1 || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const t = setTimeout(() => setKe(ke + 1), LAMA);
    return () => clearTimeout(t);
  }, [ke, jeda, dipilih]);

  return (
    <div className="flex h-full flex-col" onMouseEnter={() => setJeda(true)} onMouseLeave={() => setJeda(false)}>
      <div key={ke} className="peraga-masuk">
        <h2 className="max-w-lg text-balance text-[34px] font-bold leading-tight xl:text-[40px]">{ADEGAN[ke].judul}</h2>
        <p className="mt-3 max-w-md text-base text-[var(--on-hero-muted)]">{ADEGAN[ke].teks}</p>
        <div aria-hidden className="mt-7">
          {ADEGAN[ke].isi}
        </div>
      </div>
      <div className="-ml-2 mt-auto flex gap-1">
        {ADEGAN.map((a, i) => (
          <button
            key={a.judul}
            type="button"
            aria-label={a.judul}
            aria-current={i === ke}
            onClick={() => {
              setKe(i);
              setDipilih(true);
            }}
            className="group flex h-11 min-w-6 items-center justify-center focus-visible:outline-white"
          >
            <span className={cx("block h-2 rounded-full transition-colors", i === ke ? "w-7 bg-gold" : "w-2 bg-white/45 group-hover:bg-white")} />
          </button>
        ))}
      </div>
    </div>
  );
}

const KARTU = "rounded-[18px] bg-white text-[#0b1f44]";

function Negara() {
  return (
    <div className="flex max-w-md flex-wrap gap-3">
      {[
        ["Jepang", "-rotate-3"],
        ["Prancis", "rotate-2"],
        ["Jerman", "rotate-3"],
        ["Indonesia", "-rotate-2"],
        ["Belanda", "rotate-1"],
      ].map(([nama, putar], i) => (
        <span key={nama} className="peraga-pop" style={{ animationDelay: `${200 + i * 110}ms` }}>
          <span className={cx(KARTU, putar, "flex h-11 items-center gap-2.5 px-3.5 text-sm font-bold")}>
            <BenderaKecil nama={nama} />
            {nama}
          </span>
        </span>
      ))}
    </div>
  );
}

const PITA: Record<string, { tegak?: boolean; warna: string[] }> = {
  Prancis: { tegak: true, warna: ["#0055a4", "#fff", "#ef4135"] },
  Jerman: { warna: ["#111", "#d00", "#ffce00"] },
  Indonesia: { warna: ["#e70011", "#fff"] },
  Belanda: { warna: ["#ae1c28", "#fff", "#21468b"] },
};

/** Digambar sendiri supaya peragaan tampil lengkap tanpa menunggu gambar dari jaringan. */
function BenderaKecil({ nama }: { nama: string }) {
  const pita = PITA[nama];
  return (
    <svg viewBox="0 0 27 18" className="h-[18px] w-[27px] rounded-[3px] ring-1 ring-[#0b1f44]/15">
      <rect width="27" height="18" fill="#fff" />
      {pita ? (
        pita.warna.map((w, i) => {
          const n = pita.warna.length;
          return pita.tegak ? <rect key={w} x={(i * 27) / n} width={27 / n} height="18" fill={w} /> : <rect key={w} y={(i * 18) / n} width="27" height={18 / n} fill={w} />;
        })
      ) : (
        <circle cx="13.5" cy="9" r="5.4" fill="#bc002d" />
      )}
    </svg>
  );
}

function Syarat() {
  return (
    <div className={cx(KARTU, "w-72 p-4")}>
      <p className="text-xs text-[#54637f]">Contoh pemeriksaan</p>
      {[
        { nama: "IPK 3,62", batas: "minimal 3,25", ada: true },
        { nama: "Semester 5", batas: "batas 7", ada: true },
        { nama: "Skor IELTS", batas: "belum ada", ada: false },
      ].map((s, i) => (
        <p key={s.nama} className="mt-2.5 flex items-center gap-2.5 text-sm">
          <span className="peraga-pop" style={{ animationDelay: `${450 + i * 350}ms` }}>
            {s.ada ? <CircleCheck className="h-5 w-5 text-[#14744a]" /> : <CircleAlert className="h-5 w-5 text-[#8a5a00]" />}
          </span>
          <b>{s.nama}</b>
          <span className={cx("ml-auto text-xs", s.ada ? "text-[#54637f]" : "text-[#8a5a00]")}>{s.batas}</span>
        </p>
      ))}
    </div>
  );
}

function Tenggat() {
  return (
    <div className="w-72">
      <div className={cx(KARTU, "flex p-3")}>
        {[..."SSRKJSM"].map((h, i) => (
          <span key={i} className="relative flex-1 py-1.5 text-center">
            {i === 4 && <span className="peraga-pop absolute inset-x-0 inset-y-0 rounded-xl bg-gold" style={{ animationDelay: "450ms" }} />}
            <span className={cx("relative block text-xs", i === 4 ? "text-[#0b1f44]" : "text-[#54637f]")}>{h}</span>
            <b className="relative text-sm">{14 + i}</b>
          </span>
        ))}
      </div>
      <div className="peraga-turun ml-6 mt-3 flex items-center gap-3 rounded-[18px] bg-gold p-3.5 text-[#2a1c00]">
        <AlarmClock className="h-5 w-5 shrink-0" />
        <span className="text-xs">
          <b className="block text-sm">Tutup 3 hari lagi</b>
          Transkrip belum diunggah
        </span>
      </div>
    </div>
  );
}
