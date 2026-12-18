import {
  Bookmark,
  Brain,
  CalendarCheck,
  ChartNoAxesColumn,
  ClipboardList,
  Database,
  FileText,
  GraduationCap,
  Home,
  IdCard,
  Inbox,
  MessageCircle,
  Sparkles,
  User,
} from "lucide-react";
import type { ComponentType } from "react";

export type Menu = { href: string; label: string; ikon: ComponentType<{ className?: string }> };
export type GrupMenu = { judul: string; butir: Menu[] };

/** Menu mahasiswa dikelompokkan menurut tujuan, agar pengguna baru cepat menemukan langkah berikutnya. */
export const GRUP_MAHASISWA: GrupMenu[] = [
  { judul: "Utama", butir: [{ href: "/", label: "Beranda", ikon: Home }] },
  {
    judul: "Beasiswa",
    butir: [
      { href: "/rekomendasi", label: "Rekomendasi", ikon: Sparkles },
      { href: "/jelajah", label: "Jelajah", ikon: GraduationCap },
      { href: "/tersimpan", label: "Tersimpan", ikon: Bookmark },
    ],
  },
  {
    judul: "Persiapan",
    butir: [
      { href: "/kalender", label: "Kalender dan Checklist", ikon: CalendarCheck },
      { href: "/dokumen", label: "Dokumen Saya", ikon: FileText },
    ],
  },
  {
    judul: "Bantuan",
    butir: [
      { href: "/chat", label: "Chatbot AI", ikon: MessageCircle },
      { href: "/memori", label: "Memori Pintar", ikon: Brain },
    ],
  },
  { judul: "Akun", butir: [{ href: "/profil", label: "Profil Saya", ikon: User }] },
];

/** Menu dosen. Fitur beasiswa yang sama dipakai bersama; profil akademik menggantikan profil mahasiswa. */
export const GRUP_DOSEN: GrupMenu[] = [
  { judul: "Utama", butir: [{ href: "/dosen", label: "Beranda Dosen", ikon: Home }] },
  {
    judul: "Beasiswa",
    butir: [
      { href: "/jelajah", label: "Jelajah", ikon: GraduationCap },
      { href: "/tersimpan", label: "Tersimpan", ikon: Bookmark },
    ],
  },
  {
    judul: "Persiapan",
    butir: [
      { href: "/kalender", label: "Kalender dan Checklist", ikon: CalendarCheck },
      { href: "/dokumen", label: "Dokumen Saya", ikon: FileText },
    ],
  },
  { judul: "Bantuan", butir: [{ href: "/chat", label: "Chatbot AI", ikon: MessageCircle }] },
  { judul: "Akun", butir: [{ href: "/dosen/profil", label: "Profil Akademik", ikon: IdCard }] },
];

export const GRUP_ADMIN: GrupMenu[] = [
  {
    judul: "Panel Admin",
    butir: [
      { href: "/admin", label: "Dashboard Admin", ikon: ChartNoAxesColumn },
      { href: "/admin/antrean", label: "Antrean Validasi", ikon: ClipboardList },
      { href: "/admin/sumber", label: "Kelola Sumber", ikon: Database },
      { href: "/admin/laporan", label: "Laporan Sistem", ikon: Inbox },
    ],
  },
];

/** Tampilan kerangka aplikasi: menentukan menu, judul, dan beranda. */
export type Mode = "mahasiswa" | "dosen" | "admin";

export const GRUP_PER_MODE: Record<Mode, GrupMenu[]> = { mahasiswa: GRUP_MAHASISWA, dosen: GRUP_DOSEN, admin: GRUP_ADMIN };
export const BERANDA: Record<Mode, string> = { mahasiswa: "/", dosen: "/dosen", admin: "/admin" };
export const NAMA_MODE: Record<Mode, string> = { mahasiswa: "SMART", dosen: "Portal Dosen", admin: "Panel Admin" };
export const PROFIL: Record<Mode, string> = { mahasiswa: "/profil", dosen: "/dosen/profil", admin: "/admin" };

const diBawah = (path: string, akar: string) => path === akar || path.startsWith(akar + "/");

/**
 * Menentukan tampilan untuk jalur dan peran pengguna.
 * `tolak` berisi area yang tidak boleh dibuka peran ini; `alihkan` berisi tujuan bila pengguna sebaiknya dipindahkan.
 */
export function modeTampilan(path: string, peran: string): { mode: Mode; tolak?: "admin" | "dosen"; alihkan?: string } {
  const dasar: Mode = peran === "dosen" ? "dosen" : "mahasiswa";
  if (diBawah(path, "/admin")) return peran === "admin" ? { mode: "admin" } : { mode: dasar, tolak: "admin" };
  if (diBawah(path, "/dosen")) return peran === "dosen" ? { mode: "dosen" } : { mode: dasar, tolak: "dosen" };
  if (peran === "dosen" && (path === "/" || path === "/profil")) return { mode: "dosen", alihkan: path === "/" ? "/dosen" : "/dosen/profil" };
  return { mode: dasar };
}

const AKAR = new Set(["/", "/admin", "/dosen"]);

export function aktifKah(path: string, href: string) {
  if (AKAR.has(href)) return path === href;
  return path === href || path.startsWith(href + "/");
}

/** Label halaman aktif untuk jejak navigasi di kepala halaman. */
export function judulHalaman(path: string, mode: Mode): string | null {
  const grup = GRUP_PER_MODE[mode];
  for (const g of grup) for (const m of g.butir) if (aktifKah(path, m.href)) return m.label;
  if (path === "/pengaturan") return "Pengaturan";
  if (path === "/notifikasi") return "Notifikasi";
  return null;
}
