import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { PANDUAN_KARTU, aturPreferensi } from "@/lib/preferensi";
import { tokenStore } from "@/lib/token";
import type { Rekomendasi } from "@/lib/types";
import { PaletCari } from "./PaletCari";
import { SumberJawaban } from "./SumberJawaban";
import { TumpukanKartu } from "./TumpukanKartu";

const push = vi.hoisted(() => vi.fn());
vi.mock("next/navigation", () => ({ useRouter: () => ({ push }), usePathname: () => "/" }));

const b = (id: string, nama: string) => ({ id, nama, penyelenggara: "Yayasan", negara: "Jepang", tenggat: null, jenjang: ["S1"], tautan_resmi: "https://contoh.id" });
const kartu = ["Satu", "Dua", "Tiga", "Empat"].map((n, i) => ({ beasiswa: b(`k${i}`, n), kategori: "memenuhi", alasan: ["Jenjang sesuai"], catatan_kekurangan: [], tenggat: null })) as unknown as Rekomendasi[];

let terkirim: string[];

function tampil(isi: React.ReactNode) {
  render(<QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>{isi}</QueryClientProvider>);
}

beforeEach(() => {
  terkirim = [];
  tokenStore.simpan({ token_akses: "a", token_penyegar: "b" });
  const data: Record<string, unknown> = {
    "/me/tersimpan": [],
    "/beasiswa": [b("j1", "MEXT")],
    "/beasiswa/negara": [
      { negara: "Indonesia", jumlah: 20, luar_negeri: false },
      { negara: "Jepang", jumlah: 9, luar_negeri: true },
    ],
  };
  vi.stubGlobal(
    "fetch",
    vi.fn(async (u: string, init: RequestInit = {}) => {
      const jalur = String(u).split("/api/v1")[1];
      if (init.method && init.method !== "GET") terkirim.push(`${init.method} ${jalur} ${init.body ?? ""}`.trim());
      return new Response(JSON.stringify({ success: true, data: data[jalur.split("?")[0]] ?? null }), { status: 200 });
    }),
  );
});
afterEach(() => {
  cleanup();
  push.mockClear();
  vi.unstubAllGlobals();
  tokenStore.hapus();
});

describe("TumpukanKartu", () => {
  beforeEach(() => aturPreferensi(PANDUAN_KARTU, "selesai"));

  it("memperlihatkan dua kartu di belakang yang tidak dapat difokus", () => {
    tampil(<TumpukanKartu daftar={kartu} />);
    expect(screen.getByText("Kartu 1 dari 4")).toBeInTheDocument();
    expect(screen.getByRole("article", { name: "Satu" })).toBeInTheDocument();
    for (const n of ["Dua", "Tiga"]) expect(screen.getByText(n).closest("article")).toHaveAttribute("aria-hidden", "true");
    expect(screen.queryByText("Empat")).toBeNull();
  });

  it("panah kanan menyimpan dan Urungkan mengembalikannya", async () => {
    tampil(<TumpukanKartu daftar={kartu} />);
    fireEvent.keyDown(document.body, { key: "ArrowRight" });
    expect(await screen.findByText("Satu disimpan")).toBeInTheDocument();
    expect(screen.getByText("Kartu 2 dari 4")).toBeInTheDocument();
    await waitFor(() => expect(terkirim).toEqual(['POST /beasiswa/k0/interaksi {"aksi":"simpan"}']));
    fireEvent.click(screen.getByRole("button", { name: "Urungkan" }));
    expect(await screen.findByText("Kartu 1 dari 4")).toBeInTheDocument();
    expect(terkirim[1]).toBe("DELETE /beasiswa/k0/interaksi/simpan");
  });

  it("Enter membuka detail kartu depan", () => {
    tampil(<TumpukanKartu daftar={kartu} />);
    fireEvent.keyDown(document.body, { key: "Enter" });
    expect(push).toHaveBeenCalledWith("/beasiswa/k0");
  });
});

it("panduan muncul sekali untuk pengguna baru", async () => {
  window.localStorage.removeItem(PANDUAN_KARTU);
  vi.resetModules();
  const { TumpukanKartu: Segar } = await import("./TumpukanKartu");
  const { QueryClientProvider: P, QueryClient: C } = await import("@tanstack/react-query");
  render(
    <P client={new C()}>
      <Segar daftar={kartu} />
    </P>,
  );
  fireEvent.click(await screen.findByRole("button", { name: "Mulai" }));
  expect(screen.queryByText("Cara memilih beasiswa")).toBeNull();
  expect(window.localStorage.getItem(PANDUAN_KARTU)).toBe("selesai");
});

it("palet pencarian menawarkan negara lebih dulu dan mengikuti papan ketik", async () => {
  const tutup = vi.fn();
  tampil(<PaletCari tutup={tutup} />);
  const isian = screen.getByRole("combobox");
  fireEvent.change(isian, { target: { value: "jep" } });
  expect(await screen.findByText("Semua beasiswa di Jepang")).toBeInTheDocument();
  expect(await screen.findByText("MEXT")).toBeInTheDocument();
  fireEvent.keyDown(isian, { key: "Enter" });
  await waitFor(() => expect(push).toHaveBeenCalledWith("/jelajah?negara=Jepang"));
  expect(tutup).toHaveBeenCalled();
});

it("sumber jawaban hanya berupa satu tombol sampai dibuka", () => {
  render(<SumberJawaban dari="server" rujukan={[{ id: "a", nama: "LPDP" }, { id: "b", nama: "MEXT" }]} />);
  expect(screen.queryByText("LPDP")).toBeNull();
  fireEvent.click(screen.getByRole("button", { name: "2 sumber" }));
  expect(screen.getByRole("link", { name: "LPDP", hidden: true })).toHaveAttribute("href", "/beasiswa/a");
});
