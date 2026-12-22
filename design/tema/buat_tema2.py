"""10 tema SMART putaran kedua: Beranda dan Detail, ikon dan ilustrasi buatan sendiri, data contoh.
Jalankan: python buat_tema2.py, hasil: tema2-a.html (1 sampai 5) dan tema2-b.html (6 sampai 10)."""

import pathlib

# ---------- ikon (kisi 24). "a" = bidang isian (dipakai gaya duotone dan solid), "g" = garis ----------
IKON = {
    "rumah": ("M4 10.5 12 4l8 6.5V19a1.5 1.5 0 0 1-1.5 1.5h-13A1.5 1.5 0 0 1 4 19Z", "M9.5 20.5v-5a2.5 2.5 0 0 1 5 0v5"),
    "cari": ("M10.5 4a6.5 6.5 0 1 1 0 13 6.5 6.5 0 0 1 0-13Z", "M15.5 15.5l5 5M8 9a3 3 0 0 1 3-2"),
    "kalender": ("M5 5.5h14A1.5 1.5 0 0 1 20.500 7v12a1.5 1.5 0 0 1-1.5 1.5H5A1.5 1.5 0 0 1 3.500 19V7A1.5 1.5 0 0 1 5 5.5Z", "M3.500 10h17M8 3.500v4M16 3.500v4M8 14h3M13.500 14H16M8 17h3"),
    "obrol": ("M5 4.500h14A1.5 1.5 0 0 1 20.500 6v9a1.5 1.5 0 0 1-1.5 1.5h-7L7 20.500v-4H5A1.5 1.5 0 0 1 3.500 15V6A1.5 1.5 0 0 1 5 4.500Z", "M8 10.500h.01M12 10.500h.01M16 10.500h.01"),
    "orang": ("M12 3.500a4.2 4.2 0 1 1 0 8.4 4.2 4.2 0 0 1 0-8.4Z", "M4.500 20.500c.8-4 3.8-6 7.500-6s6.7 2 7.500 6"),
    "lonceng": ("M6 16.500v-6a6 6 0 0 1 12 0v6l1.500 2h-15Z", "M10 21a2 2 0 0 0 4 0"),
    "simpan": ("M6.500 3.500h11v17L12 16.500l-5.500 4Z", "M9.500 8h5"),
    "unggah": ("M4.500 14.500v4a2 2 0 0 0 2 2h11a2 2 0 0 0 2-2v-4Z", "M12 15V4m-4.500 4L12 3.500 16.500 8"),
    "berkas": ("M6 3.500h8l4.500 4.500v12.500H6Z", "M14 3.500V8h4.500M9 13h6M9 16.500h4"),
    "jam": ("M12 3.500a8.5 8.5 0 1 1 0 17 8.5 8.5 0 0 1 0-17Z", "M12 7.500V12l3.500 2"),
    "uang": ("M3.500 6.500h17v11h-17Z", "M12 9.500a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5ZM6.500 9.500v.01M17.500 14.500v.01"),
    "toga": ("M2.500 9 12 4.500 21.500 9 12 13.500Z", "M6.500 11v5c1.5 1.8 3.4 2.500 5.500 2.500s4-.7 5.500-2.500v-5M21.500 9v5.500"),
    "dunia": ("M12 3.500a8.5 8.5 0 1 1 0 17 8.5 8.5 0 0 1 0-17Z", "M3.500 12h17M12 3.500c5 4.500 5 12.500 0 17M12 3.500c-5 4.500-5 12.500 0 17"),
    "saring": ("M4 5h16l-6 7.500V19l-4 1.500v-8Z", ""),
    "cek": ("", "m5 12.500 4.500 4.500L19 7.500"),
    "kurang": ("", "M12 6v7m0 4v.01"),
    "balik": ("", "M15 5.500 8.500 12l6.500 6.500"),
    "panah": ("", "M5 12h14m-5.500-5.500L19 12l-5.500 5.500"),
}


def ik(n, s=22):
    a, g = IKON[n]
    return f"<svg class=ik width={s} height={s} viewBox='0 0 24 24'><path class=a d='{a}'/><path class=g d='{a}{g}'/></svg>"


# ---------- ilustrasi buatan sendiri (kisi 160 x 120), warna dari variabel tema ----------
def svg(isi):
    return f"<svg class=art viewBox='0 0 160 120'>{isi}</svg>"


ART = {
    "buku": svg("<ellipse cx=80 cy=108 rx=62 ry=6 fill='var(--a3)'/><rect x=32 y=86 width=96 height=18 rx=4 fill='var(--a1)'/><rect x=40 y=92 width=80 height=4 fill='#fff' opacity=.6 /><rect x=40 y=70 width=86 height=16 rx=4 fill='var(--a2)'/><rect x=36 y=54 width=84 height=16 rx=4 fill='var(--a3)'/><path d='M80 16 128 34 80 52 32 34Z' fill='var(--a4)'/><path d='M56 45v12c14 9 34 9 48 0V45L80 54Z' fill='var(--a4)'/><path d='M122 36v26' stroke='var(--a2)' stroke-width=3 /><circle cx=122 cy=66 r=6 fill='var(--a2)'/>"),
    "gunung": svg("<circle cx=124 cy=28 r=14 fill='var(--a2)'/><path d='M4 112 52 46l28 36 20-52 56 82Z' fill='var(--a3)'/><path d='M36 112 100 30l56 82Z' fill='var(--a1)'/><path d='M100 30 86 48l10-3 8 8 8-6 6 3Z' fill='#fff'/><path d='M100 30V8' stroke='var(--a4)' stroke-width=3 /><path d='M100 8h24l-7 7 7 7h-24Z' fill='var(--a2)'/><path d='M14 112c22-10 40-6 46-18s22-8 24-22' stroke='#fff' stroke-width=3 stroke-dasharray='4 6' fill='none'/>"),
    "pesawat": svg("<circle cx=80 cy=60 r=52 fill='var(--a3)'/><path d='M8 104C40 112 60 82 44 72s-20 28 8 24 34-18 40-30' stroke='var(--a1)' stroke-width=3 stroke-dasharray='5 6' fill='none'/><path d='M150 14 66 46l30 14 8 32Z' fill='var(--a1)'/><path d='M150 14 96 60l8 32Z' fill='var(--a4)'/><path d='M150 14 96 60 66 46Z' fill='#fff' opacity=.85 /><circle cx=30 cy=30 r=7 fill='var(--a2)'/><circle cx=136 cy=96 r=4 fill='var(--a2)'/>"),
    "kalender": svg("<rect x=30 y=22 width=100 height=88 rx=12 fill='#fff'/><path d='M30 34a12 12 0 0 1 12-12h76a12 12 0 0 1 12 12v12H30Z' fill='var(--a1)'/><path d='M52 12v20M108 12v20' stroke='var(--a4)' stroke-width=7 stroke-linecap=round /><g fill='var(--a3)'><rect x=42 y=56 width=16 height=13 rx=3 /><rect x=64 y=56 width=16 height=13 rx=3 /><rect x=86 y=56 width=16 height=13 rx=3 /><rect x=42 y=76 width=16 height=13 rx=3 /><rect x=64 y=76 width=16 height=13 rx=3 /></g><circle cx=112 cy=88 r=22 fill='var(--a2)'/><path d='m102 88 7 7 13-13' stroke='#fff' stroke-width=5 fill='none' stroke-linecap=round />"),
    "medali": svg("<path d='M52 8h22l16 40H68Z' fill='var(--a1)'/><path d='M108 8H86L70 48h22Z' fill='var(--a4)'/><circle cx=80 cy=76 r=34 fill='var(--a2)'/><circle cx=80 cy=76 r=24 fill='#fff' opacity=.55/><path d='m80 60 5 11 12 1-9 8 3 12-11-6-11 6 3-12-9-8 12-1Z' fill='var(--a4)'/><g fill='var(--a3)'><circle cx=26 cy=34 r=7 /><circle cx=138 cy=50 r=5 /><circle cx=30 cy=96 r=4 /><circle cx=132 cy=100 r=8 /></g>"),
    "amplop": svg("<path d='M24 52 80 14l56 38v56H24Z' fill='var(--a3)'/><rect x=42 y=28 width=76 height=66 rx=6 fill='#fff'/><g stroke='var(--a1)' stroke-width=4 stroke-linecap=round><path d='M54 44h52M54 56h52M54 68h30'/></g><path d='m24 52 56 38 56-38v56H24Z' fill='var(--a1)'/><path d='m24 108 44-30m68 30L92 78' stroke='#fff' stroke-width=2 opacity=.6 /><circle cx=108 cy=70 r=12 fill='var(--a2)'/>"),
    "globe": svg("<circle cx=74 cy=64 r=46 fill='var(--a1)'/><g fill='var(--a3)'><path d='M44 40c14-10 30-6 26 6s-18 6-18 18-18 4-8-24Z'/><path d='M82 72c14-6 30 0 22 14s-14 22-22 14 0-14-6-18Z'/></g><path d='M10 82c24 24 108 14 132-34' stroke='var(--a2)' stroke-width=4 fill='none' stroke-linecap=round /><path d='M110 14 140 26l-30 12-30-12Z' fill='var(--a4)'/><path d='M94 31v12c10 6 22 6 32 0V31l-16 7Z' fill='var(--a4)'/>"),
    "tunas": svg("<ellipse cx=80 cy=108 rx=58 ry=7 fill='var(--a3)'/><path d='M52 72h56l-8 36H60Z' fill='var(--a2)'/><rect x=46 y=64 width=68 height=12 rx=4 fill='var(--a4)'/><path d='M80 64V30' stroke='var(--a1)' stroke-width=5 /><path d='M80 44C60 46 46 34 46 18c22-2 34 10 34 26Z' fill='var(--a1)'/><path d='M80 34c2-20 16-28 34-26 0 18-14 28-34 26Z' fill='var(--a1)' opacity=.75 /><circle cx=128 cy=58 r=10 fill='var(--a3)'/><circle cx=30 cy=62 r=6 fill='var(--a3)'/>"),
    "tas": svg("<ellipse cx=80 cy=110 rx=56 ry=6 fill='var(--a3)'/><path d='M58 30c0-26 44-26 44 0' stroke='var(--a4)' stroke-width=7 fill='none'/><rect x=34 y=28 width=92 height=82 rx=28 fill='var(--a1)'/><rect x=50 y=66 width=60 height=34 rx=10 fill='var(--a2)'/><path d='M50 78h60' stroke='#fff' stroke-width=3 stroke-dasharray='6 5'/><circle cx=80 cy=48 r=9 fill='#fff'/>"),
    "bintang": svg("<path d='M80 8 94 46l40 2-31 26 11 39-34-22-34 22 11-39-31-26 40-2Z' fill='var(--a2)'/><circle cx=80 cy=66 r=17 fill='#fff'/><path d='m72 66 6 6 11-12' stroke='var(--a1)' stroke-width=5 fill='none' stroke-linecap=round /><g stroke='var(--a3)' stroke-width=4 stroke-linecap=round><path d='M20 22l8 8M140 22l-8 8M16 90l12-4M144 90l-12-4'/></g>"),
}

B = [("BU", "Beasiswa Unggulan", "Kemendikdasmen", 3, "4/5", "#1d6fd8"), ("AA", "Australia Awards", "Pemerintah Australia", 9, "3/5", "#c2410c"), ("TF", "Tanoto TELADAN", "Tanoto Foundation", 21, "5/5", "#15803d"), ("DJ", "Djarum Plus", "Djarum Foundation", 34, "4/4", "#b91c1c")]


def logo(b, s=44):
    return f"<span class=lg style='width:{s}px;height:{s}px;background:{b[5]}'>{b[0]}</span>"


def nav(gaya):
    isi = [("rumah", "Beranda"), ("cari", "Jelajah"), ("kalender", "Kalender"), ("obrol", "Asisten"), ("orang", "Akun")]
    return f"<nav class=n-{gaya}>" + "".join(f"<span class='{'on' if i == 0 else ''}'>{ik(n)}<small>{t}</small></span>" for i, (n, t) in enumerate(isi)) + "</nav>"


def kepala():
    return f"<div class=kepala><span class=ava>AD</span><div><small>Selamat malam</small><b>Adam Rahmadi</b></div><span class=bulat>{ik('lonceng')}</span></div>"


def cari():
    return f"<div class=cari>{ik('cari', 20)}<span>Cari beasiswa</span><i>{ik('saring', 18)}</i></div>"


def hero(art):
    return f"<div class=hero><div><b>Satu berkas lagi</b><p>Unggah transkrip untuk Beasiswa Unggulan</p><button>{ik('unggah', 18)}Unggah</button></div>{ART[art]}</div>"


def judul(t):
    return f"<div class=jd><b>{t}</b><a>Semua</a></div>"


def baris(b):
    return f"<div class=brs>{logo(b)}<div><b>{b[1]}</b><small>{b[2]}</small><em>{ik('jam', 14)}{b[3]} hari{ik('cek', 14)}{b[4]} syarat</em></div>{ik('simpan', 20)}</div>"


def kartu(b, art):
    return f"<div class=krt><div class=bn>{ART[art]}<span>{ik('simpan', 18)}</span></div><b>{b[1]}</b><small>{b[2]}</small><em>{ik('jam', 14)}{b[3]} hari lagi</em></div>"


def kategori():
    k = [("toga", "S1"), ("dunia", "Luar negeri"), ("uang", "Penuh"), ("jam", "Segera")]
    return "<div class=kat>" + "".join(f"<span><i>{ik(n, 24)}</i><small>{t}</small></span>" for n, t in k) + "</div>"


def angka():
    k = [("cek", "12", "Memenuhi"), ("simpan", "4", "Disimpan"), ("jam", "2", "Segera tutup")]
    return "<div class=ang>" + "".join(f"<span>{ik(n, 20)}<b>{v}</b><small>{t}</small></span>" for n, v, t in k) + "</div>"


def beranda(susun, art, art2):
    if susun == "spanduk":
        isi = kepala() + cari() + hero(art) + kategori() + judul("Tenggat terdekat") + baris(B[0]) + baris(B[1])
    elif susun == "geser":
        isi = kepala() + cari() + judul("Cocok untukmu") + f"<div class=geser>{kartu(B[0], art)}{kartu(B[1], art2)}</div>" + judul("Segera tutup") + baris(B[2]) + baris(B[3])
    elif susun == "ringkas":
        isi = kepala() + angka() + hero(art) + judul("Tenggat terdekat") + baris(B[0]) + baris(B[1]) + baris(B[2])
    elif susun == "lengkung":
        isi = "<div class=atas>" + kepala() + cari() + "</div>" + hero(art) + judul("Tenggat terdekat") + baris(B[0]) + baris(B[1]) + baris(B[2])
    else:  # sorot
        isi = kepala() + f"<div class=sorot>{ART[art]}<small>{B[0][2]}</small><b>{B[0][1]}</b><p>Ditutup 3 hari lagi. Kurang transkrip nilai.</p><button>{ik('unggah', 18)}Unggah transkrip</button></div>" + kategori() + judul("Berikutnya") + baris(B[1]) + baris(B[2])
    return isi


def detail(art2):
    syarat = [("IPK minimal 3,25", 1), ("Semester 3 sampai 7", 1), ("Warga negara Indonesia", 1), ("Transkrip nilai terbaru", 0)]
    fakta = [("jam", "3 hari", "Tenggat"), ("uang", "Penuh", "Pendanaan"), ("toga", "S1", "Jenjang")]
    return (
        f"<div class=puncak><span class=bulat>{ik('balik')}</span><span class=bulat>{ik('simpan')}</span>{ART[art2]}</div>"
        f"<div class=lembar><div class=jdl>{logo(B[0], 50)}<div><h2>{B[0][1]}</h2><small>{B[0][2]}</small></div></div>"
        + "<div class=fakta>" + "".join(f"<span>{ik(n, 22)}<b>{v}</b><small>{t}</small></span>" for n, v, t in fakta) + "</div>"
        + "<h3>Syarat</h3><ul>" + "".join(f"<li class={'ok' if ok else 'no'}><i>{ik('cek' if ok else 'kurang', 16)}</i>{t}</li>" for t, ok in syarat) + "</ul></div>"
        + f"<div class=dasar><span class=tny>{ik('obrol', 22)}</span><button>{ik('unggah', 18)}Unggah transkrip</button></div>"
    )


# nama, keterangan, font, susunan, gaya ikon, gaya nav, ilustrasi, ilustrasi detail, variabel
TEMA = [
    ("Samudra", "Biru SMART yang lebih segar", "Plus Jakarta Sans", "spanduk", "duo", "pil", "buku", "kalender", "bg:#f5f8ff;fg:#0b1f44;sub:#5b6b8c;card:#fff;pri:#1f5fd1;onpri:#fff;a1:#2f6fe0;a2:#ffb627;a3:#cfdfff;a4:#0b2a66;r:18px"),
    ("Toga Emas", "Navy dan emas, berkesan prestasi", "Outfit", "lengkung", "solid", "garis", "medali", "buku", "bg:#faf8f2;fg:#14213d;sub:#6b6f7b;card:#fff;pri:#14213d;onpri:#ffd166;a1:#2b4478;a2:#f4b942;a3:#f7e7bd;a4:#14213d;r:14px"),
    ("Daun", "Hijau tenang, tumbuh bertahap", "Figtree", "geser", "garis", "apung", "tunas", "gunung", "bg:#f3f8f3;fg:#11261b;sub:#597064;card:#fff;pri:#1f7a4d;onpri:#fff;a1:#2f9e68;a2:#ee9b4a;a3:#cfe9d6;a4:#14452f;r:20px"),
    ("Senja", "Jingga hangat dan ramah", "Nunito Sans", "sorot", "duo", "apung", "gunung", "pesawat", "bg:#fff7f2;fg:#3a1d12;sub:#86604f;card:#fff;pri:#e8622c;onpri:#fff;a1:#f07a45;a2:#ffc145;a3:#ffdcc7;a4:#7a2e14;r:24px"),
    ("Laut Dalam", "Gelap, tosca, nyaman malam hari", "Manrope", "ringkas", "duo", "pil", "pesawat", "globe", "bg:#0e1a1f;fg:#e9f4f3;sub:#8fa9ab;card:#17272e;pri:#2dd4bf;onpri:#04211d;a1:#2dd4bf;a2:#fbbf24;a3:#1f3c43;a4:#0f766e;r:18px"),
    ("Kertas Ceria", "Garis tinta tegas seperti komik", "Lexend", "spanduk", "garis", "garis", "tas", "bintang", "bg:#fffdf5;fg:#1d1b16;sub:#6d6759;card:#fff;pri:#ffcf33;onpri:#1d1b16;a1:#4aa3df;a2:#ff6f59;a3:#ffe9a3;a4:#1d1b16;r:14px"),
    ("Jendela Dunia", "Untuk beasiswa luar negeri", "Sora", "geser", "solid", "pil", "globe", "amplop", "bg:#f2f7fb;fg:#082032;sub:#577084;card:#fff;pri:#0b6fa4;onpri:#fff;a1:#1592c9;a2:#ff8a3d;a3:#cde9f6;a4:#06344f;r:16px"),
    ("Mint Bersih", "Putih lapang, aksen mint", "DM Sans", "ringkas", "garis", "apung", "kalender", "tunas", "bg:#ffffff;fg:#12201e;sub:#677a77;card:#f4f9f8;pri:#0f766e;onpri:#fff;a1:#14a89b;a2:#f97360;a3:#cdeee9;a4:#0b4f4a;r:22px"),
    ("Merah Bata", "Tegas, terasa kampus", "Rubik", "lengkung", "duo", "garis", "amplop", "medali", "bg:#f8f5f4;fg:#2a1517;sub:#79615f;card:#fff;pri:#a3262f;onpri:#fff;a1:#bf3a43;a2:#e8a33d;a3:#f3d9d6;a4:#5e141b;r:12px"),
    ("Langit Malam", "Biru gelap dengan kuning bintang", "Urbanist", "sorot", "solid", "pil", "bintang", "buku", "bg:#0d1430;fg:#eef1ff;sub:#9aa5cf;card:#182250;pri:#ffd34d;onpri:#1b1500;a1:#5b7cfa;a2:#ffd34d;a3:#26347a;a4:#8ea2ff;r:22px"),
]

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{background:#d5d8de;padding:30px;width:1704px;font-family:system-ui}
main{display:grid;grid-template-columns:800px 800px;gap:40px 44px}
figcaption{font:700 22px system-ui;color:#101216;margin-bottom:10px}figcaption small{font-weight:400;font-size:15px;margin-left:10px;color:#444}
.dua{display:flex;gap:20px}
.hp{width:390px;height:844px;border-radius:40px;overflow:hidden;position:relative;background:var(--bg);color:var(--fg);padding:44px 20px 0}
small{display:block;font-size:12px;color:var(--sub)}b{font-weight:700}h2{font-size:20px;line-height:1.2}h3{font-size:16px}
.ik{flex:none}.ik path{fill:none;stroke-linecap:round;stroke-linejoin:round}.ik .g{stroke:currentColor;stroke-width:1.7}
.duo .ik .a{fill:currentColor;opacity:.2}.solid .ik .a{fill:currentColor;opacity:.38}.solid .ik .g{stroke-width:2.1}
.solid .ik .a+.g{paint-order:stroke}
button{font:700 14px inherit;font-family:inherit;border:0;background:var(--pri);color:var(--onpri);border-radius:var(--r);padding:11px 16px;display:inline-flex;gap:8px;align-items:center;justify-content:center}
.kepala{display:flex;align-items:center;gap:12px}.kepala>div{flex:1}.kepala b{font-size:17px}
.ava{width:46px;height:46px;border-radius:50%;background:var(--a3);display:grid;place-items:center;font-weight:700;color:var(--fg)}
.bulat{width:44px;height:44px;border-radius:50%;background:var(--card);display:grid;place-items:center;box-shadow:0 2px 10px #0000000f}
.cari{display:flex;gap:10px;align-items:center;background:var(--card);border-radius:var(--r);padding:0 8px 0 14px;height:52px;margin-top:16px;color:var(--sub);font-size:14px;box-shadow:0 2px 12px #0000000d}
.cari span{flex:1}.cari i{width:36px;height:36px;border-radius:calc(var(--r) - 6px);background:var(--pri);color:var(--onpri);display:grid;place-items:center}
.hero{display:flex;align-items:center;background:var(--a3);border-radius:calc(var(--r) + 6px);padding:18px 8px 18px 18px;margin-top:16px}
.hero>div{flex:1}.hero b{font-size:19px}.hero p{font-size:12.5px;margin:4px 0 12px;line-height:1.4;opacity:.8}.hero .art{width:132px}
.kat{display:flex;justify-content:space-between;margin-top:18px}.kat span{width:76px;text-align:center}
.kat i{width:58px;height:58px;margin:0 auto 6px;border-radius:var(--r);background:var(--card);display:grid;place-items:center;color:var(--a1);box-shadow:0 2px 10px #0000000d}
.jd{display:flex;justify-content:space-between;align-items:center;margin:20px 0 10px}.jd b{font-size:17px}.jd a{font-size:13px;color:var(--a1);font-weight:700}
.brs{display:flex;gap:12px;align-items:center;background:var(--card);border-radius:var(--r);padding:12px;margin-bottom:10px;box-shadow:0 2px 12px #0000000b}
.brs>div{flex:1;min-width:0}.brs b{font-size:14.5px;display:block}
em{font-style:normal;font-size:12px;display:flex;gap:5px;align-items:center;margin-top:5px;color:var(--sub)}em svg{color:var(--a1)}em svg~svg{margin-left:10px}
.lg{border-radius:calc(var(--r) - 4px);display:grid;place-items:center;color:#fff;font-weight:800;font-size:14px;flex:none}
.geser{display:flex;gap:14px;width:420px}
.krt{width:232px;background:var(--card);border-radius:calc(var(--r) + 2px);padding:10px 10px 14px;flex:none;box-shadow:0 4px 16px #0000000f}
.bn{background:var(--a3);border-radius:var(--r);height:150px;position:relative;display:grid;place-items:center;margin-bottom:10px}.bn .art{width:170px}
.bn span{position:absolute;top:8px;right:8px;width:32px;height:32px;border-radius:50%;background:var(--card);display:grid;place-items:center}.krt>b{font-size:15px;display:block}
.ang{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:18px}.ang span{background:var(--card);border-radius:var(--r);padding:12px;box-shadow:0 2px 12px #0000000b}.ang svg{color:var(--a1)}.ang b{display:block;font-size:24px}
.atas{background:var(--a4);margin:-44px -20px 0;padding:44px 20px 24px;border-radius:0 0 32px 32px;color:#fff}.atas small{color:#ffffffb0}.atas .bulat{background:#ffffff22}.atas .cari{background:#fff;color:#667}.atas .ava{color:#111;background:#fff}
.sorot{background:var(--a3);border-radius:calc(var(--r) + 8px);padding:10px 20px 20px;margin-top:16px;text-align:center}.sorot .art{width:190px;display:block;margin:0 auto 4px}.sorot b{font-size:21px;display:block}.sorot p{font-size:13px;margin:6px 0 14px}.sorot button{width:100%}
nav{position:absolute;left:0;right:0;bottom:0;height:78px;background:var(--card);display:flex;justify-content:space-around;align-items:center;box-shadow:0 -4px 20px #0000000f}
nav span{display:flex;flex-direction:column;align-items:center;gap:3px;color:var(--sub);width:66px}nav small{font-size:11px;color:inherit}nav .on{color:var(--a1);font-weight:700}
.n-pil .on svg{background:var(--a3);border-radius:20px;padding:4px 14px;width:52px;height:30px}
.n-garis .on{border-top:3px solid var(--a1);padding-top:8px;margin-top:-10px}
.n-apung{left:14px;right:14px;bottom:14px;height:68px;border-radius:34px}.n-apung .on{background:var(--pri);color:var(--onpri);border-radius:24px;padding:7px 0}
.puncak{background:var(--a3);margin:-44px -20px 0;padding:44px 20px 0;height:270px;display:flex;justify-content:space-between;align-items:flex-start;position:relative}
.puncak .art{position:absolute;width:240px;left:75px;bottom:30px}.puncak .bulat{position:relative;z-index:1}
.lembar{background:var(--bg);margin:-28px -20px 0;border-radius:30px 30px 0 0;padding:22px 20px;position:relative}
.jdl{display:flex;gap:14px;align-items:center}
.fakta{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:18px 0}.fakta span{background:var(--card);border-radius:var(--r);padding:12px 8px;text-align:center;box-shadow:0 2px 12px #0000000b}.fakta svg{color:var(--a1)}.fakta b{display:block;font-size:15px}
ul{list-style:none;margin-top:10px}li{display:flex;gap:12px;align-items:center;font-size:14px;padding:11px 0;border-bottom:1px solid #8882}
li i{width:28px;height:28px;border-radius:50%;display:grid;place-items:center;background:#22a06b26;color:#1f9d64}li.no i{background:#e5484d26;color:#e5484d}li.no{font-weight:700}
.dasar{position:absolute;left:20px;right:20px;bottom:22px;display:flex;gap:12px}.dasar button{flex:1;height:54px;font-size:15px}
.tny{width:54px;height:54px;border-radius:var(--r);background:var(--card);display:grid;place-items:center;color:var(--a1);box-shadow:0 2px 12px #00000014}
.t5 li.ok i{background:#2dd4bf22}
.t5 .hero,.t10 .sorot,.t10 .hero{color:var(--fg)}
.t2 .atas{background:#14213d}.t9 .atas{background:#7d1c25}
.t6 .brs,.t6 .krt,.t6 .hero,.t6 .cari,.t6 .kat i,.t6 .fakta span,.t6 button,.t6 nav,.t6 .bulat,.t6 .tny{border:2px solid #1d1b16;box-shadow:3px 3px 0 #1d1b16}.t6 nav{box-shadow:none}
"""


def main():
    huruf = "&".join(f"family={t[2].replace(' ', '+')}:wght@400;600;700;800" for t in TEMA)
    for nama_berkas, rentang in (("tema2-a", range(0, 5)), ("tema2-b", range(5, 10))):
        isi = ""
        for i in rentang:
            n, ket, font, susun, gi, gn, art, art2, v = TEMA[i]
            gaya = ";".join("--" + x for x in v.split(";")) + f";font-family:\"{font}\""
            isi += f"<figure class=t{i + 1}><figcaption>{i + 1}. {n}<small>{ket}</small></figcaption><div class=dua><div class='hp {gi}' style='{gaya}'>{beranda(susun, art, art2)}{nav(gn)}</div><div class='hp {gi}' style='{gaya}'>{detail(art2)}</div></div></figure>"
        html = f"<!doctype html><html lang=id><meta charset=utf-8><title>Tema SMART (data contoh)</title><link rel=stylesheet href='https://fonts.googleapis.com/css2?{huruf}&display=swap'><style>{CSS}</style><body><main>{isi}</main>"
        pathlib.Path(__file__).with_name(nama_berkas + ".html").write_text(html, encoding="utf-8")


if __name__ == "__main__":
    main()
