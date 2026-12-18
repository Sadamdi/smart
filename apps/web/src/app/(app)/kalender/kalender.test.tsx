import { fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { ringkasKalender } from "@/lib/kalender";
import { tokenStore } from "@/lib/token";
import type { Acara, ChecklistBeasiswa } from "@/lib/types";
import KalenderChecklist from "./page";

function balas(status: number, body: unknown) {
  return { status, ok: status < 400, json: async () => body };
}

function isoDariSekarang(hari: number) {
  const d = new Date();
  d.setDate(d.getDate() + hari);
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
}

const ACARA: Acara[] = [
  { jenis: "tenggat", tanggal: isoDariSekarang(3), judul: "Beasiswa Unggulan", ref_id: "b1", selesai: false },
  { jenis: "tenggat", tanggal: isoDariSekarang(30), judul: "LPDP Reguler", ref_id: "b2", selesai: false },
  { jenis: "tugas", tanggal: isoDariSekarang(1), judul: "Minta surat rekomendasi", ref_id: "t1", selesai: false },
  { jenis: "tugas", tanggal: isoDariSekarang(2), judul: "Terjemahkan ijazah", ref_id: "t2", selesai: true },
];

const CHECKLIST: ChecklistBeasiswa[] = [
  {
    beasiswa: { id: "b1", nama: "Beasiswa Unggulan", tautan_resmi: "https://contoh.id" },
    berkas: [
      { id: "k1", nama_berkas: "KTP", selesai: true },
      { id: "k2", nama_berkas: "Transkrip", selesai: false },
    ],
  },
];

function pasang() {
  const panggilan: { url: string; method: string; body?: string }[] = [];
  vi.stubGlobal(
    "fetch",
    vi.fn(async (url: string, init?: RequestInit) => {
      const u = String(url);
      const m = init?.method ?? "GET";
      panggilan.push({ url: u, method: m, body: init?.body as string | undefined });
      if (u.includes("/me/kalender")) return balas(200, { success: true, data: ACARA });
      if (u.endsWith("/me/checklist")) return balas(200, { success: true, data: CHECKLIST });
      if (u.endsWith("/me/tugas") && m === "POST") return balas(201, { success: true, data: { id: "t3", judul: "x", tanggal: "2026-12-30", selesai: false } });
      return balas(404, { success: false, error: { code: "NOT_FOUND", message: "x" } });
    }),
  );
  return panggilan;
}

function tampil() {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  render(
    <QueryClientProvider client={client}>
      <KalenderChecklist />
    </QueryClientProvider>,
  );
}

beforeEach(() => tokenStore.simpan({ token_akses: "a", token_penyegar: "b" }));
afterEach(() => {
  vi.unstubAllGlobals();
  tokenStore.hapus();
});

describe("ringkasKalender", () => {
  it("menghitung tenggat tujuh hari, berkas siap, dan tugas aktif", () => {
    const r = ringkasKalender(ACARA, CHECKLIST);
    expect(r.tenggatDekat).toBe(1);
    expect(r.berikutnya?.judul).toBe("Beasiswa Unggulan");
    expect(r.berkasSiap).toBe(1);
    expect(r.berkasTotal).toBe(2);
    expect(r.tugasAktif).toBe(1);
  });

  it("mengabaikan tenggat yang sudah lewat", () => {
    const r = ringkasKalender([{ jenis: "tenggat", tanggal: isoDariSekarang(-2), judul: "Lama", ref_id: "x", selesai: false }], []);
    expect(r.tenggatDekat).toBe(0);
    expect(r.berikutnya).toBeNull();
  });
});

describe("Kalender dan Checklist", () => {
  it("menampilkan ringkasan, keterangan warna, dan kemajuan berkas", async () => {
    pasang();
    tampil();
    expect(await screen.findByText("1 dari 2")).toBeInTheDocument();
    expect(screen.getByText("Berikutnya: Beasiswa Unggulan")).toBeInTheDocument();
    expect(screen.getByText("1 dari 2 siap")).toBeInTheDocument();
    expect(screen.getByRole("progressbar", { name: "Berkas siap Beasiswa Unggulan" })).toHaveAttribute("aria-valuenow", "50");
    const ket = screen.getByRole("list", { name: "Keterangan warna" });
    expect(within(ket).getByText("Tenggat tersimpan")).toBeInTheDocument();
  });

  it("membuka rincian tenggat dan menutupnya dengan Escape", async () => {
    pasang();
    tampil();
    fireEvent.click(await screen.findByRole("button", { name: "LPDP Reguler" }));
    const dialog = screen.getByRole("dialog", { name: "LPDP Reguler" });
    expect(within(dialog).getByText("Tersimpan: tenggat pendaftaran")).toBeInTheDocument();
    expect(within(dialog).getByRole("link", { name: "Lihat detail" })).toHaveAttribute("href", "/beasiswa/b2");
    fireEvent.keyDown(window, { key: "Escape" });
    await waitFor(() => expect(screen.queryByRole("dialog")).not.toBeInTheDocument());
  });

  it("menambah tugas pribadi", async () => {
    const panggilan = pasang();
    tampil();
    fireEvent.change(await screen.findByLabelText("Judul tugas"), { target: { value: "Kirim esai" } });
    fireEvent.change(screen.getByLabelText("Tanggal tugas"), { target: { value: "2026-12-30" } });
    fireEvent.click(screen.getByRole("button", { name: "Tambah" }));
    await waitFor(() => expect(panggilan.some((p) => p.url.endsWith("/me/tugas") && p.method === "POST")).toBe(true));
    const kirimTugas = panggilan.find((p) => p.url.endsWith("/me/tugas") && p.method === "POST");
    expect(JSON.parse(String(kirimTugas?.body))).toEqual({ judul: "Kirim esai", tanggal: "2026-12-30" });
  });
});
