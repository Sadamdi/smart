import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import Beranda from "@/app/(app)/page";
import BerandaDosen from "@/app/(app)/dosen/page";
import { tokenStore } from "@/lib/token";

const lusa = new Date(Date.now() + 2 * 86_400_000).toISOString().slice(0, 10);
const beasiswa = { id: "b1", nama: "Beasiswa Doktor Contoh", penyelenggara: "Lembaga Contoh", tenggat: lusa, jenjang: ["S3"], tautan_resmi: "https://contoh.org" };
const PROFIL = {
  id: "p1",
  jenis_identitas: "nidn",
  nomor_identitas: "0012345678",
  bidang_ilmu: "Informatika",
  minat_riset: ["sistem rekomendasi"],
  jenjang_target: "S3",
  asal: "mandiri",
};

function pasang(peran: string, profil: unknown = PROFIL) {
  const data: Record<string, unknown> = {
    "/me": { id: "u1", nama: "Rina Lestari", email: "r@kampus.ac.id", peran, preferensi_notifikasi: {} },
    "/me/dosen": profil,
    "/rekomendasi/ringkasan": { memenuhi: 7, hampir_memenuhi: 4, belum_memenuhi: 2 },
    "/rekomendasi": [{ beasiswa, kategori: "memenuhi", alasan: ["Jenjang S3 sesuai"], catatan_kekurangan: [], skor: 1 }],
    "/me/tersimpan": [{ beasiswa: { ...beasiswa, id: "b2", nama: "Beasiswa Tersimpan Contoh" }, status_rencana: null }],
    "/me/checklist": [],
    "/me/kalender": [{ jenis: "tenggat", tanggal: lusa, judul: "Tenggat Contoh", ref_id: "b2", selesai: false }],
  };
  vi.stubGlobal(
    "fetch",
    vi.fn(async (url: string) => {
      const jalur = String(url).split("/api/v1")[1].split("?")[0];
      const ada = jalur in data;
      return { status: ada ? 200 : 404, ok: ada, json: async () => (ada ? { success: true, data: data[jalur] } : { success: false, error: { code: "NOT_FOUND", message: "x" } }) };
    }),
  );
}

function tampil(isi: React.ReactNode) {
  render(<QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>{isi}</QueryClientProvider>);
}

beforeEach(() => tokenStore.simpan({ token_akses: "a", token_penyegar: "b" }));
afterEach(() => {
  vi.unstubAllGlobals();
  tokenStore.hapus();
});

describe("beranda mahasiswa dan dosen", () => {
  it.each([
    ["mahasiswa", <Beranda key="m" />, "/profil"],
    ["dosen", <BerandaDosen key="d" />, "/dosen/profil"],
  ])("%s mendapat ringkasan, pilihan utama, tenggat, tersimpan, dan pintasan yang sama", async (peran, halaman, tautanProfil) => {
    pasang(peran);
    tampil(halaman);
    expect(await screen.findByText("Halo, Rina")).toBeInTheDocument();
    expect((await screen.findAllByText("7")).length).toBeGreaterThan(0);
    expect(screen.getByRole("link", { name: /7\s*Memenuhi/ })).toHaveAttribute("href", "/rekomendasi?kategori=memenuhi");
    expect(screen.getByRole("link", { name: /Hampir memenuhi/ })).toBeInTheDocument();
    expect(await screen.findByRole("link", { name: "Beasiswa Doktor Contoh" })).toHaveAttribute("href", "/beasiswa/b1");
    expect(await screen.findByText("Tenggat Contoh")).toBeInTheDocument();
    expect(await screen.findByRole("link", { name: /Beasiswa Tersimpan Contoh/ })).toHaveAttribute("href", "/beasiswa/b2");
    expect(screen.getByRole("link", { name: "Tenggat" })).toHaveAttribute("href", "/kalender");
    expect(screen.getByRole("link", { name: "Asisten" })).toHaveAttribute("href", "/chat");
    expect(await screen.findByRole("link", { name: "Lengkapi profil" })).toHaveAttribute("href", tautanProfil);
  });

  it("dosen tetap melihat profil akademik dan publikasi", async () => {
    pasang("dosen");
    tampil(<BerandaDosen />);
    expect(await screen.findByRole("heading", { name: "Profil akademik" })).toBeInTheDocument();
    expect(screen.getByText("0012345678")).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "Publikasi" })).toBeInTheDocument();
    expect(screen.getByRole("progressbar", { name: "Kelengkapan profil" })).toHaveAttribute("aria-valuenow", "50");
  });

  it("dosen tanpa profil diajak mengisinya, dan ringkasan beasiswa tetap tampil", async () => {
    pasang("dosen", null);
    tampil(<BerandaDosen />);
    expect(await screen.findByRole("link", { name: "Isi profil" })).toHaveAttribute("href", "/dosen/profil");
    expect(screen.getByRole("link", { name: /Hampir memenuhi/ })).toBeInTheDocument();
  });

  it("mahasiswa tidak memuat bagian khusus dosen", async () => {
    pasang("mahasiswa");
    tampil(<Beranda />);
    await screen.findByText("Halo, Rina");
    expect(screen.queryByRole("heading", { name: "Publikasi" })).toBeNull();
  });
});
