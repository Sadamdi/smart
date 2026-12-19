import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { ApiError } from "@/lib/api";
import type { ProfilDosen } from "@/lib/types";
import { KartuPublikasi } from "./KartuPublikasi";

const dasar: ProfilDosen = { id: "p", jenis_identitas: "nidn", nomor_identitas: "0012345678", asal: "mandiri" };

describe("KartuPublikasi", () => {
  it("meminta ORCID atau OpenAlex bila belum terhubung", () => {
    render(<KartuPublikasi profil={dasar} ambil={vi.fn()} />);
    expect(screen.getByText(/Isi ORCID atau ID OpenAlex/)).toBeInTheDocument();
    expect(screen.queryByRole("button")).not.toBeInTheDocument();
  });

  it("menampilkan ringkasan dan tautan profil riset", () => {
    render(
      <KartuPublikasi
        profil={{
          ...dasar,
          orcid: "0000-0002-1825-0097",
          tautan_scholar: "https://scholar.google.com/citations?user=abc",
          publikasi_diperbarui: "2026-12-19T10:00:00Z",
          publikasi: {
            sumber: "OpenAlex",
            jumlah_karya: 12,
            jumlah_sitasi: 85,
            h_index: 5,
            topik: [{ nama: "Recommender Systems" }],
            kata_kunci: [],
            afiliasi_terakhir: [],
            negara_mitra: ["Malaysia"],
            karya_kolaborasi_internasional: 2,
            karya_dibaca: 12,
            karya_terbaru: [{ judul: "Sistem rekomendasi beasiswa", tahun: 2025, sitasi: 3 }],
          },
        }}
        ambil={vi.fn()}
      />,
    );
    expect(screen.getByText("12")).toBeInTheDocument();
    expect(screen.getByText("Recommender Systems")).toBeInTheDocument();
    expect(screen.getByText(/Malaysia pada 2 karya/)).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /Google Scholar/ })).toHaveAttribute("href", "https://scholar.google.com/citations?user=abc");
    expect(screen.getByRole("button", { name: "Perbarui data" })).toBeInTheDocument();
  });

  it("menampilkan pesan server bila pengambilan gagal", async () => {
    const ambil = vi.fn().mockRejectedValue(new ApiError("UPSTREAM_UNAVAILABLE", "OpenAlex sedang tidak dapat dihubungi. Coba lagi nanti.", 503));
    render(<KartuPublikasi profil={{ ...dasar, openalex_id: "A5023888391" }} ambil={ambil} />);
    fireEvent.click(screen.getByRole("button", { name: "Ambil data publikasi" }));
    await waitFor(() => expect(ambil).toHaveBeenCalled());
    expect(await screen.findByRole("alert")).toHaveTextContent("OpenAlex sedang tidak dapat dihubungi");
  });
});
