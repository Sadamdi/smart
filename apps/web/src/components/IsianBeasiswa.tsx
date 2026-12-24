"use client";
import { Plus, Trash2 } from "lucide-react";
import { LABEL_SYARAT } from "@/lib/format";
import { CONTOH_SYARAT, JENJANG, SYARAT_ANGKA, labelJenjang, type IsianSyarat, type IsianValidasi } from "@/lib/validasi";
import { Kartu, KotakTeks, Masukan, Medan, Pilihan, Tombol } from "./ui";

function NilaiSyarat({ s, ubah }: { s: IsianSyarat; ubah: (nilai: string) => void }) {
  const label = `Isi ${LABEL_SYARAT[s.jenis] ?? s.jenis}`;
  if (s.jenis === "jenis_kampus")
    return (
      <Pilihan aria-label={label} value={s.nilai} onChange={(e) => ubah(e.target.value)}>
        <option value="">Pilih jenis kampus</option>
        <option value="negeri">Negeri</option>
        <option value="swasta">Swasta</option>
      </Pilihan>
    );
  if (s.jenis === "sertifikat_bahasa") {
    const [tes = "toefl", skor = ""] = s.nilai.split(/\s+/);
    return (
      <div className="flex gap-2">
        <Pilihan aria-label="Jenis tes bahasa" className="flex-1" value={tes || "toefl"} onChange={(e) => ubah(`${e.target.value} ${skor}`)}>
          <option value="toefl">TOEFL</option>
          <option value="ielts">IELTS</option>
        </Pilihan>
        <Masukan aria-label="Skor minimum" className="flex-1" inputMode="decimal" placeholder={tes === "ielts" ? "6.5" : "500"} value={skor} onChange={(e) => ubah(`${tes || "toefl"} ${e.target.value.replace(/\s/g, "")}`)} />
      </div>
    );
  }
  const a = SYARAT_ANGKA[s.jenis];
  return <Masukan aria-label={label} inputMode={a ? (a.bulat ? "numeric" : "decimal") : undefined} placeholder={a?.contoh ?? CONTOH_SYARAT[s.jenis] ?? "Tulis syaratnya"} value={s.nilai} onChange={(e) => ubah(e.target.value)} />;
}

/** Isian data beasiswa untuk admin, dipakai saat memeriksa hasil pemantauan dan saat menambah sendiri. */
export function IsianBeasiswa({ i, ubah, judul }: { i: IsianValidasi; ubah: (v: IsianValidasi) => void; judul: string }) {
  const set = <K extends keyof IsianValidasi>(k: K, v: IsianValidasi[K]) => ubah({ ...i, [k]: v });
  const setSyarat = (n: number, v: Partial<IsianSyarat>) => set("persyaratan", i.persyaratan.map((x, k) => (k === n ? { ...x, ...v } : x)));
  return (
    <>
      <Kartu>
        <h2 className="mb-4 text-lg font-bold text-navy">{judul}</h2>
        <div className="grid gap-4 sm:grid-cols-2">
          <Medan label="Nama beasiswa">
            <Masukan value={i.nama} maxLength={300} onChange={(e) => set("nama", e.target.value)} />
          </Medan>
          <Medan label="Penyelenggara">
            <Masukan value={i.penyelenggara} maxLength={200} onChange={(e) => set("penyelenggara", e.target.value)} />
          </Medan>
          <Medan label="Negara tujuan">
            <Masukan value={i.negara} maxLength={80} placeholder="Indonesia" onChange={(e) => set("negara", e.target.value)} />
          </Medan>
          <Medan label="Tenggat" bantuan="Kosongkan bila belum diumumkan.">
            <Masukan type="date" value={i.tenggat} onChange={(e) => set("tenggat", e.target.value)} />
          </Medan>
          <div className="sm:col-span-2">
            <Medan label="Tautan resmi">
              <Masukan type="url" value={i.tautan_resmi} placeholder="https://" onChange={(e) => set("tautan_resmi", e.target.value)} />
            </Medan>
          </div>
        </div>
        <fieldset className="mt-4">
          <legend className="mb-1.5 text-sm font-semibold text-navy">Jenjang</legend>
          <div className="flex flex-wrap gap-x-5">
            {JENJANG.map((j) => (
              <label key={j} className="flex min-h-11 items-center gap-2 text-sm text-navy">
                <input type="checkbox" className="h-5 w-5 accent-primary" checked={i.jenjang.includes(j)} onChange={(e) => set("jenjang", e.target.checked ? [...i.jenjang, j] : i.jenjang.filter((x) => x !== j))} />
                {labelJenjang(j)}
              </label>
            ))}
          </div>
        </fieldset>
        <div className="mt-4">
          <Medan label="Manfaat">
            <KotakTeks rows={4} maxLength={2000} placeholder="Contoh: biaya kuliah penuh dan uang saku bulanan" value={i.manfaat} onChange={(e) => set("manfaat", e.target.value)} />
          </Medan>
        </div>
      </Kartu>

      <Kartu>
        <h2 className="mb-1 text-lg font-bold text-navy">Persyaratan</h2>
        <p className="mb-4 text-sm text-muted">Dipakai untuk menilai kelayakan. Centang Dapat dikejar bila syaratnya masih bisa dipenuhi nanti, misalnya skor bahasa. Pisahkan beberapa isian dengan koma.</p>
        <div className="space-y-3">
          {i.persyaratan.map((s, n) => (
            <div key={n} className="grid items-center gap-2 rounded-[14px] bg-c1 p-3 sm:grid-cols-[1fr_1.4fr_auto_auto]">
              <Pilihan aria-label="Jenis syarat" value={s.jenis} onChange={(e) => setSyarat(n, { jenis: e.target.value, nilai: s.asli?.jenis === e.target.value ? s.asli.nilai : "" })}>
                {Object.entries(LABEL_SYARAT).map(([k, v]) => (
                  <option key={k} value={k}>
                    {v}
                  </option>
                ))}
              </Pilihan>
              <NilaiSyarat s={s} ubah={(nilai) => setSyarat(n, { nilai })} />
              <label className="flex min-h-11 items-center gap-2 text-sm text-navy">
                <input type="checkbox" className="h-5 w-5 accent-primary" checked={s.dapat_dikejar} onChange={(e) => setSyarat(n, { dapat_dikejar: e.target.checked })} />
                Dapat dikejar
              </label>
              <button type="button" aria-label="Hapus syarat" onClick={() => set("persyaratan", i.persyaratan.filter((_, k) => k !== n))} className="flex h-11 w-11 items-center justify-center rounded-full text-muted hover:bg-danger-soft hover:text-danger">
                <Trash2 className="h-4 w-4" aria-hidden />
              </button>
            </div>
          ))}
        </div>
        <Tombol varian="hantu" className="mt-3" onClick={() => set("persyaratan", [...i.persyaratan, { jenis: "ipk_minimum", nilai: "", dapat_dikejar: false }])}>
          <Plus className="h-4 w-4" aria-hidden /> Tambah syarat
        </Tombol>
      </Kartu>

      <Kartu>
        <h2 className="mb-3 text-lg font-bold text-navy">Berkas wajib</h2>
        <Medan label="Satu berkas per baris">
          <KotakTeks rows={4} placeholder={"Transkrip nilai\nSurat rekomendasi"} value={i.berkas} onChange={(e) => set("berkas", e.target.value)} />
        </Medan>
      </Kartu>
    </>
  );
}
