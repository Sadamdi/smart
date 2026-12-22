import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { tokenStore } from "@/lib/token";
import type { Pengguna } from "@/lib/types";
import { KartuDataDiri } from "./KartuDataDiri";

const SAYA = {
  id: "u1",
  nama: "Rina Lestari",
  email: "rina@kampus.ac.id",
  peran: "dosen",
  kewarganegaraan: null,
  kampus: null,
  negara_domisili: "Indonesia",
  provinsi_domisili: "Jawa Timur",
  kota_domisili: null,
  preferensi_notifikasi: { email: true, push: true },
} as unknown as Pengguna;

function pasang() {
  const kiriman: { url: string; isi: Record<string, unknown> }[] = [];
  vi.stubGlobal(
    "fetch",
    vi.fn(async (url: string, init?: RequestInit) => {
      const u = String(url);
      if (init?.method === "PUT") kiriman.push({ url: u, isi: JSON.parse(String(init.body)) });
      const data = u.endsWith("/referensi/wilayah") ? { negara: ["Indonesia", "Jepang"], provinsi: ["Jawa Timur", "Bali"], negara_asal: "Indonesia" } : {};
      return { status: 200, ok: true, json: async () => ({ success: true, data }) };
    }),
  );
  render(
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
      <KartuDataDiri saya={SAYA} />
    </QueryClientProvider>,
  );
  return kiriman;
}

beforeEach(() => tokenStore.simpan({ token_akses: "a", token_penyegar: "b" }));
afterEach(() => {
  vi.unstubAllGlobals();
  tokenStore.hapus();
});

describe("KartuDataDiri", () => {
  it("menyimpan hanya data diri tanpa menyentuh kolom profil mahasiswa", async () => {
    const kiriman = pasang();
    fireEvent.change(screen.getByLabelText(/^kampus/i), { target: { value: "Universitas Contoh" } });
    fireEvent.change(screen.getByLabelText(/^kewarganegaraan/i), { target: { value: "Indonesia" } });
    fireEvent.change(screen.getByLabelText(/^kota atau kabupaten/i), { target: { value: "Malang" } });
    fireEvent.click(screen.getByRole("button", { name: "Simpan data diri" }));
    expect(await screen.findByRole("status")).toHaveTextContent("Tersimpan pukul");
    expect(kiriman).toHaveLength(1);
    expect(kiriman[0].url).toMatch(/\/me\/profil$/);
    expect(Object.keys(kiriman[0].isi).sort()).toEqual(["kampus", "kewarganegaraan", "kota_domisili", "nama", "negara_domisili", "provinsi_domisili"]);
    expect(kiriman[0].isi).toMatchObject({ kampus: "Universitas Contoh", kota_domisili: "Malang", nama: "Rina Lestari" });
  });

  it("provinsi hanya untuk Indonesia dan nama wajib diisi", async () => {
    const kiriman = pasang();
    await screen.findByRole("option", { name: "Jepang" });
    fireEvent.change(screen.getByLabelText(/^negara/i), { target: { value: "Jepang" } });
    await waitFor(() => expect(screen.queryByLabelText(/^provinsi/i)).not.toBeInTheDocument());
    fireEvent.change(screen.getByLabelText(/^nama lengkap/i), { target: { value: " " } });
    fireEvent.click(screen.getByRole("button", { name: "Simpan data diri" }));
    expect(await screen.findByText("Nama lengkap wajib diisi.")).toBeInTheDocument();
    expect(kiriman).toHaveLength(0);
    fireEvent.change(screen.getByLabelText(/^nama lengkap/i), { target: { value: "Rina" } });
    fireEvent.click(screen.getByRole("button", { name: "Simpan data diri" }));
    await waitFor(() => expect(kiriman[0]?.isi).toMatchObject({ nama: "Rina", negara_domisili: "Jepang", provinsi_domisili: null }));
  });
});
