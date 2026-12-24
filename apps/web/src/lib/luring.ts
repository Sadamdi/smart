/**
 * Mode luring web: salinan data terakhir, antrean perubahan, dan pengiriman ulang saat server terjangkau lagi.
 * Urutannya selalu kirim dulu lalu unduh, supaya perubahan pengguna tidak tertimpa data lama dari server.
 */
import { bacaBrankas, kosongkanBrankas, tulisBrankas } from "./brankas";
import { gabungTigaArah, labelKolom, samaNilai, type Beda, type Objek } from "./gabung";
import type { BeasiswaDetail } from "./types";

export type Perubahan = { id: string; metode: string; jalur: string; isi?: unknown; waktu: string; judul: string; dasar?: Objek };
export type Bentrok = Beda & { id: string; jalur: string; waktu: string; kunci: string[] };
export type Status = "diam" | "luring" | "mengirim" | "selesai" | "bentrok";
type Keadaan = { status: Status; teks: string; antrean: Perubahan[]; bentrok: Bentrok[]; dataPada: string | null };
type Salinan = { data: unknown; meta?: unknown; waktu: string };
type Kirim = (jalur: string, metode: string, isi?: unknown) => Promise<unknown>;
/** Jembatan ke klien API; didaftarkan api.ts agar tidak saling mengimpor. */
type Jembatan = {
  tersambung: () => Promise<boolean>;
  kirim: Kirim;
  baca: (jalur: string) => Promise<unknown>;
  paket: (etag: string | null) => Promise<{ data: BeasiswaDetail[] | null; etag: string | null }>;
};

const AWAL: Keadaan = { status: "diam", teks: "", antrean: [], bentrok: [], dataPada: null };
let keadaan = AWAL;
const pendengar = new Set<() => void>();
let jembatan: Jembatan | null = null;
let segarkan: (() => void) | null = null;
let terputus = false;
let sibuk = false;
let ke = 0;
let coba: ReturnType<typeof setTimeout> | null = null;
let sembunyi: ReturnType<typeof setTimeout> | null = null;

export const pasangJembatan = (j: Jembatan) => void (jembatan = j);
/** Dipanggil sesudah sinkron selesai; Providers memakainya untuk memuat ulang data di layar. */
export const saatTersinkron = (fn: (() => void) | null) => void (segarkan = fn);
export const langganan = (fn: () => void) => {
  pendengar.add(fn);
  return () => void pendengar.delete(fn);
};
export const bacaKeadaan = () => keadaan;
export const keadaanServer = () => AWAL;

function ubah(p: Partial<Keadaan>) {
  keadaan = { ...keadaan, ...p };
  pendengar.forEach((f) => f());
}

// ---------- salinan data ----------

/** Hanya data milik pengguna dan katalog. Halaman admin dan instansi selalu dari server. */
const DISALIN = /^\/(me(?!\/(ekspor|foto|dokumen\/))|rekomendasi|notifikasi|chat\/(riwayat|sesi|statistik)|referensi|beasiswa\/negara)/;

export async function simpanSalinan(jalur: string, data: unknown, meta?: unknown) {
  if (!DISALIN.test(jalur)) return;
  if (jalur === "/me") await pastikanPemilik((data as { id: string }).id);
  await tulisBrankas(`get:${jalur}`, { data, meta, waktu: new Date().toISOString() } satisfies Salinan);
}

/** Ganti akun di peramban yang sama: data dan antrean akun lama tidak boleh ikut. */
async function pastikanPemilik(id: string) {
  const lama = await bacaBrankas<string>("pemilik");
  if (lama && lama !== id) {
    await kosongkanBrankas();
    ubah({ antrean: [], bentrok: [], dataPada: null });
  }
  if (lama !== id) await tulisBrankas("pemilik", id);
}

const salinan = async (jalur: string) => (await bacaBrankas<Salinan>(`get:${jalur}`))?.data;
const katalog = async () => (await bacaBrankas<{ etag: string | null; data: BeasiswaDetail[] }>("katalog"))?.data ?? [];

const normal = (s?: string | null) => (s ?? "").toLowerCase();

/** Jawaban untuk permintaan baca saat server tidak terjangkau; null bila datanya memang belum pernah diunduh. */
export async function layaniBaca(jalur: string): Promise<{ data: unknown; meta?: { kursor_berikut: string | null } } | null> {
  const s = await bacaBrankas<Salinan>(`get:${jalur}`);
  if (s && jalur.startsWith("/rekomendasi?")) {
    const dilewati = new Set(keadaan.antrean.map((e) => interaksi(e.metode, e.jalur, e.isi)).filter((i) => i?.aksi === "lewati" && !i.batal).map((i) => i!.id));
    return { data: (s.data as { beasiswa: Baris }[]).filter((r) => !dilewati.has(r.beasiswa.id)) };
  }
  if (s) return { data: s.data };
  const u = new URL(jalur, "http://lokal");
  if (u.pathname === "/beasiswa") {
    const p = u.searchParams;
    const [q, jenjang, negara, wilayah] = ["q", "jenjang", "negara", "wilayah"].map((k) => p.get(k) ?? "");
    const mulai = Number(p.get("kursor")?.replace("lokal:", "") ?? 0);
    const batas = Number(p.get("batas") ?? 12);
    const semua = await katalog();
    if (!semua.length) return null;
    const cocok = semua
      .filter(
        (b) =>
          (!q || [b.nama, b.penyelenggara, b.negara].some((x) => normal(x).includes(q.toLowerCase()))) &&
          (!jenjang || b.jenjang?.includes(jenjang)) &&
          (!negara || normal(b.negara) === negara.toLowerCase()) &&
          (!wilayah || Boolean(b.luar_negeri) === (wilayah === "luar")),
      )
      .sort((a, b) => (a.tenggat ?? "9999").localeCompare(b.tenggat ?? "9999"));
    const lanjut = mulai + batas < cocok.length ? `lokal:${mulai + batas}` : null;
    return { data: cocok.slice(mulai, mulai + batas), meta: { kursor_berikut: lanjut } };
  }
  const id = /^\/beasiswa\/([0-9a-f-]{36})$/.exec(u.pathname)?.[1];
  const b = id && (await katalog()).find((x) => x.id === id);
  return b ? { data: b } : null;
}

// ---------- antrean ----------

async function simpanAntrean(antrean: Perubahan[]) {
  ubah({ antrean });
  await tulisBrankas("antrean", antrean);
}

async function ubahSalinan(jalur: string, fn: (lama: never) => unknown) {
  const s = await bacaBrankas<Salinan>(`get:${jalur}`);
  if (s?.data) await tulisBrankas(`get:${jalur}`, { ...s, data: fn(s.data as never) });
}

const namaBeasiswa = async (id: string) =>
  (await katalog()).find((b) => b.id === id)?.nama ?? "beasiswa";

const interaksi = (metode: string, jalur: string, isi?: unknown) => {
  const m = /^\/beasiswa\/([^/]+)\/interaksi(?:\/(simpan|lewati))?$/.exec(jalur);
  if (!m) return null;
  const aksi = metode === "DELETE" ? m[2] : (isi as { aksi?: string } | undefined)?.aksi;
  return aksi === "simpan" || aksi === "lewati" ? { id: m[1], aksi, batal: metode === "DELETE" } : null;
};

type Baris = { id: string };

/**
 * Menerapkan perubahan ke salinan lokal dan memasukkannya ke antrean. Mengembalikan data pengganti jawaban server, atau
 * undefined bila perubahan ini memang harus lewat server (kata sandi, unggah berkas, tanya Asisten, dan sejenisnya).
 */
export async function layaniTulis(jalur: string, metode: string, isi?: unknown): Promise<{ data: unknown } | undefined> {
  const o = (isi ?? {}) as Objek;
  const selesai = async (judul: string, data: unknown = null, dasar?: Objek) => {
    // Tanpa penyimpanan, perubahan bisa hilang saat tab ditutup; lebih baik jujur gagal.
    if (!(await tulisBrankas("antrean", keadaan.antrean))) return undefined;
    await masukAntrean({ metode, jalur, isi, judul, dasar });
    return { data };
  };

  const i = interaksi(metode, jalur, isi);
  if (i) {
    const nama = await namaBeasiswa(i.id);
    if (i.aksi === "lewati") return selesai(i.batal ? `Munculkan lagi ${nama}` : `Lewati ${nama}`);
    const b = (await katalog()).find((x) => x.id === i.id);
    await ubahSalinan("/me/tersimpan", (l: { beasiswa: Baris }[]) => {
      const sisa = l.filter((t) => t.beasiswa.id !== i.id);
      return i.batal || !b ? sisa : [{ beasiswa: b, status_rencana: null }, ...sisa];
    });
    return selesai(i.batal ? `Batal menyimpan ${nama}` : `Simpan ${nama}`);
  }
  if (metode === "DELETE" && jalur === "/me/lewati") return selesai("Munculkan lagi kartu yang dilewati");

  if (metode === "PUT" && (jalur === "/me/profil" || jalur === "/me/dosen")) {
    const sumber = jalur === "/me/profil" ? "/me" : jalur;
    const lama = (await salinan(sumber)) as Objek | null | undefined;
    if (lama === undefined) return undefined;
    const dasar = Object.fromEntries(Object.keys(o).map((k) => [k, lama?.[k] ?? null]));
    const baru = { ...lama, ...o };
    await ubahSalinan(sumber, () => baru);
    const kolom = Object.keys(o).filter((k) => !samaNilai(o[k], dasar[k])).map(labelKolom);
    const judul = kolom.length ? `Ubah ${kolom.slice(0, 3).join(", ")}${kolom.length > 3 ? ", dan lainnya" : ""}` : "Ubah profil";
    return selesai(judul, baru, dasar);
  }

  let m = /^\/me\/checklist\/(.+)$/.exec(jalur);
  if (m && metode === "PUT") {
    const id = m[1];
    await ubahSalinan("/me/checklist", (l: { berkas: Baris[] }[]) =>
      l.map((c) => ({ ...c, berkas: c.berkas.map((b) => (b.id === id ? { ...b, selesai: o.selesai } : b)) })),
    );
    return selesai(o.selesai ? "Tandai berkas siap" : "Tandai berkas belum siap");
  }
  if (metode === "PUT" && (m = /^\/notifikasi\/(?:(.+)\/baca|baca-semua)$/.exec(jalur))) {
    const id = m[1];
    await ubahSalinan("/notifikasi", (l: Baris[]) => l.map((n) => (!id || n.id === id ? { ...n, dibaca: true } : n)));
    return selesai(id ? "Tandai notifikasi dibaca" : "Tandai semua notifikasi dibaca");
  }
  if (metode === "PUT" && jalur === "/me/preferensi-notifikasi") {
    await ubahSalinan("/me", (p: Objek) => ({ ...p, preferensi_notifikasi: o }));
    return selesai("Ubah preferensi pengingat");
  }
  if (metode === "PUT" && jalur === "/me/memori/pengaturan") {
    await ubahSalinan("/me/memori/statistik", (s: Objek) => ({ ...s, memori_aktif: o.aktif }));
    return selesai(o.aktif ? "Nyalakan Memori Pintar" : "Matikan Memori Pintar");
  }
  m = /^\/me\/memori\/(.+)$/.exec(jalur);
  if (m && (metode === "PATCH" || metode === "DELETE")) {
    const id = m[1];
    await ubahSalinan("/me/memori", (l: Baris[]) =>
      metode === "DELETE" ? l.filter((x) => x.id !== id) : l.map((x) => (x.id === id ? { ...x, ...o } : x)),
    );
    return selesai(metode === "DELETE" ? "Hapus memori" : "Ubah memori");
  }
  m = /^\/me\/tugas\/(.+)$/.exec(jalur);
  if (m && (metode === "PUT" || metode === "DELETE")) return selesai(metode === "DELETE" ? "Hapus tugas" : "Ubah tugas");
  return undefined;
}

async function masukAntrean(p: Omit<Perubahan, "id" | "waktu">) {
  let antrean = [...keadaan.antrean];
  const i = interaksi(p.metode, p.jalur, p.isi);
  if (i) {
    // Hanya keputusan terakhir atas satu beasiswa yang dikirim.
    antrean = antrean.filter((e) => interaksi(e.metode, e.jalur, e.isi)?.id !== i.id);
  } else if (p.dasar) {
    const lama = antrean.find((e) => e.jalur === p.jalur && e.dasar);
    if (lama) {
      antrean = antrean.filter((e) => e !== lama);
      p = { ...p, isi: { ...(lama.isi as Objek), ...(p.isi as Objek) }, dasar: { ...p.dasar, ...lama.dasar } };
    }
  } else if (p.metode === "PUT") {
    antrean = antrean.filter((e) => !(e.metode === "PUT" && e.jalur === p.jalur));
  }
  antrean.push({ ...p, id: crypto.randomUUID(), waktu: new Date().toISOString() });
  await simpanAntrean(antrean);
  hitung();
}

export const bisaDibatalkan = (p: Perubahan) => Boolean(p.dasar) || interaksi(p.metode, p.jalur, p.isi) !== null;

/** Membatalkan perubahan yang belum terkirim dan memulihkan nilai sebelumnya. */
export async function batalkan(p: Perubahan) {
  if (!keadaan.antrean.includes(p)) return;
  await simpanAntrean(keadaan.antrean.filter((e) => e !== p));
  const i = interaksi(p.metode, p.jalur, p.isi);
  if (p.dasar) await ubahSalinan(p.jalur === "/me/profil" ? "/me" : p.jalur, (l: Objek) => ({ ...l, ...p.dasar }));
  else if (i?.aksi === "simpan") {
    const b = (await katalog()).find((x) => x.id === i.id);
    await ubahSalinan("/me/tersimpan", (l: { beasiswa: Baris }[]) =>
      i.batal && b ? [{ beasiswa: b, status_rencana: null }, ...l] : l.filter((t) => t.beasiswa.id !== i.id),
    );
  }
  hitung();
  segarkan?.();
}

// ---------- pengiriman ----------

type Galat = { code?: string; status?: number };
const ditolakTetap = (e: Galat) => (e.status ?? 0) >= 400 && (e.status ?? 0) < 500 && ![401, 408, 425, 429].includes(e.status!);

async function kosongkanAntrean(j: Jembatan): Promise<string[]> {
  const ditolak: string[] = [];
  while (keadaan.antrean.length) {
    const p = keadaan.antrean[0];
    try {
      if (p.dasar) await kirimProfil(j, p);
      else await j.kirim(p.jalur, p.metode, p.isi);
    } catch (e) {
      if (!ditolakTetap(e as Galat)) throw e;
      ditolak.push(p.judul); // mis. beasiswa sudah dihapus: antrean tidak boleh macet, pengguna diberi tahu
    }
    // Isi antrean bisa bertambah selama mengirim; yang dibuang hanya yang ini.
    await simpanAntrean(keadaan.antrean.filter((e) => e.id !== p.id));
  }
  return ditolak;
}

async function kirimProfil(j: Jembatan, p: Perubahan) {
  const server = ((await j.baca(p.jalur === "/me/profil" ? "/me" : p.jalur)) ?? {}) as Objek;
  const g = gabungTigaArah(p.dasar!, p.isi as Objek, server);
  if (g.bentrok.length) {
    const kolom = new Set(g.bentrok.map((b) => b.kolom));
    const bentrok = [
      ...keadaan.bentrok.filter((b) => b.jalur !== p.jalur || !kolom.has(b.kolom)),
      ...g.bentrok.map((b) => ({ ...b, id: crypto.randomUUID(), jalur: p.jalur, waktu: p.waktu, kunci: Object.keys(p.isi as Objek) })),
    ];
    ubah({ bentrok });
    await tulisBrankas("bentrok", bentrok);
  }
  const berubah = Object.entries(g.hasil).filter(([k, v]) => !samaNilai(v, server[k]));
  if (!berubah.length) return;
  // Profil akademik dosen diganti seluruhnya oleh server; profil akun cukup kolom yang berubah.
  await j.kirim(p.jalur, "PUT", p.jalur === "/me/dosen" ? g.hasil : Object.fromEntries(berubah));
}

/** Nilai server sudah dipakai sejak sinkron, jadi hanya pilihan nilai peramban yang perlu dikirim. */
export async function putuskanBentrok(b: Bentrok, pakaiMilikku: boolean) {
  const j = jembatan;
  if (pakaiMilikku && j) {
    const server = ((await j.baca(b.jalur === "/me/profil" ? "/me" : b.jalur)) ?? {}) as Objek;
    const [atas, anak] = b.kolom.split(".");
    const nilai = anak ? { ...(server[atas] as Objek | null), [anak]: b.milikku } : b.milikku;
    const dasar = b.jalur === "/me/dosen" ? Object.fromEntries(b.kunci.map((k) => [k, server[k] ?? null])) : {};
    await j.kirim(b.jalur, "PUT", { ...dasar, [atas]: nilai });
  }
  const bentrok = keadaan.bentrok.filter((x) => x.id !== b.id);
  ubah({ bentrok });
  await tulisBrankas("bentrok", bentrok);
  hitung();
  segarkan?.();
}

// ---------- status dan sambungan ----------

const jam = (iso: string) => {
  const w = new Date(iso);
  return `${String(w.getHours()).padStart(2, "0")}.${String(w.getMinutes()).padStart(2, "0")}`;
};
export const waktuPukul = (iso: string) => `Pukul ${jam(iso)}`;
const waktuData = (iso: string | null) =>
  iso ? `Data per ${new Date(iso).toLocaleDateString("id-ID", { day: "numeric", month: "short" })}, ${jam(iso)}` : "Belum ada data tersimpan";

function hitung() {
  if (sibuk) return;
  if (terputus) {
    if (sembunyi) clearTimeout(sembunyi);
    ubah({ status: "luring", teks: `Luring. ${waktuData(keadaan.dataPada)}` });
  } else if (keadaan.bentrok.length) {
    const n = keadaan.bentrok.length;
    ubah({ status: "bentrok", teks: `${n} data berbeda dengan yang di server` });
  } else if (keadaan.status !== "selesai") ubah({ status: "diam", teks: "" });
}

const JEDA = [5, 10, 20, 40, 60];
function jadwalkan() {
  if (coba) return;
  coba = setTimeout(async () => {
    coba = null;
    ke += 1;
    if (!(await sambungkan()) && terputus) jadwalkan();
  }, JEDA[Math.min(ke, JEDA.length - 1)] * 1000);
}

export function tandaiLuring() {
  terputus = true;
  hitung();
  jadwalkan();
}
/** Server menjawab lagi pada permintaan biasa; perubahan yang tertunda langsung menyusul. */
export function tandaiTersambung() {
  if (terputus || (keadaan.antrean.length && !sibuk)) void sambungkan();
}

/** Satu tab saja yang mengirim; tab lain cukup memuat ulang datanya. */
const sendiri = <T>(fn: () => Promise<T>, lain: T): Promise<T> =>
  typeof navigator !== "undefined" && navigator.locks
    ? (navigator.locks.request("smart-sinkron", { ifAvailable: true }, async (k) => (k ? fn() : lain)) as Promise<T>)
    : fn();

export async function sambungkan(): Promise<boolean> {
  const j = jembatan;
  if (!j || sibuk) return false;
  sibuk = true;
  try {
    return await sendiri(async () => {
      if (!(await j.tersambung())) {
        terputus = true;
        return false;
      }
      const antrean = (await bacaBrankas<Perubahan[]>("antrean")) ?? keadaan.antrean;
      ubah({ antrean });
      const jumlah = antrean.length;
      const umumkan = terputus || jumlah > 0;
      terputus = false;
      ke = 0;
      if (umumkan) ubah({ status: "mengirim", teks: jumlah ? `Tersambung lagi. Mengirim ${jumlah} perubahan` : "Tersambung lagi. Memuat data terbaru" });
      const ditolak = await kosongkanAntrean(j);
      const lama = await bacaBrankas<{ etag: string | null; data: BeasiswaDetail[] }>("katalog");
      const p = await j.paket(lama?.etag ?? null);
      let baru = 0;
      if (p.data) {
        const kenal = new Set(lama?.data.map((b) => b.id));
        baru = lama ? p.data.filter((b) => !kenal.has(b.id)).length : 0;
        await tulisBrankas("katalog", { etag: p.etag, data: p.data });
      }
      const dataPada = new Date().toISOString();
      await tulisBrankas("dataPada", dataPada);
      ubah({ dataPada });
      if (umumkan) {
        ubah({
          status: "selesai",
          teks: ditolak.length ? `Tidak diterima server: ${ditolak.join(", ")}` : baru ? `Semua tersimpan. ${baru} beasiswa baru` : "Semua tersimpan",
        });
        if (sembunyi) clearTimeout(sembunyi);
        sembunyi = setTimeout(
          () => {
            ubah({ status: "diam", teks: "" });
            hitung();
          },
          ditolak.length ? 8000 : 4000,
        );
        segarkan?.();
      }
      return true;
    }, false);
  } catch (e) {
    if ((e as Galat).code === "NETWORK") terputus = true;
    return false;
  } finally {
    sibuk = false;
    hitung();
    if (terputus) jadwalkan();
  }
}

/** Dipanggil sekali saat aplikasi dibuka oleh pengguna yang sudah masuk. */
export async function mulaiLuring(): Promise<() => void> {
  const [antrean, bentrok, dataPada] = await Promise.all([
    bacaBrankas<Perubahan[]>("antrean"),
    bacaBrankas<Bentrok[]>("bentrok"),
    bacaBrankas<string>("dataPada"),
  ]);
  ubah({ antrean: antrean ?? [], bentrok: bentrok ?? [], dataPada });
  const daring = () => void sambungkan();
  window.addEventListener("online", daring);
  window.addEventListener("offline", tandaiLuring);
  void sambungkan();
  return () => {
    window.removeEventListener("online", daring);
    window.removeEventListener("offline", tandaiLuring);
    if (coba) clearTimeout(coba);
    coba = null;
  };
}

/** Keluar atau hapus akun: tidak ada data pribadi yang tertinggal di peramban. */
export async function bersihkanLuring() {
  if (coba) clearTimeout(coba);
  coba = null;
  terputus = false;
  keadaan = AWAL;
  pendengar.forEach((f) => f());
  await kosongkanBrankas();
}

/** Sesi berakhir sendiri: salinan dibuang, perubahan yang belum terkirim menunggu pemilik yang sama masuk lagi. */
export const bersihkanSalinan = () => kosongkanBrankas(["antrean", "bentrok", "pemilik"]);
