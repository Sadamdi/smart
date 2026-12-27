"""Menyusun peta kode dari isi repo: jalur API, tabel, halaman web, layar HP, skrip, variabel env, tugas terjadwal, dan uji.

  python agents/tools/peta.py            menulis agents/PETA-KODE.md
  python agents/tools/peta.py --periksa  kode keluar 1 bila petanya sudah tertinggal
"""
import ast
import pathlib
import re
import sys

AKAR = pathlib.Path(__file__).resolve().parents[2]
TUJUAN = AKAR / "agents/PETA-KODE.md"
BE, WEB, HP = AKAR / "apps/backend", AKAR / "apps/web/src", AKAR / "apps/mobile"


def baca(p):
    return p.read_text(encoding="utf-8")


def ringkas(t, n=150):
    t = re.sub(r"\s+", " ", (t or "").strip().split("\n\n")[0]).replace("|", "/")
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + " ..."


def dok(p):
    try:
        return ringkas(ast.get_docstring(ast.parse(baca(p))))
    except SyntaxError:
        return ""


def komentar(p):
    """Komentar pertama di berkas TS, TSX, atau Dart."""
    m = re.search(r"/\*\*(.*?)\*/|^\s*///?\s?(.+(?:\n\s*///?\s?.+)*)", baca(p)[:6000], re.S | re.M)
    return ringkas(re.sub(r"\n\s*(\*|///?)\s?", " ", (m[1] or m[2]).lstrip("*/ "))) if m else ""


def tabel(kepala, baris):
    return [f"| {' | '.join(kepala)} |", f"| {' | '.join('---' for _ in kepala)} |", *(f"| {' | '.join(b)} |" for b in baris), ""]


def api():
    baris = []
    for p in sorted((BE / "app/api/v1").glob("*.py")):
        if p.stem == "__init__":
            continue
        isi, pohon = baca(p), ast.parse(baca(p))
        awalan = dict(re.findall(r"(\w+)\s*=\s*APIRouter\((?:[^()]|\([^()]*\))*?prefix=\"([^\"]+)\"", isi))
        for f in (n for n in pohon.body if isinstance(n, ast.FunctionDef | ast.AsyncFunctionDef)):
            for d in f.decorator_list:
                if isinstance(d, ast.Call) and isinstance(d.func, ast.Attribute) and d.func.attr in ("get", "post", "put", "patch", "delete") and d.args:
                    jalur = awalan.get(getattr(d.func.value, "id", ""), "") + str(getattr(d.args[0], "value", "?"))
                    baris.append((d.func.attr.upper(), f"`{jalur}`", p.name, ringkas(ast.get_docstring(f), 110) or f.name.replace("_", " ")))
    return baris


def tabel_db():
    baris = []
    for k in ast.parse(baca(BE / "app/models/tables.py")).body:
        if isinstance(k, ast.ClassDef):
            nama = next((s.value.value for s in k.body if isinstance(s, ast.Assign) and getattr(s.targets[0], "id", "") == "__tablename__"), None)
            if nama:
                kolom = [s.target.id for s in k.body if isinstance(s, ast.AnnAssign)]
                baris.append((f"`{nama}`", k.name, ", ".join(kolom)))
    return baris


def halaman():
    baris = []
    for p in sorted((WEB / "app").rglob("*")):
        if p.name in ("page.tsx", "route.ts"):
            r = p.parent.relative_to(WEB / "app").as_posix()
            baris.append((f"`/{re.sub(r'\([^)]*\)/?', '', r).strip('/').strip('.')}`", re.search(r"\((\w+)\)", r)[1] if "(" in r else "umum", p.relative_to(AKAR / "apps/web").as_posix()))
    return baris


def env():
    baris = []
    for p in (BE / ".env.example", AKAR / "apps/web/.env.example"):
        lalu = ""
        for b in baca(p).splitlines():
            if m := re.match(r"#?\s*([A-Z][A-Z0-9_]+)=", b):
                baris.append((f"`{m[1]}`", p.parent.name, ringkas(lalu, 120)))
                lalu = ""
            elif b.startswith("#"):
                lalu += " " + b.lstrip("# ")
            elif not b.strip():
                lalu = ""
    return baris


def susun():
    tugas = re.findall(r"add_job\((\w+),\s*\"(\w+)\",\s*(.*?),\s*max_instances", baca(BE / "app/main.py"))
    o = ["# PETA-KODE.md : daftar isi kode", "", "Dibuat oleh `python agents/tools/peta.py`. Jangan disunting langsung; jalankan ulang sesudah menambah jalur, tabel, halaman, atau skrip. Penjelasan cara kerjanya ada di `PETA-PROYEK.md`.", ""]
    a, d, h, e = api(), tabel_db(), halaman(), env()
    o += [f"## Jalur API ({len(a)}), awalan `/api/v1`", "", *tabel(("Metode", "Jalur", "Berkas", "Guna"), a)]
    o += [f"## Tabel basis data ({len(d)})", "", *tabel(("Tabel", "Model", "Kolom"), d)]
    o += ["## Tugas terjadwal", "", *tabel(("Fungsi", "Jenis", "Waktu"), [(f"`{f}`", j, w) for f, j, w in tugas])]
    for judul, folder in (("Layanan backend", "app/services"), ("Mesin rekomendasi", "app/rekomendasi"), ("Inti backend", "app/core"), ("Skrip backend", "scripts")):
        o += [f"## {judul}, `apps/backend/{folder}`", "", *tabel(("Berkas", "Isi"), [(p.name, dok(p)) for p in sorted((BE / folder).glob("*.py")) if p.stem != "__init__"])]
    o += [f"## Halaman web ({len(h)})", "", *tabel(("Alamat", "Kelompok", "Berkas"), h)]
    for judul, folder, pola in (("Komponen web", WEB / "components", "*.tsx"), ("Pustaka web", WEB / "lib", "*.ts*")):
        o += [f"## {judul}", "", *tabel(("Berkas", "Isi"), [(p.name, komentar(p)) for p in sorted(folder.glob(pola)) if ".test." not in p.name])]
    for judul, folder in (("Layar dan data HP", HP / "lib/features"), ("Inti HP", HP / "lib/core"), ("Portal di HP", HP / "lib/portal")):
        o += [f"## {judul}", "", *tabel(("Berkas", "Isi"), [(p.relative_to(HP / "lib").as_posix(), komentar(p)) for p in sorted(folder.rglob("*.dart"))])]
    o += [f"## Variabel env ({len(e)})", "", "Nilainya tidak pernah ditulis di repo.", "", *tabel(("Nama", "Bagian", "Keterangan"), e)]
    uji = [("Backend", BE / "tests", "test_*.py"), ("Web", WEB, "*.test.ts*"), ("HP", HP / "test", "*_test.dart"), ("Pemantau", AKAR / "apps/crawler/tests", "test_*.py"), ("ML", AKAR / "apps/ml/tests", "test_*.py")]
    o += ["## Uji otomatis", "", *tabel(("Bagian", "Berkas", "Daftar"), [(n, str(len(f)), ", ".join(x.name for x in f)) for n, d, g in uji if (f := sorted(d.rglob(g)))])]
    return "\n".join(o).rstrip() + "\n"


baru = susun()
if "--periksa" in sys.argv:
    sama = TUJUAN.exists() and baca(TUJUAN).replace("\r\n", "\n") == baru
    print("peta sesuai kode" if sama else "peta tertinggal, jalankan python agents/tools/peta.py")
    sys.exit(0 if sama else 1)
TUJUAN.write_text(baru, encoding="utf-8", newline="\n")
print(TUJUAN, len(baru) // 1024, "KB")
