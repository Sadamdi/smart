"""10 arah tema SMART (layar Beranda mobile, data contoh). Jalankan: python buat_tema.py, hasil: tema.html."""

import pathlib

# hari, nama, penyelenggara, syarat terpenuhi, total
D = [
    (3, "Beasiswa Unggulan", "Kemendikdasmen", 4, 5),
    (9, "Australia Awards", "Pemerintah Australia", 3, 5),
    (21, "Tanoto TELADAN", "Tanoto Foundation", 5, 5),
    (34, "Djarum Plus", "Djarum Foundation", 4, 4),
]
NAV = ["Beranda", "Jelajah", "Kalender", "Asisten", "Akun"]


def seg(ok, total):
    return "<span class=seg>" + "".join(f"<i class={'on' if i < ok else 'off'}></i>" for i in range(total)) + "</span>"


def nav():
    return "<nav>" + "".join(f"<span class={'on' if i == 0 else ''}>{n}</span>" for i, n in enumerate(NAV)) + "</nav>"


def agenda():
    tgl = ["25 Des", "31 Des", "12 Jan", "25 Jan"]
    rows = "".join(
        f"<div class=r><time><b>{t.split()[0]}</b>{t.split()[1]}</time><div class=c><h3>{n}</h3><p>{o}</p><p class=m>{a} dari {b} syarat</p></div></div>"
        for t, (h, n, o, a, b) in zip(tgl, D)
    )
    return f"<header><p>Selasa, 22 Desember</p><h1>Tiga hari lagi.</h1></header><div class=tugas><h2>Unggah transkrip nilai</h2><p>Syarat terakhir Beasiswa Unggulan.</p><button>Unggah</button></div>{rows}"


def papan():
    rows = "".join(
        f"<div class=r><b>{h:02d}</b><div><h3>{n}</h3><p>{o}</p></div><em class={'ok' if a == b else 'kurang'}>{'SIAP' if a == b else f'KURANG {b - a}'}</em></div>"
        for h, n, o, a, b in D + [(48, "Bank Indonesia", "Bank Indonesia", 3, 4), (70, "Chevening", "Pemerintah Inggris", 2, 5)]
    )
    return f"<header><h1>KEBERANGKATAN BEASISWA</h1><p>22 DES 20.40</p></header><div class=kol><span>HARI</span><span>TUJUAN</span><span>STATUS</span></div>{rows}<div class=tugas>Panggilan terakhir: Beasiswa Unggulan. Transkrip belum diunggah.<button>Unggah transkrip</button></div>"


def rapor():
    rows = "".join(f"<tr><td><h3>{n}</h3><p>{o}</p></td><td>{a}/{b}</td><td class={'d' if h <= 7 else ''}>{h} hr</td></tr>" for h, n, o, a, b in D)
    return f"<header><p>Universitas Islam Negeri Maulana Malik Ibrahim</p><h1>Halo, Adam</h1><p>Teknik Informatika, semester 5</p></header><section><h2>Catatan untukmu</h2><p>Beasiswa Unggulan tinggal menunggu transkrip nilai. Pendaftaran ditutup Jumat, 25 Desember.</p><button>Unggah transkrip</button></section><table><tr><th>Beasiswa</th><th>Syarat</th><th>Sisa</th></tr>{rows}</table>"


def brutal():
    rows = "".join(f"<div class='r k{i}'><h3>{n}</h3><div><span>{h} HARI</span><span>{a}/{b} SYARAT</span></div></div>" for i, (h, n, o, a, b) in enumerate(D[1:]))
    return f"<header><h1>ADAM, KEJAR INI DULU</h1></header><div class=tugas><b>3</b><p>hari lagi</p><h2>Beasiswa Unggulan</h2><p>Kurang: transkrip nilai</p><button>UNGGAH SEKARANG</button></div>{rows}"


def majalah():
    rows = "".join(f"<div class=r><h3>{n}</h3><p>{o}, {a} dari {b} syarat</p><b>{h}</b></div>" for h, n, o, a, b in D[1:])
    return f"<header><h1>SMART</h1><p>Edisi 22 Desember</p></header><article><b class=besar>3</b><p class=ket>hari tersisa</p><h2>Beasiswa Unggulan tinggal satu berkas lagi</h2><p>Transkrip nilaimu belum ada. Empat syarat lain sudah terpenuhi.</p><button>Unggah transkrip</button></article><h4>Berikutnya</h4>{rows}"


def tiket():
    rows = "".join(f"<div class=t><div><p>{o}</p><h3>{n}</h3>{seg(a, b)}</div><aside><b>{h}</b>hari</aside></div>" for h, n, o, a, b in D)
    return f"<header><h1>Halo, Adam</h1><p>4 tiket beasiswa menunggu</p></header>{rows}<button>Unggah transkrip untuk tiket pertama</button>"


def fokus():
    rows = "".join(f"<div class=r><span>{n}</span><b>{h} hari</b></div>" for h, n, o, a, b in D[1:])
    return f"<header><p>Fokus hari ini</p></header><div class=tugas><h1>Unggah transkrip nilai</h1><p>Beasiswa Unggulan ditutup dalam</p><div class=jam><b>02</b><span>hari</span><b>14</b><span>jam</span></div><button>Pilih berkas</button></div><h4>Sesudah itu</h4>{rows}"


def ramah():
    rows = "".join(
        f"<div class=r><div class=cincin style='--p:{a / b * 100}%'><i>{a}/{b}</i></div><div><h3>{n}</h3><p>{h} hari lagi</p></div></div>" for h, n, o, a, b in D
    )
    return f"<header><h1>Hai Adam!</h1><p>Satu langkah lagi buat yang pertama.</p></header><div class=tugas><h2>Transkripmu mana?</h2><p>Unggah, lalu Beasiswa Unggulan lengkap.</p><button>Unggah transkrip</button></div>{rows}"


def swiss():
    rows = "".join(f"<div class=g><h3>{n}</h3><div class=jalur><i style='width:{max(h, 8) / 40 * 100}%'>{h} hari</i></div><p>{a}/{b} syarat</p></div>" for h, n, o, a, b in D)
    return f"<header><h1>Linimasa<br>tenggat</h1><p>22 Des sampai 31 Jan</p></header><div class=sumbu><span>Hari ini</span><span>20</span><span>40 hari</span></div>{rows}<div class=tugas><h2>Unggah transkrip</h2><p>Unggulan, sisa 3 hari.</p><button>Unggah</button></div>"


def jalan():
    langkah = [("Profil terisi", "Selesai", "s"), ("Syarat diperiksa", "4 dari 5", "s"), ("Unggah transkrip", "Langkahmu sekarang", "n"), ("Kirim pendaftaran", "Paling lambat 25 Desember", "b")]
    l = "".join(f"<li class={c}><h3>{a}</h3><p>{b}</p></li>" for a, b, c in langkah)
    rows = "".join(f"<div class=r><span>{n}</span><b>{h} hari</b></div>" for h, n, o, a, b in D[1:])
    return f"<header><p>Halo, Adam</p><h1>Beasiswa Unggulan</h1><p class=sisa>3 hari lagi</p></header><ol>{l}</ol><button>Unggah transkrip</button><h4>Jalur lain</h4>{rows}"


TEMA = [
    ("agenda", "1. Agenda", "Buku agenda, tanggal jadi tulang punggung", agenda, "Bricolage+Grotesque:opsz,wght@12..96,400;12..96,700;12..96,800"),
    ("papan", "2. Papan Keberangkatan", "Padat, gelap, seperti papan jadwal bandara", papan, "Barlow+Condensed:wght@500;600;700"),
    ("rapor", "3. Buku Akademik", "Formal kampus, serif, tabel rapi", rapor, "Source+Serif+4:opsz,wght@8..60,400;8..60,600;8..60,700"),
    ("brutal", "4. Poster Tegas", "Blok warna, garis tebal, sangat lugas", brutal, "Archivo:wght@500;700;900"),
    ("majalah", "5. Majalah", "Satu berita utama, angka besar", majalah, "Newsreader:opsz,wght@6..72,400;6..72,600;6..72,700"),
    ("tiket", "6. Tiket", "Tiap beasiswa selembar tiket dengan sobekan hari", tiket, "Outfit:wght@400;600;800"),
    ("fokus", "7. Malam Fokus", "Satu tugas, hitung mundur, sisanya diredam", fokus, "Manrope:wght@400;600;800"),
    ("ramah", "8. Teman Belajar", "Bulat, hangat, cincin kemajuan", ramah, "Nunito:wght@400;700;900"),
    ("swiss", "9. Linimasa", "Kisi Swiss, panjang batang menunjukkan sisa waktu", swiss, "Schibsted+Grotesk:wght@400;600;900"),
    ("jalan", "10. Peta Langkah", "Biru SMART, pendaftaran sebagai langkah berurutan", jalan, "Plus+Jakarta+Sans:wght@400;600;800"),
]

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{background:#d9dbe0;font-family:system-ui;padding:32px;width:2160px}
main{display:grid;grid-template-columns:repeat(5,390px);gap:44px 36px}
figure figcaption{font:700 20px system-ui;color:#111;margin-bottom:4px}
figure small{display:block;font:400 14px system-ui;color:#333;margin-bottom:10px;height:18px}
.hp{width:390px;height:800px;border-radius:30px;overflow:hidden;position:relative;padding:34px 22px 0}
h1,h2,h3,h4,p{line-height:1.25}
button{font:inherit;font-weight:700;border:0;padding:13px 20px;cursor:pointer}
nav{position:absolute;left:0;right:0;bottom:0;height:62px;display:flex;justify-content:space-around;align-items:center;font-size:12px}
.seg{display:flex;gap:4px;margin-top:8px}.seg i{width:22px;height:5px;border-radius:3px}

.agenda{background:#fbfbf8;color:#1c1b19;font-family:'Bricolage Grotesque'}
.agenda h1{font-size:46px;font-weight:800;letter-spacing:-1.5px}.agenda header p{color:#6b675f}
.agenda .tugas{border-top:3px solid #1c1b19;border-bottom:1px solid #1c1b19;padding:16px 0 18px;margin:18px 0 6px}
.agenda button{background:#d8341f;color:#fff;border-radius:6px;margin-top:12px}
.agenda .r{display:flex;gap:18px;padding:15px 0;border-bottom:1px solid #d8d5cc}.agenda time{width:48px;text-align:center;font-size:13px}.agenda time b{display:block;font-size:28px}
.agenda .r:first-of-type time b{color:#d8341f}.agenda p{font-size:13px;color:#6b675f}
.agenda nav{border-top:1px solid #1c1b19;background:#fbfbf8}.agenda nav .on{font-weight:800;color:#d8341f}

.papan{background:#111210;color:#f2efe6;font-family:'Barlow Condensed';letter-spacing:.3px}
.papan h1{font-size:27px;color:#ffb81c}.papan header p{color:#8f8d85}
.papan .kol,.papan .r{display:grid;grid-template-columns:52px 1fr 90px;gap:10px;align-items:center}
.papan .kol{color:#8f8d85;font-size:13px;margin:20px 0 6px;border-bottom:2px solid #ffb81c;padding-bottom:5px}
.papan .r{padding:11px 0;border-bottom:1px solid #2c2d29}.papan .r>b{font-size:34px;color:#ffb81c}.papan h3{font-size:21px}.papan p{color:#8f8d85}
.papan em{font-style:normal;font-weight:700;text-align:right}.papan .ok{color:#7ee08a}.papan .kurang{color:#ff8a6b}
.papan .tugas{margin-top:18px;font-size:18px}.papan button{display:block;width:100%;background:#ffb81c;color:#111;margin-top:10px}
.papan nav{background:#1b1c19;color:#8f8d85;font-size:14px}.papan nav .on{color:#ffb81c}

.rapor{background:#f4f6f1;color:#17251d;font-family:'Source Serif 4'}
.rapor header{background:#14432f;color:#f4f6f1;margin:-34px -22px 0;padding:42px 22px 22px}.rapor header h1{font-size:34px;margin:8px 0 2px}.rapor header p{font-size:13px;opacity:.85}
.rapor section{padding:20px 0;border-bottom:4px double #14432f}.rapor h2{font-size:18px;margin-bottom:6px}
.rapor button{background:#14432f;color:#fff;margin-top:12px;border-radius:3px}
.rapor table{width:100%;border-collapse:collapse;margin-top:10px}.rapor th{text-align:left;font-size:13px;font-weight:400;color:#56665c;padding:6px 0;border-bottom:1px solid #14432f}
.rapor td{padding:11px 0;border-bottom:1px solid #c9d2c8;font-size:15px}.rapor td p{font-size:12px;color:#56665c}.rapor .d{color:#a4231a;font-weight:700}
.rapor nav{background:#fff;border-top:3px solid #c9a227}.rapor nav .on{font-weight:700;color:#14432f}

.brutal{background:#ffd93b;color:#0d0d0d;font-family:Archivo}
.brutal h1{font-size:40px;font-weight:900;line-height:1;letter-spacing:-1px}
.brutal .tugas{background:#fff;border:3px solid #0d0d0d;box-shadow:7px 7px 0 #0d0d0d;padding:16px;margin:18px 0 22px}
.brutal .tugas>b{font-size:88px;font-weight:900;line-height:.9;color:#e0301e;float:left;margin-right:10px}.brutal .tugas h2{clear:both;margin-top:10px;font-size:23px}
.brutal button{width:100%;background:#0d0d0d;color:#fff;margin-top:12px;font-weight:900}
.brutal .r{border:3px solid #0d0d0d;padding:11px 14px;margin-bottom:10px;background:#fff}.brutal .k0{background:#8fd3ff}.brutal .k1{background:#b7f0a8}
.brutal .r div{display:flex;justify-content:space-between;font-weight:700;font-size:12px;margin-top:5px}
.brutal nav{background:#0d0d0d;color:#fff}.brutal nav .on{background:#ffd93b;color:#0d0d0d;padding:6px 10px;font-weight:900}

.majalah{background:#fff;color:#101418;font-family:Newsreader}
.majalah header{display:flex;justify-content:space-between;align-items:baseline;border-bottom:2px solid #101418;padding-bottom:8px}.majalah header h1{font-size:28px;letter-spacing:5px}
.majalah .besar{font-size:170px;line-height:.95;color:#1746c4;font-weight:400;display:block;margin-top:6px}.majalah .ket{font-size:18px;color:#1746c4}
.majalah h2{font-size:29px;margin:8px 0}.majalah article p{font-size:16px}.majalah button{background:none;border:2px solid #1746c4;color:#1746c4;margin-top:12px}
.majalah h4{margin:18px 0 0;font-size:15px;border-bottom:1px solid #101418;padding-bottom:4px}
.majalah .r{position:relative;padding:8px 50px 8px 0;border-bottom:1px solid #ddd}.majalah .r h3{font-size:18px}.majalah .r p{font-size:13px;color:#555}.majalah .r b{position:absolute;right:0;top:8px;font-size:28px;font-weight:400}
.majalah nav{border-top:2px solid #101418;background:#fff;font-size:14px}.majalah nav .on{font-weight:700;color:#1746c4}

.tiket{background:#0f6b66;color:#10211f;font-family:Outfit}
.tiket header{color:#fff;margin-bottom:18px}.tiket h1{font-size:34px;font-weight:800}
.tiket .t{display:flex;background:#fffdf6;border-radius:16px;margin-bottom:13px;position:relative}
.tiket .t>div{flex:1;padding:16px}.tiket .t p{font-size:12px;color:#5b6b68}.tiket h3{font-size:18px}
.tiket aside{width:92px;border-left:2px dashed #0f6b66;display:flex;flex-direction:column;align-items:center;justify-content:center;font-size:12px}.tiket aside b{font-size:32px;font-weight:800}
.tiket .t:before,.tiket .t:after{content:'';position:absolute;right:81px;width:22px;height:22px;border-radius:50%;background:#0f6b66}.tiket .t:before{top:-11px}.tiket .t:after{bottom:-11px}
.tiket .t:first-of-type{background:#ffe08a}.tiket .seg i.on{background:#0f6b66}.tiket .seg i.off{background:#c8cfc9}
.tiket button{width:100%;background:#ff6b4a;color:#1c0a05;border-radius:14px}
.tiket nav{background:#fffdf6;border-radius:24px 24px 0 0}.tiket nav .on{font-weight:800;color:#0f6b66}

.fokus{background:#161a1f;color:#e8ecef;font-family:Manrope}
.fokus header{color:#9aa4ae}.fokus .tugas{background:#20262d;border-radius:26px;padding:26px 22px;margin-top:14px}
.fokus h1{font-size:36px;font-weight:800;letter-spacing:-1px}.fokus .tugas p{color:#9aa4ae;margin-top:16px}
.fokus .jam{display:flex;align-items:baseline;gap:6px;margin:4px 0 22px}.fokus .jam b{font-size:66px;font-weight:800;color:#c6f432;font-variant-numeric:tabular-nums}.fokus .jam span{margin-right:12px;color:#9aa4ae}
.fokus button{width:100%;background:#c6f432;color:#151a05;border-radius:16px}
.fokus h4{margin:30px 0 4px;color:#9aa4ae;font-weight:600}.fokus .r{display:flex;justify-content:space-between;padding:15px 0;border-bottom:1px solid #2a313a}
.fokus nav{color:#9aa4ae;background:#161a1f}.fokus nav .on{color:#c6f432;font-weight:800}

.ramah{background:#fff6ef;color:#3b2416;font-family:Nunito}
.ramah h1{font-size:38px;font-weight:900}.ramah header p{color:#85604a}
.ramah .tugas{background:#ff8a5b;border-radius:28px;padding:20px;margin:18px 0;color:#2b1206}.ramah h2{font-size:23px;font-weight:900}
.ramah button{background:#fff;border-radius:30px;margin-top:12px;color:#2b1206}
.ramah .r{display:flex;gap:14px;align-items:center;background:#fff;border-radius:22px;padding:12px;margin-bottom:10px}
.ramah .cincin{width:52px;height:52px;border-radius:50%;background:conic-gradient(#1f9d77 var(--p),#eadfd6 0);display:grid;place-items:center;flex:none}
.ramah .cincin i{font-style:normal;font-weight:900;font-size:13px;background:#fff;width:40px;height:40px;border-radius:50%;display:grid;place-items:center}
.ramah .r p{font-size:13px;color:#85604a}
.ramah nav{background:#fff;border-radius:30px;margin:0 14px 12px;height:58px}.ramah nav .on{background:#d9f3e9;padding:7px 12px;border-radius:20px;font-weight:900;color:#11684e}

.swiss{background:#eeeeea;color:#111;font-family:'Schibsted Grotesk'}
.swiss h1{font-size:46px;font-weight:900;line-height:.95;letter-spacing:-2px}.swiss header p{margin-top:8px}
.swiss .sumbu{display:flex;justify-content:space-between;border-bottom:2px solid #111;font-size:12px;margin-top:22px;padding-bottom:4px}
.swiss .g{padding:12px 0;border-bottom:1px solid #bbb}.swiss h3{font-size:16px}.swiss .g p{font-size:12px;color:#555}
.swiss .jalur{margin:6px 0}.swiss .jalur i{display:block;font-style:normal;font-size:12px;font-weight:600;background:#111;color:#fff;padding:4px 8px;white-space:nowrap;min-width:64px}
.swiss .g:nth-of-type(3) .jalur i{background:#e1261c}
.swiss .tugas{background:#e1261c;color:#fff;padding:16px;margin-top:18px}.swiss button{background:#fff;color:#111;margin-top:10px}
.swiss nav{background:#111;color:#bbb}.swiss nav .on{color:#fff;font-weight:900}

.jalan{background:#f7f9fd;color:#051b38;font-family:'Plus Jakarta Sans'}
.jalan header{background:#123a73;color:#fff;margin:-34px -22px 0;padding:44px 22px 24px;border-radius:0 0 30px 30px}.jalan h1{font-size:30px;font-weight:800;margin:6px 0}.jalan .sisa{color:#f5b73b;font-weight:800}
.jalan ol{list-style:none;margin:24px 0 8px}.jalan li{position:relative;padding:0 0 20px 38px}
.jalan li:before{content:'';position:absolute;left:0;top:1px;width:20px;height:20px;border-radius:50%;border:3px solid #aab6cc;background:#f7f9fd;z-index:1}
.jalan li:after{content:'';position:absolute;left:9px;top:20px;bottom:0;width:3px;background:#aab6cc}.jalan li:last-child:after{display:none}
.jalan li.s:before,.jalan li.s:after{background:#225eaa;border-color:#225eaa}.jalan li.n:before{border-color:#f5b73b;background:#f5b73b}
.jalan li p{font-size:13px;color:#576676}.jalan li.n h3{font-size:19px}
.jalan button{width:100%;background:#225eaa;color:#fff;border-radius:14px}
.jalan h4{margin:22px 0 2px}.jalan .r{display:flex;justify-content:space-between;padding:10px 0;border-bottom:1px solid #d6e3ff;font-size:14px}
.jalan nav{background:#fff;border-top:1px solid #d6e3ff}.jalan nav .on{color:#225eaa;font-weight:800}
"""


def main():
    huruf = "&".join("family=" + t[4] for t in TEMA)
    isi = "".join(f"<figure><figcaption>{j}</figcaption><small>{k}</small><div class='hp {c}'>{f()}{nav()}</div></figure>" for c, j, k, f, _ in TEMA)
    html = f"<!doctype html><html lang=id><meta charset=utf-8><title>10 tema SMART (data contoh)</title><link rel=stylesheet href='https://fonts.googleapis.com/css2?{huruf}&display=swap'><style>{CSS}</style><body><main>{isi}</main>"
    pathlib.Path(__file__).with_name("tema.html").write_text(html, encoding="utf-8")


if __name__ == "__main__":
    main()
