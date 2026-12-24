"""Mengenali negara tujuan dan situs penyelenggara sebuah beasiswa. Murni dan tanpa basis data.

Sumber lintas negara (portal, lembaga dunia) mencatat "Internasional" untuk semua temuannya, padahal kebanyakan programnya
berada di satu negara. Urutan bukti: penyelenggara yang dikenal, negara tujuan yang tertulis di nama, lalu domain laman
resminya. Tanpa bukti, nilai lama dipertahankan; program yang memang lintas negara tetap "Internasional".
"""

import re
from functools import lru_cache
from urllib.parse import urlparse

from app.rekomendasi.wilayah import _KUNCI_NEGARA, NEGARA_ASAL, negara_kanonik

INTERNASIONAL = "Internasional"
UNI_EROPA = "Uni Eropa"
KAWASAN = (INTERNASIONAL, UNI_EROPA)

# Laman informasi pihak ketiga: domain dan logonya bukan milik penyelenggara beasiswa.
PORTAL = (
    "indbeasiswa.com", "infobeasiswa.id", "beasiswa.id", "satubeasiswa.kemdiktisaintek.go.id", "luarkampus.id",
    "beasiswapascasarjana.com", "scholarshipsads.com", "scholars4dev.com", "opportunitiescorners.com", "opportunitydesk.org",
    "opportunitiesforafricans.com", "afterschoolafrica.com", "youthop.com", "scholarshipdb.net", "scholarshipportal.com",
    "mastersportal.com", "bachelorsportal.com", "phdportal.com", "studyportals.com", "findaphd.com", "iefa.org",
    "internationalstudent.com", "euraxess.ec.europa.eu", "erasmusintern.org", "bit.ly", "s.id", "forms.gle", "linktr.ee",
    "docs.google.com", "drive.google.com", "youtube.com", "instagram.com", "facebook.com",
)  # fmt: skip

# (pola pada "nama | penyelenggara", negara, situs resmi). Baris pertama yang cocok dipakai.
_DIKENAL: tuple[tuple[str, str, str], ...] = (
    # lintas negara: situsnya dikenal, negaranya sengaja tetap Internasional
    (r"asian development bank|\badb\b", INTERNASIONAL, "adb.org"),
    (r"islamic development bank|\bisdb\b", INTERNASIONAL, "isdb.org"),
    (r"world bank|mcnamara", INTERNASIONAL, "worldbank.org"),
    (r"rotary", INTERNASIONAL, "rotary.org"),
    (r"aga khan", INTERNASIONAL, "akdn.org"),
    (r"\bmpower\b", INTERNASIONAL, "mpowerfinancing.com"),
    (r"united nations|ohchr", INTERNASIONAL, "ohchr.org"),
    (r"university of the people", INTERNASIONAL, "uopeople.edu"),
    (r"prince claus", INTERNASIONAL, "princeclausfund.org"),
    (r"erasmus mundus|erasmus\+", UNI_EROPA, "erasmus-plus.ec.europa.eu"),
    # Jepang
    (r"uniqlo", "Jepang", "uniqlo.com"),
    (r"\butrip\b|university of tokyo|tokyo university", "Jepang", "u-tokyo.ac.jp"),
    (r"\bnig\b", "Jepang", "nig.ac.jp"),
    (r"\bmext\b|kementerian pendidikan, budaya, olahraga", "Jepang", "mext.go.jp"),
    (r"abp shizuoka|shizuoka", "Jepang", "abp.icsu.shizuoka.ac.jp"),
    (r"honjo", "Jepang", "hisf.or.jp"),
    (r"nagoya university", "Jepang", "nagoya-u.ac.jp"),
    (r"tokyo nodai", "Jepang", "nodai.ac.jp"),
    (r"jfunu|united nations university", "Jepang", "unu.edu"),
    (r"keizo obuchi", "Jepang", "unesco.org"),
    # Korea Selatan, Tiongkok, Taiwan, Singapura, Malaysia
    (r"\bkaist\b", "Korea Selatan", "kaist.ac.kr"),
    (r"\bgks\b|global korea scholarship", "Korea Selatan", "studyinkorea.go.kr"),
    (r"sejong university", "Korea Selatan", "sejong.ac.kr"),
    (r"yenching", "Tiongkok", "yenchingacademy.pku.edu.cn"),
    (r"schwarzman", "Tiongkok", "schwarzmanscholars.org"),
    (r"xiamen university", "Tiongkok", "xmu.edu.cn"),
    (r"changsha university", "Tiongkok", "csust.edu.cn"),
    (r"chinese government scholarship|great wall co-sponsored", "Tiongkok", "campuschina.org"),
    (r"taiwanicdf", "Taiwan", "icdf.org.tw"),
    (r"national taiwan university", "Taiwan", "ntu.edu.tw"),
    (r"taipei tech", "Taiwan", "ntut.edu.tw"),
    (r"national university of singapore|\bnus\b", "Singapura", "nus.edu.sg"),
    (r"universiti putra malaysia|\bupm\b", "Malaysia", "upm.edu.my"),
    (r"\bmardi\b", "Malaysia", "mardi.gov.my"),
    (r"bulacan state|\bbulsu\b", "Filipina", "bulsu.edu.ph"),
    # Inggris
    (r"rhodes scholar", "Inggris", "rhodeshouse.ox.ac.uk"),
    (r"weidenfeld|oxford|clarendon", "Inggris", "ox.ac.uk"),
    (r"gates cambridge", "Inggris", "gatescambridge.org"),
    (r"cambridge", "Inggris", "cam.ac.uk"),
    (r"chevening", "Inggris", "chevening.org"),
    (r"marshall scholarship", "Inggris", "marshallscholarship.org"),
    (r"queen elizabeth commonwealth", INTERNASIONAL, "acu.ac.uk"),
    (r"commonwealth master|commonwealth scholarship commission", "Inggris", "cscuk.fcdo.gov.uk"),
    (r"commonwealth youth", INTERNASIONAL, "thecommonwealth.org"),
    (r"british council", "Inggris", "britishcouncil.org"),
    (r"edinburgh", "Inggris", "ed.ac.uk"),
    (r"\blse\b|london school of economics", "Inggris", "lse.ac.uk"),
    (r"nottingham", "Inggris", "nottingham.ac.uk"),
    (r"durham university", "Inggris", "durham.ac.uk"),
    (r"asbs global impact|adam smith business school|university of glasgow", "Inggris", "gla.ac.uk"),
    (r"unicaf", "Inggris", "unicaf.org"),
    # Jerman, Prancis, Belanda, Belgia, Swiss, dan Eropa lain
    (r"\bdesy\b", "Jerman", "desy.de"),
    (r"deutschlandstipendium", "Jerman", "deutschlandstipendium.de"),
    (r"heinrich b(?:o|oe|ö)ll", "Jerman", "boell.de"),
    (r"konrad adenauer", "Jerman", "kas.de"),
    (r"max[- ]planck|\bimprs\b", "Jerman", "mpg.de"),
    (r"in-country/in-region", INTERNASIONAL, "daad.de"),
    (r"\bdaad\b", "Jerman", "daad.de"),
    (r"campus france|eiffel", "Prancis", "campusfrance.org"),
    (r"sciences po", "Prancis", "sciencespo.fr"),
    (r"agropolis", "Prancis", "agropolis-fondation.fr"),
    (r"bocconi", "Italia", "unibocconi.it"),
    (r"aalto", "Finlandia", "aalto.fi"),
    (r"\bkth\b", "Swedia", "kth.se"),
    (r"\bdtu\b|technical university of denmark", "Denmark", "dtu.dk"),
    (r"stipendium hungaricum", "Hungaria", "stipendiumhungaricum.hu"),
    (r"t(?:ü|u)rkiye (?:scholarships|burslar)", "Turki", "turkiyeburslari.gov.tr"),
    (r"t(?:ü|u)b[iİ]̇?tak", "Turki", "tubitak.gov.tr"),
    (r"government of flanders|master mind", "Belgia", "studyinflanders.be"),
    (r"european diplomacy summit", "Belgia", ""),
    (r"\bgcsp\b", "Swiss", "gcsp.ch"),
    (r"university of galway", "Irlandia", "universityofgalway.ie"),
    (r"instituto superior t(?:é|e)cnico", "Portugal", "tecnico.ulisboa.pt"),
    (r"universidade do porto", "Portugal", "up.pt"),
    (r"unesco/poland", "Polandia", "unesco.org"),
    (r"unesco/isedc", "Rusia", "unesco.org"),
    # Amerika Serikat dan Kanada
    (r"fulbright", "Amerika Serikat", "fulbrightprogram.org"),
    (r"humphrey fellowship", "Amerika Serikat", "humphreyfellowship.org"),
    (r"ysea?li", "Amerika Serikat", "asean.usmission.gov"),
    (r"hansen (?:leadership|foundation)", "Amerika Serikat", "hansenleadershipinstitute.org"),
    (r"knight-hennessy|stanford", "Amerika Serikat", "stanford.edu"),
    (r"\byale\b", "Amerika Serikat", "yale.edu"),
    (r"\bharvard\b", "Amerika Serikat", "harvard.edu"),
    (r"\bcolumbia (?:university|sps)", "Amerika Serikat", "columbia.edu"),
    (r"\bmit\b", "Amerika Serikat", "mit.edu"),
    (r"university of rochester", "Amerika Serikat", "rochester.edu"),
    (r"university of oregon", "Amerika Serikat", "uoregon.edu"),
    (r"illinois wesleyan", "Amerika Serikat", "iwu.edu"),
    (r"^american university\b|\| american university", "Amerika Serikat", "american.edu"),
    (r"eastern mennonite|summer peacebuilding", "Amerika Serikat", "emu.edu"),
    (r"techleaders|american councils", "Amerika Serikat", "americancouncils.org"),
    (r"world press institute", "Amerika Serikat", "worldpressinstitute.org"),
    (r"presidential precinct", "Amerika Serikat", "presidentialprecinct.org"),
    (r"davis-putter", "Amerika Serikat", "davisputter.org"),
    (r"\baauw\b", "Amerika Serikat", "aauw.org"),
    (r"university of toronto|lester b\.? pearson", "Kanada", "utoronto.ca"),
    (r"mccall macbain", "Kanada", "mccallmacbainscholars.org"),
    (r"mcgill", "Kanada", "mcgill.ca"),
    (r"\bubc\b|university of british columbia", "Kanada", "ubc.ca"),
    (r"banting", "Kanada", "banting.fellowships-bourses.gc.ca"),
    (r"trudeau foundation", "Kanada", "trudeaufoundation.ca"),
    (r"university of manitoba", "Kanada", "umanitoba.ca"),
    (r"york university", "Kanada", "yorku.ca"),
    (r"carleton (?:university|prestige)", "Kanada", "carleton.ca"),
    (r"canadian international development", "Kanada", "educanada.ca"),
    # Australia
    (r"australia awards", "Australia", "dfat.gov.au"),
    (r"\banu\b|australian national university", "Australia", "anu.edu.au"),
    (r"melbourne", "Australia", "unimelb.edu.au"),
    (r"monash", "Australia", "monash.edu"),
    (r"macquarie", "Australia", "mq.edu.au"),
    (r"university of sydney", "Australia", "sydney.edu.au"),
    (r"swinburne", "Australia", "swinburne.edu.au"),
    # Asia lain, Timur Tengah, Afrika
    (r"\bkaust\b|king abdullah university", "Arab Saudi", "kaust.edu.sa"),
    (r"alula fellowships", "Arab Saudi", "unesco.org"),
    (r"hamad bin khalifa", "Qatar", "hbku.edu.qa"),
    (r"inlaks", "India", "inlaksfoundation.org"),
    (r"mahindra education", "India", "kcmet.org"),
    (r"narotam", "India", "nsfoundation.co.in"),
    (r"\bnlng\b", "Nigeria", "nigerialng.com"),
    # Indonesia
    (r"\bbaznas\b", NEGARA_ASAL, "baznas.go.id"),
    (r"\bbank indonesia\b", NEGARA_ASAL, "bi.go.id"),
    (r"bank mega syariah", NEGARA_ASAL, "megasyariah.co.id"),
    (r"\bybm brilian\b", NEGARA_ASAL, "ybmbrilian.id"),
    (r"bakti nusa", NEGARA_ASAL, "baktinusa.id"),
    (r"\bkemenkes\b|kementerian kesehatan", NEGARA_ASAL, "kemkes.go.id"),
    (r"kementerian perdagangan", NEGARA_ASAL, "kemendag.go.id"),
    (r"\bbpdpks\b|sdm sawit|sawit indonesia", NEGARA_ASAL, "bpdp.or.id"),
    (r"\bitsb\b", NEGARA_ASAL, "itsb.ac.id"),
    (r"kip kuliah|kip-kuliah", NEGARA_ASAL, "kemdiktisaintek.go.id"),
    (r"program indonesia pintar|\bpip\b", NEGARA_ASAL, "kemendikdasmen.go.id"),
    (r"banyuwangi", NEGARA_ASAL, "banyuwangikab.go.id"),
    (r"bojonegoro", NEGARA_ASAL, "bojonegorokab.go.id"),
    (r"kota blitar", NEGARA_ASAL, "blitarkota.go.id"),
    (r"kutai timur", NEGARA_ASAL, "kutaitimurkab.go.id"),
    (r"dicoding", NEGARA_ASAL, "dicoding.com"),
    (r"djarum", NEGARA_ASAL, "djarumbeasiswaplus.org"),
    (r"\blpdp\b", NEGARA_ASAL, "lpdp.kemenkeu.go.id"),
    (r"tanoto", NEGARA_ASAL, "tanotofoundation.org"),
    (r"amazon web services", "", "aws.amazon.com"),
    (r"asia foundation", "", "asiafoundation.org"),
    (r"\bafs\b", INTERNASIONAL, "afs.org"),
)  # fmt: skip
_POLA = tuple((re.compile(p, re.IGNORECASE), n, s) for p, n, s in _DIKENAL)

_TLD = {
    "jp": "Jepang", "kr": "Korea Selatan", "au": "Australia", "uk": "Inggris", "nl": "Belanda", "de": "Jerman",
    "fr": "Prancis", "it": "Italia", "es": "Spanyol", "pt": "Portugal", "be": "Belgia", "ch": "Swiss", "at": "Austria",
    "se": "Swedia", "no": "Norwegia", "dk": "Denmark", "fi": "Finlandia", "pl": "Polandia", "cz": "Ceko", "hu": "Hungaria",
    "ie": "Irlandia", "nz": "Selandia Baru", "ca": "Kanada", "cn": "Tiongkok", "tw": "Taiwan", "hk": "Hong Kong",
    "sg": "Singapura", "my": "Malaysia", "th": "Thailand", "ph": "Filipina", "vn": "Vietnam", "tr": "Turki", "in": "India",
    "pk": "Pakistan", "bd": "Bangladesh", "qa": "Qatar", "sa": "Arab Saudi", "ae": "Uni Emirat Arab", "ro": "Rumania",
    "gr": "Yunani", "ee": "Estonia", "lv": "Latvia", "lt": "Lituania", "is": "Islandia", "za": "Afrika Selatan",
    "ng": "Nigeria", "ke": "Kenya", "br": "Brasil", "mx": "Meksiko", "ar": "Argentina", "cl": "Chili", "ru": "Rusia",
    "id": NEGARA_ASAL, "edu": "Amerika Serikat", "gov": "Amerika Serikat",
}  # fmt: skip
_LINTAS_NEGARA = ("unu.edu", "uopeople.edu", "unesco.org", "europa.eu")

_NAMA = "|".join(re.escape(n) for n in sorted({*_KUNCI_NEGARA, "wales", "scotland"} - {"wni"}, key=len, reverse=True))
_TUJUAN = re.compile(
    rf"(?:\b(?:in|di|ke|at|beasiswa|scholarships? in|government of|pemerintah|study in)\s+(?:the\s+)?({_NAMA})\b"
    rf"|,\s*({_NAMA})\b|\b(?:dan|and|&)\s+({_NAMA})\b|\b({_NAMA})\s*(?:$|\(|\||20\d\d))",
    re.IGNORECASE,
)


def _host(tautan: str | None) -> str:
    return (urlparse(tautan or "").hostname or "").lower().removeprefix("www.")


def _di(host: str, daftar: tuple[str, ...]) -> bool:
    return any(host == d or host.endswith("." + d) for d in daftar)


def portal(tautan: str | None) -> bool:
    return _di(_host(tautan), PORTAL)


@lru_cache(maxsize=4096)
def kenali(nama: str, penyelenggara: str | None) -> tuple[str, str] | None:
    """(negara, situs) penyelenggara yang dikenal; salah satunya boleh kosong."""
    teks = f"{nama} | {penyelenggara or ''}"
    return next(((negara, situs) for pola, negara, situs in _POLA if pola.search(teks)), None)


def negara_di_nama(nama: str) -> list[str]:
    """Negara tujuan yang tertulis di nama program, tanpa Indonesia (biasanya menyebut pelamarnya)."""
    teks = re.split(r"\b(?:for|untuk|bagi)\b", nama, maxsplit=1, flags=re.IGNORECASE)
    hasil: list[str] = []
    for bagian in teks[:1]:
        for m in _TUJUAN.finditer(bagian):
            n = negara_kanonik(next(g for g in m.groups() if g))
            if n and n != NEGARA_ASAL and n not in hasil:
                hasil.append(n)
    return hasil


def negara_dari_domain(tautan: str | None) -> str | None:
    host = _host(tautan)
    if not host or _di(host, PORTAL) or _di(host, _LINTAS_NEGARA):
        return None
    return _TLD.get(host.rsplit(".", 1)[-1])


def tebak_negara(nama: str, penyelenggara: str | None, tautan: str | None, sekarang: str | None) -> str | None:
    """Negara yang sebaiknya dicatat. Negara pasti dari sumber resmi tidak diubah; yang diperbaiki hanya nilai kosong,
    kawasan ("Internasional", "Uni Eropa"), dan negara bawaan portal atau laman Indonesia yang mengumumkan program luar."""
    dikenal = kenali(nama, penyelenggara)
    if sekarang and sekarang not in KAWASAN and not portal(tautan):
        if sekarang != NEGARA_ASAL:
            return sekarang
        # Laman Indonesia juga mengumumkan program luar negeri (KAIST, DAAD, Fulbright); bukti yang jelas didahulukan.
        tertulis = negara_di_nama(nama)
        return (
            (dikenal and dikenal[0])
            or (tertulis[0] if len(tertulis) == 1 else None)
            or negara_dari_domain(tautan)
            or sekarang
        )
    if dikenal and dikenal[0]:
        # situs lembaga dunia pada data portal: "Internasional" lebih tepat daripada negara portalnya
        return sekarang if sekarang == UNI_EROPA and dikenal[0] == INTERNASIONAL else dikenal[0]
    tertulis = negara_di_nama(nama)
    if len(tertulis) == 1:
        return tertulis[0]
    if tertulis:
        return INTERNASIONAL
    if sekarang == UNI_EROPA:
        return sekarang  # program bersama beberapa kampus; domain salah satu kampus bukan bukti
    return negara_dari_domain(tautan) or sekarang


def situs_penyelenggara(nama: str, penyelenggara: str | None, tautan: str | None) -> str | None:
    """Domain untuk logo bila tautan resminya mengarah ke portal; None berarti domain tautan sendiri sudah tepat atau
    penyelenggaranya belum dikenal (aplikasi memakai inisial, bukan logo portal)."""
    if not portal(tautan):
        return None
    dikenal = kenali(nama, penyelenggara)
    return (dikenal[1] or None) if dikenal else None
