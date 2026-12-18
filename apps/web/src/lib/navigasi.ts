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

const AKAR = new Set(["/", "/admin"]);

export function aktifKah(path: string, href: string) {
  if (AKAR.has(href)) return path === href;
  return path === href || path.startsWith(href + "/");
}

/** Label halaman aktif untuk jejak navigasi di kepala halaman. */
export function judulHalaman(path: string, admin: boolean): string | null {
  const grup = admin ? GRUP_ADMIN : GRUP_MAHASISWA;
  for (const g of grup) for (const m of g.butir) if (aktifKah(path, m.href)) return m.label;
  if (path === "/pengaturan") return "Pengaturan";
  if (path === "/notifikasi") return "Notifikasi";
  return null;
}
