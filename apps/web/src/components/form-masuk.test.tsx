import { render, screen } from "@testing-library/react";
import { renderToString } from "react-dom/server";
import { describe, expect, it, vi } from "vitest";
import { FormDaftar } from "./FormDaftar";
import { FormMasuk } from "./FormMasuk";

vi.mock("next/navigation", () => ({ useRouter: () => ({ replace: vi.fn() }) }));

describe.each([
  ["Masuk", FormMasuk],
  ["Buat akun", FormDaftar],
])("Formulir %s", (tombol, Formulir) => {
  it("tidak bisa terkirim sebelum JavaScript siap, dan isinya tidak pernah masuk ke alamat", () => {
    const wadah = document.createElement("div");
    wadah.innerHTML = renderToString(<Formulir />);
    expect(wadah.querySelector("form")?.getAttribute("method")).toBe("post");
    expect(wadah.querySelector("button[type=submit]")).toBeDisabled();
  });

  it("aktif setelah siap", () => {
    render(<Formulir />);
    expect(screen.getByRole("button", { name: tombol })).toBeEnabled();
  });
});
