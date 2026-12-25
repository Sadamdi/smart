"use client";
import { useId, useState, type CSSProperties } from "react";
import { cx } from "./ui";

export type RasaNyala = "senang" | "lirik" | "tutup" | "girang" | "bingung";
export type MimikNyala = { rasa: RasaNyala; panjang?: number; kacamata?: boolean };

/**
 * Nyala sebagai SVG hidup: mata, mulut, dan kacamata berganti lewat transisi CSS (globals.css, awalan `ny-`).
 * Saat mimiknya berganti ia melompat kecil, atau menggeleng bila bingung.
 */
export function Nyala({ mimik, className, style }: { mimik: MimikNyala; className?: string; style?: CSSProperties }) {
  const { rasa, kacamata = false, panjang = 0 } = mimik;
  // Gradien butuh id yang unik karena Nyala bisa tampil lebih dari sekali di satu halaman.
  const warna = useId();
  const tanda = `${rasa}-${kacamata}`;
  // Dua nama animasi yang sama isinya dipakai bergantian supaya gerakannya terulang tiap kali mimik berganti.
  const [reaksi, setReaksi] = useState({ tanda, ke: 0 });
  if (reaksi.tanda !== tanda) setReaksi({ tanda, ke: reaksi.ke + 1 });
  const gerak = reaksi.ke === 0 ? "" : `${rasa === "bingung" ? "ny-geleng" : "ny-lompat"}-${reaksi.ke % 2}`;

  const geser = rasa === "lirik" ? [-5 + 10 * Math.min(panjang / 26, 1), 5] : rasa === "bingung" ? [-3, -5] : [0, 0];
  const tampil = (r: RasaNyala[]) => cx("ny-ganti", r.includes(rasa) ? "opacity-100" : "opacity-0");
  const terpejam = rasa === "tutup" || rasa === "girang";
  return (
    <svg viewBox="0 0 200 200" aria-hidden data-rasa={rasa} data-kacamata={kacamata} className={cx("ny", gerak, className)} style={style}>
      <defs>
        <linearGradient id={`${warna}b`} x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#5a8bff" />
          <stop offset="1" stopColor="#5a3fc0" />
        </linearGradient>
        <linearGradient id={`${warna}s`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#f3efff" />
          <stop offset="1" stopColor="#c3b6ff" />
        </linearGradient>
      </defs>
      <circle cx="100" cy="164" r="30" fill="#ffe7b0" />
      <path d="M84 52Q78 26 62 22M116 52Q122 26 138 22" fill="none" stroke="#7f7be8" strokeWidth="5" strokeLinecap="round" />
      <circle cx="62" cy="22" r="7" fill="#ffb627" />
      <circle cx="138" cy="22" r="7" fill="#ffb627" />
      <path className="ny-sayap ny-sayap-kiri" d="M70 98C30 66 12 92 24 112C34 128 58 122 70 112Z" fill={`url(#${warna}s)`} />
      <path className="ny-sayap ny-sayap-kanan" d="M130 98C170 66 188 92 176 112C166 128 142 122 130 112Z" fill={`url(#${warna}s)`} />
      <path d="M78 138Q100 190 122 138Z" fill="#ffb627" />
      <path d="M58 104C58 76 76 62 100 62S142 76 142 104C142 134 124 150 100 150S58 134 58 104Z" fill={`url(#${warna}b)`} />
      <g className="ny-mata" style={{ transform: `scaleY(${terpejam ? 0 : 1})` }}>
        <circle cx="82" cy="102" r="13" fill="#fff" />
        <circle cx="118" cy="102" r="13" fill="#fff" />
        <g className="ny-bola" style={{ transform: `translate(${geser[0]}px, ${geser[1]}px)` }}>
          <circle cx="84" cy="104" r="7" fill="#14206a" />
          <circle cx="116" cy="104" r="7" fill="#14206a" />
          <circle cx="87" cy="101" r="2.5" fill="#fff" />
          <circle cx="119" cy="101" r="2.5" fill="#fff" />
        </g>
      </g>
      <g fill="none" stroke="#fff" strokeLinecap="round">
        <path className={tampil(["tutup"])} strokeWidth="5" d="M71 101Q82 112 93 101M107 101Q118 112 129 101" />
        <path className={tampil(["girang"])} strokeWidth="5" d="M72 104Q82 92 92 104M108 104Q118 92 128 104" />
        <path className={tampil(["senang", "lirik"])} strokeWidth="4" d="M90 122Q100 131 110 122" />
        <path className={tampil(["tutup"])} strokeWidth="4" d="M94 125Q100 128 106 125" />
        <path className={tampil(["bingung"])} strokeWidth="4" d="M90 127Q96 121 101 126T112 126" />
      </g>
      <path className={tampil(["girang"])} fill="#fff" d="M87 118H113Q111 134 100 134T87 118Z" />
      <g className="ny-kacamata" fill="none" stroke="#ffb627" strokeWidth="4" style={{ opacity: kacamata ? 1 : 0, transform: kacamata ? "none" : "translateY(-26px)" }}>
        <circle cx="82" cy="102" r="17" />
        <circle cx="118" cy="102" r="17" />
        <path d="M99 100Q100 98 101 100" />
      </g>
      <path d="M76 66V76Q100 66 124 76V66Z" fill={`url(#${warna}s)`} />
      <path d="M100 34 148 54 100 72 52 54Z" fill={`url(#${warna}s)`} />
      <path d="M142 57V82" fill="none" stroke="#ffb627" strokeWidth="4" strokeLinecap="round" />
      <circle cx="142" cy="86" r="6" fill="#ffb627" />
    </svg>
  );
}
