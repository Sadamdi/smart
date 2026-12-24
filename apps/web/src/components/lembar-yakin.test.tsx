import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { ApiError } from "@/lib/api";
import { LembarYakin } from "./LembarYakin";

describe("LembarYakin", () => {
  it("menjalankan aksi lalu menutup", async () => {
    const jalankan = vi.fn().mockResolvedValue(undefined);
    const tutup = vi.fn();
    render(<LembarYakin y={{ judul: "Hapus semua memori", aksi: "Hapus semua", jalankan }} tutup={tutup} />);
    fireEvent.click(screen.getByRole("button", { name: "Hapus semua" }));
    await waitFor(() => expect(tutup).toHaveBeenCalledOnce());
    expect(jalankan).toHaveBeenCalledOnce();
  });

  it("batal tidak menjalankan apa pun", () => {
    const jalankan = vi.fn();
    const tutup = vi.fn();
    render(<LembarYakin y={{ judul: "Hapus", aksi: "Ya, hapus", jalankan }} tutup={tutup} />);
    fireEvent.click(screen.getByRole("button", { name: "Batal" }));
    expect(tutup).toHaveBeenCalledOnce();
    expect(jalankan).not.toHaveBeenCalled();
  });

  it("isian kosong ditolak dan kegagalan tampil tanpa menutup", async () => {
    const jalankan = vi.fn().mockRejectedValue(new ApiError("CONFLICT", "Nama sudah dipakai.", 409));
    const tutup = vi.fn();
    render(<LembarYakin y={{ judul: "Ganti nama", aksi: "Simpan nama", isian: { label: "Nama percakapan", nilai: "Lama" }, jalankan }} tutup={tutup} />);
    const kolom = screen.getByLabelText("Nama percakapan");
    fireEvent.change(kolom, { target: { value: "  " } });
    expect(screen.getByRole("button", { name: "Simpan nama" })).toHaveProperty("disabled", true);
    fireEvent.change(kolom, { target: { value: " Baru " } });
    fireEvent.click(screen.getByRole("button", { name: "Simpan nama" }));
    expect((await screen.findByRole("alert")).textContent).toContain("Nama sudah dipakai.");
    expect(jalankan).toHaveBeenCalledWith("Baru");
    expect(tutup).not.toHaveBeenCalled();
  });
});
