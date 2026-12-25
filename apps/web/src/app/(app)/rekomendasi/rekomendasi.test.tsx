import { render, screen, waitFor } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { tokenStore } from "@/lib/token";
import Rekomendasi from "./page";

vi.mock("next/navigation", () => ({ useSearchParams: () => new URLSearchParams() }));

function balas(status: number, body: unknown) {
  return { status, ok: status < 400, json: async () => body };
}

const PROFIL_DOSEN = {
  id: "p1",
  jenis_identitas: "nidn",
  nomor_identitas: "0012345678",
  pendidikan_terakhir: "S2",
  bidang_ilmu: "Informatika",
  minat_riset: ["sistem rekomendasi"],
  jenjang_target: "S3",
  asal: "mandiri",
};

function pasang(peran: string) {
  const panggilan: string[] = [];
  vi.stubGlobal(
    "fetch",
    vi.fn(async (url: string) => {
      const u = String(url);
      panggilan.push(u);
      if (u.endsWith("/me")) return balas(200, { success: true, data: { id: "u1", nama: "Rina Dosen", email: "r@kampus.ac.id", peran } });
      if (u.endsWith("/me/dosen")) return balas(200, { success: true, data: PROFIL_DOSEN });
      if (u.includes("/rekomendasi/ringkasan")) return balas(200, { success: true, data: { memenuhi: 0, hampir_memenuhi: 0, belum_memenuhi: 0 } });
      if (u.includes("/rekomendasi")) return balas(200, { success: true, data: [] });
      return balas(404, { success: false, error: { code: "NOT_FOUND", message: "x" } });
    }),
  );
  return panggilan;
}

function tampil() {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  render(
    <QueryClientProvider client={client}>
      <Rekomendasi />
    </QueryClientProvider>,
  );
}

beforeEach(() => tokenStore.simpan({ token_akses: "a", token_penyegar: "b" }));
afterEach(() => {
  vi.unstubAllGlobals();
  tokenStore.hapus();
});

describe("Rekomendasi", () => {
  it("dosen melihat ringkasan profil akademik dan diarahkan ke profil dosen", async () => {
    pasang("dosen");
    tampil();
    expect(await screen.findByText("Informatika | Lulusan S2 | Menuju S3")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Lengkapi" })).toHaveAttribute("href", "/dosen/profil");
    expect(await screen.findByRole("link", { name: "Lengkapi profil" })).toHaveAttribute("href", "/dosen/profil");
  });

  it("mahasiswa tidak memuat profil dosen", async () => {
    const panggilan = pasang("mahasiswa");
    tampil();
    expect(await screen.findByText("Profil akademik belum diisi.")).toBeInTheDocument();
    await waitFor(() => expect(panggilan.some((u) => u.includes("/rekomendasi"))).toBe(true));
    expect(panggilan.some((u) => u.endsWith("/me/dosen"))).toBe(false);
    expect(await screen.findByRole("link", { name: "Lengkapi profil" })).toHaveAttribute("href", "/profil");
  });
});
