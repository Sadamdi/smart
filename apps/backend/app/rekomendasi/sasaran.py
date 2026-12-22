"""Aturan sasaran program saat beasiswa masuk: program yang jelas khusus warga negara atau kelompok lain (bukan WNI) dan
nama program yang terlalu umum. Murni, tanpa basis data.

Prinsip: hanya pembatasan yang tertulis tegas yang ditolak. Program yang terbuka untuk semua negara, negara berkembang,
ASEAN, Asia, atau Indonesia tetap masuk, begitu pula program Indonesia untuk kelompok tertentu (3T, Papua, disabilitas,
santri). Nama negara yang hanya disebut sambil lalu (Chinese Government Scholarship, Japanese Studies Fellowship) tidak
dianggap pembatasan. Bila tidak pasti, beasiswa diteruskan ke validasi, yang membaca syarat kewarganegaraan dari laman.
"""

import re

from app.rekomendasi.ganda import KATA_UMUM, ciri

# Sebutan warga negara atau kawasan yang tidak mencakup Indonesia. Indonesia, ASEAN, Asia, Asia Tenggara, negara
# berkembang, dan internasional sengaja tidak ada di sini.
_WARGA_LAIN = (
    r"colombian|mexican|chilean|peruvian|brazilian|argentin(e|ian)|ecuadorian|bolivian|venezuelan|uruguayan|paraguayan|"
    r"cuban|guatemalan|honduran|salvadoran|nicaraguan|costa rican|panamanian|dominican|puerto rican|jamaican|haitian|"
    r"latin american|latino|latina|latinx|hispanic|caribbean|"
    r"canadian|american|u\.?s\.?|australian|new zealand(er)?|kiwi|british|uk|english|scottish|welsh|irish|"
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
_ORANG = r"(students?|citizens?|nationals?|residents?|applicants?|graduates?|women|youth|scholars?|learners?|people)"
# "Colombian master's students", "for Mexican students", "UK and EU students", "US citizens".
_POLA_WARGA = re.compile(
    rf"\b(?:{_WARGA_LAIN})(?:\s+(?:and|or|&|/)\s+(?:{_WARGA_LAIN}))*\s+(?:[\w'\u2019-]+\s+){{0,2}}?{_ORANG}\b",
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
    r"\bnative american\b|\balaska native\b|\bnative hawaiian\b|\bm[eé]tis\b|\binuit\b|\bs[aá]mi\b|"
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


def alasan_bukan_wni(nama: str | None) -> str | None:
    """Alasan singkat bila nama program menyatakan tegas bahwa program itu khusus warga negara atau kelompok lain
    yang tidak mencakup WNI; None bila tidak ada pembatasan tegas pada nama."""
    teks = (nama or "").strip()
    if not teks or TERMASUK_WNI.search(teks):
        return None
    m = _KELOMPOK_LAIN.search(teks)
    if m:
        return f"khusus kelompok {m.group(0)}"
    m = _POLA_WARGA.search(teks) or _POLA_UNTUK.search(teks) or _DALAM_NEGERI.search(teks)
    if m:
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
    c = ciri(nama or "")
    if c.angka or c.romawi:
        return False
    kata = {k for k in c.kata if k not in KATA_UMUM}
    return all(k in KATA_NAMA_UMUM or len(k) <= 1 for k in kata)
