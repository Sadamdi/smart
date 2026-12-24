"""Membangun design/smart-ui.figcraft dari layar HTML (mobil.py, web.py).

Jalankan: python bangun.py. Edge (tanpa jendela) mengukur setiap elemen, hasilnya diubah menjadi lapisan FigCraft asli
(kotak, vektor, teks) sehingga tetap dapat disunting. Render PNG ditulis ke design/render/.
"""
import json
import pathlib
import re
import subprocess
import tempfile

import alur
import interaksi
import mobil
import sambut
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
// Gradien: henti CSS boleh tidak rata, FigCraft membaginya rata, jadi warnanya diambil ulang tiap sepersepuluh.
const rata = h => { if (h.length === 2) return h.map(x => x[0]);
  const s = h.map(([c, p]) => [c.match(/[0-9a-f]{2}/g).map(v => parseInt(v, 16)), p]);
  return [...Array(11)].map((_, i) => { const p = i * 10; let k = s.findIndex(x => x[1] >= p); if (k < 0) k = s.length - 1; const [b, q] = s[k], [a, o] = s[Math.max(k - 1, 0)], t = q === o ? 1 : (p - o) / (q - o);
    return '#' + [0, 1, 2].map(j => Math.round(a[j] + (b[j] - a[j]) * t).toString(16).padStart(2, '0')).join(''); }); };
function gradien(citra, w, h) {
  const m = citra.match(/^linear-gradient\(([\d.]+deg)?,?\s*(.*)\)$/); if (!m) return null;
  const a = (m[1] ? parseFloat(m[1]) : 180) * Math.PI / 180, henti = [...m[2].matchAll(/(rgba?\([^)]*\))\s*([\d.]+)?%?/g)];
  const n = henti.length, d = [Math.sin(a), -Math.cos(a)], l = (Math.abs(w * d[0]) + Math.abs(h * d[1])) / 2;
  return {type: 'linearGradient', stops: rata(henti.map((x, i) => [hex(x[1]), x[2] === undefined ? i * 100 / (n - 1) : +x[2]])), from: [r2(.5 - d[0] * l / w), r2(.5 - d[1] * l / h)], to: [r2(.5 + d[0] * l / w), r2(.5 + d[1] * l / h)]};
}
function isian(e, f) {
  const m = f.match(/url\("?#([^")]+)"?\)/); if (!m) return hex(f);
  const g = e.ownerSVGElement.querySelector('#' + m[1]) || document.getElementById(m[1]); if (!g) return null;
  const v = k => g[k].baseVal.value;
  return {type: 'linearGradient', stops: [...g.querySelectorAll('stop')].map(s => hex(getComputedStyle(s).stopColor)), from: [v('x1'), v('y1')], to: [v('x2'), v('y2')]};
}
function ukur(layar) {
  const O = layar.getBoundingClientRect(), out = [], tekan = [];
  const kotak = (x, y, w, h, s) => out.push({t: 'k', x: r2(x), y: r2(y), w: r2(w), h: r2(h), ...s});
  function bentuk(e) {
    const m = e.getScreenCTM(); if (!m) return; const s = Math.hypot(m.a, m.b), tx = m.e - O.left, ty = m.f - O.top, g = getComputedStyle(e);
    const gaya = {fill: g.fill === 'none' ? null : isian(e, g.fill), stroke: g.stroke === 'none' ? null : hex(g.stroke), sw: r2(parseFloat(g.strokeWidth) * s), op: +g.opacity};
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
    const g = getComputedStyle(e), q = e.getBoundingClientRect();
    if (e.tagName.toLowerCase() === 'svg') {
      const latar = gradien(g.backgroundImage, q.width, q.height) || hex(g.backgroundColor);  // Gambar berlatar menjadi bingkai yang memotong isinya.
      if (latar) out.push({t: 'g', nama: 'Pemandangan', putar: 0, fill: latar, x: r2(q.left - O.left), y: r2(q.top - O.top), w: r2(q.width), h: r2(q.height)});
      e.querySelectorAll('path,rect,circle,ellipse').forEach(x => { if (!x.closest('defs')) bentuk(x); });
      if (latar) out.push({t: '/g'});
      return;
    }
    const D = e.dataset, nav = e.closest('.nav,.sisi') && !e.children.length && e.textContent;
    if (D.ke) tekan.push({ke: D.ke, geser: +(D.geser || 0), x: r2(q.left - O.left), y: r2(q.top - O.top), w: r2(q.width), h: r2(q.height)});
    if (nav) { const n = e.parentElement.getBoundingClientRect(); tekan.push({nav, x: r2(n.left - O.left), y: r2(n.top - O.top), w: r2(n.width), h: r2(n.height)}); }
    if (D.nama && e !== layar) out.push({t: 'g', nama: D.nama, putar: +D.putar, x: r2(q.left - O.left), y: r2(q.top - O.top), w: r2(q.width), h: r2(q.height)});
    if (e !== layar && q.width && q.height) {
      const fill = gradien(g.backgroundImage, q.width, q.height) || hex(g.backgroundColor), bw = parseFloat(g.borderTopWidth), semua = bw && g.borderTopStyle !== 'none' && parseFloat(g.borderLeftWidth) === bw;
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
    if (D.nama && e !== layar) out.push({t: '/g'});
  }
  elemen(layar);
  return {nama: layar.dataset.nama, grup: layar.dataset.grup, jenis: layar.dataset.jenis, gelap: +layar.dataset.gelap, w: O.width, h: O.height, fill: gradien(getComputedStyle(layar).backgroundImage, O.width, O.height) || hex(getComputedStyle(layar).backgroundColor), isi: out, tekan};
}
document.fonts.ready.then(() => { document.getElementById('hasil').textContent = JSON.stringify([...document.querySelectorAll('.layar')].map(ukur)); });
"""


def halaman():
    bagian = []
    for gelap, var in ((0, VAR_TERANG), (1, VAR_GELAP)):
        gaya = ";".join(f"--{k}:{v}" for k, v in var.items())
        for grup, nama, fn in mobil.LAYAR:
            status = "" if nama in mobil.TANPA_STATUS else mobil.status()
            bagian.append(f"<div class='layar hp' data-jenis=mobile data-grup='{grup}' data-nama='{nama}' data-gelap={gelap} style='{gaya}'>{status}{fn()}</div>")
        for grup, nama, fn in web.LAYAR:
            bagian.append(f"<div class='layar web' data-jenis=web data-grup='{grup}' data-nama='{nama}' data-gelap={gelap} style='{gaya}'>{fn()}</div>")
    return ("<!doctype html><html lang=id><meta charset=utf-8><title>Revamp SMART (data contoh)</title>"
            "<link rel=stylesheet href='https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap'>"
            f"<style>{CSS}{mobil.CSS}{web.CSS}{alur.CSS}</style><body>{''.join(bagian)}<script type='application/json' id=hasil></script><script>{UKUR}</script>")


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
JENIS = {"frame.create": "frame", "shape.rectangle": "rectangle", "shape.ellipse": "ellipse", "vector.create": "vector", "text.create": "text"}
simpul, akar = {}, {}


def add(command, params):
    """Menambah lapisan ke pohon induknya. Satu bingkai teratas menjadi satu langkah, jadi jauh lebih cepat."""
    params = dict(params)
    n = {"type": JENIS[command], **params}
    induk = n.pop("parent", None)
    kunci = len(simpul) + 1
    simpul[kunci] = n
    if induk is None:
        akar[kunci] = n
        steps.append({"command": "node.create", "params": n})
    else:
        simpul[induk].setdefault("children", []).append(n)
    n["_kunci"] = kunci
    return kunci


def beri_nomor():
    """Nomor lapisan mengikuti urutan pembuatan: induk, lalu anak-anaknya."""
    nomor, berikut = {}, 2

    def telusur(n):
        nonlocal berikut
        nomor[n.pop("_kunci")] = berikut
        berikut += 1
        for a in n.get("children", []):
            telusur(a)

    for s in steps:
        if s["command"] == "node.create":
            telusur(s["params"])
            s["params"]["select"] = False
        elif s["command"] == "page.add":
            nomor[s.pop("_kunci")] = berikut
            berikut += 1
    for s in steps:
        if s["command"] == "proto.interaction.add":
            s["params"]["id"] = nomor[s["params"]["id"]]
            s["params"]["action"]["dest"] = nomor[s["params"]["action"]["dest"]]
    return nomor


BOBOT = {400: "Regular", 500: "Medium", 600: "SemiBold", 700: "Bold", 800: "ExtraBold"}


def lakukan(command, params):
    """Langkah yang tidak membuat lapisan, jadi nomor lapisan berikutnya tidak bergeser."""
    steps.append({"command": command, "params": params})


def isi_layar(induk, isi):
    """Menggambar isi layar; bagian bertanda data-nama menjadi bingkai sendiri agar bisa miring dan beranimasi."""
    tumpuk, geser = [induk], [(0, 0)]
    for e in isi:
        if e["t"] == "/g":
            tumpuk.pop(), geser.pop()
        elif e["t"] == "g":
            dx, dy = geser[-1]
            tumpuk.append(add("frame.create", {"parent": tumpuk[-1], "x": e["x"] - dx, "y": e["y"] - dy, "width": e["w"], "height": e["h"], "name": e["nama"], "props": {**cat(e.get("fill")), "clip": bool(e.get("fill")), "rotation": e["putar"]}}))
            geser.append((e["x"], e["y"]))
        else:
            dx, dy = geser[-1]
            gambar(tumpuk[-1], {**e, "x": e["x"] - dx, "y": e["y"] - dy})


def prototipe(layar):
    """Halaman kedua: setiap layar interaksi sebagai bingkai lepas yang saling terhubung lewat titik tekan."""
    halaman_p = {}
    for jenis, lebar, tinggi, navigasi, mulai in (("mobile", 390, 844, interaksi.NAV_HP, "Layar pembuka"), ("web", 1280, 800, interaksi.NAV_WEB, "Layar pembuka")):
        nama_alur = [n for _, _, hp, w in [sambut.ALUR, *interaksi.ALUR] for n, _ in (hp if jenis == "mobile" else w)]
        urut = [n for n in dict.fromkeys([mulai, *nama_alur, "Detail", "Asisten"])]
        indeks = {s["nama"]: s for s in layar if s["jenis"] == jenis and not s["gelap"]}
        for nama in urut:  # layar yang dituju dari layar mana pun ikut masuk, jadi tidak ada titik tekan yang buntu
            for t in indeks[nama]["tekan"]:
                tuju = navigasi.get(t["nav"]) if "nav" in t else t["ke"].split("|")[0]
                if tuju in indeks and tuju not in urut:
                    urut.append(tuju)
        halaman_p[jenis] = add_halaman("Prototipe HP" if jenis == "mobile" else "Prototipe web")
        bingkai = {}
        for i, nama in enumerate(urut):
            s = indeks[nama]
            g = add("frame.create", {"x": (i % 7) * (lebar + 120), "y": (i // 7) * (tinggi + 160), "width": lebar, "height": tinggi, "name": nama, "props": {**cat(s["fill"]), "clip": True}})
            isi_layar(g, s["isi"])
            bingkai[nama] = g
        for nama, g in bingkai.items():
            # tekan paling luas dulu supaya yang kecil berada di atasnya
            for t in sorted(indeks[nama]["tekan"], key=lambda t: -t["w"] * t["h"]):
                if "nav" in t:
                    tuju = navigasi.get(t["nav"])
                    aturan = [tuju, "dissolve", "left", "180", "easeOut"]
                else:
                    aturan = t["ke"].split("|")
                    tuju = aturan[0]
                if tuju not in bingkai or tuju == nama or t["w"] <= 0:
                    if tuju and tuju not in bingkai:
                        print("titik tekan tanpa tujuan:", jenis, nama, "->", tuju)
                    continue
                r = add("shape.rectangle", {"parent": g, "x": t["x"], "y": t["y"], "width": t["w"], "height": max(t["h"], 24), "name": f"Tekan: {tuju}", "props": {"fill": "#FFFFFF01"}})
                arah = {} if aturan[1] in ("dissolve", "smartAnimate") else {"direction": aturan[2]}
                for pemicu in ["onClick"] + (["onDrag"] if t.get("geser") else []):
                    lakukan("proto.interaction.add", {"id": r, "trigger": {"type": pemicu}, "action": {"type": "navigate", "dest": bingkai[tuju]}, "transition": {"type": aturan[1], **arah}, "durationMs": int(aturan[3]), "easing": aturan[4]})
            oto = interaksi.OTOMATIS.get((jenis, nama))
            if oto:
                lakukan("proto.interaction.add", {"id": g, "trigger": {"type": "afterDelay", "ms": oto[1]}, "action": {"type": "navigate", "dest": bingkai[oto[0]]}, "transition": {"type": "dissolve"}, "durationMs": 200, "easing": "easeOut"})
        lakukan("proto.settings", {"device": "None"})
    return halaman_p


def add_halaman(nama):
    kunci = len(simpul) + 1
    simpul[kunci] = {}
    steps.append({"command": "page.add", "params": {"name": nama}, "_kunci": kunci})
    return kunci


def cat(f):
    """Warna rata atau gradien menjadi isian FigCraft."""
    return {"fills": [f]} if isinstance(f, dict) else {"fill": f or "none"}


def props_dari(e):
    p = cat(e.get("fill"))
    if e.get("stroke") and e.get("sw"):
        p.update(stroke=e["stroke"], strokeWeight=e["sw"], strokeCap="round", strokeJoin="round")
    if e.get("dash"):
        p["dashes"] = e["dash"]
    if e.get("op", 1) < 1:
        p["opacity"] = e["op"]
    if e.get("r"):
        p["cornerRadius"] = e["r"]
    if e.get("shadow"):
        p["effects"] = [{"type": "dropShadow", "offset": [0, 3], "radius": 12, "color": "#1C186014"}]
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


def teks_papan(induk, x, y, isi, ukuran, warna="#14206a", tebal="SemiBold"):
    p = {"x": x, "y": y, "text": isi, "name": isi[:24], "props": {"fill": warna, "fontFamily": "Inter", "fontStyle": tebal, "fontSize": ukuran}}
    if induk is not None:
        p["parent"] = induk
    add("text.create", p)


def panah(induk, x, y, panjang):
    add("shape.rectangle", {"parent": induk, "x": x, "y": y - 2, "width": panjang - 14, "height": 4, "name": "Garis alur", "props": {"fill": "#5A45B4"}})
    add("vector.create", {"parent": induk, "path": "M0 0L16 11L0 22Z", "x": x + panjang - 16, "y": y - 11, "width": 16, "height": 22, "name": "Ujung panah", "props": {"fill": "#5A45B4"}})


def susun(layar):
    indeks = {(s["jenis"], s["gelap"], s["nama"]): s for s in layar}
    dipakai = set()
    bagian = []
    for no, (judul, ket, hp, web_) in enumerate(alur.ALUR, 1):
        bagian.append((no, judul, ket, {"mobile": hp, "web": web_}))
    y = 0
    teks_papan(None, 0, y, "SMART: desain per alur", 72, tebal="Bold")
    y += 140
    for no, judul, ket, jalur in bagian:
        for jenis, lebar, tinggi, jarak in (("mobile", 390, 844, 130), ("web", 1280, 800, 170)):
            langkah = jalur[jenis]
            if not langkah:  # alur yang hanya ada di satu platform
                continue
            for nama, _ in langkah:
                dipakai.add((jenis, nama))
            w = 80 + len(langkah) * lebar + (len(langkah) - 1) * jarak
            h = 190 + 2 * (tinggi + 60) + 40
            nama_papan = f"Alur {no} {'HP' if jenis == 'mobile' else 'Web'}"
            f = add("frame.create", {"x": 0, "y": y, "width": w, "height": h, "name": nama_papan, "props": {"fill": "#ECEAFB", "clip": True}})
            teks_papan(f, 40, 30, f"Alur {no}: {judul} ({'HP' if jenis == 'mobile' else 'web'})", 44, tebal="Bold")
            teks_papan(f, 40, 96, ket + ". Baris atas mode terang, baris bawah mode gelap.", 22, "#5b6b8c", "Medium")
            for gelap in (0, 1):
                yy = 190 + gelap * (tinggi + 60)
                for i, (nama, aksi) in enumerate(langkah):
                    s = indeks[(jenis, gelap, nama)]
                    x = 40 + i * (lebar + jarak)
                    if not gelap:
                        teks_papan(f, x, 144, f"{i + 1}. {aksi}", 20 if jenis == "web" else 18, "#5A45B4", "Bold")
                    g = add("frame.create", {"parent": f, "x": x, "y": yy, "width": lebar, "height": tinggi, "name": f"{i + 1}. {nama}{' (gelap)' if gelap else ''}",
                                             "props": {**cat(s["fill"]), "clip": True, "cornerRadius": 28 if jenis == "mobile" else 12}})
                    isi_layar(g, s["isi"])
                    if i + 1 < len(langkah):
                        panah(f, x + lebar + 16, yy + tinggi / 2, jarak - 32)
            y += h + 100
        y += 120
    return sorted({(s["jenis"], s["nama"]) for s in layar} - dipakai)


def fc(*arg):
    return subprocess.Popen([FC, *map(str, arg)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="utf-8", errors="replace")


def main():
    layar = ukur(halaman())
    print("layar di luar alur:", susun(layar))
    halaman_p = prototipe(layar)
    lakukan("page.select", {"index": 0})
    nomor = beri_nomor()
    luar = DESAIN / "out"
    naskah, hasil = luar / "smart-ui.script.json", DESAIN / "smart-ui.figcraft"
    naskah.write_text(json.dumps(steps), encoding="utf-8")
    p = fc("run", naskah, "--out", hasil)
    keluaran, galat = p.communicate()
    gagal = [b for b in keluaran.splitlines() if '"ok":false' in b]
    print("layar:", len(layar), "lapisan:", len(simpul), "langkah:", len(steps), "gagal:", len(gagal))
    if p.returncode:
        raise SystemExit("\n".join(b[:400] for b in gagal[:3]) + galat[-600:])
    keluar = DESAIN / "render"
    for lama in keluar.glob("*.png"):
        lama.unlink()
    kerja = {"papan": fc("export", hasil, "--out", keluar, "--page", "Page 1", "--format", "png", "--scale", "0.35")}
    for jenis, h in halaman_p.items():
        nama = "hp" if jenis == "mobile" else "web"
        skrip = luar / f"prototipe-{nama}.script.json"
        skrip.write_text(json.dumps([{"command": "file.exportPrototypeHtml", "params": {"page": nomor[h], "path": str(DESAIN / f"prototipe-{nama}.html")}}]), encoding="utf-8")
        kerja[nama] = fc("run", skrip, "--in", hasil)
    for nama, k in kerja.items():
        o, e = k.communicate()
        print(nama, k.returncode, (o or e)[-400:].strip())


if __name__ == "__main__":
    main()
