import { act, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { ApiError } from "@/lib/api";
import { FormDaftar } from "./FormDaftar";
import { FormMasuk } from "./FormMasuk";
import { PanelAuth } from "./PanelAuth";
import { PeragaManfaat } from "./PeragaManfaat";

const masuk = vi.hoisted(() => vi.fn());
vi.mock("next/navigation", () => ({ useRouter: () => ({ replace: vi.fn() }) }));
vi.mock("@/lib/auth", async (asli) => ({ ...(await asli<object>()), masuk }));

const nyala = () => document.querySelector("svg[data-rasa]")!;

beforeEach(() => {
  masuk.mockReset();
  vi.stubGlobal("matchMedia", () => ({ matches: false, addEventListener() {}, removeEventListener() {} }));
});

describe("Nyala bereaksi pada isian", () => {
  it("melirik email, memejam pada kata sandi, mengintip bila ditampilkan, bingung bila gagal", async () => {
    masuk.mockRejectedValue(new ApiError("INVALID", "Email atau kata sandi salah.", 401));
    render(
      <PanelAuth judul="Masuk" deskripsi="" sapaan={{ judul: "Halo lagi!", teks: "" }} mimikAwal={{ rasa: "senang" }}>
        <FormMasuk />
      </PanelAuth>,
    );
    expect(nyala()).toHaveAttribute("data-rasa", "senang");
    const email = screen.getByLabelText("Email");
    act(() => email.focus());
    fireEvent.input(email, { target: { value: "a@b.ac.id" } });
    expect(nyala()).toHaveAttribute("data-rasa", "lirik");
    const sandi = document.querySelector<HTMLInputElement>("input[name=kata_sandi]")!;
    act(() => sandi.focus());
    fireEvent.input(sandi, { target: { value: "rahasia-uji" } });
    expect(nyala()).toHaveAttribute("data-rasa", "tutup");
    fireEvent.click(screen.getByRole("button", { name: "Tampilkan karakter" }));
    expect(nyala()).toHaveAttribute("data-rasa", "lirik");
    fireEvent.click(screen.getByRole("button", { name: "Masuk" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("Email atau kata sandi salah.");
    expect(nyala()).toHaveAttribute("data-rasa", "bingung");
    fireEvent.input(sandi, { target: { value: "rahasia-baru" } });
    await waitFor(() => expect(screen.queryByRole("alert")).toBeNull());
  });

  it("berkacamata untuk dosen dan mencentang syarat kata sandi", async () => {
    render(
      <PanelAuth judul="Buat akun" deskripsi="" mimikAwal={{ rasa: "girang" }}>
        <FormDaftar />
      </PanelAuth>,
    );
    expect(nyala()).toHaveAttribute("data-kacamata", "false");
    fireEvent.click(screen.getByRole("radio", { name: /Dosen/ }));
    expect(nyala()).toHaveAttribute("data-kacamata", "true");
    const syarat = screen.getByText("Minimal 8 karakter");
    expect(syarat).not.toHaveClass("text-ok");
    fireEvent.input(document.querySelector("input[name=kata_sandi]")!, { target: { value: "12345678" } });
    await waitFor(() => expect(syarat).toHaveClass("text-ok"));
  });
});

describe("PeragaManfaat", () => {
  it("berganti sendiri sampai adegan terakhir lalu berhenti", () => {
    vi.useFakeTimers();
    render(<PeragaManfaat />);
    const judul = () => screen.getByRole("heading").textContent;
    expect(judul()).toBe("Beasiswa resmi dari banyak negara");
    for (let i = 0; i < 6; i++) act(() => vi.advanceTimersByTime(6000));
    expect(judul()).toBe("Ingat tenggat sebelum terlewat");
    expect(vi.getTimerCount()).toBe(0);
    vi.useRealTimers();
  });

  it("berhenti berganti setelah pengguna memilih", () => {
    vi.useFakeTimers();
    render(<PeragaManfaat />);
    fireEvent.click(screen.getByRole("button", { name: "Jelas kenapa sesuai untukmu" }));
    act(() => vi.advanceTimersByTime(20000));
    expect(screen.getByRole("heading")).toHaveTextContent("Jelas kenapa sesuai untukmu");
    vi.useRealTimers();
  });
});
