"""Aturan sasaran program saat beasiswa masuk: program yang jelas khusus warga negara atau kelompok lain (bukan WNI) dan
nama program yang terlalu umum. Murni, tanpa basis data.

Prinsip: hanya pembatasan yang tertulis tegas yang ditolak. Program yang terbuka untuk semua negara, negara berkembang,
ASEAN, Asia, atau Indonesia tetap masuk, begitu pula program Indonesia untuk kelompok tertentu (3T, Papua, disabilitas,
santri). Nama negara yang hanya disebut sambil lalu (Chinese Government Scholarship, Japanese Studies Fellowship) tidak
dianggap pembatasan. Bila tidak pasti, beasiswa diteruskan ke validasi, yang membaca syarat kewarganegaraan dari laman.
"""

import re

from app.rekomendasi.ganda import KATA_UMUM, SINONIM, _ascii, ada_huruf_non_latin, ciri

# Sebutan warga negara atau kawasan yang tidak mencakup Indonesia. Indonesia, ASEAN, Asia, Asia Tenggara, negara
# berkembang, dan internasional sengaja tidak ada di sini.
_WARGA_LAIN = (
    r"colombian|mexican|chilean|peruvian|brazilian|argentin(e|ian)|ecuadorian|bolivian|venezuelan|uruguayan|paraguayan|"
    r"cuban|guatemalan|honduran|salvadoran|nicaraguan|costa rican|panamanian|dominican|puerto rican|jamaican|haitian|"
    r"latin american|latino|latina|latinx|hispanic|caribbean|"
    r"canadian|american|u\.?s\.?|australian|new zealand(er)?|kiwi|british|uk|scottish|welsh|irish|"
    r"eu|eea|european|nordic|swiss|german|french|dutch|belgian|austrian|italian|spanish|portuguese|swedish|norwegian|"
    r"danish|finnish|icelandic|polish|czech|slovak|hungarian|romanian|bulgarian|greek|croatian|serbian|ukrainian|"
    r"estonian|latvian|lithuanian|"
    r"african|sub-saharan|nigerian|kenyan|ghanaian|ethiopian|rwandan|ugandan|tanzanian|south african|egyptian|"
    r"moroccan|zimbabwean|zambian|"
    r"arab|emirati|saudi|qatari|kuwaiti|omani|bahraini|jordanian|lebanese|palestinian|iraqi|iranian|israeli|turkish|"
    r"indian|pakistani|bangladeshi|sri lankan|nepali|nepalese|afghan|"
    r"chinese|japanese|korean|taiwanese|hong kong|mongolian|"
    r"singaporean|malaysian|thai|vietnamese|filipino|cambodian|lao|burmese|myanmar|bruneian|timorese|"
    r"kazakh|uzbek|kyrgyz|tajik|turkmen|russian"
)
# Kata orang hanya bentuk jamak. Bentuk tunggal sering kata sifat atau nama program ("Estonian National Scholarships",
# "Chinese Graduate School", "Korean Student Scholarship"), jadi diserahkan ke validasi.
_ORANG = r"(students|citizens|nationals|residents|applicants|graduates|women|youth)"
# Di antara sebutan kebangsaan dan kata orang hanya boleh ada kata jenjang ("Colombian master's students"). Kata lain
# (Language, Studies, Government, Research, nama program) berarti kebangsaan itu merujuk bahasa, bidang, atau
# penyelenggara, bukan pelamar: "Chinese Language Students", "Japanese Government Research Students".
_JENJANG_SISIP = (
    r"(?:master['\u2019]?s|masters|master|doctoral|phd|undergraduate|graduate|postgraduate|bachelor['\u2019]?s|"
    r"bachelors|bachelor|sarjana|magister|doktoral)"
)
# "Colombian master's students", "for Mexican students", "UK and EU students", "US citizens".
_POLA_WARGA = re.compile(
    rf"\b(?:{_WARGA_LAIN})(?:\s+(?:and|or|&|/)\s+(?:{_WARGA_LAIN}))*\s+(?:{_JENJANG_SISIP}\s+){{0,2}}{_ORANG}\b",
    re.IGNORECASE,
)
# "for young Africans", "for Canadians": sebutan jamak sesudah kata untuk.
_POLA_UNTUK = re.compile(
    rf"\b(?:for|untuk|bagi)\s+(?:young\s+|talented\s+|outstanding\s+)?(?:{_WARGA_LAIN})s\b", re.IGNORECASE
)
# Ungkapan yang berarti hanya pelajar dalam negeri penyelenggara.
_DALAM_NEGERI = re.compile(
    r"\b(home|domestic)\s+(fee\s+)?(students?|applicants?)\b|\bpermanent residents?\b|\bhome fee status\b",
    re.IGNORECASE,
)
# Kelompok masyarakat adat atau etnis di negara lain.
_KELOMPOK_LAIN = re.compile(
    r"\baboriginal\b|\btorres strait\b|\bm[aā]ori\b|\bpasifika\b|\bpacific islanders?\b|\bfirst nations\b|"
    r"\bnative american\b|\bamerican indians?\b|\balaska native\b|\bnative hawaiian\b|\bm[eé]tis\b|\binuit\b|\bs[aá]mi\b|"
    r"\bindigenous\s+(australians?|canadians?|students?|applicants?|peoples?\s+of\s+(australia|canada))\b|"
    r"\b(black|bame)\s+(british|students?|applicants?)\b",
    re.IGNORECASE,
)
# Penanda bahwa Indonesia tetap termasuk walau ada sebutan kawasan lain.
TERMASUK_WNI = re.compile(
    r"indonesia|\bwni\b|\basean\b|south[- ]?east asia|asia tenggara|\basia(n)?\b(?!\s*pacific island)|"
    r"developing countr|negara berkembang|international|internasional|all (countries|nationalities)|"
    r"semua negara|any nationality|global south|\bnon-?\s?(eu|eea|european|uk|us|domestic)\b|other nationalities|"
    r"\boverseas\b",
    re.IGNORECASE,
)


# "Non-Arab Students", "women who are not U.S. citizens": sebutan itu justru dikecualikan, jadi bukan pembatasan.
_NON_SEBELUM = re.compile(r"\b(non[-\s]?|not\s+|bukan\s+|selain\s+|except\s+)$", re.IGNORECASE)


def alasan_bukan_wni(nama: str | None, negara: str | None = None) -> str | None:
    """Alasan singkat bila nama program menyatakan tegas bahwa program itu khusus warga negara atau kelompok lain
    yang tidak mencakup WNI; None bila tidak ada pembatasan tegas pada nama.

    `negara` adalah negara penyelenggara bila diketahui. Untuk penyelenggara Indonesia, "domestic students" atau
    "home students" berarti mahasiswa Indonesia, jadi tidak ditolak."""
    teks = (nama or "").strip()
    if not teks or TERMASUK_WNI.search(teks):
        return None
    m = _KELOMPOK_LAIN.search(teks)
    if m:
        return f"khusus kelompok {m.group(0)}"
    pola_semua = (
        (_POLA_WARGA, _POLA_UNTUK) if (negara or "").strip() == "Indonesia" else (_POLA_WARGA, _POLA_UNTUK, _DALAM_NEGERI)
    )
    for pola in pola_semua:
        for m in pola.finditer(teks):
            if not _NON_SEBELUM.search(teks[: m.start()]):  # "Non-Arab Students" justru membuka untuk yang lain
                return f"khusus {m.group(0)}"
    return None


# Kata yang tidak membedakan satu program dari program lain. Nama yang hanya terdiri atas kata ini (setelah padanan
# lintas bahasa dan kata umum dibuang), misalnya "Research Scholarship" atau "PhD Scholarships", dianggap generik.
KATA_NAMA_UMUM = {
    "research", "graduate", "postgraduate", "undergraduate", "master", "doctoral", "postdoctoral", "doctorate",
    "international", "student", "students", "merit", "excellence", "university", "universitas", "award", "awards",
    "fellowship", "studentship", "studentships", "tuition", "fee", "fees", "waiver", "waivers", "full", "partial",
    "entrance", "global", "academic", "need", "based", "financial", "aid", "funding", "funded", "grant", "grants",
    "bursary", "bursaries", "stipend", "stipends", "prestasi", "mahasiswa", "kuliah", "s1", "s2", "s3", "d3", "d4",
    "opportunities", "opportunity", "other", "more", "information", "info", "apply", "new", "open", "call", "general",
    "pendidikan", "bantuan", "biaya", "studi", "program", "course", "courses", "degree", "taught", "pg", "ug", "hdr",
    "mres", "mphil", "msc", "ma", "ba", "bsc", "level", "year", "years", "annual", "current", "available", "external",
    "internal", "faculty", "school", "college", "department", "pascasarjana", "sarjana", "penuh", "parsial",
}  # fmt: skip


def nama_generik(nama: str | None) -> bool:
    """Nama program yang tidak memuat satu kata pun yang membedakan (nama lembaga, nama tokoh, nama skema)."""
    if ada_huruf_non_latin(nama):
        return False  # kata umumnya hanya dikenali dalam aksara Latin; 燕京奖学金 (Yenching) jangan dianggap generik
    c = ciri(nama or "")
    if c.angka or c.romawi:
        return False
    kata = {k for k in c.kata if k not in KATA_UMUM}
    return all(k in KATA_NAMA_UMUM or len(k) <= 1 for k in kata)


_AWAL_INDONESIA = ("beasiswa", "bantuan", "hibah", "program")


def _inti_penyelenggara(penyelenggara: str | None) -> str | None:
    """Nama penyelenggara tanpa keterangan tambahan: "The University of Tokyo, Graduate School" menjadi
    "University of Tokyo"."""
    p = re.split(r"[,;|]| - | dikelola ", (penyelenggara or "").strip(), maxsplit=1)[0].strip()
    p = re.sub(r"^the\s+", "", re.sub(r"\s+", " ", p), flags=re.IGNORECASE).strip(" -:")
    return p[:80].strip() if len(p) >= 3 else None


def _kata_pembeda(teks: str) -> set[str]:
    return {k for k in ciri(teks).kata if k not in KATA_UMUM and k not in KATA_NAMA_UMUM and len(k) > 1}


def penyelenggara_tertulis(penyelenggara: str | None, teks: str | None) -> str | None:
    """Nama penyelenggara hanya bila benar tertulis di laman (seluruh kata pembedanya ada), bukan tebakan AI."""
    p = _inti_penyelenggara(penyelenggara)
    if not p or not teks:
        return None
    kata = _kata_pembeda(p)
    if not kata:
        return None
    if p.lower() in teks.lower():
        return p
    token = {SINONIM.get(t, t) for t in re.findall(r"[a-z0-9]+", _ascii(teks.lower()))}
    return p if kata <= token else None


def nama_dengan_penyelenggara(nama: str | None, penyelenggara: str | None) -> str | None:
    """Nama generik dilengkapi nama penyelenggara: "Excellence Scholarship" dari Aalto University menjadi
    "Aalto University Excellence Scholarship", "Beasiswa Prestasi" dari Universitas Diponegoro menjadi
    "Beasiswa Prestasi Universitas Diponegoro". None bila penyelenggara tidak diketahui atau hasilnya tetap generik."""
    p = _inti_penyelenggara(penyelenggara)
    if not nama or not p:
        return None
    pembeda = _kata_pembeda(p)
    if not pembeda:
        return None  # penyelenggara sendiri tidak membedakan, misalnya "Graduate School"
    if pembeda <= ciri(nama).kata:
        baru = nama  # nama sudah memuat penyelenggara; jangan diulang
    elif nama.strip().lower().startswith(_AWAL_INDONESIA):
        baru = f"{nama.strip()} {p}"
    else:
        baru = f"{p} {nama.strip()}"
    baru = re.sub(r"\s+", " ", baru).strip()[:300]
    return None if nama_generik(baru) else baru
