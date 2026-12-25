import { afterEach, expect, it, vi } from "vitest";

const muat = async (edisi: string) => {
  vi.resetModules();
  vi.stubEnv("NEXT_PUBLIC_EDISI", edisi);
  const c = (await import("../../next.config")).default;
  return { alihan: await c.redirects!(), ganti: (await c.rewrites!()) as { beforeFiles: { source: string; destination: string }[] } };
};
afterEach(() => vi.unstubAllEnvs());

it("SMART: beranda tetap, halaman portal tidak terbuka", async () => {
  const { alihan, ganti } = await muat("");
  expect(ganti.beforeFiles).toEqual([]);
  const asal = alihan.map((a) => a.source);
  expect(asal).toContain("/info/:sisa*");
  expect(asal).toContain("/beasiswa-doktoral/:sisa*");
  expect(asal).toContain("/unggah-laporan/:sisa*");
  expect(asal).not.toContain("/masuk/:sisa*");
  expect(asal).not.toContain("/beasiswa/:sisa*");
});

it("portal: beranda langsung informasi, semua halaman berakun kembali ke beranda", async () => {
  const { alihan, ganti } = await muat("portal");
  expect(ganti.beforeFiles).toEqual([{ source: "/", destination: "/info" }]);
  const asal = alihan.map((a) => a.source);
  for (const h of ["/masuk", "/daftar", "/admin", "/dosen", "/profil", "/beasiswa"]) expect(asal).toContain(`${h}/:sisa*`);
  expect(asal).not.toContain("/beasiswa-doktoral/:sisa*");
  expect(alihan.every((a) => a.destination === "/")).toBe(true);
});
