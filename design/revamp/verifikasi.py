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


PENGANTAR = {TUJUAN: "Sesudah kodenya benar, kamu langsung bisa membuat kata sandi baru. ", "Ganti email": "Demi keamanan, kode dikirim ke email lamamu dulu. Sesudah itu kamu bisa menulis email baru. ", "Konfirmasi email baru": "Satu langkah lagi: pastikan alamat barunya benar. "}


def isi_kode(keadaan="kosong", tuju="Ganti kata sandi: formulir", judul=TUJUAN, ke_mana="ad***@contoh.ac.id", batal="Email dan kata sandi", teks_batal="Batal"):
    pesan = {"kosong": "<small class=ps6>Berlaku 10 menit. Tidak ada di kotak masuk? Periksa folder spam.</small>", "salah": "<small class='ps6 er'>Kode salah. Periksa lagi email terakhir dari SMART</small>",
             "lanjut": f"<small class='ps6 ok'>{ik('cek', 16)} Disetujui lewat email. Formulirnya dibuka.</small>"}[keadaan]
    ulang = tbl("Kirim ulang kode" if keadaan == "salah" else "Kirim ulang dalam 38 detik", None, "dua", True)
    return (f"<h2>{judul}</h2><div class=srt6>{bulatik('surat')}<p>{PENGANTAR.get(judul, "")}Ketik kode yang dikirim ke <b>{ke_mana}</b>, atau tekan tombol di email itu dan layar ini lanjut sendiri.</p></div>"
            + ke(kotak({"kosong": ANGKA[:2], "salah": "", "lanjut": ""}[keadaan], keadaan == "salah"), tuju, LARUT) + pesan + JARAK + ulang + ajakan("", teks_batal, batal))


def hp_kode(keadaan):
    return lambda: lembar(akses.keamanan(), isi_kode(keadaan))


def isi_sandi_baru(tuju):
    return f"<h2>{TUJUAN}</h2>{JARAK}" + kolom("Kata sandi baru", "••••••••••") + kolom("Ulangi kata sandi baru", "••••••••••") + ke(tbl("Simpan kata sandi baru", None, "", True), tuju, LARUT)


def isi_email_baru(tuju, belum=False):
    return ("<h2>Ganti email</h2>" + (f"<p class=ket>adam@contoh.ac.id belum pernah diverifikasi, jadi buktikan dengan kata sandi akunmu.</p>" if belum else "") + JARAK + kolom("Email baru", "adam.baru@contoh.ac.id")
            + (kolom("Kata sandi akun", "••••••••") if belum else "") + "<p class=ket>Kode terakhir dikirim ke alamat baru ini.</p>" + JARAK + ke(tbl("Lanjut", None, "", True), tuju, LARUT))


# Nama layar: (isi lembar). Dipakai HP dan web dengan halaman belakang masing-masing.
def langkah(akun):
    return {
        "Ganti kata sandi: formulir": lambda: isi_sandi_baru(akun),
        "Ganti email: kode email lama": lambda: isi_kode("kosong", "Ganti email: alamat baru", "Ganti email", batal=akun),
        "Ganti email: alamat baru": lambda: isi_email_baru("Ganti email: kode email baru"),
        "Ganti email: kode email baru": lambda: isi_kode("kosong", akun, "Konfirmasi email baru", "ad***@contoh.ac.id", akun),
        "Ganti email: email lama belum terbukti": lambda: isi_email_baru("Ganti email: kode email baru", True),
    }


def w_pengaturan():
    a = web.kartu("<p class=ket><b>adam@contoh.ac.id</b> <span class='lnc ok'>Terverifikasi</span></p><p class=ket>Kode dikirim ke email ini dulu, lalu kamu menulis email yang baru.</p>" + JARAK + ke(tbl("Ganti email"), "Ganti email: kode email lama", LARUT), "Ganti email")
    b = web.kartu("<p class=ket>Kode dikirim ke <b>adam@contoh.ac.id</b>. Sesudah itu kamu membuat kata sandi baru.</p>" + JARAK + ke(tbl("Ganti kata sandi"), "Verifikasi: kode", LARUT), "Ganti kata sandi")
    return web.kop("Pengaturan", "Tampilan, pengingat, keamanan akun, dan data pribadi") + web.kol(a, b)


def w_lembar(isi):
    return lambda: modal(web.kerangka("umum", "Pengaturan", w_pengaturan()), isi(), 460, 150)


def w_kode(keadaan):
    return lambda: modal(web.kerangka("umum", "Pengaturan", w_pengaturan()), isi_kode(keadaan, batal="Pengaturan: keamanan"), 460, 150)


# ---------- Halaman tautan dari email ----------

RINCI = f"<div class='mini datar'>{ik('perisai', 24)}<div class=isi><b>{TUJUAN}</b><small>ad***@contoh.ac.id</small><small>Diminta 25 Desember 2026 pukul 10.35</small></div></div>"
TAUTAN = {
    "Tautan: periksa": ("Benar ini kamu?", "Setujui hanya bila kamu sendiri yang memintanya.", "lirik",
                        lambda: RINCI + "<p class=ket>Perangkat yang meminta bisa membuat kata sandi baru untuk akun ini.</p>" + JARAK + ke(tbl("Ya, ini saya", None, "", True), "Tautan: disetujui", LARUT) + "<div style='height:10px'></div>" + ke(tbl("Bukan saya", None, "dua", True), "Tautan: ditolak", LARUT)
                        + "<p class=ket style='margin-top:14px;font-size:12px'>Memilih Bukan saya membatalkan permintaan dan mengeluarkan akun dari semua perangkat.</p>"),
    "Tautan: disetujui": ("Benar ini kamu?", "Setujui hanya bila kamu sendiri yang memintanya.", "girang",
                          lambda: mini("Disetujui", "Kembali ke perangkat tempat kamu memintanya. Layarnya lanjut sendiri di sana.", bulatik("cek", "ok"), None) + JARAK + tbl("Buka SMART", None, "", True)),
    "Tautan: ditolak": ("Benar ini kamu?", "Setujui hanya bila kamu sendiri yang memintanya.", "bingung",
                        lambda: mini("Permintaan dibatalkan", "Semua sesi akun ini sudah diakhiri. Ada yang sempat masuk ke akunmu, jadi segera buat kata sandi baru.", bulatik("kurang", "er"), None) + JARAK + ke(tbl("Buat kata sandi baru", None, "", True), "Lupa sandi", LARUT)),
}


def hp_tautan(n):
    judul, ket, rasa, isi = TAUTAN[n]
    return lambda: layar_auth(judul, ket, 430, nyala(150, rasa), JARAK + isi(), 150, 214)


def w_tautan(n):
    judul, ket, rasa, isi = TAUTAN[n]
    return lambda: panel(judul, ket, nyala(300, rasa)) + f"<div class=frm style='top:220px'><h1>{judul}</h1>{JARAK}{isi()}</div>"


# ---------- Lupa kata sandi: kode dulu, lalu kata sandi baru ----------

KET_LUPA = "Bila adam@kampus.ac.id terdaftar, kode 6 angka segera sampai di sana. Ketik kodenya, atau tekan tombol di email itu untuk langsung membuat kata sandi baru."


def isi_lupa(salah=False):
    return (f"<p class=ket>{KET_LUPA}</p>{JARAK}" + ke(kotak("" if salah else ANGKA[:2], salah), "Lupa sandi: sandi baru", LARUT) + (galat("Kode salah atau sudah tidak berlaku. Periksa email terakhir dari SMART, atau minta kode baru.") if salah else "<small class=ps6>Berlaku 30 menit. Tidak ada di kotak masuk? Periksa folder spam.</small>")
            + ajakan("", "Kirim ulang kode" if salah else "Kirim ulang dalam 38 detik", "Lupa sandi: terkirim"))


def isi_sandi_lupa():
    return "<p class=ket>Kodenya benar. Buat kata sandi baru untuk adam@kampus.ac.id.</p>" + JARAK + sandi("••••••••••", False) + ke(tbl("Simpan kata sandi", None, "", True), "Beranda", LARUT)


def hp_lupa(salah=False):
    return lambda: layar_auth("Periksa emailmu", "Data dan beasiswa tersimpanmu tetap ada.", 430, nyala(150, "bingung" if salah else "girang"), JARAK + isi_lupa(salah), 150, 214, "Masuk")


def hp_sandi_lupa():
    return layar_auth("Buat kata sandi baru", "Data dan beasiswa tersimpanmu tetap ada.", 500, nyala(170, "tutup"), JARAK + isi_sandi_lupa(), 170, 250, "Masuk")


def w_lupa(isi, rasa="girang"):
    return lambda: panel("Tenang, bisa diatur ulang", "Data dan beasiswa tersimpanmu tetap ada.", nyala(300, rasa)) + f"<div class=frm style='top:190px'><h1>Lupa kata sandi</h1>{JARAK}{isi()}</div>"


# ---------- Sesudah mendaftar: verifikasi disarankan, boleh nanti ----------

KET_AWAL = "Verifikasi emailmu supaya akun bisa dipulihkan. Boleh juga nanti."
isi_awal = lambda: isi_kode("kosong", "Beranda", "", batal="Beranda", teks_batal="Nanti saja").replace("<h2></h2>", "")
hp_awal = lambda: layar_auth("Akunmu sudah jadi", KET_AWAL, 430, nyala(150, "girang"), isi_awal(), 150, 214)
w_awal = lambda: panel("Akunmu sudah jadi", KET_AWAL, nyala(300, "girang")) + f"<div class=frm style='top:190px'><h1>Akunmu sudah jadi</h1><p class=ket>{KET_AWAL}</p>{isi_awal()}</div>"


# ---------- Verifikasi email akun dan hapus akun ----------


def ajakan_email():
    return ke(mini("Verifikasi emailmu", "Pastikan adam@contoh.ac.id benar, supaya akunmu bisa dipulihkan bila lupa kata sandi.", bulatik("surat")), "Verifikasi email: kode", NAIK)


def hp_belum():
    s = akses.keamanan().replace("<span class='lnc ok'>Terverifikasi</span>", "").replace("Kode dikirim ke email ini dulu, lalu kamu menulis email yang baru.", "Tulis email yang baru, lalu buktikan dengan kode yang dikirim ke sana.")
    i = s.index("<div class=kartu")
    return s[:i] + ajakan_email() + "<div style='height:4px'></div>" + s[i:]


def hapus():
    return lembar(interaksi.privasi(), "<h2>Hapus akun dan data?</h2><p class=ket>Profil, dokumen, percakapan, memori, dan foto dihapus dari server dan ponsel ini. Tidak dapat dikembalikan.</p>" + JARAK
                  + kolom("Ketik HAPUS untuk melanjutkan", "HAPUS") + ke(tbl("Hapus akun", None, "bahaya", True), "Hapus akun: kode", LARUT) + "<div style='height:10px'></div>" + ke(tbl("Batal", None, "dua", True), "Privasi", TURUN))


def hapus_kode():
    return lembar(interaksi.privasi(), isi_kode("kosong", "Masuk", "Hapus akun", batal="Privasi"))


# ---------- Email ----------

SURAT = {
    "Email: kode verifikasi": ("Ganti kata sandi di SMART", ["Masukkan kode ini di SMART untuk membuka formulir kata sandi baru, atau setujui langsung lewat tombol di bawah."], "Periksa dan setujui", "Tautan: periksa",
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
GANTI_WEB = {"Lupa sandi: terkirim": w_lupa(isi_lupa), "Email: kata sandi baru": surat("Email: kata sandi baru")}
_SAMA = [("Email", n, surat(n)) for n in SURAT if n not in GANTI_HP]
HP = [("Verifikasi", "Verifikasi: kode", hp_kode("kosong")), ("Verifikasi", "Kode: salah", hp_kode("salah")), ("Verifikasi", "Verifikasi: disetujui dari email", hp_kode("lanjut")),
      ("Verifikasi", "Email belum terverifikasi", hp_belum), ("Verifikasi", "Verifikasi email: kode", lambda: lembar(hp_belum(), isi_kode("kosong", "Email dan kata sandi", "Verifikasi email"))), ("Verifikasi", "Hapus akun: kode", hapus_kode),
      ("Masuk", "Lupa sandi: kode salah", hp_lupa(True)), ("Masuk", "Lupa sandi: sandi baru", hp_sandi_lupa), ("Masuk", "Sesudah mendaftar", hp_awal)] + [("Verifikasi", n, (lambda n, f: lambda: lembar(hp_belum() if "belum" in n else akses.keamanan(), f()))(n, f)) for n, f in langkah("Email dan kata sandi").items()] + [("Verifikasi", n, hp_tautan(n)) for n in TAUTAN] + _SAMA
WEB = [("Verifikasi", "Pengaturan: keamanan", lambda: web.kerangka("umum", "Pengaturan", w_pengaturan())), ("Verifikasi", "Verifikasi: kode", w_kode("kosong")), ("Verifikasi", "Kode: salah", w_kode("salah")), ("Verifikasi", "Verifikasi: disetujui dari email", w_kode("lanjut")),
       ("Masuk", "Lupa sandi: kode salah", w_lupa(lambda: isi_lupa(True), "bingung")), ("Masuk", "Lupa sandi: sandi baru", w_lupa(isi_sandi_lupa, "tutup")), ("Masuk", "Sesudah mendaftar", w_awal)] + [("Verifikasi", n, w_lembar(f)) for n, f in langkah("Pengaturan: keamanan").items()] + [("Verifikasi", n, w_tautan(n)) for n in TAUTAN] + _SAMA
NAMA_HP = {"Lupa sandi: kode salah", "Lupa sandi: sandi baru", "Sesudah mendaftar", *TAUTAN}

def _alur_ubah(awal):
    return [(awal, "Tekan Ganti kata sandi"), ("Verifikasi: kode", "Kode dikirim ke email akun"), ("Email: kode verifikasi", "Baca kodenya, atau tekan tombolnya"), ("Kode: salah", "Bila salah ketik"), ("Ganti kata sandi: formulir", "Baru terbuka sesudah kode benar"), ("Tautan: periksa", "Jalan kedua: satu tekan"),
            ("Tautan: disetujui", "Boleh dari perangkat lain"), ("Verifikasi: disetujui dari email", "Layar awal lanjut sendiri"), ("Tautan: ditolak", "Bukan saya: batal, semua sesi berakhir")]


def _alur_email(awal):
    return [(awal, "Tekan Ganti email"), ("Ganti email: kode email lama", "Bukti pemilik akun"), ("Ganti email: alamat baru", "Tulis email baru"), ("Ganti email: kode email baru", "Bukti alamatnya tidak salah ketik"), ("Ganti email: email lama belum terbukti", "Bila email lama belum pernah diverifikasi: kata sandi"), ("Email: akan diganti", "Pemilik alamat lama itu diberi tahu")]


ALUR = [
    ("Ganti kata sandi", "Kode dulu, baru isi. Kata sandi lama tidak diminta. Kode dan tautan berlaku 10 menit, sekali pakai, mati setelah lima kali salah", _alur_ubah("Email dan kata sandi"), _alur_ubah("Pengaturan: keamanan")),
    ("Ganti email", "Kode pertama ke email lama supaya akun tidak bisa dipindahkan orang lain. Kode kedua ke email baru supaya salah ketik tidak mengunci akun", _alur_email("Email dan kata sandi"), _alur_email("Pengaturan: keamanan")),
    ("Verifikasi email dan hapus akun", "Sesudah mendaftar, verifikasi disarankan dan boleh dilewati. Email wajib terbukti sebelum pengingat email atau pengajuan admin instansi",
     [("Sesudah mendaftar", "Ketik kode, atau Nanti saja"), ("Email belum terverifikasi", "Diingatkan lagi di sini dan di Beranda"), ("Verifikasi email: kode", "Ketik kodenya"), ("Hapus akun", "Ketik HAPUS"), ("Hapus akun: kode", "Kode terakhir sebelum dihapus")],
     [("Sesudah mendaftar", "Ketik kode, atau Nanti saja")]),
]

CSS = """
.lbl6{display:block;font-size:13px;margin:0 0 8px}.kode6{display:flex;gap:8px}.kode6 i{flex:1;height:54px;border-radius:14px;border:2px solid var(--line);background:var(--card);display:flex;align-items:center;justify-content:center;font-style:normal;font-weight:700;font-size:22px;color:var(--ink)}
.kode6 .isi6{background:var(--a3)}.kode6 .fks6{border-color:var(--pri)}.kode6 .er{border-color:var(--err);background:var(--errs)}.kode6 .jeda6{margin-right:8px}
.srt6{display:flex;gap:12px;margin:12px 0 18px}.srt6 p{margin:0;font-size:13.5px;line-height:20px;color:var(--sub)}.srt6 p b{color:var(--ink)}.ps6{display:flex;gap:6px;align-items:center;margin-top:10px;font-size:13px;line-height:18px}.ps6.er{color:var(--err)}.ps6.ok{color:var(--ok)}
.surat .k6{font-size:30px;letter-spacing:5px;margin:6px 0 16px}.surat .k6 small{letter-spacing:0;font-weight:500;font-size:13px;margin-bottom:4px}.surat .aws{background:#ffefd0;color:#6b4600;border-radius:14px;padding:12px 14px;font-size:13.5px}
.pfl{border:2px solid #ffb627;color:var(--ink)!important;width:44px;height:44px;border-radius:22px;background:var(--a3);display:flex;align-items:center;justify-content:center;font-weight:700;font-size:14px}
"""
