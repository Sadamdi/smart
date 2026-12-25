import { TAMPILAN_REKOMENDASI } from "@/lib/preferensi";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { tokenStore } from "@/lib/token";
import Rekomendasi from "../rekomendasi/page";
import Jelajah from "./page";

vi.mock("next/navigation", () => ({ useSearchParams: () => new URLSearchParams(), useRouter: () => ({ push: vi.fn(), replace: vi.fn() }), usePathname: () => "/" }));

const DATA: Record<string, unknown> = {
  "/me": { id: "u", nama: "Rina", email: "rina@example.org", peran: "mahasiswa", jenjang: "S1", preferensi_notifikasi: {} },
  "/beasiswa/negara": [
    { negara: "Indonesia", jumlah: 9, luar_negeri: false },
    { negara: "Jepang", jumlah: 4, luar_negeri: true },
  ],
  "/beasiswa/provinsi": [{ provinsi: "Jawa Timur", jumlah: 5 }],
  "/rekomendasi/ringkasan": { memenuhi: 2, hampir_memenuhi: 3, belum_memenuhi: 1 },
};
let diminta: string[] = [];

beforeEach(() => {
  diminta = [];
  tokenStore.simpan({ token_akses: "a", token_penyegar: "b" });
  vi.stubGlobal(
    "fetch",
    vi.fn(async (url: string) => {
      const jalur = String(url).split("/api/v1")[1] ?? "";
      diminta.push(jalur);
      return { status: 200, ok: true, json: async () => ({ success: true, data: DATA[jalur.split("?")[0]] ?? [], meta: { kursor_berikut: null } }) };
    }),
  );
});
afterEach(() => {
  vi.unstubAllGlobals();
  tokenStore.hapus();
});

const tampil = (isi: React.ReactNode) => render(<QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>{isi}</QueryClientProvider>);
const terakhir = (awal: string) => new URLSearchParams(diminta.filter((d) => d.split("?")[0] === awal).at(-1)?.split("?")[1]);

describe("Jelajah", () => {
  it("mulai dari semua negara, lalu ke provinsi lewat Indonesia", async () => {
    tampil(<Jelajah />);
    expect(await screen.findByRole("heading", { name: "13 beasiswa di seluruh dunia" })).toBeInTheDocument();
    expect(terakhir("/beasiswa").get("wilayah")).toBeNull();
    fireEvent.click(screen.getByRole("button", { name: /^Indonesia/ }));
    await waitFor(() => expect(terakhir("/beasiswa").get("wilayah")).toBe("dalam"));
    fireEvent.click(await screen.findByRole("button", { name: /^Jawa Timur/ }));
    await waitFor(() => expect(terakhir("/beasiswa").get("provinsi")).toBe("Jawa Timur"));
    fireEvent.click(screen.getByRole("button", { name: /tampilkan semua provinsi/ }));
    await waitFor(() => expect(terakhir("/beasiswa").get("provinsi")).toBeNull());
  });
});

describe("Untukmu", () => {
  it("wilayah dan urutan baru berlaku setelah Terapkan", async () => {
    tampil(<Rekomendasi />);
    expect(await screen.findByText("Dalam negeri, paling sesuai")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Atur rekomendasi" }));
    fireEvent.click(screen.getByRole("button", { name: "Luar negeri", hidden: true }));
    fireEvent.click(screen.getByRole("button", { name: "Tenggat terdekat", hidden: true }));
    expect(screen.getByText("Dalam negeri, paling sesuai")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Terapkan", hidden: true }));
    expect(await screen.findByText("Luar negeri, tenggat terdekat")).toBeInTheDocument();
    await waitFor(() => expect(terakhir("/rekomendasi").get("wilayah")).toBe("luar"));
    expect(terakhir("/rekomendasi").get("urut")).toBe("tenggat");
  });
  it("bentuk kartu atau daftar dipilih di lembar yang sama, bawaannya kartu", async () => {
    tampil(<Rekomendasi />);
    fireEvent.click(await screen.findByRole("button", { name: "Atur rekomendasi" }));
    expect(screen.getByRole("button", { name: "Kartu", hidden: true })).toHaveAttribute("aria-pressed", "true");
    fireEvent.click(screen.getByRole("button", { name: "Daftar", hidden: true }));
    expect(localStorage.getItem(TAMPILAN_REKOMENDASI) ?? "kartu").toBe("kartu");
    fireEvent.click(screen.getByRole("button", { name: "Terapkan", hidden: true }));
    await waitFor(() => expect(localStorage.getItem(TAMPILAN_REKOMENDASI)).toContain("daftar"));
  });
});
