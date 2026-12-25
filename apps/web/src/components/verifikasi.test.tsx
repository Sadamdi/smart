import { act, cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { ApiError } from "@/lib/api";

const kirim = vi.fn();
const apiFetch = vi.fn();
vi.mock("@/lib/api", async (asli) => ({ ...(await asli<typeof import("@/lib/api")>()), kirim: (...a: unknown[]) => kirim(...a), apiFetch: (...a: unknown[]) => apiFetch(...a) }));
const replace = vi.fn();
vi.mock("next/navigation", () => ({ useRouter: () => ({ replace, push: vi.fn() }) }));
const daftar = vi.fn();
vi.mock("@/lib/auth", async (asli) => ({ ...(await asli<typeof import("@/lib/auth")>()), daftar: (...a: unknown[]) => daftar(...a) }));
let saya = { email: "lama@example.com", email_terverifikasi_pada: "2026-12-25T00:00:00Z" as string | null };
vi.mock("@/lib/hooks", async (asli) => ({ ...(await asli<typeof import("@/lib/hooks")>()), useSaya: () => ({ data: saya }) }));

import { FormLupaSandi } from "./FormAkses";
import { FormDaftar } from "./FormDaftar";
import { FormTautan } from "./FormTautan";
import { GantiEmail, GantiSandi } from "./KeamananAkun";
import { useVerifikasi } from "./LembarVerifikasi";

const V = { perlu: true, id: "v1", dikirim_ke: "ma***@example.com", berlaku_detik: 600, jeda_detik: 45 };
const RAHASIA = "a".repeat(64);

function Coba({ jalankan }: { jalankan: (b: unknown) => Promise<unknown> }) {
  const { mulai, lembar } = useVerifikasi();
  return (
    <>
      <button onClick={() => void mulai({ tujuan: "hapus_akun" }, { jalankan })}>Mulai</button>
      {lembar}
    </>
  );
}

beforeEach(() => {
  kirim.mockReset();
  apiFetch.mockReset();
  replace.mockReset();
  daftar.mockReset();
  saya = { email: "lama@example.com", email_terverifikasi_pada: "2026-12-25T00:00:00Z" };
});
const dalam = (isi: React.ReactNode) => render(<QueryClientProvider client={new QueryClient()}>{isi}</QueryClientProvider>);
const ketik = (label: string | RegExp, value: string) => fireEvent.change(screen.getByLabelText(label), { target: { value } });
const dikirim = (jalur: string) => kirim.mock.calls.filter((c) => c[0] === jalur).map((c) => c[2]);
afterEach(() => vi.useRealTimers());

describe("lembar verifikasi", () => {
  it("mengirim sendiri begitu enam angka terisi, dan memberi tahu bila salah", async () => {
    kirim.mockResolvedValue({ data: V });
    const jalankan = vi.fn().mockRejectedValueOnce(new ApiError("VALIDATION", "Kode salah.", 422)).mockResolvedValueOnce(undefined);
    render(<Coba jalankan={jalankan} />);
    fireEvent.click(screen.getByText("Mulai"));
    const isian = await screen.findByLabelText("Kode 6 angka");
    expect(screen.getByText("ma***@example.com")).toBeTruthy();
    expect((await screen.findByRole("button", { name: /Kirim ulang dalam/ }) as HTMLButtonElement).disabled).toBe(true);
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

  it("meminta kata sandi akun bila pengiriman email mati", async () => {
    kirim.mockResolvedValue({ data: { ...V, perlu: false, id: null } });
    const jalankan = vi.fn().mockResolvedValue(undefined);
    render(<Coba jalankan={jalankan} />);
    fireEvent.click(screen.getByText("Mulai"));
    fireEvent.change(await screen.findByLabelText("Kata sandi akun"), { target: { value: "rahasia" } });
    expect(jalankan).not.toHaveBeenCalled();
    fireEvent.click(screen.getByRole("button", { name: "Lanjut" }));
    await waitFor(() => expect(jalankan).toHaveBeenCalledWith({ kata_sandi: "rahasia" }));
  });
});

describe("kode dulu, baru isi", () => {
  const token = { data: { token_akses: "a", token_penyegar: "b", kedaluwarsa_detik: 900 } };

  it("ganti kata sandi: formulir baru terbuka sesudah kodenya benar, tanpa kata sandi lama", async () => {
    kirim.mockImplementation(async (jalur: string) => (jalur.endsWith("/kode") ? { data: { status: "disetujui" } } : jalur === "/auth/ganti-kata-sandi" ? token : { data: V }));
    dalam(<GantiSandi />);
    expect(screen.queryByLabelText(/Kata sandi/)).toBeNull();
    fireEvent.click(screen.getByRole("button", { name: "Ganti kata sandi" }));
    await screen.findByLabelText("Kode 6 angka");
    expect(screen.queryByLabelText(/Kata sandi baru/)).toBeNull();
    ketik("Kode 6 angka", "123456");
    await screen.findByLabelText(/^Kata sandi baru/);
    expect(dikirim("/auth/verifikasi/v1/kode")).toEqual([{ kode: "123456" }]);
    expect(screen.queryByLabelText("Kata sandi saat ini")).toBeNull();
    ketik(/^Kata sandi baru/, "sandi-yang-baru");
    ketik("Ulangi kata sandi baru", "sandi-yang-baru");
    fireEvent.click(screen.getByRole("button", { name: "Simpan kata sandi baru" }));
    expect(await screen.findByText(/Kata sandi diganti/)).toBeTruthy();
    expect(dikirim("/auth/ganti-kata-sandi")).toEqual([{ kata_sandi_baru: "sandi-yang-baru", verifikasi_id: "v1" }]);
  });

  it("ganti email: kode ke email lama, lalu alamat baru, lalu kode ke alamat baru", async () => {
    kirim.mockImplementation(async (jalur: string, _m: string, isi?: { email_baru?: string }) => {
      if (jalur.endsWith("/kode")) return { data: { status: "disetujui" } };
      if (jalur === "/auth/ganti-email") return token;
      return { data: isi?.email_baru ? { ...V, id: "v2", dikirim_ke: "ba***@example.com" } : V };
    });
    dalam(<GantiEmail />);
    fireEvent.click(screen.getByRole("button", { name: "Ganti email" }));
    await screen.findByText(/email lamamu dulu/);
    ketik("Kode 6 angka", "111111");
    await screen.findByLabelText(/^Email baru/);
    expect(screen.queryByLabelText("Kata sandi akun")).toBeNull();
    ketik(/^Email baru/, "baru@example.com");
    fireEvent.click(screen.getByRole("button", { name: "Lanjut" }));
    await screen.findByText("ba***@example.com");
    expect(dikirim("/auth/verifikasi")).toEqual([{ tujuan: "ganti_email" }, { tujuan: "ganti_email", email_baru: "baru@example.com", izin_id: "v1" }]);
    ketik("Kode 6 angka", "222222");
    expect(await screen.findByText(/Email diganti/)).toBeTruthy();
    expect(dikirim("/auth/ganti-email")).toEqual([{ email_baru: "baru@example.com", verifikasi_id: "v2", kode: "222222" }]);
  });

  it("email lama belum terbukti: kata sandi menggantikan kode, dan email lama tidak dikirimi kode", async () => {
    saya = { ...saya, email_terverifikasi_pada: null };
    kirim.mockResolvedValue({ data: { ...V, id: "v2" } });
    dalam(<GantiEmail />);
    fireEvent.click(screen.getByRole("button", { name: "Ganti email" }));
    await screen.findByLabelText("Kata sandi akun");
    expect(kirim).not.toHaveBeenCalled();
    ketik(/^Email baru/, "baru@example.com");
    ketik("Kata sandi akun", "rahasia");
    fireEvent.click(screen.getByRole("button", { name: "Lanjut" }));
    await screen.findByLabelText("Kode 6 angka");
    expect(dikirim("/auth/verifikasi")).toEqual([{ tujuan: "ganti_email", email_baru: "baru@example.com", kata_sandi: "rahasia" }]);
  });
});

describe("sesudah mendaftar", () => {
  async function isiDaftar() {
    daftar.mockResolvedValue(undefined);
    dalam(<FormDaftar />);
    ketik("Nama lengkap", "Rina");
    ketik("Email", "rina@example.com");
    ketik(/^Kata sandi/, "sandi-panjang");
    ketik("Ulangi kata sandi", "sandi-panjang");
    fireEvent.click(await screen.findByRole("button", { name: "Buat akun" }));
  }

  it("verifikasi disarankan dan boleh dilewati", async () => {
    kirim.mockResolvedValue({ data: V });
    await isiDaftar();
    expect(await screen.findByRole("region", { name: "Verifikasi email" })).toBeTruthy();
    expect(replace).not.toHaveBeenCalled();
    fireEvent.click(screen.getByRole("button", { name: "Nanti saja" }));
    expect(replace).toHaveBeenCalledWith("/profil");
  });

  it("kode benar menandai email lalu melanjutkan; kode gagal dikirim tidak menahan pendaftar", async () => {
    kirim.mockResolvedValue({ data: V });
    await isiDaftar();
    fireEvent.change(await screen.findByLabelText("Kode 6 angka"), { target: { value: "123456" } });
    await waitFor(() => expect(replace).toHaveBeenCalledWith("/profil"));
    expect(dikirim("/auth/verifikasi-email")).toEqual([{ verifikasi_id: "v1", kode: "123456" }]);
    cleanup();
    replace.mockReset();
    kirim.mockRejectedValue(new ApiError("UPSTREAM", "Email mati.", 503));
    await isiDaftar();
    await waitFor(() => expect(replace).toHaveBeenCalledWith("/profil"));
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
  it("kolom kata sandi baru muncul sesudah kodenya benar", async () => {
    apiFetch
      .mockResolvedValueOnce({ data: { otomatis: true } })
      .mockRejectedValueOnce(new ApiError("VALIDATION", "Kode salah.", 422))
      .mockResolvedValueOnce({ data: { kode: "ABCDE-TIKET" } })
      .mockResolvedValueOnce(undefined);
    dalam(<FormLupaSandi />);
    ketik("Email akun", "a@example.com");
    fireEvent.click(screen.getByRole("button", { name: "Minta kode" }));
    await screen.findByLabelText("Kode 6 angka");
    ketik("Kode 6 angka", "012345");
    expect(await screen.findByText("Kode salah.")).toBeTruthy();
    expect(screen.queryByLabelText(/^Kata sandi baru/)).toBeNull();
    ketik("Kode 6 angka", "123450");
    await screen.findByLabelText(/^Kata sandi baru/);
    ketik(/^Kata sandi baru/, "kata-sandi-baru");
    ketik("Ulangi kata sandi", "kata-sandi-baru");
    fireEvent.click(screen.getByRole("button", { name: "Simpan kata sandi" }));
    await waitFor(() => expect(apiFetch).toHaveBeenCalledTimes(4));
    expect(apiFetch.mock.calls.slice(1).map((c) => [c[0], JSON.parse(c[1].body)])).toEqual([
      ["/auth/lupa-sandi/kode", { email: "a@example.com", kode: "012345" }],
      ["/auth/lupa-sandi/kode", { email: "a@example.com", kode: "123450" }],
      ["/auth/atur-ulang-sandi", { kode: "ABCDE-TIKET", kata_sandi_baru: "kata-sandi-baru" }],
    ]);
  });
});
