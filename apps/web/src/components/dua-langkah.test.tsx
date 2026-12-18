import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { ApiError } from "@/lib/api";
import { AktifkanDuaLangkah, VerifikasiDuaLangkah } from "./DuaLangkah";

const token = { token_akses: "a", token_penyegar: "p", kedaluwarsa_detik: 900 };

describe("AktifkanDuaLangkah", () => {
  it("menampilkan kunci lalu mengaktifkan dengan kode", async () => {
    const mulai = vi.fn().mockResolvedValue({ rahasia: "ABCDEFGHIJKLMNOP", uri: "otpauth://totp/SMART:a?secret=ABCDEFGHIJKLMNOP" });
    const aktifkan = vi.fn().mockResolvedValue(token);
    const selesai = vi.fn();
    render(<AktifkanDuaLangkah mulai={mulai} aktifkan={aktifkan} selesai={selesai} />);
    fireEvent.click(screen.getByRole("button", { name: "Mulai pengaturan" }));
    expect(await screen.findByTestId("kunci-rahasia")).toHaveTextContent("ABCD EFGH IJKL MNOP");
    expect(screen.getByRole("link", { name: /buka di aplikasi autentikator/i })).toHaveAttribute("href", expect.stringMatching(/^otpauth:/));
    fireEvent.change(screen.getByLabelText(/kode verifikasi/i), { target: { value: "123 456" } });
    fireEvent.click(screen.getByRole("button", { name: "Aktifkan" }));
    await waitFor(() => expect(aktifkan).toHaveBeenCalledWith("123456"));
    expect(selesai).toHaveBeenCalledWith(token);
  });
});

describe("VerifikasiDuaLangkah", () => {
  it("menolak kode yang belum lengkap tanpa memanggil API", async () => {
    const verifikasi = vi.fn();
    render(<VerifikasiDuaLangkah verifikasi={verifikasi} selesai={vi.fn()} />);
    fireEvent.change(screen.getByLabelText(/kode verifikasi/i), { target: { value: "12" } });
    fireEvent.click(screen.getByRole("button", { name: "Verifikasi" }));
    expect(await screen.findByText("Masukkan 6 digit kode dari aplikasi autentikator")).toBeInTheDocument();
    expect(verifikasi).not.toHaveBeenCalled();
  });

  it("menampilkan pesan server bila kode salah", async () => {
    const verifikasi = vi.fn().mockRejectedValue(new ApiError("VALIDATION", "Kode verifikasi salah atau sudah dipakai", 422));
    const selesai = vi.fn();
    render(<VerifikasiDuaLangkah verifikasi={verifikasi} selesai={selesai} />);
    fireEvent.change(screen.getByLabelText(/kode verifikasi/i), { target: { value: "654321" } });
    fireEvent.click(screen.getByRole("button", { name: "Verifikasi" }));
    expect(await screen.findByText("Kode verifikasi salah atau sudah dipakai")).toBeInTheDocument();
    expect(selesai).not.toHaveBeenCalled();
  });
});
