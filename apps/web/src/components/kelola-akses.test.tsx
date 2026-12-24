import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import type { KodeBaru } from "@/lib/akses";
import { LembarKode } from "./KelolaAkses";

const kode: KodeBaru = {
  id: "k1",
  jenis: "undangan_admin_instansi",
  email: "rina@kampus.ac.id",
  nama: null,
  status: "aktif",
  nama_instansi: "Kampus A",
  dibuat_pada: null,
  kedaluwarsa_pada: null,
  kode: "ABCDE-FGHJK-LMNPQ-RSTUV",
};

describe("LembarKode", () => {
  it("menampilkan cara kirim sendiri bila email tidak terkirim", () => {
    render(<LembarKode k={kode} tutup={vi.fn()} />);
    expect(screen.getByText("Undangan siap dikirim")).toBeInTheDocument();
    expect(screen.queryByText("Emailnya tidak sampai? Kirim sendiri")).toBeNull();
    expect(screen.getByText(kode.kode)).toBeInTheDocument();
  });
  it("melipat cara kirim sendiri bila email sudah terkirim", () => {
    render(<LembarKode k={{ ...kode, terkirim: true }} tutup={vi.fn()} />);
    expect(screen.getByText("Undangan terkirim")).toBeInTheDocument();
    expect(screen.getByText("Emailnya tidak sampai? Kirim sendiri").closest("details")).not.toHaveAttribute("open");
  });
});
