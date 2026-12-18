import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

vi.mock("next/link", () => ({ default: ({ href, children, ...p }: { href: string; children: React.ReactNode }) => <a href={href} {...p}>{children}</a> }));

import { KartuBeasiswa } from "./KartuBeasiswa";
import { nadaTenggat, PitaTenggat } from "./PitaTenggat";
import { TabSegmen } from "./ui";

const hari = new Date(2027, 0, 10);

describe("PitaTenggat", () => {
  it("menentukan nada dari sisa hari", () => {
    expect(nadaTenggat(null, hari)).toBe("kosong");
    expect(nadaTenggat("2027-01-09", hari)).toBe("lewat");
    expect(nadaTenggat("2027-01-17", hari)).toBe("dekat");
    expect(nadaTenggat("2027-01-18", hari)).toBe("normal");
  });

  it("menampilkan tanggal dan sisa hari dengan kata, bukan warna saja", () => {
    const { container } = render(<PitaTenggat tenggat="2027-01-11" sekarang={hari} />);
    expect(screen.getByText("Tenggat 11 Januari 2027")).toBeTruthy();
    expect(screen.getByText("Besok")).toBeTruthy();
    expect(container.querySelector("[data-nada='dekat']")).toBeTruthy();
  });

  it("tanpa tanggal mengarahkan ke laman resmi", () => {
    render(<PitaTenggat tenggat={null} sekarang={hari} />);
    expect(screen.getByText("Tenggat belum diumumkan")).toBeTruthy();
    expect(screen.getByText("Cek laman resmi")).toBeTruthy();
  });
});

describe("TabSegmen", () => {
  it("menandai pilihan aktif dan memanggil onPilih", () => {
    const pilih = vi.fn();
    render(
      <TabSegmen
        label="Urutan"
        nilai="a"
        onPilih={pilih}
        pilihan={[
          { nilai: "a", label: "Paling sesuai" },
          { nilai: "b", label: "Sesuai, tenggat terdekat", jumlah: 4 },
        ]}
      />,
    );
    expect(screen.getByRole("group", { name: "Urutan" })).toBeTruthy();
    expect(screen.getByRole("button", { name: "Paling sesuai" }).getAttribute("aria-pressed")).toBe("true");
    fireEvent.click(screen.getByRole("button", { name: /Sesuai, tenggat terdekat/ }));
    expect(pilih).toHaveBeenCalledWith("b");
    expect(screen.getByText("4")).toBeTruthy();
  });
});

describe("KartuBeasiswa varian", () => {
  const dasar = { id: "1", nama: "Beasiswa Uji", tautan_resmi: "https://contoh.id", tenggat: null };
  const kel = { kategori: "hampir_memenuhi", skor_kelayakan: 60, syarat_terpenuhi: 3, syarat_total: 5 };
  const kurang = ["IPK kurang 0,15 dari batas", "Skor TOEFL belum diisi", "Surat rekomendasi belum ada"];

  it("ringkas menampilkan dua kekurangan teratas dan sisanya diringkas", () => {
    render(<KartuBeasiswa beasiswa={dasar} kelayakan={kel} kurang={kurang} alasan={["Jenjang sesuai"]} />);
    expect(screen.getByText("Yang masih kurang")).toBeTruthy();
    expect(screen.getByText(kurang[0])).toBeTruthy();
    expect(screen.getByText(kurang[1])).toBeTruthy();
    expect(screen.queryByText(kurang[2])).toBeNull();
    expect(screen.getByText("dan 1 lainnya di halaman detail")).toBeTruthy();
    expect(screen.getByText("Jenjang sesuai")).toBeTruthy();
  });

  it("lengkap menampilkan semua kekurangan dan alasan", () => {
    render(<KartuBeasiswa beasiswa={dasar} kelayakan={kel} kurang={kurang} alasan={["Jenjang sesuai"]} varian="lengkap" />);
    for (const k of kurang) expect(screen.getByText(k)).toBeTruthy();
    expect(screen.getByText("Kenapa sesuai")).toBeTruthy();
    expect(screen.queryByText(/lainnya di halaman detail/)).toBeNull();
  });

  it("tanpa kekurangan tidak menampilkan kotaknya", () => {
    render(<KartuBeasiswa beasiswa={dasar} kelayakan={{ ...kel, kategori: "memenuhi" }} />);
    expect(screen.queryByText("Yang masih kurang")).toBeNull();
  });
});
