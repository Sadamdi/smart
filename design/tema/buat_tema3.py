"""Putaran ketiga: 10 tema dengan susunan layar berbeda. Tema 1 (Samudra) dipertahankan. Data contoh.
Jalankan: python buat_tema3.py, hasil: tema3-a.html (1 sampai 5) dan tema3-b.html (6 sampai 10)."""

import pathlib

from buat_tema2 import ART, B, CSS, TEMA, beranda, detail, ik, logo, nav

SYARAT = [("IPK minimal 3,25", 1), ("Semester 3 sampai 7", 1), ("Warga negara Indonesia", 1), ("Transkrip nilai terbaru", 0)]


def daftar_syarat():
    return "<ul>" + "".join(f"<li class={'ok' if ok else 'no'}><i>{ik('cek' if ok else 'kurang', 16)}</i>{t}</li>" for t, ok in SYARAT) + "</ul>"


def atas(judul, kanan="lonceng"):
    return f"<div class=bar><h1>{judul}</h1><span class=bulat>{ik(kanan)}</span></div>"


def balik(judul=""):
    return f"<div class=bar><span class=bulat>{ik('balik')}</span><b>{judul}</b><span class=bulat>{ik('simpan')}</span></div>"


def aksi(teks="Unggah transkrip"):
    return f"<div class=dasar><span class=tny>{ik('obrol')}</span><button>{ik('unggah', 18)}{teks}</button></div>"


# ---------- 2 Toga Emas: agenda berkalender ----------
def b2():
    hari = "".join(f"<span class='{c}'><small>{h}</small><b>{t}</b><i></i></span>" for h, t, c in [("Sen", 21, ""), ("Sel", 22, ""), ("Rab", 23, "kini"), ("Kam", 24, ""), ("Jum", 25, ""), ("Sab", 26, "tanda"), ("Min", 27, "")])
    urut = "".join(f"<div class=ag><div class=tgl><b>{t}</b><small>{bl}</small></div><div class=isi>{logo(b, 36)}<div><b>{b[1]}</b><small>{ket}</small></div></div></div>" for t, bl, b, ket in [("26", "Des", B[0], "Batas unggah berkas"), ("01", "Jan", B[1], "Pendaftaran ditutup"), ("13", "Jan", B[2], "Semua syarat terpenuhi"), ("26", "Jan", B[3], "Semua syarat terpenuhi")])
    return f"<div class=kopk>{atas('Desember 2026', 'kalender')}<div class=minggu>{hari}</div></div><h3 class=sek>Agenda tenggatmu</h3>{urut}" + nav("garis")


def d2():
    return (balik("Detail") + f"<div class=piagam>{ART['medali']}<h2>{B[0][1]}</h2><small>{B[0][2]}</small></div>"
            "<div class=hitung>" + "".join(f"<span><b>{v}</b><small>{t}</small></span>" for v, t in [("03", "hari"), ("11", "jam"), ("42", "menit")]) + "</div>"
            "<h3 class=sek>Syarat</h3>" + daftar_syarat() + aksi())


# ---------- 3 Daun: kesiapan dulu ----------
def b3():
    def grup(t, ket, isi):
        return f"<div class=grup><div class=jd><b>{t}</b><small>{ket}</small></div>{isi}</div>"

    def br(b, k):
        return f"<div class=mini>{logo(b, 38)}<div><b>{b[1]}</b><small>{k}</small></div>{ik('panah', 18)}</div>"

    return (atas("Halo, Adam") + f"<div class=cincin><div class=ring><b>75%</b><small>siap</small></div><div><b>Profilmu hampir lengkap</b><small>6 dari 8 berkas sudah ada</small><button>{ik('unggah', 16)}Lengkapi</button></div></div>"
            + grup("Bisa didaftar sekarang", "2 beasiswa", br(B[2], "21 hari lagi") + br(B[3], "34 hari lagi"))
            + grup("Kurang satu langkah", "2 beasiswa", br(B[0], "Unggah transkrip, 3 hari lagi") + br(B[1], "Butuh skor IELTS, 9 hari lagi")) + nav("apung"))


def d3():
    langkah = "".join(f"<div class='cl {c}'><i>{ik('cek' if c == 'ok' else 'unggah', 18)}</i><div><b>{t}</b><small>{k}</small></div></div>" for t, k, c in [("IPK minimal 3,25", "IPK kamu 3,62", "ok"), ("Semester 3 sampai 7", "Kamu semester 5", "ok"), ("Warga negara Indonesia", "Sesuai profil", "ok"), ("Transkrip nilai terbaru", "Ketuk untuk mengunggah", "no")])
    return balik(B[0][1]) + f"<div class=tengah>{ART['tunas']}<h2>Tinggal 1 berkas</h2><small>Ditutup dalam 3 hari</small></div><div class=prog><i style='width:75%'></i></div>{langkah}" + aksi()


# ---------- 4 Senja: tumpukan kartu, geser untuk memilih ----------
def b4():
    return (atas("Untukmu", "saring") + f"<div class=tumpuk><div class='lap l2'></div><div class='lap l1'></div><div class=depan>{ART['pesawat']}<small>{B[1][2]}</small><h2>{B[1][1]}</h2><p>Kuliah S2 di Australia dengan pendanaan penuh.</p><div class=cip><span>{ik('jam', 14)}9 hari</span><span>{ik('cek', 14)}3/5 syarat</span><span>{ik('dunia', 14)}Luar negeri</span></div></div></div>"
            f"<div class=pilih><span><b style='font-size:22px;line-height:1'>&times;</b><small>Lewati</small></span><span class=besar>{ik('simpan', 30)}<small>Simpan</small></span><span>{ik('panah')}<small>Detail</small></span></div>" + nav("apung"))


def d4():
    return (f"<div class=penuh>{balik()}{ART['pesawat']}<h2>{B[1][1]}</h2><small>{B[1][2]}</small></div>"
            "<div class=tab><span class=on>Syarat</span><span>Manfaat</span><span>Berkas</span><span>Jadwal</span></div>"
            + daftar_syarat() + aksi("Siapkan berkas"))


# ---------- 5 Laut Dalam: daftar padat berkolom ----------
def b5():
    rows = B + [("LP", "LPDP Reguler", "Kementerian Keuangan", 48, "5/6", "#7c3aed"), ("BI", "Beasiswa Bank Indonesia", "Bank Indonesia", 52, "4/5", "#0e7490"), ("KS", "KIP Kuliah", "Kemendiktisaintek", 61, "3/3", "#a16207")]
    tabel = "".join(f"<div class='tr {'genting' if b[3] < 10 else ''}'>{logo(b, 34)}<div><b>{b[1]}</b><small>{b[2]}</small></div><span>{b[4]}</span><strong>{b[3]}h</strong></div>" for b in rows)
    return (atas("Jelajah", "saring") + f"<div class=cari>{ik('cari', 20)}<span>412 beasiswa terbit</span></div>"
            "<div class=cip><span class=on>Semua</span><span>S1</span><span>Luar negeri</span><span>Penuh</span></div>"
            "<div class=th><span>Nama</span><span>Syarat</span><span>Sisa</span></div>" + tabel + nav("pil"))


def d5():
    fakta = [("jam", "Tenggat", "26 Des 2026"), ("uang", "Pendanaan", "Penuh"), ("toga", "Jenjang", "S1"), ("dunia", "Lokasi", "Dalam negeri"), ("berkas", "Berkas", "4 dokumen"), ("cek", "Syarat", "4 dari 5")]
    return (balik("Detail") + f"<div class=jdl>{logo(B[0], 52)}<div><h2>{B[0][1]}</h2><small>{B[0][2]}</small></div></div><div class=petak>"
            + "".join(f"<span>{ik(n, 20)}<small>{t}</small><b>{v}</b></span>" for n, t, v in fakta) + "</div><h3 class=sek>Syarat</h3>" + daftar_syarat() + aksi())


# ---------- 6 Kertas Ceria: papan tempel ----------
def b6():
    nota = "".join(f"<div class='nota n{i}'><i class=pin></i>{ART[a]}<b>{b[1]}</b><em>{ik('jam', 14)}{b[3]} hari</em></div>" for i, (b, a) in enumerate(zip(B, ["buku", "pesawat", "tunas", "bintang"])))
    return atas("Papanmu", "cari") + "<div class=cip><span class=on>Disimpan</span><span>Disiapkan</span><span>Terkirim</span></div>" + f"<div class=papan>{nota}</div>" + nav("garis")


def d6():
    return (balik("Tiket beasiswa") + f"<div class=tiket><div class=t1>{ART['buku']}<h2>{B[0][1]}</h2><small>{B[0][2]}</small></div><div class=sobek></div>"
            "<div class=t2x><span><small>Tutup</small><b>26 Des</b></span><span><small>Dana</small><b>Penuh</b></span><span><small>Jenjang</small><b>S1</b></span></div></div>"
            + daftar_syarat() + aksi())


# ---------- 7 Jendela Dunia: jelajah menurut negara ----------
def b7():
    negara = "".join(f"<span class='{c}'><i style='background:{w}'>{k}</i><small>{n}</small></span>" for k, n, w, c in [("ID", "Indonesia", "#c1121f", ""), ("AU", "Australia", "#1d3f8f", "on"), ("JP", "Jepang", "#b8325a", ""), ("GB", "Inggris", "#40326b", ""), ("DE", "Jerman", "#333333", "")])
    pos = "".join(f"<div class=pos><div>{ART[a]}</div><b>{b[1]}</b><small>{k}</small></div>" for b, a, k in [(B[1], "globe", "S2, 9 hari lagi"), (("RT", "Research Training", "", 60, "", ""), "pesawat", "S3, 60 hari lagi")])
    return (atas("Mau kuliah di mana?", "cari") + f"<div class=peta>{ART['globe']}</div><div class=negara>{negara}</div><h3 class=sek>Australia, 38 beasiswa</h3><div class=geser>{pos}</div>" + nav("pil"))


def d7():
    return (balik("Pas keberangkatan") + f"<div class=pas><div class=rute><span><b>MLG</b><small>Malang</small></span>{ART['pesawat']}<span><b>CBR</b><small>Canberra</small></span></div><h2>{B[1][1]}</h2><small>{B[1][2]}</small>"
            "<div class=t2x><span><small>Gerbang tutup</small><b>01 Jan</b></span><span><small>Kelas</small><b>S2</b></span><span><small>Dana</small><b>Penuh</b></span></div></div>"
            "<h3 class=sek>Sebelum berangkat</h3><ul><li class=ok><i>" + ik('cek', 16) + "</i>Ijazah S1</li><li class=ok><i>" + ik('cek', 16) + "</i>Paspor berlaku</li><li class=no><i>" + ik('kurang', 16) + "</i>Skor IELTS 6,5</li></ul>" + aksi("Siapkan berkas"))


# ---------- 8 Mint Bersih: asisten sebagai beranda ----------
def b8():
    saran = "".join(f"<span>{ik(n, 22)}<b>{t}</b></span>" for n, t in [("jam", "Apa yang tutup minggu ini?"), ("cek", "Mana yang sudah bisa kudaftar?"), ("dunia", "Beasiswa S2 ke luar negeri"), ("berkas", "Periksa berkasku")])
    return (atas("", "orang") + f"<div class=sapa>{ART['kalender']}<h1>Mau cari apa, Adam?</h1></div><div class=saran>{saran}</div><div class=perlu><small>Perlu perhatian</small><div class=mini>{logo(B[0], 38)}<div><b>{B[0][1]}</b><small>3 hari lagi, kurang transkrip</small></div>{ik('panah', 18)}</div></div>"
            f"<div class=tulis><span>Tanya soal beasiswa</span><button>{ik('panah', 20)}</button></div>" + nav("garis"))


def d8():
    return (balik(B[0][1]) + "<div class=gel aku>Apa syarat Beasiswa Unggulan?</div>"
            f"<div class=gel><p>Ada 4 syarat utama. Tiga sudah kamu penuhi.</p>{daftar_syarat()}<small>Sumber: laman resmi penyelenggara</small></div>"
            "<div class=gel aku>Kapan ditutup?</div><div class=gel>26 Desember 2026, tiga hari lagi.</div>"
            f"<div class=tulis><span>Tulis pertanyaan</span><button>{ik('panah', 20)}</button></div>")


# ---------- 9 Merah Bata: majalah ----------
def b9():
    urut = "".join(f"<div class=no><strong>{i + 2}</strong><div><b>{b[1]}</b><small>{b[2]}</small></div><em>{b[3]} hari</em></div>" for i, b in enumerate(B[1:]))
    return (f"<div class=mast><h1>SMART</h1><small>Rabu, 23 Desember 2026</small></div><div class=utama>{ART['amplop']}<h2>Beasiswa Unggulan ditutup tiga hari lagi</h2><p>Kamu hanya kurang transkrip nilai.</p></div>{urut}"
            + nav("garis"))


def d9():
    return (balik() + f"<h1 class=judulbesar>{B[0][1]}</h1><small>{B[0][2]}</small><div class=gambar>{ART['medali']}</div>"
            "<p class=alinea>Bantuan biaya kuliah bagi mahasiswa berprestasi. Ditutup <b>26 Desember 2026</b>.</p><h3 class=sek>Yang harus dipenuhi</h3>" + daftar_syarat() + aksi())


# ---------- 10 Langit Malam: peta perjalanan ----------
def b10():
    titik = "".join(f"<div class='titik {c}'><i>{ik(n, 20)}</i><div><b>{t}</b><small>{k}</small></div></div>" for n, t, k, c in [("cek", "Profil lengkap", "Selesai", "ok"), ("cek", "Pilih beasiswa", "4 disimpan", "ok"), ("unggah", "Siapkan berkas", "Transkrip untuk Unggulan, 3 hari", "kini"), ("panah", "Kirim pendaftaran", "Di laman penyelenggara", ""), ("toga", "Pengumuman", "Menunggu", "")])
    return atas("Perjalananmu") + f"<div class=langit>{ART['bintang']}<div><b>Tahap 3 dari 5</b><small>Beasiswa Unggulan</small></div></div><div class=jalur>{titik}</div>" + nav("pil")


def d10():
    tahap = "<div class=tahap>" + "".join(f"<span class='{c}'></span>" for c in ["on", "on", "on", "", ""]) + "</div>"
    return (balik("Siapkan berkas") + tahap + f"<div class=tengah>{ART['buku']}<h2>{B[0][1]}</h2><small>Tahap 3 dari 5, tersisa 3 hari</small></div><div class=jatuh>{ik('unggah', 28)}<b>Letakkan transkrip di sini</b><small>PDF, paling besar 5 MB</small></div>"
            "<div class=mini>" + ik('berkas') + "<div><b>KTM.pdf</b><small>Sudah diunggah</small></div>" + ik('cek', 18) + "</div><div class=mini>" + ik('berkas') + "<div><b>Surat rekomendasi.pdf</b><small>Sudah diunggah</small></div>" + ik('cek', 18) + "</div>" + aksi("Pilih berkas"))


LAYAR = [None, (b2, d2), (b3, d3), (b4, d4), (b5, d5), (b6, d6), (b7, d7), (b8, d8), (b9, d9), (b10, d10)]

# nama, keterangan, font, gaya ikon, variabel
T = [
    ("Samudra", "dipertahankan: spanduk, kategori, daftar tenggat", "Plus Jakarta Sans", "duo", TEMA[0][8]),
    ("Toga Emas", "agenda berkalender", "Outfit", "solid", TEMA[1][8]),
    ("Daun", "kesiapan berkas lebih dulu", "Figtree", "garis", TEMA[2][8]),
    ("Senja", "tumpukan kartu, satu per satu", "Nunito Sans", "duo", TEMA[3][8]),
    ("Laut Dalam", "daftar padat berkolom", "Manrope", "duo", TEMA[4][8]),
    ("Kertas Ceria", "papan tempel dan tiket", "Lexend", "garis", TEMA[5][8]),
    ("Jendela Dunia", "jelajah menurut negara", "Sora", "solid", TEMA[6][8]),
    ("Mint Bersih", "asisten sebagai beranda", "DM Sans", "garis", TEMA[7][8]),
    ("Merah Bata", "majalah", "Rubik", "duo", TEMA[8][8]),
    ("Langit Malam", "peta perjalanan bertahap", "Urbanist", "solid", TEMA[9][8]),
]

CSS3 = """
h1{font-size:25px;line-height:1.15}.bar{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:14px}.sek{margin:18px 0 8px}
.cip{display:flex;gap:8px;margin:12px 0;flex-wrap:wrap}.cip span{display:flex;gap:5px;align-items:center;background:var(--card);border-radius:20px;padding:7px 13px;font-size:12.5px}.cip .on{background:var(--pri);color:var(--onpri);font-weight:700}
.mini{display:flex;gap:12px;align-items:center;background:var(--card);border-radius:var(--r);padding:11px;margin-bottom:8px}.mini>div{flex:1;min-width:0}.mini b{display:block;font-size:14px}
.tengah{text-align:center;margin-bottom:14px}.tengah .art{width:180px;display:block;margin:0 auto 6px}
.kopk{background:var(--a4);color:#fff;margin:-44px -20px 0;padding:44px 20px 18px;border-radius:0 0 26px 26px}.kopk .bulat{background:#ffffff1f}
.minggu{display:flex;justify-content:space-between}.minggu span{width:44px;text-align:center;border-radius:14px;padding:8px 0}.minggu small{color:#ffffffa0}.minggu b{display:block;font-size:17px}.minggu i{display:block;width:6px;height:6px;border-radius:50%;margin:4px auto 0}.minggu .kini{background:var(--a2);color:#14213d}.minggu .kini small{color:#14213d}.minggu .tanda i{background:var(--a2)}
.ag{display:flex;gap:12px;margin-bottom:12px}.tgl{width:46px;text-align:center;padding-top:8px}.tgl b{font-size:22px;display:block}.ag .isi{flex:1;display:flex;gap:10px;align-items:center;background:var(--card);border-radius:var(--r);padding:14px 12px;min-width:0}.ag .isi b{font-size:14px;display:block}
.piagam{border:2px solid var(--a2);outline:1px solid var(--a2);outline-offset:4px;border-radius:8px;text-align:center;padding:14px;background:var(--card);margin:6px 4px}.piagam .art{width:120px;display:block;margin:0 auto}
.hitung{display:flex;gap:10px;margin-top:18px}.hitung span{flex:1;background:var(--a4);color:#fff;border-radius:12px;text-align:center;padding:10px}.hitung b{font-size:28px;display:block;color:var(--a2)}.hitung small{color:#ffffffb0}
.cincin{display:flex;gap:16px;align-items:center;background:var(--a3);border-radius:24px;padding:18px}.cincin b{display:block}.cincin button{margin-top:10px;padding:8px 14px}
.ring{width:104px;height:104px;flex:none;border-radius:50%;background:radial-gradient(var(--card) 58%,transparent 60%),conic-gradient(var(--pri) 75%,#fff 0);display:flex;flex-direction:column;align-items:center;justify-content:center}.ring b{font-size:24px}
.grup .jd{margin:16px 0 8px}
.prog{height:10px;border-radius:6px;background:var(--a3);margin-bottom:16px}.prog i{display:block;height:10px;border-radius:6px;background:var(--pri)}
.cl{display:flex;gap:12px;align-items:center;padding:11px 12px;border-radius:var(--r);background:var(--card);margin-bottom:8px}.cl>i{width:36px;height:36px;border-radius:50%;display:grid;place-items:center;background:var(--pri);color:var(--onpri)}.cl b{display:block;font-size:14px}.cl.no{border:2px dashed var(--a2)}.cl.no>i{background:var(--a2)}
.tumpuk{position:relative;height:520px}.lap{position:absolute;left:26px;right:26px;top:0;height:470px;border-radius:30px;background:var(--a3)}.l1{left:13px;right:13px;top:12px;background:var(--a2)}.depan{position:absolute;left:0;right:0;top:26px;bottom:0;background:var(--card);border-radius:30px;padding:20px;box-shadow:0 14px 30px #00000022}.depan .art{width:100%;height:220px;background:var(--a3);border-radius:22px;margin-bottom:14px}.depan h2{font-size:26px}.depan p{font-size:13.5px;margin-top:6px}.depan .cip span{background:var(--bg)}
.pilih{display:flex;justify-content:center;gap:30px;align-items:center;margin-top:16px;text-align:center}.pilih span{width:60px;height:60px;border-radius:50%;background:var(--card);display:flex;flex-direction:column;align-items:center;justify-content:center;box-shadow:0 4px 14px #00000018}.pilih small{font-size:10px;color:inherit}.pilih .besar{width:78px;height:78px;background:var(--pri);color:var(--onpri)}
.penuh{background:var(--a3);margin:-44px -20px 0;padding:44px 20px 20px;text-align:center;border-radius:0 0 40px 40px}.penuh .bar{text-align:left}.penuh .art{width:230px;display:block;margin:0 auto}
.tab{display:flex;justify-content:space-between;margin:16px 0 4px;border-bottom:2px solid #8883}.tab span{padding:8px 6px;font-size:14px;color:var(--sub)}.tab .on{color:var(--fg);font-weight:700;border-bottom:3px solid var(--pri);margin-bottom:-2px}
.th{display:flex;font-size:12px;color:var(--sub);gap:14px;padding:0 4px 6px;border-bottom:1px solid #8884}.th span:first-child{flex:1}
.tr{display:flex;gap:10px;align-items:center;padding:11px 4px;border-bottom:1px solid #8883}.tr>div{flex:1;min-width:0}.tr b{display:block;font-size:13.5px}.tr span{font-size:13px}.tr strong{width:40px;text-align:right;color:var(--a1)}.tr.genting strong{color:var(--a2)}
.petak{display:grid;grid-template-columns:1fr 1fr;gap:1px;background:#8883;margin-top:16px;border-radius:14px;overflow:hidden}.petak span{background:var(--card);padding:12px}.petak svg{color:var(--a1)}.petak b{font-size:14px}
.papan{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:8px}.nota{border:2px solid #1d1b16;box-shadow:4px 4px 0 #1d1b16;border-radius:6px;padding:16px 10px 12px;position:relative;background:#fff}.nota .art{width:100%;height:110px}.nota b{display:block;font-size:14px;min-height:38px}.pin{position:absolute;top:-9px;left:50%;width:18px;height:18px;border-radius:50%;background:var(--a2);border:2px solid #1d1b16}.n0{background:#ffe9a3;transform:rotate(-2.500deg)}.n1{background:#d4ecfb;transform:rotate(2deg)}.n2{background:#dcf3dd;transform:rotate(1.500deg)}.n3{background:#ffdcd5;transform:rotate(-1.800deg)}
.tiket,.pas{background:var(--card);border-radius:18px;text-align:center;padding:14px 14px 4px}.tiket{border:2px solid #1d1b16}.tiket .art{width:130px}.sobek{border-top:3px dashed #8886;margin:12px -14px}.t2x{display:flex;justify-content:space-around;padding:6px 0 10px;margin-top:6px}.t2x b{font-size:17px}
.pas{border-top:12px solid var(--pri);box-shadow:0 8px 24px #00000018}.rute{display:flex;align-items:center;justify-content:space-between}.rute b{font-size:30px;display:block}.rute .art{width:120px}
.peta{text-align:center}.peta .art{width:230px}.negara{display:flex;justify-content:space-between;margin-top:6px;text-align:center}.negara i{width:52px;height:52px;border-radius:50%;display:grid;place-items:center;color:#fff;font-style:normal;font-weight:700;margin:0 auto 4px}.negara .on i{outline:3px solid var(--a2);outline-offset:3px}
.pos{width:220px;flex:none;background:var(--card);border-radius:16px;padding:8px 8px 12px;border:1px solid #8883}.pos>div{background:var(--a3);border-radius:10px;text-align:center}.pos .art{width:130px}.pos b{display:block;margin-top:8px}
.sapa{text-align:center;margin-top:-20px}.sapa .art{width:150px}.saran{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:14px 0}.saran span{background:var(--card);border-radius:20px;padding:14px;min-height:96px;display:flex;flex-direction:column;justify-content:space-between;gap:10px}.saran svg{color:var(--a1)}.saran b{font-size:13px;line-height:1.35}
.tulis{position:absolute;left:20px;right:20px;bottom:92px;height:58px;border-radius:30px;background:var(--card);display:flex;align-items:center;padding:0 6px 0 20px;color:var(--sub);border:1.500px solid var(--a1)}.tulis span{flex:1;font-size:14px}.tulis button{width:46px;height:46px;border-radius:50%;padding:0}
.gel{background:var(--card);border-radius:20px 20px 20px 4px;padding:12px 14px;margin-bottom:10px;font-size:14px;max-width:310px}.gel.aku{background:var(--pri);color:var(--onpri);margin-left:auto;border-radius:20px 20px 4px 20px;width:fit-content}.gel li{padding:7px 0;font-size:13px}
.d .gel~.tulis{bottom:22px}
.mast{border-bottom:5px solid var(--pri);padding-bottom:8px;display:flex;justify-content:space-between;align-items:flex-end}.mast h1{font-size:38px;letter-spacing:-1px;color:var(--pri)}
.utama{padding:12px 0;border-bottom:1px solid var(--fg)}.utama .art{width:100%;height:200px;background:var(--a3)}.utama h2{font-size:27px;margin:10px 0 4px}.utama p{font-size:14px}
.no{display:flex;gap:14px;align-items:center;padding:12px 0;border-bottom:1px solid #8884}.no strong{font-size:34px;color:var(--pri);width:26px}.no>div{flex:1}.no em{margin:0}
li.no{gap:12px;padding:11px 0}
.judulbesar{font-size:36px;color:var(--pri)}.gambar{background:var(--a3);text-align:center;margin:14px -20px}.gambar .art{width:220px}.alinea{font-size:15px;line-height:1.55}
.langit{display:flex;gap:12px;align-items:center;background:var(--card);border-radius:22px;padding:12px}.langit .art{width:100px}.langit b{display:block;font-size:19px}
.jalur{margin-top:20px;position:relative}.jalur:before{content:"";position:absolute;left:23px;top:20px;bottom:30px;border-left:3px dashed var(--a1)}.titik{display:flex;gap:16px;align-items:center;margin-bottom:26px;position:relative}.titik>i{width:48px;height:48px;border-radius:50%;background:var(--card);display:grid;place-items:center;border:2px solid var(--a1)}.titik b{display:block}.titik.ok>i{background:var(--a1);color:#fff}.titik.kini>i{background:var(--a2);border-color:var(--a2);color:#1b1500;outline:6px solid #ffd34d33}
.tahap{display:flex;gap:6px;margin-bottom:14px}.tahap span{flex:1;height:8px;border-radius:4px;background:var(--card)}.tahap .on{background:var(--a2)}
.jatuh{border:2px dashed var(--a1);border-radius:22px;text-align:center;padding:20px;margin-bottom:12px}.jatuh b{display:block}
"""


def hp(isi, gi, gaya, extra=""):
    return f"<div class='hp {gi} {extra}' style='{gaya}'>{isi}</div>"


def main():
    huruf = "&".join(f"family={t[2].replace(' ', '+')}:wght@400;600;700;800" for t in T)
    for nama_berkas, rentang in (("tema3-a", range(0, 5)), ("tema3-b", range(5, 10))):
        isi = ""
        for i in rentang:
            n, ket, font, gi, v = T[i]
            gaya = ";".join("--" + x for x in v.split(";")) + f";font-family:\"{font}\""
            if i == 0:
                kiri, kanan = beranda("spanduk", "buku", "kalender") + nav("pil"), detail("kalender")
            else:
                kiri, kanan = LAYAR[i][0](), LAYAR[i][1]()
            isi += f"<figure class=t{i + 1}><figcaption>{i + 1}. {n}<small>{ket}</small></figcaption><div class=dua>{hp(kiri, gi, gaya)}{hp(kanan, gi, gaya, 'd')}</div></figure>"
        # aturan garis tebal tema 6 lama tidak dipakai untuk susunan baru selain tombol dan kartu
        html = f"<!doctype html><html lang=id><meta charset=utf-8><title>Tema SMART (data contoh)</title><link rel=stylesheet href='https://fonts.googleapis.com/css2?{huruf}&display=swap'><style>{CSS}{CSS3}</style><body><main>{isi}</main>"
        pathlib.Path(__file__).with_name(nama_berkas + ".html").write_text(html, encoding="utf-8")


if __name__ == "__main__":
    main()
