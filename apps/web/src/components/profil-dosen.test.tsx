import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { ApiError } from "@/lib/api";
import type { ProfilDosen } from "@/lib/types";
import { FormProfilDosen } from "./FormProfilDosen";

function isi(label: RegExp, nilai: string) {
  fireEvent.change(screen.getByLabelText(label), { target: { value: nilai } });
}

describe("FormProfilDosen", () => {
  it("menolak NIDN yang bukan 10 digit tanpa memanggil API", async () => {
    const simpan = vi.fn();
    render(<FormProfilDosen profil={null} simpan={simpan} />);
    isi(/^nidn/i, "12345");
    fireEvent.click(screen.getByRole("button", { name: "Simpan profil akademik" }));
    expect(await screen.findByText("NIDN harus terdiri dari 10 digit angka")).toBeInTheDocument();
    expect(simpan).not.toHaveBeenCalled();
  });

  it("beralih ke NUPTK lalu menyimpan muatan yang rapi", async () => {
    const simpan = vi.fn().mockResolvedValue(undefined);
    render(<FormProfilDosen profil={null} simpan={simpan} />);
    fireEvent.click(screen.getByRole("button", { name: "NUPTK" }));
    isi(/^nuptk/i, "1234567890123456");
    isi(/^bidang ilmu/i, "Informatika");
    isi(/^minat riset/i, "sistem rekomendasi, NLP, nlp");
    expect(screen.getByRole("list", { name: "Minat riset terbaca" }).children).toHaveLength(2);
    fireEvent.click(screen.getByRole("button", { name: "Simpan profil akademik" }));
    await waitFor(() =>
      expect(simpan).toHaveBeenCalledWith(
        expect.objectContaining({ jenis_identitas: "nuptk", nomor_identitas: "1234567890123456", minat_riset: ["sistem rekomendasi", "NLP"], orcid: null }),
      ),
    );
    expect(await screen.findByRole("status")).toHaveTextContent("Tersimpan pukul");
  });

  it("mengirim syarat beasiswa dan menyembunyikan negara tujuan untuk studi dalam negeri", async () => {
    const simpan = vi.fn().mockResolvedValue(undefined);
    render(<FormProfilDosen profil={null} simpan={simpan} />);
    isi(/^nidn/i, "0012345678");
    isi(/^status kepegawaian/i, "tetap_pns");
    isi(/^tahun mulai mengabdi/i, "2015");
    isi(/^ipk terakhir/i, "3,65");
    isi(/^skor toefl/i, "560");
    expect(screen.getByLabelText(/^negara tujuan/i)).toBeInTheDocument();
    isi(/^tujuan studi/i, "dalam_negeri");
    expect(screen.queryByLabelText(/^negara tujuan/i)).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Simpan profil akademik" }));
    await waitFor(() =>
      expect(simpan).toHaveBeenCalledWith(
        expect.objectContaining({
          status_kepegawaian: "tetap_pns",
          tahun_mulai_mengabdi: 2015,
          ipk_terakhir: 3.65,
          skor_bahasa: { toefl: 560 },
          tujuan_studi: "dalam_negeri",
          negara_tujuan: null,
        }),
      ),
    );
  });

  it("menampilkan pesan dari server bila nomor sudah dipakai", async () => {
    const simpan = vi.fn().mockRejectedValue(new ApiError("CONFLICT", "Nomor identitas ini sudah terdaftar pada akun lain", 409));
    render(
      <FormProfilDosen
        profil={{ id: "p", jenis_identitas: "nidn", nomor_identitas: "0012345678", asal: "mandiri" }}
        simpan={simpan}
      />,
    );
    expect(screen.getByLabelText(/^nidn/i)).toHaveValue("0012345678");
    fireEvent.click(screen.getByRole("button", { name: "Simpan profil akademik" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("Nomor identitas ini sudah terdaftar pada akun lain");
  });

  it("isian yang belum disentuh mengikuti profil terbaru, ketikan pengguna dipertahankan", async () => {
    const simpan = vi.fn().mockResolvedValue(undefined);
    const dasar = { id: "p1", jenis_identitas: "nidn", nomor_identitas: "0012345678", asal: "mandiri" } as unknown as ProfilDosen;
    const { rerender } = render(<FormProfilDosen profil={dasar} simpan={simpan} />);
    isi(/^bidang ilmu/i, "Informatika");
    rerender(<FormProfilDosen profil={{ ...dasar, ipk_terakhir: "3.80" } as ProfilDosen} simpan={simpan} />);
    await waitFor(() => expect(screen.getByLabelText(/^ipk terakhir/i)).toHaveValue("3.80"));
    expect(screen.getByLabelText(/^bidang ilmu/i)).toHaveValue("Informatika");
    fireEvent.click(screen.getByRole("button", { name: "Simpan profil akademik" }));
    await waitFor(() => expect(simpan).toHaveBeenCalledWith(expect.objectContaining({ ipk_terakhir: 3.8, bidang_ilmu: "Informatika" })));
  });
});
