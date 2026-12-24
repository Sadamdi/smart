"""Laut Senja: satu keluarga gradien untuk semua layar.

Navy warna utama, ungu dan pink warna pendukung (masukan tim, 24 Desember 2026). Gradien selalu punya sumber: langit
senja (atas ke cakrawala), air yang memantulkannya, atau cahaya lentera Nyala dari kanan bawah. Permukaan baca (kartu
putih, formulir, daftar) tetap datar agar teks mudah dibaca. Kuning adalah cahaya ekor Nyala dan hanya
berarti satu hal: di sinilah kamu menekan (tombol utama, panah kartu, kirim, simpan, tab aktif), serta tenggat."""

GELAP, NAVY, NILA, UNGU, PLUM, MAWAR, FAJAR = "#0a1440", "#14206a", "#2e2f8c", "#50359b", "#85409a", "#c14f8f", "#ff9dbd"
SUB = "#d5d6ff"  # teks kedua di atas langit


NYALA = "linear-gradient(180deg,#ffce54 0%,#ffae2e 100%)"  # cahaya ekor Nyala, teks navy di atasnya


def gr(sudut, *henti):
    return f"linear-gradient({sudut}deg," + ",".join(f"{c} {p}%" for c, p in henti) + ")"


def langit(cakrawala=78):
    """Cakrawala dalam persen tinggi gambar: di situlah pink muncul, tepat di atas permukaan air."""
    return gr(180, (GELAP, 0), (NAVY, round(cakrawala * .38)), (UNGU, round(cakrawala * .78)), (MAWAR, cakrawala), (NAVY, 100))


KARTU = {
    "malam": gr(125, ("#0f1b5c", 0), ("#24339b", 62), ("#4b49c4", 100)),
    "senja": gr(125, ("#2c2580", 0), ("#5a379f", 60), ("#8f4db0", 100)),
    "fajar": gr(125, ("#4f2a86", 0), ("#8c3d93", 58), ("#c04f86", 100)),
}
TERANG = dict(logo="#14206a", topi="#14206a", bg="#f7f6ff", latar=gr(180, ("#f4f3ff", 0), ("#fdf6fb", 100)), fg="#151a4a", sub="#5d608a", card="#ffffff", pri="#3c3fae", onpri="#ffffff",
              tombol=gr(100, ("#2a37a3", 0), ("#6a3aa6", 100)), a1="#5a45b4", a2="#ffb627", a3="#e9e7ff", a4="#14206a", mwr="#b8377a", mwrs="#ffe6f0", line="#deddf3", ok="#14744a", oks="#d8f3e5", err="#c22f3f", errs="#fde3e8", laut="#dcdcff", darat="#b4b5e4")
MALAM = dict(TERANG, logo="#ffffff", topi="#c3c0ff", bg="#0e1138", latar=gr(180, ("#0d1238", 0), ("#1c1040", 100)), fg="#efeeff", sub="#a9abd8", card="#1b1d4c", pri="#b3b8ff",
             tombol=gr(100, ("#4353d6", 0), ("#9350bd", 100)), a1="#c0aeff", a3="#2b2c6c", a4="#0f1750", mwr="#ff9dc3", mwrs="#4a2150", line="#34366f", ok="#5fd39a", oks="#123f38", err="#ff93a0", errs="#4a1c38", laut="#161a4a", darat="#3d4390")
