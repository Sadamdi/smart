"""Komponen bersama desain revamp SMART: gaya Samudra (warna, ikon, ilustrasi). Data di layar adalah contoh."""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "tema"))
from buat_tema2 import ART, IKON  # noqa: E402
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "logo"))
from buat_logo import huruf, nyala  # noqa: E402
from warna import MALAM, TERANG  # noqa: E402

IKON.update({
    "atur": ("M12 8.500a3.5 3.5 0 1 1 0 7 3.5 3.5 0 0 1 0-7Z", "M12 3v3M12 18v3M3 12h3M18 12h3M5.600 5.600l2.100 2.100M16.300 16.300l2.100 2.100M18.400 5.600l-2.100 2.100M7.700 16.300l-2.100 2.100"),
    "tambah": ("", "M12 5v14M5 12h14"),
    "minus": ("", "M5 12h14"),
    "alat": ("", "M14.500 5.500a4 4 0 0 0-5 5L4 16v4h4l5.500-5.500a4 4 0 0 0 5-5l-2.800 2.800-3.200-.8-.8-3.200Z"),
    "tutup": ("", "M6 6l12 12M18 6 6 18"),
    "kunci": ("M8 11a4.500 4.500 0 1 1 0 9 4.500 4.500 0 0 1 0-9Z", "M11.200 12.300 19.500 4M16 7.500l2.500 2.500M8 15.500v.01"),
    "pensil": ("M4.500 19.500 5.500 15 16 4.500l3.500 3.500L9 18.500Z", "M13.500 7l3.500 3.500"),
    "bintang": ("M12 3.500l2.600 5.400 5.900.8-4.300 4.100 1.100 5.800L12 16.800l-5.300 2.800 1.100-5.800L3.500 9.700l5.900-.8Z", ""),
    "gedung": ("M4.500 20.500v-15h10v15Z", "M14.500 10h5v10.500h-15M8 9h3M8 12.500h3M8 16h3"),
    "grafik": ("M4 4v16h16", "M8 16v-4M12 16V8M16 16v-6"),
    "keluar": ("M5 4h8v16H5Z", "M10 12h10m-3.500-3.500L20 12l-3.500 3.500"),
    "titik": ("", "M12 5.500v.01M12 12v.01M12 18.500v.01"),
    "kirim": ("M4 12 20 4.500 15 20l-3.500-6Z", "M11.500 14 20 4.500"),
    "perisai": ("M12 3.500 19.500 6v5.500c0 4.800-3.200 7.800-7.500 9-4.300-1.200-7.500-4.200-7.500-9V6Z", "m8.500 12 2.500 2.500 4.500-4.500"),
    "kamera": ("M4 8h4l1.500-2.500h5L16 8h4v11H4Z", "M12 10.500a3 3 0 1 1 0 6 3 3 0 0 1 0-6Z"),
    "gambar": ("M4 5h16v14H4Z", "m4 16 5-5 4 4 2.500-2.500L20 17M15.500 8.500v.01"),
    "putar": ("", "M19.500 12a7.500 7.500 0 1 1-2.300-5.400M19.500 4v4h-4"),
    "kartu2": ("M7 8h13v11H7Z", "M4 15V5h12"),
    "daftar": ("", "M9 7h11M9 12h11M9 17h11M4.500 7v.01M4.500 12v.01M4.500 17v.01"),
    "luring": ("M7 3.500h10v17H7Z", "M10.500 17.500h3"),
})

VAR_TERANG, VAR_GELAP = TERANG, MALAM


def ik(n, s=22, kelas=""):
    a, g = IKON[n]
    if n == "titik":
        return f"<svg class='ik {kelas}' width={s} height={s} viewBox='0 0 24 24'>" + "".join(f"<circle cx='12' cy='{y}' r='2' fill='currentColor'/>" for y in (5, 12, 19)) + "</svg>"
    isi = (f"<path d='{a}' fill='currentColor' opacity='.18' stroke='none'/>" if a else "") + f"<path d='{a}{g}' fill='none' stroke='currentColor' stroke-width='1.7' stroke-linecap='round' stroke-linejoin='round'/>"
    return f"<svg class='ik {kelas}' width={s} height={s} viewBox='0 0 24 24'>{isi}</svg>"


def art(n, w=None):
    a = ART[n]
    return a.replace("<svg class=art", f"<svg class=art width={w} height={round(w * .75)}") if w else a


def maskot(w=120, rasa="senang", topi=None):
    # tanpa warna khusus, topi mengikuti mode terang atau gelap
    return f"<svg width={w} height={w} viewBox='0 0 200 200' style='color:var(--topi)'>{nyala(rasa, topi or 'currentColor')}</svg>"


def tulisan(w=120, warna=None):
    return f"<svg width={w} height={round(w * 130 / 430)} viewBox='0 0 430 130' style='color:var(--logo)'>{huruf(warna or 'currentColor')}</svg>"


LOGO = maskot(40)

# gambar otomatis menurut beasiswa; bila admin mengunggah gambar resmi, gambar itu yang dipakai
GAMBAR = {"BU": "buku", "AA": "pesawat", "TF": "tunas", "DJ": "bintang", "LP": "medali", "BD": "gunung", "RT": "globe", "DA": "globe", "KS": "tas"}


def thumb(b, s=56):
    """Logo penyelenggara di atas ubin putih; gambar SMART hanya dipakai bila logo tidak ada."""
    if b[0] == "TF":
        return f"<span class=thumb style='width:{s}px;height:{s}px'>{art(GAMBAR.get(b[0], 'amplop'), s - 6)}</span>"
    return f"<span class='thumb logo' style='width:{s}px;height:{s}px;color:{b[6]}'>{b[0]}</span>"


# inisial, nama, penyelenggara, sisa hari, syarat terpenuhi, total, warna
B = [
    ("BU", "Beasiswa Unggulan", "Kemendikdasmen", 3, 4, 5, "#1d6fd8"),
    ("AA", "Australia Awards", "Pemerintah Australia", 9, 3, 5, "#c2410c"),
    ("TF", "Tanoto TELADAN", "Tanoto Foundation", 21, 5, 5, "#15803d"),
    ("DJ", "Djarum Plus", "Djarum Foundation", 34, 4, 4, "#b91c1c"),
]
DN = [B[0], B[2], B[3], ("BI", "Beasiswa BI", "Bank Indonesia", 40, 3, 4, "#1d4f91")]  # contoh dalam negeri


def lg(b, s=44):
    return f"<span class=lg style='width:{s}px;height:{s}px;background:{b[6]}'>{b[0]}</span>"


def tbl(teks, ikon=None, jenis="", lebar=False):
    return f"<span class='btn {jenis} {'penuhl' if lebar else ''}'>{ik(ikon, 18) if ikon else ''}{teks}</span>"


def chips(daftar, aktif=0):
    return "<div class=cip>" + "".join(f"<span class='{'on' if i == aktif else ''}'>{t}</span>" for i, t in enumerate(daftar)) + "</div>"


def jd(t, k="Semua"):
    return f"<div class=jd><b>{t}</b><a>{k}</a></div>"


def baris(b, ekor="simpan"):
    return (f"<div class=brs>{thumb(b)}<div class=isi><b>{b[1]}</b><small>{b[2]}</small><div class=meta>{ik('jam', 14)}<span class='{'genting' if b[3] <= 7 else ''}'>{b[3]} hari</span>"
            f"{ik('cek', 14)}<span>{b[4]}/{b[5]} syarat</span></div></div>{ik(ekor, 20) if ekor else ''}</div>")


def mini(judul, ket, depan, ekor="panah", kelas=""):
    return f"<div class='mini {kelas}'>{depan}<div class=isi><b>{judul}</b><small>{ket}</small></div>{ik(ekor, 18) if ekor else ''}</div>"


def bulatik(n, kelas=""):
    return f"<span class='bi {kelas}'>{ik(n, 20)}</span>"


def saklar(on=True):
    return f"<span class='sak {'on' if on else ''}'><i></i></span>"


def kolom(label, nilai, ikon=None, petunjuk=False):
    return f"<div class=kol><small>{label}</small><div>{ik(ikon, 18) if ikon else ''}<span class='{'ph' if petunjuk else ''}'>{nilai}</span></div></div>"


def syarat():
    d = [("IPK minimal 3,25", "IPK kamu 3,62", 1), ("Semester 3 sampai 7", "Kamu semester 5", 1), ("Warga negara Indonesia", "Sesuai profil", 1), ("Transkrip nilai terbaru", "Belum diunggah", 0)]
    return "".join(f"<div class=sy><i class='{'ok' if o else 'no'}'>{ik('cek' if o else 'kurang', 16)}</i><div class=isi><b>{t}</b><small>{k}</small></div></div>" for t, k, o in d)


def kosong(gambar, judul, isi, aksi):
    return f"<div class=ksg>{art(gambar, 130)}<b>{judul}</b><small>{isi}</small>{tbl(aksi)}</div>"


CSS = """
.thumb{position:relative;display:flex;align-items:center;justify-content:center;background:var(--a3);border-radius:16px;flex:none}.thumb.logo{background:#fff;border:1px solid var(--line);font-weight:800;font-size:18px}.thumb em{position:absolute;right:-4px;bottom:-4px;font-style:normal;font-size:9px;font-weight:800;color:#fff;border-radius:7px;padding:2px 5px}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:Inter,sans-serif;background:#888}
.layar{position:relative;overflow:hidden;background:var(--bg);background-image:var(--latar);color:var(--fg);margin-bottom:20px;font-size:14px;line-height:1.35}
svg{flex:none;display:block}b{font-weight:700}small{display:block;font-size:12px;color:var(--sub)}
h1{font-size:24px;line-height:1.2}h2{font-size:19px;line-height:1.25}h3{font-size:15px;margin:18px 0 10px}
.btn{display:inline-flex;gap:8px;align-items:center;justify-content:center;background:#ffb627;background-image:linear-gradient(180deg,#ffce54 0%,#ffae2e 100%);color:#14206a;font-weight:700;border-radius:16px;padding:11px 18px;font-size:14px;white-space:nowrap}
.btn.dua{background:var(--card);background-image:none;color:var(--pri);border:1px solid var(--line)}.btn.bahaya{background:var(--errs);background-image:none;color:var(--err)}.btn.penuhl{display:flex;width:100%;height:52px}
.lg{display:flex;align-items:center;justify-content:center;border-radius:13px;color:#fff;font-weight:800;font-size:14px;flex:none}
.ava{width:44px;height:44px;border-radius:22px;background:var(--a3);display:flex;align-items:center;justify-content:center;font-weight:700;flex:none}
.bulat{width:44px;height:44px;border-radius:22px;background:var(--card);display:flex;align-items:center;justify-content:center;flex:none;box-shadow:0 2px 10px rgba(28,24,96,.07)}
.cari{display:flex;gap:10px;align-items:center;background:var(--card);border-radius:18px;padding:0 8px 0 14px;height:52px;color:var(--sub);box-shadow:0 2px 12px rgba(28,24,96,.06)}
.cari>span{flex:1}.cari i{width:36px;height:36px;border-radius:12px;background:var(--pri);background-image:var(--tombol);color:var(--onpri);display:flex;align-items:center;justify-content:center}
.hero{display:flex;align-items:center;background:var(--a3);border-radius:24px;padding:18px 10px 18px 18px;margin-top:14px}.hero>div{flex:1}.hero b{font-size:19px}.hero p{font-size:12.5px;margin:4px 0 12px}
.jd{display:flex;justify-content:space-between;align-items:center;margin:18px 0 10px}.jd b{font-size:16px}.jd a{font-size:13px;color:var(--a1);font-weight:700}
.kat{display:flex;justify-content:space-between;margin-top:16px}.kat>div{width:76px;text-align:center}.kat i{width:56px;height:56px;margin:0 auto 6px;border-radius:18px;background:var(--card);display:flex;align-items:center;justify-content:center;color:var(--a1);box-shadow:0 2px 10px rgba(28,24,96,.06)}
.brs,.mini{display:flex;gap:12px;align-items:center;background:var(--card);border-radius:18px;padding:12px;margin-bottom:10px;box-shadow:0 2px 12px rgba(28,24,96,.05)}
.isi{flex:1;min-width:0}.isi b{display:block;font-size:14px}
.meta{display:flex;gap:5px;align-items:center;margin-top:5px;font-size:12px;color:var(--sub)}.meta svg{color:var(--a1)}.meta svg~svg{margin-left:9px}.genting{color:var(--err);font-weight:700}
.bi{width:40px;height:40px;border-radius:13px;background:var(--a3);color:var(--a1);display:flex;align-items:center;justify-content:center;flex:none}.bi.ok{background:var(--oks);color:var(--ok)}.bi.er{background:var(--errs);color:var(--err)}
.cip{display:flex;gap:8px;margin:12px 0;flex-wrap:wrap}.cip span{background:var(--card);border-radius:17px;padding:8px 14px;font-size:12.5px;border:1px solid var(--line)}.cip span.on{background:var(--pri);background-image:var(--tombol);color:var(--onpri);border-color:var(--pri);font-weight:700}
.sy{display:flex;gap:12px;align-items:center;padding:10px 0;border-bottom:1px solid var(--line)}.sy i{width:28px;height:28px;border-radius:14px;display:flex;align-items:center;justify-content:center;background:var(--oks);color:var(--ok);flex:none}.sy i.no{background:var(--errs);color:var(--err)}
.sak{width:46px;height:28px;border-radius:14px;background:var(--line);display:flex;align-items:center;padding:3px;flex:none}.sak i{width:22px;height:22px;border-radius:11px;background:#fff}.sak.on{background:var(--pri);background-image:var(--tombol);justify-content:flex-end}
.kol{margin-bottom:12px}.kol>small{margin-bottom:5px}.kol>div{display:flex;gap:10px;align-items:center;background:var(--card);border:1px solid var(--line);border-radius:14px;height:48px;padding:0 14px}
.kol .ph{color:var(--sub);opacity:.7}
.ksg{text-align:center;background:var(--card);border-radius:22px;padding:18px}.ksg .art{margin:0 auto 6px}.ksg b{display:block;font-size:16px;margin-bottom:4px}.ksg small{margin-bottom:14px}
.kartu{background:var(--card);border-radius:20px;padding:16px;box-shadow:0 2px 12px rgba(28,24,96,.05)}
.prog{height:8px;border-radius:4px;background:var(--a3);overflow:hidden;margin:8px 0}.prog i{display:block;height:8px;border-radius:4px;background:var(--pri);background-image:var(--tombol)}
.angka{display:flex;gap:10px}.angka>div{flex:1;background:var(--card);border-radius:18px;padding:14px;box-shadow:0 2px 12px rgba(28,24,96,.05)}.angka svg{color:var(--a1);margin-bottom:6px}.angka b{display:block;font-size:24px}
"""
