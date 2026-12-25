import { act, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { ApiError } from "@/lib/api";

const kirim = vi.fn();
const apiFetch = vi.fn();
vi.mock("@/lib/api", async (asli) => ({ ...(await asli<typeof import("@/lib/api")>()), kirim: (...a: unknown[]) => kirim(...a), apiFetch: (...a: unknown[]) => apiFetch(...a) }));
vi.mock("next/navigation", () => ({ useRouter: () => ({ replace: vi.fn(), push: vi.fn() }) }));

import { FormLupaSandi } from "./FormAkses";
import { FormTautan } from "./FormTautan";
import { useVerifikasi } from "./LembarVerifikasi";

const V = { perlu: true, id: "v1", dikirim_ke: "ma***@example.com", berlaku_detik: 600, jeda_detik: 45 };
const RAHASIA = "a".repeat(64);

function Coba({ jalankan }: { jalankan: (b: unknown) => Promise<unknown> }) {
  const { mulai, lembar } = useVerifikasi();
  return (
    <>
      <button onClick={() => void mulai({ tujuan: "ganti_sandi", kata_sandi: "rahasia" }, jalankan)}>Mulai</button>
      {lembar}
    </>
  );
}

beforeEach(() => {
  kirim.mockReset();
  apiFetch.mockReset();
});
afterEach(() => vi.useRealTimers());

describe("lembar verifikasi", () => {
  it("mengirim sendiri begitu enam angka terisi, dan memberi tahu bila salah", async () => {
    kirim.mockResolvedValue({ data: V });
    const jalankan = vi.fn().mockRejectedValueOnce(new ApiError("VALIDATION", "Kode salah.", 422)).mockResolvedValueOnce(undefined);
    render(<Coba jalankan={jalankan} />);
    fireEvent.click(screen.getByText("Mulai"));
    const isian = await screen.findByLabelText("Kode 6 angka");
    expect(screen.getByText("ma***@example.com")).toBeTruthy();
    expect((screen.getByRole("button", { name: /Kirim ulang dalam/ }) as HTMLButtonElement).disabled).toBe(true);
    fireEvent.change(isian, { target: { value: "123 45" } });
    expect(jalankan).not.toHaveBeenCalled();
    fireEvent.change(isian, { target: { value: "123 456" } });
    expect(await screen.findByText("Kode salah.")).toBeTruthy();
    expect((isian as HTMLInputElement).value).toBe("");
    fireEvent.change(isian, { target: { value: "654321" } });
    await waitFor(() => expect(screen.queryByLabelText("Kode 6 angka")).toBeNull());
    expect(jalankan).toHaveBeenLastCalledWith({ verifikasi_id: "v1", kode: "654321" });
  });

  it("lanjut sendiri setelah disetujui lewat tautan di perangkat lain", async () => {
    vi.useFakeTimers();
    kirim.mockImplementation(async (jalur: string) => ({ data: jalur.endsWith("/v1") ? { status: "disetujui" } : V }));
    const jalankan = vi.fn().mockResolvedValue(undefined);
    render(<Coba jalankan={jalankan} />);
    await act(async () => fireEvent.click(screen.getByText("Mulai")));
    await act(async () => void (await vi.advanceTimersByTimeAsync(3100)));
    expect(jalankan).toHaveBeenCalledWith({ verifikasi_id: "v1" });
  });

  it("langsung mengerjakan perubahan bila server tidak meminta kode", async () => {
    kirim.mockResolvedValue({ data: { ...V, perlu: false, id: null } });
    const jalankan = vi.fn().mockResolvedValue(undefined);
    render(<Coba jalankan={jalankan} />);
    fireEvent.click(screen.getByText("Mulai"));
    await waitFor(() => expect(jalankan).toHaveBeenCalledWith({}));
    expect(screen.queryByLabelText("Kode 6 angka")).toBeNull();
  });
});

describe("halaman tautan", () => {
  const isi = { tujuan: "ganti_sandi", email: "ma***@example.com", status: "menunggu", diminta_pada: "2026-12-25T03:35:00Z" };

  it("membuka tautan belum menyetujui; keputusannya satu tekan tombol", async () => {
    window.history.replaceState(null, "", `/verifikasi#${RAHASIA}`);
    apiFetch.mockResolvedValueOnce({ data: isi }).mockResolvedValueOnce({ data: { ...isi, status: "disetujui" } });
    render(<FormTautan />);
    const ya = await screen.findByRole("button", { name: "Ya, ini saya" });
    expect(window.location.hash).toBe("");
    expect(apiFetch).toHaveBeenCalledTimes(1);
    fireEvent.click(ya);
    expect(await screen.findByText("Disetujui")).toBeTruthy();
    expect(JSON.parse(apiFetch.mock.calls[1][1].body)).toEqual({ rahasia: RAHASIA, setuju: true });
  });

  it("Bukan saya mengarahkan ke pembuatan kata sandi baru, dan tautan rusak dijelaskan", async () => {
    window.history.replaceState(null, "", `/verifikasi#${RAHASIA}`);
    apiFetch.mockResolvedValueOnce({ data: isi }).mockResolvedValueOnce({ data: { ...isi, status: "ditolak" } });
    const { unmount } = render(<FormTautan />);
    fireEvent.click(await screen.findByRole("button", { name: "Bukan saya" }));
    expect((await screen.findByRole("link", { name: "Buat kata sandi baru" })).getAttribute("href")).toBe("/lupa-sandi");
    unmount();
    render(<FormTautan />);
    expect((await screen.findByRole("alert")).textContent).toContain("tidak berlaku lagi");
  });
});

describe("lupa kata sandi", () => {
  it("kode dan kata sandi baru diisi di layar yang sama", async () => {
    apiFetch.mockResolvedValueOnce({ data: { otomatis: true } }).mockRejectedValueOnce(new ApiError("VALIDATION", "Kode salah.", 422));
    render(
      <QueryClientProvider client={new QueryClient()}>
        <FormLupaSandi />
      </QueryClientProvider>,
    );
    fireEvent.change(screen.getByLabelText("Email akun"), { target: { value: "a@example.com" } });
    fireEvent.click(screen.getByRole("button", { name: "Minta kode" }));
    fireEvent.change(await screen.findByLabelText("Kode 6 angka"), { target: { value: "012345" } });
    fireEvent.change(screen.getByLabelText(/^Kata sandi baru/), { target: { value: "kata-sandi-baru" } });
    fireEvent.change(screen.getByLabelText("Ulangi kata sandi"), { target: { value: "kata-sandi-baru" } });
    fireEvent.click(screen.getByRole("button", { name: "Simpan kata sandi" }));
    expect(await screen.findByText("Kode salah.")).toBeTruthy();
    expect(JSON.parse(apiFetch.mock.calls[1][1].body)).toEqual({ email: "a@example.com", kode: "012345", kata_sandi_baru: "kata-sandi-baru" });
  });
});
