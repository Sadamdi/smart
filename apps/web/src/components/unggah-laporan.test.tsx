import { fireEvent, render, screen } from "@testing-library/react";
import { expect, it, vi } from "vitest";
import type { HasilPeriksa, LaporanMasuk } from "@/lib/portal";
import { PilihKolom } from "./UnggahLaporan";

const kolom = (judul: string, ubah: Partial<HasilPeriksa["kolom"][number]> = {}) => ({ judul, larangan: null, disarankan: false, ragam: 1, contoh: [{ nilai: "Aktif", jumlah: 3 }], ...ubah });
const hasil: HasilPeriksa = { jumlah_baris: 3, kolom: [kolom("Tahap Studi", { disarankan: true }), kolom("Catatan"), kolom("NIDN", { larangan: "Data pribadi", contoh: [] })] };
const lama: LaporanMasuk = { id: "1", nama: "Januari", jumlah_baris: 5, diunggah_pada: "2026-12-25T00:00:00Z", kolom: [] };

it("menyarankan kolom, menahan data pribadi, dan mengirim pilihan", () => {
  const simpan = vi.fn();
  render(<PilihKolom hasil={hasil} namaAwal="Februari" ada={[lama]} menyimpan={false} galat={null} simpan={simpan} />);
  expect(screen.getAllByRole("checkbox")).toHaveLength(2);
  expect(screen.getByRole("checkbox", { name: /Tahap Studi/ })).toBeChecked();
  expect(screen.getByText("NIDN: data pribadi")).toBeInTheDocument();
  fireEvent.click(screen.getByRole("checkbox", { name: /Catatan/ }));
  fireEvent.click(screen.getByRole("button", { name: "Simpan ke Dashboard" }));
  expect(simpan).toHaveBeenCalledWith("Februari", ["Tahap Studi", "Catatan"]);
});

it("memberi tahu bila laporan bernama sama akan diganti", () => {
  render(<PilihKolom hasil={hasil} namaAwal="januari" ada={[lama]} menyimpan={false} galat={null} simpan={vi.fn()} />);
  expect(screen.getByRole("button", { name: "Ganti laporan" })).toBeEnabled();
  fireEvent.change(screen.getByLabelText(/Nama laporan/), { target: { value: " " } });
  expect(screen.getByRole("button", { name: "Simpan ke Dashboard" })).toBeDisabled();
});
