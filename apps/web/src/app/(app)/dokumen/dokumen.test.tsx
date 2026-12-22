import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { tokenStore } from "@/lib/token";
import type { Dokumen } from "@/lib/types";
import DokumenSaya from "./page";

function balas(status: number, body: unknown) {
  return { status, ok: status < 400, json: async () => body };
}

const DOKUMEN: Dokumen[] = [
  { id: "d1", jenis: "cv", nama_berkas: "cv-adam.pdf", status_baca: "selesai", hasil_baca: { ipk: 3.7 }, tanggal_unggah: "2026-12-01T03:00:00Z", ada_berkas: true },
  { id: "d2", jenis: "sertifikat", nama_berkas: "toefl.pdf", status_baca: "gagal", hasil_baca: null, tanggal_unggah: "2026-12-02T03:00:00Z", ada_berkas: true },
];

function pasang(daftar: Dokumen[] = DOKUMEN, terapkan: unknown = { kolom_terisi: [] }) {
  const panggilan: { url: string; method: string }[] = [];
  vi.stubGlobal(
    "fetch",
    vi.fn(async (url: string, init?: RequestInit) => {
      const u = String(url);
      const m = init?.method ?? "GET";
      panggilan.push({ url: u, method: m });
      if (u.endsWith("/me/dokumen") && m === "GET") return balas(200, { success: true, data: daftar });
      if (u.endsWith("/terapkan-ke-profil") && m === "POST") return balas(200, { success: true, data: terapkan });
      if (u.includes("/me/dokumen/") && m === "DELETE") return balas(200, { success: true, data: null });
      return balas(404, { success: false, error: { code: "NOT_FOUND", message: "x" } });
    }),
  );
  return panggilan;
}

function tampil() {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  render(
    <QueryClientProvider client={client}>
      <DokumenSaya />
    </QueryClientProvider>,
  );
}

beforeEach(() => tokenStore.simpan({ token_akses: "a", token_penyegar: "b" }));
afterEach(() => {
  vi.unstubAllGlobals();
  tokenStore.hapus();
});

describe("Dokumen Saya", () => {
  it("menyaring berkas tersimpan menurut jenis", async () => {
    pasang();
    tampil();
    expect(await screen.findByText("cv-adam.pdf")).toBeInTheDocument();
    const saring = screen.getByRole("group", { name: "Saring jenis" });
    fireEvent.click(within(saring).getByRole("button", { name: "Sertifikat (1)" }));
    expect(screen.queryByText("cv-adam.pdf")).not.toBeInTheDocument();
    expect(screen.getByText("toefl.pdf")).toBeInTheDocument();
    fireEvent.click(within(saring).getByRole("button", { name: "Semua (2)" }));
    expect(screen.getByText("cv-adam.pdf")).toBeInTheDocument();
  });

  it("meminta konfirmasi sebelum menghapus berkas", async () => {
    const panggilan = pasang();
    tampil();
    fireEvent.click(await screen.findByRole("button", { name: "Hapus cv-adam.pdf" }));
    const dialog = screen.getByRole("alertdialog", { name: "Hapus cv-adam.pdf?" });
    expect(panggilan.some((p) => p.method === "DELETE")).toBe(false);
    fireEvent.click(within(dialog).getByRole("button", { name: "Batal" }));
    expect(screen.queryByRole("alertdialog")).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Hapus cv-adam.pdf" }));
    fireEvent.click(within(screen.getByRole("alertdialog")).getByRole("button", { name: "Hapus" }));
    await waitFor(() => expect(panggilan.some((p) => p.method === "DELETE" && p.url.endsWith("/me/dokumen/d1"))).toBe(true));
  });

  it("menampilkan keadaan kosong saat belum ada dokumen", async () => {
    pasang([]);
    tampil();
    expect(await screen.findByText("Belum ada dokumen")).toBeInTheDocument();
    expect(screen.queryByRole("group", { name: "Saring jenis" })).not.toBeInTheDocument();
  });

  it("menerapkan hasil baca ke profil dan memuat ulang profil akademik dosen", async () => {
    pasang(DOKUMEN, { kolom_terisi: ["ipk_terakhir", "skor_bahasa"], catatan: null });
    const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    client.setQueryData(["dosen", "profil"], { ipk_terakhir: null });
    render(
      <QueryClientProvider client={client}>
        <DokumenSaya />
      </QueryClientProvider>,
    );
    fireEvent.click(await screen.findByRole("button", { name: "Terapkan ke profil" }));
    expect(await screen.findByText("Terisi di profil: IPK terakhir, skor bahasa.")).toBeInTheDocument();
    expect(client.getQueryState(["dosen", "profil"])?.isInvalidated).toBe(true);
  });

  it("meneruskan catatan server bila dosen belum mengisi nomor identitas", async () => {
    pasang(DOKUMEN, { kolom_terisi: [], catatan: "Isi NIDN atau NUPTK di Profil dosen lebih dulu." });
    tampil();
    fireEvent.click(await screen.findByRole("button", { name: "Terapkan ke profil" }));
    expect(await screen.findByText("Isi NIDN atau NUPTK di Profil dosen lebih dulu.")).toBeInTheDocument();
  });
});
