import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { adaRincian, RincianResmi } from "@/components/RincianResmi";
import type { RincianBeasiswa } from "@/lib/types";

const KOSONG: RincianBeasiswa = { manfaat: [], syarat: [], berkas: [], cara_daftar: [], jadwal: [], kontak: [], catatan: [], lainnya: [], sumber: [] };

describe("RincianResmi", () => {
  it("menampilkan hanya bagian yang ada, syarat menurut pengantarnya, dan tautan sumber", () => {
    render(
      <RincianResmi
        rincian={{
          ...KOSONG,
          bahasa: "en",
          kuota: "20 places",
          syarat: [
            { judul: "", teks: "Indonesian citizen" },
            { judul: "Applicants are not eligible if they", teks: "Hold a US residence permit" },
          ],
          jadwal: [{ waktu: "July to August, 2027", teks: "Results are announced" }],
          lainnya: [{ judul: "Reminder", butir: ["No other government scholarship"] }],
          kontak: ["beasiswa@contoh.example"],
          sumber: ["https://www.contoh.example/beasiswa"],
          dibaca_pada: "2026-12-25T00:00:00Z",
        }}
      />,
    );
    expect(screen.getByText("Applicants are not eligible if they")).toBeInTheDocument();
    expect(screen.getByText("July to August, 2027")).toBeInTheDocument();
    expect(screen.getByText("Reminder")).toBeInTheDocument();
    expect(screen.getByText(/bahasa aslinya/)).toBeInTheDocument();
    expect(screen.queryByText("Manfaat")).toBeNull();
    expect(screen.getByRole("link", { name: "beasiswa@contoh.example" })).toHaveAttribute("href", "mailto:beasiswa@contoh.example");
    expect(screen.getByRole("link", { name: /^contoh\.example/ })).toBeInTheDocument();
  });

  it("menganggap rincian kosong sebagai tidak ada", () => {
    expect(adaRincian(null)).toBe(false);
    expect(adaRincian(KOSONG)).toBe(false);
    expect(adaRincian({ ...KOSONG, manfaat: ["x"] })).toBe(true);
  });
});
