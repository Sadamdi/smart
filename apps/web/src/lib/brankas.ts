/**
 * Penyimpanan tersegel di peramban (IndexedDB) untuk data yang dipakai saat luring.
 * Kuncinya AES-GCM 256 bit yang dibuat peramban dan tidak dapat diekspor, jadi berkas IndexedDB yang disalin tidak dapat
 * dibaca. Bila peramban tidak menyediakannya, semua fungsi diam dan aplikasi hanya bekerja saat tersambung.
 */
const NAMA = "smart-lokal";
let bukaan: Promise<IDBDatabase | null> | null = null;
let kunciAktif: Promise<CryptoKey> | null = null;

const janji = <T>(r: IDBRequest<T>) =>
  new Promise<T>((ok, gagal) => {
    r.onsuccess = () => ok(r.result);
    r.onerror = () => gagal(r.error);
  });

function buka(): Promise<IDBDatabase | null> {
  if (typeof indexedDB === "undefined" || !globalThis.crypto?.subtle) return Promise.resolve(null);
  return (bukaan ??= new Promise((ok) => {
    const r = indexedDB.open(NAMA, 1);
    r.onupgradeneeded = () => {
      r.result.createObjectStore("kunci");
      r.result.createObjectStore("isi");
    };
    r.onsuccess = () => ok(r.result);
    r.onerror = () => ok(null);
    r.onblocked = () => ok(null);
  }));
}

function kunci(db: IDBDatabase): Promise<CryptoKey> {
  return (kunciAktif ??= (async () => {
    const lama = await janji(db.transaction("kunci").objectStore("kunci").get("utama"));
    if (lama) return lama as CryptoKey;
    const baru = await crypto.subtle.generateKey({ name: "AES-GCM", length: 256 }, false, ["encrypt", "decrypt"]);
    // Tab lain mungkin sudah lebih dulu membuat kunci; yang pertama tersimpan yang dipakai.
    const gudang = db.transaction("kunci", "readwrite").objectStore("kunci");
    const ada = await janji(gudang.get("utama"));
    if (ada) return ada as CryptoKey;
    await janji(gudang.put(baru, "utama"));
    return baru;
  })().catch((e) => {
    kunciAktif = null;
    throw e;
  }));
}

const teks = new TextEncoder();

/** Nama kunci ikut diautentikasi, jadi isi satu catatan tidak dapat ditukar dengan catatan lain. */
export async function bacaBrankas<T>(nama: string): Promise<T | null> {
  try {
    const db = await buka();
    if (!db) return null;
    const x = (await janji(db.transaction("isi").objectStore("isi").get(nama))) as { iv: Uint8Array<ArrayBuffer>; data: ArrayBuffer } | undefined;
    if (!x) return null;
    const polos = await crypto.subtle.decrypt({ name: "AES-GCM", iv: x.iv, additionalData: teks.encode(nama) }, await kunci(db), x.data);
    return JSON.parse(new TextDecoder().decode(polos)) as T;
  } catch {
    return null;
  }
}

export async function tulisBrankas(nama: string, isi: unknown): Promise<boolean> {
  try {
    const db = await buka();
    if (!db) return false;
    const iv = crypto.getRandomValues(new Uint8Array(12));
    const data = await crypto.subtle.encrypt({ name: "AES-GCM", iv, additionalData: teks.encode(nama) }, await kunci(db), teks.encode(JSON.stringify(isi)));
    await janji(db.transaction("isi", "readwrite").objectStore("isi").put({ iv, data }, nama));
    return true;
  } catch {
    return false;
  }
}

/** Membuang isi kecuali yang disebut; tanpa pengecualian, kuncinya ikut dibuang. Dipakai saat keluar, ganti akun, atau hapus akun. */
export async function kosongkanBrankas(kecuali: string[] = []): Promise<void> {
  try {
    const db = await buka();
    if (!db) return;
    const gudang = db.transaction("isi", "readwrite").objectStore("isi");
    for (const k of await janji(gudang.getAllKeys())) if (!kecuali.includes(String(k))) gudang.delete(k);
    if (kecuali.length === 0) {
      kunciAktif = null;
      await janji(db.transaction("kunci", "readwrite").objectStore("kunci").delete("utama"));
    }
  } catch {
    /* tidak ada yang perlu dibersihkan */
  }
}
