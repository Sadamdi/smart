"""Lembar kontak dari design/render untuk pemeriksaan cepat. Pakai: python lembar.py awalan lebar tinggi keluaran.png"""
import pathlib, subprocess, sys
awalan, w, keluar = sys.argv[1], int(sys.argv[2]), pathlib.Path(sys.argv[4]).resolve()
gbr = sorted(p for p in (pathlib.Path(__file__).parent.parent / "render").glob("*.png") if p.name.startswith(awalan) and (("(gelap)" in p.name) == (len(sys.argv) > 5)))
isi = "".join(f"<figure style='margin:0'><img src='{p.resolve().as_uri()}' width={w}><figcaption>{p.stem}</figcaption></figure>" for p in gbr)
h = keluar.with_suffix(".html")
h.write_text(f"<meta charset=utf-8><body style='margin:12px;background:#9aa;display:flex;flex-wrap:wrap;gap:12px;font:11px sans-serif'>{isi}", encoding="utf-8")
subprocess.run([r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files", "--virtual-time-budget=20000", f"--window-size=1800,{sys.argv[3]}", f"--screenshot={keluar}", h.as_uri()], capture_output=True, timeout=200)
print(len(gbr))
