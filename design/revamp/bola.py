"""Bola dunia contoh untuk halaman Jelajah luar negeri. Cara menghitungnya sama dengan aplikasi (proyeksi ortografik)."""

import json
import math
import pathlib

_D = json.loads((pathlib.Path(__file__).resolve().parents[2] / "apps/web/public/peta/dunia.json").read_text(encoding="utf-8"))
PUSAT = _D["pusat"]
R = math.pi / 180


def titik(lon, lat, lon0, lat0):
    a, b, c = (lon - lon0) * R, lat * R, lat0 * R
    return math.cos(b) * math.sin(a), math.cos(c) * math.sin(b) - math.sin(c) * math.cos(b) * math.cos(a), math.sin(c) * math.sin(b) + math.cos(c) * math.cos(b) * math.cos(a)


def _jalur(q, lon0, lat0, r, m):
    t = [titik(q[i] / 10, q[i + 1] / 10, lon0, lat0) for i in range(0, len(q), 2)]
    if all(z < 0 for _, _, z in t):
        return ""
    d = []
    for x, y, z in t:
        if z < 0:
            n = math.hypot(x, y) or 1
            x, y = x / n, y / n
        s = f"{m + x * r:.1f} {m - y * r:.1f}"
        if not d or d[-1] != s:
            d.append(s)
    return "M" + "L".join(d) + "Z" if len(d) > 2 else ""


def _lapis(d, warna, opasitas=1, gaya="fill"):
    isi = f"fill='currentColor' opacity='{opasitas}'" if gaya == "fill" else f"fill='none' stroke='currentColor' stroke-width='{gaya}' opacity='{opasitas}' stroke-linecap='round'"
    return f"<g style='color:{warna}'><path d='{d}' {isi}/></g>"


def bola(ukuran, lon0, lat0, berdata, pin=(), sorot=None, busur=None):
    """berdata: kode negara yang punya beasiswa. pin: (kode, teks). busur: (dari, ke)."""
    m, r = ukuran / 2, ukuran / 2 - 6
    j = {"": "", "ada": "", "sorot": ""}
    for k, P in _D["bentuk"].items():
        j["sorot" if k == sorot else "ada" if k in berdata else ""] += "".join(_jalur(q, lon0, lat0, r, m) for q in P)
    ling = lambda rr: f"M{m - rr} {m}a{rr} {rr} 0 1 0 {2 * rr} 0a{rr} {rr} 0 1 0 {-2 * rr} 0Z"  # noqa: E731
    s = _lapis(ling(r + 5), "var(--pri)", .12) + _lapis(ling(r), "var(--laut)") + _lapis(j[""], "var(--darat)") + _lapis(j["ada"], "var(--pri)") + (_lapis(j["sorot"], "var(--a2)") if j["sorot"] else "")
    if busur:
        a, b = [[v / 10 for v in PUSAT[k]] for k in busur]
        v = lambda p: (math.cos(p[1] * R) * math.cos(p[0] * R), math.cos(p[1] * R) * math.sin(p[0] * R), math.sin(p[1] * R))  # noqa: E731
        va, vb = v(a), v(b)
        w = math.acos(sum(x * y for x, y in zip(va, vb)))
        d = []
        for i in range(25):
            t = i / 24
            c = [(math.sin((1 - t) * w) * x + math.sin(t * w) * y) / math.sin(w) for x, y in zip(va, vb)]
            x, y, _ = titik(math.atan2(c[1], c[0]) / R, math.asin(max(-1, min(1, c[2]))) / R, lon0, lat0)
            h = 1 + .22 * math.sin(math.pi * t)
            d.append(f"{m + x * r * h:.1f} {m - y * r * h:.1f}")
        s += _lapis("M" + "L".join(d), "var(--a2)", 1, "3")
    p = ""
    for k, teks in pin:
        x, y, z = titik(*[v / 10 for v in PUSAT[k]], lon0, lat0)
        if z > .1:
            p += f"<b class=pin style='left:{m + x * r - 14:.0f}px;top:{m - y * r - 14:.0f}px'>{teks}</b>"
    return f"<div class=bola style='width:{ukuran}px;height:{ukuran}px'><svg width={ukuran} height={ukuran} viewBox='0 0 {ukuran} {ukuran}'>{s}</svg>{p}</div>"
