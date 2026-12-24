import { expect, it } from "vitest";
import { pisahJawaban } from "./sumber";

it("membuang daftar sumber yang ditulis model di akhir jawaban", () => {
  expect(pisahJawaban("Coba **LPDP**.\n\n**Sumber:**\n- [LPDP](https://lpdp.go.id)\n- https://contoh.id")).toEqual({ teks: "Coba **LPDP**.", dari: "server" });
  expect(pisahJawaban("Isi.\n\nSumber: Beasiswa A, Beasiswa B").teks).toBe("Isi.");
});
it("mengenali jawaban dari model di ponsel", () => {
  expect(pisahJawaban("Isi.\n\nSumber: A\n\n(Dijawab model AI di ponsel)")).toEqual({ teks: "Isi.", dari: "ponsel" });
});
it("tidak membuang kata sumber di tengah kalimat", () => {
  const t = "Sumber dana berasal dari negara.\n\nSiapkan berkasnya.";
  expect(pisahJawaban(t).teks).toBe(t);
});
