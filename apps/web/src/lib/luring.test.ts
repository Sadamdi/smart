import { beforeEach, describe, expect, it, vi } from "vitest";

// IndexedDB tidak ada di jsdom; brankas diganti peta di memori. Enkripsinya sendiri diuji di peramban sungguhan.
const isi = vi.hoisted(() => new Map<string, unknown>());
vi.mock("./brankas", () => ({
  bacaBrankas: async (k: string) => structuredClone(isi.get(k) ?? null),
  tulisBrankas: async (k: string, v: unknown) => (isi.set(k, structuredClone(v)), true),
  kosongkanBrankas: async (kecuali: string[] = []) => [...isi.keys()].filter((k) => !kecuali.includes(k)).forEach((k) => isi.delete(k)),
}));

const ID = "11111111-1111-4111-8111-111111111111";
const ID2 = "22222222-2222-4222-8222-222222222222";
const katalog = [
  { id: ID, nama: "MEXT", negara: "Jepang", luar_negeri: true, jenjang: ["S2"], tenggat: "2027-02-01", tautan_resmi: "https://a.jp" },
  { id: ID2, nama: "Beasiswa Unggul", negara: "Indonesia", luar_negeri: false, jenjang: ["S1"], tenggat: "2027-01-10", tautan_resmi: "https://b.id" },
];

let hidup = false;
let profil: Record<string, unknown>;
let terkirim: { url: string; metode: string; isi: unknown }[];
let api: typeof import("./api");
let luring: typeof import("./luring");

const balas = (status: number, data: unknown) => new Response(JSON.stringify(data), { status });

beforeEach(async () => {
  vi.resetModules();
  isi.clear();
  hidup = true;
  terkirim = [];
  profil = { id: "p1", nama: "Uji", ipk: "3.50", semester: 5 };
  vi.stubGlobal(
    "fetch",
    vi.fn(async (u: string, init: RequestInit = {}) => {
      if (!hidup) throw new TypeError("putus");
      const url = String(u).replace(/^.*\/api\/v1/, "");
      const metode = init.method ?? "GET";
      if (metode !== "GET") {
        terkirim.push({ url, metode, isi: init.body ? JSON.parse(String(init.body)) : undefined });
        if (url === "/me/profil") profil = { ...profil, ...JSON.parse(String(init.body)) };
        if (url.includes(ID2)) return balas(404, { success: false, error: { code: "NOT_FOUND", message: "Tidak ada" } });
      }
      if (url === "/me") return balas(200, { success: true, data: profil });
      if (url === "/me/tersimpan") return balas(200, { success: true, data: [] });
      if (url === "/beasiswa/sinkron") return balas(200, { success: true, data: katalog });
      return balas(200, { success: true, data: null });
    }),
  );
  const { tokenStore } = await import("./token");
  tokenStore.simpan({ token_akses: "a", token_penyegar: "b" });
  api = await import("./api");
  luring = await import("./luring");
  await api.api("/me");
  await api.api("/me/tersimpan");
  await luring.sambungkan();
  await vi.waitFor(() => expect(isi.has("get:/me/tersimpan")).toBe(true));
});

describe("mode luring", () => {
  it("membaca salinan dan menyaring katalog saat server tidak terjangkau", async () => {
    hidup = false;
    expect((await api.api<{ nama: string }>("/me")).data.nama).toBe("Uji");
    expect((await api.api<{ nama: string }[]>("/beasiswa?batas=12&q=jepang")).data.map((b) => b.nama)).toEqual(["MEXT"]);
    expect((await api.api<{ nama: string }[]>("/beasiswa?wilayah=dalam")).data.map((b) => b.nama)).toEqual(["Beasiswa Unggul"]);
    expect(luring.bacaKeadaan().status).toBe("luring");
    await expect(api.api("/admin/laporan")).rejects.toMatchObject({ code: "NETWORK" });
  });

  it("hanya mengirim keputusan terakhir atas satu beasiswa", async () => {
    hidup = false;
    await api.kirim(`/beasiswa/${ID}/interaksi`, "POST", { aksi: "simpan" });
    expect((await api.api<unknown[]>("/me/tersimpan")).data).toHaveLength(1);
    await api.kirim(`/beasiswa/${ID}/interaksi/simpan`, "DELETE");
    expect((await api.api<unknown[]>("/me/tersimpan")).data).toHaveLength(0);
    expect(luring.bacaKeadaan().antrean).toHaveLength(1);
    hidup = true;
    expect(await luring.sambungkan()).toBe(true);
    expect(terkirim).toEqual([{ url: `/beasiswa/${ID}/interaksi/simpan`, metode: "DELETE", isi: undefined }]);
    expect(isi.get("antrean")).toEqual([]);
  });

  it("menggabung perubahan profil dari dua perangkat dan menanyakan yang bertabrakan", async () => {
    hidup = false;
    await api.kirim("/me/profil", "PUT", { ipk: 3.6, semester: 6 });
    profil = { ...profil, ipk: "3.70" }; // diubah dari perangkat lain
    hidup = true;
    await luring.sambungkan();
    expect(terkirim).toEqual([{ url: "/me/profil", metode: "PUT", isi: { semester: 6 } }]);
    const [b] = luring.bacaKeadaan().bentrok;
    expect(b).toMatchObject({ kolom: "ipk", milikku: 3.6, server: "3.70" });
    await luring.putuskanBentrok(b, true);
    expect(terkirim.at(-1)!.isi).toEqual({ ipk: 3.6 });
    expect(luring.bacaKeadaan().bentrok).toEqual([]);
  });

  it("melewati perubahan yang ditolak server dan memberi tahu pengguna", async () => {
    hidup = false;
    await api.kirim(`/beasiswa/${ID2}/interaksi`, "POST", { aksi: "simpan" });
    await api.kirim(`/beasiswa/${ID}/interaksi`, "POST", { aksi: "simpan" });
    hidup = true;
    await luring.sambungkan();
    expect(terkirim).toHaveLength(2);
    expect(luring.bacaKeadaan()).toMatchObject({ antrean: [], status: "selesai", teks: "Tidak diterima server: Simpan Beasiswa Unggul" });
  });

  it("membatalkan perubahan yang belum terkirim", async () => {
    hidup = false;
    await api.kirim("/me/profil", "PUT", { semester: 8 });
    await luring.batalkan(luring.bacaKeadaan().antrean[0]);
    expect((await api.api<{ semester: number }>("/me")).data.semester).toBe(5);
    expect(luring.bacaKeadaan().antrean).toEqual([]);
  });

  it("tidak mewariskan data ke akun lain di peramban yang sama", async () => {
    hidup = false;
    await api.kirim(`/beasiswa/${ID}/interaksi`, "POST", { aksi: "simpan" });
    await luring.simpanSalinan("/me", { id: "p2", nama: "Lain" });
    expect(luring.bacaKeadaan().antrean).toEqual([]);
    expect(isi.has("antrean")).toBe(false);
  });

  it("tidak mengeluarkan pengguna saat penyegaran token gagal karena jaringan", async () => {
    const { tokenStore } = await import("./token");
    vi.stubGlobal("fetch", vi.fn(async (u: string) => {
      if (String(u).endsWith("/auth/refresh")) throw new TypeError("putus");
      return balas(401, { success: false, error: { code: "UNAUTHORIZED", message: "x" } });
    }));
    await api.api("/me").catch(() => undefined);
    expect(tokenStore.ada()).toBe(true);
  });
});
