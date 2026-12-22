"""Membangun design/smart-ui.figcraft dari layar HTML (mobil.py, web.py).

Jalankan: python bangun.py. Edge (tanpa jendela) mengukur setiap elemen, hasilnya diubah menjadi lapisan FigCraft asli
(kotak, vektor, teks) sehingga tetap dapat disunting. Render PNG ditulis ke design/render/.
"""
import json
import pathlib
import re
import subprocess
import tempfile

import mobil
import web
from dasar import CSS, VAR_GELAP, VAR_TERANG

SINI = pathlib.Path(__file__).resolve().parent
DESAIN = SINI.parent
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
FC = r"C:\Program Files\ArtCraft\FigCraft\figcraft-cli.exe"

UKUR = r"""
const hex = c => { const m = c.match(/[\d.]+/g); if (!m) return null; const a = m.length > 3 ? +m[3] : 1; if (a === 0) return null;
  const h = v => Math.round(v).toString(16).padStart(2, '0'); return '#' + h(+m[0]) + h(+m[1]) + h(+m[2]) + (a < 1 ? h(a * 255) : ''); };
const r2 = v => Math.round(v * 100) / 100;
function ukur(layar) {
  const O = layar.getBoundingClientRect(), out = [];
  const kotak = (x, y, w, h, s) => out.push({t: 'k', x: r2(x), y: r2(y), w: r2(w), h: r2(h), ...s});
  function bentuk(e) {
    const m = e.getScreenCTM(); if (!m) return; const s = Math.hypot(m.a, m.b), tx = m.e - O.left, ty = m.f - O.top, g = getComputedStyle(e);
    const gaya = {fill: g.fill === 'none' ? null : hex(g.fill), stroke: g.stroke === 'none' ? null : hex(g.stroke), sw: r2(parseFloat(g.strokeWidth) * s), op: +g.opacity};
    if (g.strokeDasharray !== 'none') gaya.dash = g.strokeDasharray.split(/[ ,]+/).map(v => r2(parseFloat(v) * s));
    const n = e.tagName.toLowerCase(), b = e.getBBox();
    if (n === 'path') out.push({t: 'p', d: e.getAttribute('d'), x: r2(tx + b.x * s - b.x), y: r2(ty + b.y * s - b.y), w: r2(b.width * s), h: r2(b.height * s), ...gaya});
    else if (n === 'rect') kotak(tx + b.x * s, ty + b.y * s, b.width * s, b.height * s, {...gaya, r: r2((+e.getAttribute('rx') || 0) * s)});
    else out.push({t: 'o', x: r2(tx + b.x * s), y: r2(ty + b.y * s), w: r2(b.width * s), h: r2(b.height * s), ...gaya});
  }
  function teks(node, el) {
    const g = getComputedStyle(el), re = /\S+/g, baris = []; let m;
    while ((m = re.exec(node.data))) {
      const rg = document.createRange(); rg.setStart(node, m.index); rg.setEnd(node, m.index + m[0].length);
      const q = rg.getClientRects()[0]; if (!q) continue;
      const akhir = baris[baris.length - 1];
      if (akhir && Math.abs(akhir.y - q.top) < 3) { akhir.s += ' ' + m[0]; akhir.r = q.right; }
      else baris.push({s: m[0], x: q.left, y: q.top, r: q.right, h: q.height});
    }
    for (const l of baris) out.push({t: 't', s: l.s, x: r2(l.x - O.left), y: r2(l.y - O.top), w: r2(l.r - l.x), h: r2(l.h), size: parseFloat(g.fontSize), weight: +g.fontWeight, fill: hex(g.color)});
  }
  function elemen(e) {
    if (e.tagName.toLowerCase() === 'svg') { e.querySelectorAll('path,rect,circle,ellipse').forEach(bentuk); return; }
    const g = getComputedStyle(e), q = e.getBoundingClientRect();
    if (e !== layar && q.width && q.height) {
      const fill = hex(g.backgroundColor), bw = parseFloat(g.borderTopWidth), semua = bw && g.borderTopStyle !== 'none' && parseFloat(g.borderLeftWidth) === bw;
      const rad = ['borderTopLeftRadius', 'borderTopRightRadius', 'borderBottomRightRadius', 'borderBottomLeftRadius'].map(k => Math.min(parseFloat(g[k]) || 0, q.width / 2, q.height / 2));
      const bayang = g.boxShadow !== 'none';
      if (fill || semua || bayang) kotak(q.left - O.left, q.top - O.top, q.width, q.height, {fill, r: rad, stroke: semua ? hex(g.borderTopColor) : null, sw: bw, dash: g.borderTopStyle === 'dashed' ? [6, 5] : null, shadow: bayang ? g.boxShadow : null});
      if (!semua && parseFloat(g.borderBottomWidth)) kotak(q.left - O.left, q.bottom - O.top - parseFloat(g.borderBottomWidth), q.width, parseFloat(g.borderBottomWidth), {fill: hex(g.borderBottomColor)});
      if (!semua && bw) kotak(q.left - O.left, q.top - O.top, q.width, bw, {fill: hex(g.borderTopColor)});
    }
    const sebelum = getComputedStyle(e, '::before');
    if (sebelum.content === '""') { const x = parseFloat(sebelum.left), t = parseFloat(sebelum.top), b = parseFloat(sebelum.bottom);
      kotak(q.left - O.left + x, q.top - O.top + t, parseFloat(sebelum.width), q.height - t - b, {fill: hex(sebelum.backgroundColor)}); }
    for (const c of e.childNodes) { if (c.nodeType === 1) elemen(c); else if (c.nodeType === 3 && c.data.trim()) teks(c, e); }
  }
  elemen(layar);
  return {nama: layar.dataset.nama, grup: layar.dataset.grup, jenis: layar.dataset.jenis, gelap: +layar.dataset.gelap, w: O.width, h: O.height, fill: hex(getComputedStyle(layar).backgroundColor), isi: out};
}
document.fonts.ready.then(() => { document.getElementById('hasil').textContent = JSON.stringify([...document.querySelectorAll('.layar')].map(ukur)); });
"""


def halaman():
    bagian = []
    for gelap, var in ((0, VAR_TERANG), (1, VAR_GELAP)):
        gaya = ";".join(f"--{k}:{v}" for k, v in var.items())
        for grup, nama, fn in mobil.LAYAR:
            if gelap and nama not in mobil.GELAP:
                continue
            status = "" if nama in mobil.TANPA_STATUS else mobil.status()
            bagian.append(f"<div class='layar hp' data-jenis=mobile data-grup='{grup}' data-nama='{nama}' data-gelap={gelap} style='{gaya}'>{status}{fn()}</div>")
        for grup, nama, fn in web.LAYAR:
            if gelap and nama not in web.GELAP:
                continue
            bagian.append(f"<div class='layar web' data-jenis=web data-grup='{grup}' data-nama='{nama}' data-gelap={gelap} style='{gaya}'>{fn()}</div>")
    return ("<!doctype html><html lang=id><meta charset=utf-8><title>Revamp SMART (data contoh)</title>"
            "<link rel=stylesheet href='https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap'>"
            f"<style>{CSS}{mobil.CSS}{web.CSS}</style><body>{''.join(bagian)}<script type='application/json' id=hasil></script><script>{UKUR}</script>")


def ukur(html):
    p = SINI / "layar.html"
    p.write_text(html, encoding="utf-8")
    with tempfile.TemporaryDirectory() as prof:
        r = subprocess.run([EDGE, "--headless=new", "--disable-gpu", f"--user-data-dir={prof}", "--virtual-time-budget=30000", "--window-size=1400,900", "--hide-scrollbars", "--dump-dom", p.as_uri()],
                           capture_output=True, encoding="utf-8", timeout=300)
    m = re.search(r'id="hasil">(.*?)</script>', r.stdout, re.S)
    if not m or not m.group(1):
        raise SystemExit("Edge tidak mengembalikan ukuran layar: " + r.stderr[-500:])
    return json.loads(m.group(1))


steps, _next = [], [2]


def add(command, params):
    steps.append({"command": command, "params": {**params, "select": False}})
    _next[0] += 1
    return _next[0] - 1


BOBOT = {400: "Regular", 500: "Medium", 600: "SemiBold", 700: "Bold", 800: "ExtraBold"}


def props_dari(e):
    p = {"fill": e.get("fill") or "none"}
    if e.get("stroke") and e.get("sw"):
        p.update(stroke=e["stroke"], strokeWeight=e["sw"], strokeCap="round", strokeJoin="round")
    if e.get("dash"):
        p["dashes"] = e["dash"]
    if e.get("op", 1) < 1:
        p["opacity"] = e["op"]
    if e.get("r"):
        p["cornerRadius"] = e["r"]
    if e.get("shadow"):
        p["effects"] = [{"type": "dropShadow", "offset": [0, 3], "radius": 12, "color": "#0B1F4414"}]
    return p


def gambar(parent, e):
    if e["t"] == "t":
        add("text.create", {"parent": parent, "x": e["x"], "y": e["y"], "text": e["s"], "name": e["s"][:24],
                            "props": {"fill": e["fill"], "fontFamily": "Inter", "fontStyle": BOBOT.get(e["weight"], "Regular"), "fontSize": e["size"], "lineHeight": e["h"]}})
        return
    if not (e.get("fill") or (e.get("stroke") and e.get("sw")) or e.get("shadow")):
        return
    if e["t"] == "p":
        p = {"parent": parent, "path": e["d"], "x": e["x"], "y": e["y"], "name": "Vektor", "props": props_dari(e)}
        if e["w"] > 0.05:
            p["width"] = e["w"]
        if e["h"] > 0.05:
            p["height"] = e["h"]
        add("vector.create", p)
        return
    if e["w"] <= 0 or e["h"] <= 0:
        return
    add("shape.ellipse" if e["t"] == "o" else "shape.rectangle",
        {"parent": parent, "x": e["x"], "y": e["y"], "width": e["w"], "height": e["h"], "name": "Lingkaran" if e["t"] == "o" else "Kotak", "props": props_dari(e)})


def susun(layar):
    urut = ["Masuk", "Mahasiswa", "Dosen", "Admin"]
    y = 0
    for jenis, gelap, per_baris, jarak in (("mobile", 0, 8, 60), ("mobile", 1, 10, 60), ("web", 0, 4, 80), ("web", 1, 4, 80)):
        judul = f"{'Mobile' if jenis == 'mobile' else 'Web'}, mode {'gelap' if gelap else 'terang'}"
        add("text.create", {"x": 0, "y": y, "text": judul, "name": judul, "props": {"fill": "#0B1F44", "fontFamily": "Inter", "fontStyle": "Bold", "fontSize": 48}})
        y += 100
        for grup in urut:
            pilih = [s for s in layar if s["jenis"] == jenis and s["gelap"] == gelap and s["grup"] == grup]
            if not pilih:
                continue
            add("text.create", {"x": 0, "y": y, "text": grup, "name": grup, "props": {"fill": "#1F5FD1", "fontFamily": "Inter", "fontStyle": "Bold", "fontSize": 28}})
            y += 60
            for i, s in enumerate(pilih):
                x = (i % per_baris) * (s["w"] + jarak)
                yy = y + (i // per_baris) * (s["h"] + 90)
                label = f"{s['grup']}: {s['nama']}" + (" (gelap)" if gelap else "")
                add("text.create", {"x": x, "y": yy, "text": label, "name": label, "props": {"fill": "#0B1F44", "fontFamily": "Inter", "fontStyle": "SemiBold", "fontSize": 18}})
                f = add("frame.create", {"x": x, "y": yy + 34, "width": s["w"], "height": s["h"], "name": f"{'M' if jenis == 'mobile' else 'W'} {label}",
                                         "props": {"fill": s["fill"], "clip": True, "cornerRadius": 28 if jenis == "mobile" else 0}})
                for e in s["isi"]:
                    gambar(f, e)
            y += ((len(pilih) - 1) // per_baris + 1) * (pilih[0]["h"] + 90) + 40
        y += 120


def main():
    layar = ukur(halaman())
    susun(layar)
    naskah = DESAIN / "out" / "smart-ui.script.json"
    naskah.write_text(json.dumps(steps), encoding="utf-8")
    hasil = DESAIN / "smart-ui.figcraft"
    r = subprocess.run([FC, "run", str(naskah), "--out", str(hasil)], capture_output=True, encoding="utf-8", errors="replace")
    gagal = [l for l in r.stdout.splitlines() if '"ok":false' in l]
    print("layar:", len(layar), "langkah:", len(steps), "gagal:", len(gagal))
    for l in gagal[:5]:
        print(l[:400])
    if r.returncode:
        print(r.stderr[-600:])
    keluar = DESAIN / "render"
    e = subprocess.run([FC, "export", str(hasil), "--out", str(keluar), "--format", "png"], capture_output=True, encoding="utf-8", errors="replace")
    print("ekspor:", (e.stderr or e.stdout)[-300:].strip())


if __name__ == "__main__":
    main()
