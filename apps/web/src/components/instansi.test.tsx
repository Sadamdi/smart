import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { ApiError } from "@/lib/api";
import type { HasilUnggah, Pengajuan } from "@/lib/instansi";
import { FormPengajuan, HasilUnggahPanel, KartuPengajuanAdmin } from "./Instansi";

const pengajuan: Pengajuan = {
  id: "p1",
  status: "menunggu",
  alasan: "Staf akademik yang mengelola data dosen",
  catatan_keputusan: null,
  dibuat_pada: "2026-12-18T07:00:00Z",
  diputuskan_pada: null,
  instansi: { id: "i1", nama: "UIN Malang", jenis: "perguruan_tinggi", domain_surel: "uin-malang.ac.id", status: "menunggu" },
  pemohon: { id: "u1", nama: "Rina", email: "rina@uin-malang.ac.id", peran: "dosen" },
  domain_surel_cocok: true,
};

const hasil = (ubah: Partial<HasilUnggah> = {}): HasilUnggah => ({
  nama_berkas: "dosen.csv",
  total_baris: 2,
  baris_sah: 2,
  baru: 2,
  diperbarui: 0,
  disimpan: false,
  galat: [],
  peringatan: [],
  pratinjau: [],
  ...ubah,
});

describe("FormPengajuan", () => {
  it("menolak isian yang belum lengkap tanpa mengirim", async () => {
    const kirim = vi.fn();
    render(<FormPengajuan kirim={kirim} />);
    fireEvent.click(screen.getByRole("button", { name: "Kirim pengajuan" }));
    expect(await screen.findByText("Nama instansi minimal 3 karakter")).toBeInTheDocument();
    expect(kirim).not.toHaveBeenCalled();
  });

  it("mengirim muatan yang sudah dirapikan", async () => {
    const kirim = vi.fn().mockResolvedValue({});
    const selesai = vi.fn();
    render(<FormPengajuan kirim={kirim} selesai={selesai} />);
    fireEvent.change(screen.getByLabelText(/nama instansi/i), { target: { value: "UIN Malang" } });
    fireEvent.change(screen.getByLabelText(/domain surel resmi/i), { target: { value: "@UIN-Malang.ac.id" } });
    fireEvent.change(screen.getByLabelText(/peran anda di instansi/i), { target: { value: "Staf akademik fakultas" } });
    fireEvent.click(screen.getByRole("button", { name: "Kirim pengajuan" }));
    await waitFor(() =>
      expect(kirim).toHaveBeenCalledWith({ nama_instansi: "UIN Malang", jenis: "perguruan_tinggi", domain_surel: "uin-malang.ac.id", alasan: "Staf akademik fakultas" }),
    );
    expect(selesai).toHaveBeenCalled();
  });

  it("menampilkan pesan server bila pengajuan ditolak", async () => {
    const kirim = vi.fn().mockRejectedValue(new ApiError("CONFLICT", "Anda sudah punya pengajuan yang menunggu", 409));
    render(<FormPengajuan kirim={kirim} />);
    fireEvent.change(screen.getByLabelText(/nama instansi/i), { target: { value: "UIN Malang" } });
    fireEvent.change(screen.getByLabelText(/peran anda di instansi/i), { target: { value: "Staf akademik fakultas" } });
    fireEvent.click(screen.getByRole("button", { name: "Kirim pengajuan" }));
    expect(await screen.findByText("Anda sudah punya pengajuan yang menunggu")).toBeInTheDocument();
  });
});

describe("KartuPengajuanAdmin", () => {
  it("menyetujui dengan satu tombol", async () => {
    const putuskan = vi.fn().mockResolvedValue({});
    render(<KartuPengajuanAdmin p={pengajuan} putuskan={putuskan} />);
    expect(screen.getByText("Memakai domain resmi")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Setujui" }));
    await waitFor(() => expect(putuskan).toHaveBeenCalledWith({ id: "p1", setujui: true, catatan: undefined }));
  });

  it("mewajibkan alasan saat menolak", async () => {
    const putuskan = vi.fn().mockResolvedValue({});
    render(<KartuPengajuanAdmin p={pengajuan} putuskan={putuskan} />);
    fireEvent.click(screen.getByRole("button", { name: "Tolak" }));
    fireEvent.click(screen.getByRole("button", { name: "Kirim penolakan" }));
    expect(await screen.findByText(/tuliskan alasan penolakan/i)).toBeInTheDocument();
    expect(putuskan).not.toHaveBeenCalled();
    fireEvent.change(screen.getByLabelText(/alasan penolakan/i), { target: { value: "Surel tidak dari kampus" } });
    fireEvent.click(screen.getByRole("button", { name: "Kirim penolakan" }));
    await waitFor(() => expect(putuskan).toHaveBeenCalledWith({ id: "p1", setujui: false, catatan: "Surel tidak dari kampus" }));
  });
});

describe("HasilUnggahPanel", () => {
  it("menawarkan simpan bila semua baris sah", () => {
    const simpan = vi.fn();
    render(<HasilUnggahPanel hasil={hasil()} simpan={simpan} />);
    fireEvent.click(screen.getByRole("button", { name: "Simpan 2 data dosen" }));
    expect(simpan).toHaveBeenCalled();
  });

  it("menyembunyikan simpan dan menampilkan galat per baris", () => {
    render(
      <HasilUnggahPanel
        hasil={hasil({ baris_sah: 1, galat: [{ baris: 3, kolom: "email", pesan: "format tidak valid" }] })}
        simpan={vi.fn()}
      />,
    );
    expect(screen.queryByRole("button", { name: /simpan/i })).not.toBeInTheDocument();
    expect(screen.getByText("Baris 3")).toBeInTheDocument();
    expect(screen.getByText("Email: format tidak valid")).toBeInTheDocument();
  });
});
