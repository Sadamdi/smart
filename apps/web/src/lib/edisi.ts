/** Edisi situs. Portal studi lanjut memakai tema, komponen, dan server yang sama dengan SMART, tetapi tanpa akun. */
export const PORTAL = process.env.NEXT_PUBLIC_EDISI === "portal";
export const NAMA_PORTAL = "Bidang Studi Lanjut (Doctoral)";
export const KET_PORTAL = "Roadmap, informasi, mentoring, dan fasilitasi studi doktoral dosen infokom";
/** Nama organisasi pengelola, diisi lewat pengaturan situs. */
export const PENGELOLA = process.env.NEXT_PUBLIC_PENGELOLA ?? "";
