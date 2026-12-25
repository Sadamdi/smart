"""Verifikasi lewat email: kode 6 angka atau satu tekan tautan, untuk ganti kata sandi, ganti email, hapus akun, lupa
kata sandi, dan email akun baru. Mengikuti layar yang sudah dibangun di web dan HP. Data di layar adalah contoh."""

import akses
import interaksi
import web
from akses import JARAK, KAKI, lembar, modal, tautan
from dasar import bulatik, ik, kolom, mini, tbl
from interaksi import LARUT, NAIK, TURUN, ke
from mobil import atas
from sambut import ajakan, galat, layar_auth, nyala, panel, sandi

ANGKA = "482915"
TUJUAN = "Ganti kata sandi"


def kotak(isi="", salah=False):
    """Enam kotak; kotak yang menunggu isian bertepi terang."""
    k = "".join(f"<i class='{'er' if salah else 'isi6' if n < len(isi) else 'fks6' if n == len(isi) else ''}{' jeda6' if n == 2 else ''}'>{isi[n] if n < len(isi) else ''}</i>" for n in range(6))
    return f"<b class=lbl6>Kode 6 angka</b><div class=kode6>{k}</div>"


def isi_kode(keadaan="kosong", tuju="Email dan kata sandi", judul=TUJUAN, ke_mana="ad***@contoh.ac.id"):
    pesan = {"kosong": "<small class=ps6>Berlaku 10 menit. Tidak ada di kotak masuk? Periksa folder spam.</small>", "salah": "<small class='ps6 er'>Kode salah. Periksa lagi email terakhir dari SMART</small>",
             "lanjut": f"<small class='ps6 ok'>{ik('cek', 16)} Disetujui lewat email. Kata sandi sedang diganti.</small>"}[keadaan]
    ulang = tbl("Kirim ulang kode" if keadaan == "salah" else "Kirim ulang dalam 38 detik", None, "dua", True)
    return (f"<h2>{judul}</h2><div class=srt6>{bulatik('surat')}<p>Kami mengirim email ke <b>{ke_mana}</b>. Ketik kodenya di sini, atau tekan tombol di email itu dan layar ini lanjut sendiri.</p></div>"
            + ke(kotak({"kosong": ANGKA[:2], "salah": "", "lanjut": ""}[keadaan], keadaan == "salah"), "Kode: salah" if keadaan == "kosong" else tuju, LARUT) + pesan + JARAK + ulang + ajakan("", "Batal", tuju))


def hp_kode(keadaan):
    return lambda: lembar(akses.keamanan(), isi_kode(keadaan))


def w_pengaturan():
    a = web.kartu("<p class=ket>Kode konfirmasi dikirim ke email akunmu sebelum kata sandinya diganti.</p>" + JARAK + kolom("Kata sandi lama", "••••••••") + kolom("Kata sandi baru", "••••••••••") + kolom("Ulangi kata sandi baru", "••••••••••") + ke(tbl("Ganti kata sandi"), "Verifikasi: kode", LARUT), "Ganti kata sandi")
    b = web.kartu("<p class=ket>Email saat ini: adam@contoh.ac.id (terverifikasi). Kode konfirmasi dikirim ke alamat yang baru.</p>" + JARAK + kolom("Email baru", "nama@kampus.ac.id", None, True) + kolom("Kata sandi saat ini", "Wajib diisi", None, True) + tbl("Ganti email"), "Ganti email")
    return web.kop("Pengaturan", "Tampilan, pengingat, keamanan akun, dan data pribadi") + web.kol(a, b)


def w_kode(keadaan):
    return lambda: modal(web.kerangka("umum", "Pengaturan", w_pengaturan()), isi_kode(keadaan, "Pengaturan: keamanan"), 460, 150)


# ---------- Halaman tautan dari email ----------

RINCI = f"<div class='mini datar'>{ik('perisai', 24)}<div class=isi><b>{TUJUAN}</b><small>ad***@contoh.ac.id</small><small>Diminta 25 Desember 2026 pukul 10.35</small></div></div>"
TAUTAN = {
    "Tautan: periksa": ("Benar ini kamu?", "Setujui hanya bila kamu sendiri yang memintanya.", "lirik",
                        lambda: RINCI + "<p class=ket>Kata sandi akun ini diganti dengan yang baru saja diketik di perangkat yang meminta.</p>" + JARAK + ke(tbl("Ya, ini saya", None, "", True), "Tautan: disetujui", LARUT) + "<div style='height:10px'></div>" + ke(tbl("Bukan saya", None, "dua", True), "Tautan: ditolak", LARUT)
                        + "<p class=ket style='margin-top:14px;font-size:12px'>Memilih Bukan saya membatalkan permintaan dan mengeluarkan akun dari semua perangkat.</p>"),
    "Tautan: disetujui": ("Benar ini kamu?", "Setujui hanya bila kamu sendiri yang memintanya.", "girang",
                          lambda: mini("Disetujui", "Kembali ke perangkat tempat kamu memintanya. Perubahannya lanjut sendiri di sana.", bulatik("cek", "ok"), None) + JARAK + tbl("Buka SMART", None, "", True)),
    "Tautan: ditolak": ("Benar ini kamu?", "Setujui hanya bila kamu sendiri yang memintanya.", "bingung",
                        lambda: mini("Permintaan dibatalkan", "Semua sesi akun ini sudah diakhiri. Orang yang meminta mengetahui kata sandimu, jadi segera buat kata sandi baru.", bulatik("kurang", "er"), None) + JARAK + ke(tbl("Buat kata sandi baru", None, "", True), "Lupa sandi", LARUT)),
}


def hp_tautan(n):
    judul, ket, rasa, isi = TAUTAN[n]
    return lambda: layar_auth(judul, ket, 430, nyala(150, rasa), JARAK + isi(), 150, 214)


def w_tautan(n):
    judul, ket, rasa, isi = TAUTAN[n]
    return lambda: panel(judul, ket, nyala(300, rasa)) + f"<div class=frm style='top:220px'><h1>{judul}</h1>{JARAK}{isi()}</div>"


# ---------- Lupa kata sandi: kode dan kata sandi baru di satu layar ----------

KET_LUPA = "Bila adam@kampus.ac.id terdaftar, kode 6 angka segera sampai di sana dan berlaku 30 menit. Tombol di email itu juga bisa langsung dipakai."


def isi_lupa(salah=False):
    return (f"<p class=ket>{KET_LUPA}</p>{JARAK}" + ke(kotak("" if salah else ANGKA, salah), "Lupa sandi: kode salah", LARUT) + JARAK + sandi("••••••••••", False) + (galat("Kode salah atau sudah tidak berlaku. Periksa email terakhir dari SMART, atau minta kode baru.") if salah else "")
            + ke(tbl("Simpan kata sandi", None, "", True), "Beranda", LARUT) + ajakan("", "Kirim ulang kode" if salah else "Kirim ulang dalam 38 detik", "Lupa sandi: terkirim"))


def hp_lupa(salah=False):
    return lambda: layar_auth("Periksa emailmu", "Data dan beasiswa tersimpanmu tetap ada.", 336 if salah else 350, nyala(118, "bingung" if salah else "girang"), JARAK + isi_lupa(salah), 118, 246, "Masuk")


def w_lupa(salah=False):
    return lambda: panel("Tenang, bisa diatur ulang", "Data dan beasiswa tersimpanmu tetap ada.", nyala(300, "bingung" if salah else "girang")) + f"<div class=frm style='top:150px'><h1>Lupa kata sandi</h1>{JARAK}{isi_lupa(salah)}</div>"


# ---------- Verifikasi email akun dan hapus akun ----------


def ajakan_email():
    return ke(mini("Verifikasi emailmu", "Pastikan adam@contoh.ac.id benar, supaya akunmu bisa dipulihkan bila lupa kata sandi.", bulatik("surat")), "Verifikasi email: kode", NAIK)


def hp_belum():
    s = akses.keamanan()
    i = s.index("<div class=kartu")
    return s[:i] + ajakan_email() + "<div style='height:4px'></div>" + s[i:]


def hapus():
    return lembar(interaksi.privasi(), "<h2>Hapus akun dan data?</h2><p class=ket>Profil, dokumen, percakapan, memori, dan foto dihapus dari server dan ponsel ini. Tidak dapat dikembalikan.</p>" + JARAK
                  + kolom("Ketik HAPUS untuk melanjutkan", "HAPUS") + kolom("Kata sandi", "••••••••") + ke(tbl("Hapus akun", None, "bahaya", True), "Hapus akun: kode", LARUT) + "<div style='height:10px'></div>" + ke(tbl("Batal", None, "dua", True), "Privasi", TURUN))


def hapus_kode():
    return lembar(interaksi.privasi(), isi_kode("kosong", "Privasi", "Hapus akun"))


# ---------- Email ----------

SURAT = {
    "Email: kode verifikasi": ("Ganti kata sandi di SMART", ["Masukkan kode ini di SMART untuk mengganti kata sandi, atau setujui langsung lewat tombol di bawah."], "Periksa dan setujui", "Tautan: periksa",
                               "Bukan Anda yang meminta? Tekan tombol di atas lalu pilih Bukan saya. Jangan berikan kode ini kepada siapa pun."),
    "Email: kata sandi baru": ("Buat kata sandi SMART yang baru", ["Kami menerima permintaan mengatur ulang kata sandi akun SMART Anda.", "Ketik kode ini di halaman Lupa kata sandi, atau tekan tombol di bawah untuk langsung membuat kata sandi baru."], "Buat kata sandi baru", "Kode: sandi baru",
                               "Bukan Anda yang meminta? Abaikan email ini dan jangan berikan kodenya kepada siapa pun. Kata sandi lama tetap berlaku."),
    "Email: akan diganti": ("Ada permintaan mengganti email akun SMART", ["Seseorang yang sudah masuk ke akun Anda meminta email akun ini diganti dengan alamat lain."], "Bukan saya, amankan akun", "Lupa sandi",
                            "Bila ini memang Anda, abaikan saja. Bila bukan, kata sandi baru mengakhiri semua sesi dan membatalkan permintaannya."),
}


def surat(n):
    judul, isi, label, tuju, awas = SURAT[n]
    k = "" if n == "Email: akan diganti" else f"<div class='kode k6'><small>Kode Anda</small>{ANGKA[:3]} {ANGKA[3:]}</div>"
    return lambda: f"<div class=surat><div class=merek>SMART</div><div class=badan><h2>{judul}</h2>{''.join(f'<p>{p}</p>' for p in isi)}{k}{ke(tbl(label), tuju, LARUT)}{JARAK}<p class=aws>{awas}</p><hr><small>{KAKI}</small></div></div>"


GANTI_HP = {"Lupa sandi: terkirim": hp_lupa(), "Hapus akun": hapus, "Email: kata sandi baru": surat("Email: kata sandi baru")}
GANTI_WEB = {"Lupa sandi: terkirim": w_lupa(), "Email: kata sandi baru": surat("Email: kata sandi baru")}
_SAMA = [("Email", n, surat(n)) for n in SURAT if n not in GANTI_HP]
HP = [("Verifikasi", "Verifikasi: kode", hp_kode("kosong")), ("Verifikasi", "Kode: salah", hp_kode("salah")), ("Verifikasi", "Verifikasi: disetujui dari email", hp_kode("lanjut")),
      ("Verifikasi", "Email belum terverifikasi", hp_belum), ("Verifikasi", "Verifikasi email: kode", lambda: lembar(hp_belum(), isi_kode("kosong", "Email dan kata sandi", "Verifikasi email"))), ("Verifikasi", "Hapus akun: kode", hapus_kode),
      ("Masuk", "Lupa sandi: kode salah", hp_lupa(True))] + [("Verifikasi", n, hp_tautan(n)) for n in TAUTAN] + _SAMA
WEB = [("Verifikasi", "Pengaturan: keamanan", lambda: web.kerangka("umum", "Pengaturan", w_pengaturan())), ("Verifikasi", "Verifikasi: kode", w_kode("kosong")), ("Verifikasi", "Kode: salah", w_kode("salah")), ("Verifikasi", "Verifikasi: disetujui dari email", w_kode("lanjut")),
       ("Masuk", "Lupa sandi: kode salah", w_lupa(True))] + [("Verifikasi", n, w_tautan(n)) for n in TAUTAN] + _SAMA
NAMA_HP = {"Lupa sandi: kode salah", *TAUTAN}

ALUR = [
    ("Verifikasi perubahan akun", "Kata sandi, email, dan hapus akun baru berubah setelah kode 6 angka diketik atau tautannya disetujui. Kode berlaku 10 menit, sekali pakai, mati setelah lima kali salah",
     [("Email dan kata sandi", "Isi, lalu tekan Ganti"), ("Verifikasi: kode", "Kode dikirim ke email"), ("Email: kode verifikasi", "Baca kodenya, atau tekan tombolnya"), ("Kode: salah", "Bila salah ketik"), ("Tautan: periksa", "Jalan kedua: satu tekan"), ("Tautan: disetujui", "Boleh dari perangkat lain"), ("Verifikasi: disetujui dari email", "Layar awal lanjut sendiri"), ("Tautan: ditolak", "Bukan saya: batal, semua sesi berakhir")],
     [("Pengaturan: keamanan", "Isi, lalu tekan Ganti"), ("Verifikasi: kode", "Kode dikirim ke email"), ("Email: kode verifikasi", "Baca kodenya, atau tekan tombolnya"), ("Kode: salah", "Bila salah ketik"), ("Tautan: periksa", "Jalan kedua: satu tekan"), ("Tautan: disetujui", "Boleh dari perangkat lain"), ("Verifikasi: disetujui dari email", "Layar awal lanjut sendiri"), ("Tautan: ditolak", "Bukan saya: batal, semua sesi berakhir")]),
    ("Verifikasi email dan hapus akun", "Email akun dibuktikan sebelum pengingat email atau pengajuan admin instansi. Hapus akun meminta HAPUS, kata sandi, lalu kode",
     [("Email belum terverifikasi", "Tekan Verifikasi emailmu"), ("Verifikasi email: kode", "Ketik kodenya"), ("Email dan kata sandi", "Ajakannya hilang"), ("Email: akan diganti", "Pemilik alamat lama ikut diberi tahu"), ("Hapus akun", "Ketik HAPUS dan kata sandi"), ("Hapus akun: kode", "Kode terakhir sebelum dihapus")],
     [("Email: akan diganti", "Pemilik alamat lama ikut diberi tahu")]),
]

CSS = """
.lbl6{display:block;font-size:13px;margin:0 0 8px}.kode6{display:flex;gap:8px}.kode6 i{flex:1;height:54px;border-radius:14px;border:2px solid var(--line);background:var(--card);display:flex;align-items:center;justify-content:center;font-style:normal;font-weight:700;font-size:22px;color:var(--ink)}
.kode6 .isi6{background:var(--a3)}.kode6 .fks6{border-color:var(--pri)}.kode6 .er{border-color:var(--err);background:var(--errs)}.kode6 .jeda6{margin-right:8px}
.srt6{display:flex;gap:12px;margin:12px 0 18px}.srt6 p{margin:0;font-size:13.5px;line-height:20px;color:var(--sub)}.srt6 p b{color:var(--ink)}.ps6{display:flex;gap:6px;align-items:center;margin-top:10px;font-size:13px;line-height:18px}.ps6.er{color:var(--err)}.ps6.ok{color:var(--ok)}
.surat .k6{font-size:30px;letter-spacing:5px;margin:6px 0 16px}.surat .k6 small{letter-spacing:0;font-weight:500;font-size:13px;margin-bottom:4px}.surat .aws{background:#ffefd0;color:#6b4600;border-radius:14px;padding:12px 14px;font-size:13.5px}
.pfl{border:2px solid #ffb627;color:var(--ink)!important;width:44px;height:44px;border-radius:22px;background:var(--a3);display:flex;align-items:center;justify-content:center;font-weight:700;font-size:14px}
"""
