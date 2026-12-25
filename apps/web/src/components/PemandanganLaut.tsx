import { Nyala, type MimikNyala } from "./Nyala";
import { cx } from "./ui";

const BINTANG = [
  [2.5, 44, 4],
  [90, 14, 4],
  [86, 34, 3],
  [3.5, 64, 3],
  [95, 56, 4],
  [62, 7, 3],
];

/** Gelombang yang berulang mulus: lebarnya dua kali wadah, jadi pergeserannya tidak pernah memperlihatkan tepi. */
function Ombak({ className, warna }: { className: string; warna: string }) {
  return (
    <svg viewBox="0 0 1200 60" preserveAspectRatio="none" className={cx("laut-ombak absolute left-0 w-[200%]", className)}>
      <path fill={warna} d="M0 12Q75 0 150 12T300 12T450 12T600 12T750 12T900 12T1050 12T1200 12V60H0Z" />
    </svg>
  );
}

/**
 * Laut senja dengan Nyala. Mengisi induknya yang `relative` dan berkelas `langit`; ombak bergerak sekali
 * lalu tenang. `tepi`: ombak terdekat sewarna halaman, dipakai saat formulir berada tepat di bawahnya.
 */
export function PemandanganLaut({ mimik, tepi = false, posisi }: { mimik: MimikNyala; tepi?: boolean; posisi: string }) {
  return (
    <div aria-hidden className={cx("pointer-events-none absolute inset-0 overflow-hidden", tepi ? "laut-pendek" : "laut-tinggi")}>
      {BINTANG.map(([x, y, r]) => (
        <span key={`${x}-${y}`} className="absolute rounded-full bg-[var(--on-hero-muted)] opacity-55" style={{ left: `${x}%`, top: `${y}%`, width: r, height: r }} />
      ))}
      <div className={cx("laut-nyala absolute aspect-square", posisi)}>
        <span className="absolute -inset-[56%] rounded-full bg-[var(--fajar)]/10" />
        <span className="absolute -inset-[26%] rounded-full bg-[var(--fajar)]/15" />
        <span className="absolute -inset-[2%] rounded-full bg-[var(--fajar)]/25" />
      </div>
      <Ombak className="laut-jauh" warna="var(--plum)" />
      <Ombak className="laut-tengah" warna="var(--langit-c)" />
      <div className={cx("laut-nyala absolute aspect-square", posisi)}>
        <span className="laut-pantul absolute left-1/2 top-[99%] w-1/2 -translate-x-1/2 space-y-1.5">
          <i className="mx-auto block h-1 rounded-full bg-gold/50" />
          <i className="mx-auto block h-1 w-3/5 rounded-full bg-gold/35" />
          <i className="mx-auto block h-1 w-1/3 rounded-full bg-gold/20" />
        </span>
        <span className="laut-datang block h-full w-full">
          <Nyala mimik={mimik} className="h-full w-full" />
        </span>
      </div>
      {tepi && <Ombak className="laut-dekat" warna="var(--surface)" />}
    </div>
  );
}
