/** Logo penyelenggara dari ikon laman resminya, dan bendera negara. Bila tidak ada, pemanggil memakai gambar SMART. */
const BUKAN_PENYELENGGARA = ["indbeasiswa", "satubeasiswa", "opportunitiesforafricans", "opportunitydesk", "scholarshipportal", "mastersportal", "bachelorsportal", "phdportal", "scholars4dev", "afterschoolafrica", "studyportals", "luarkampus", "beasiswapascasarjana", "scholarshipdb", "findaphd", "euraxess", "bit.ly", "forms.gle", "google", "youtube", "instagram", "facebook", "linktr.ee", "blogspot", "wordpress"];
const KODE: Record<string, string> = { "indonesia": "id", "australia": "au", "jepang": "jp", "japan": "jp", "korea": "kr", "korea selatan": "kr", "south korea": "kr", "china": "cn", "tiongkok": "cn", "taiwan": "tw", "hong kong": "hk", "singapura": "sg", "singapore": "sg", "malaysia": "my", "thailand": "th", "vietnam": "vn", "filipina": "ph", "philippines": "ph", "brunei": "bn", "india": "in", "pakistan": "pk", "bangladesh": "bd", "inggris": "gb", "united kingdom": "gb", "uk": "gb", "britania raya": "gb", "amerika serikat": "us", "united states": "us", "usa": "us", "kanada": "ca", "canada": "ca", "meksiko": "mx", "mexico": "mx", "brasil": "br", "brazil": "br", "argentina": "ar", "chili": "cl", "chile": "cl", "kolombia": "co", "colombia": "co", "peru": "pe", "jerman": "de", "germany": "de", "belanda": "nl", "netherlands": "nl", "prancis": "fr", "perancis": "fr", "france": "fr", "italia": "it", "italy": "it", "spanyol": "es", "spain": "es", "portugal": "pt", "belgia": "be", "belgium": "be", "swiss": "ch", "switzerland": "ch", "austria": "at", "swedia": "se", "sweden": "se", "norwegia": "no", "norway": "no", "denmark": "dk", "finlandia": "fi", "finland": "fi", "islandia": "is", "irlandia": "ie", "ireland": "ie", "polandia": "pl", "poland": "pl", "ceko": "cz", "czech republic": "cz", "czechia": "cz", "hungaria": "hu", "hungary": "hu", "rumania": "ro", "romania": "ro", "yunani": "gr", "greece": "gr", "rusia": "ru", "russia": "ru", "turki": "tr", "turkey": "tr", "türkiye": "tr", "arab saudi": "sa", "saudi arabia": "sa", "uni emirat arab": "ae", "united arab emirates": "ae", "qatar": "qa", "mesir": "eg", "egypt": "eg", "maroko": "ma", "morocco": "ma", "afrika selatan": "za", "south africa": "za", "nigeria": "ng", "kenya": "ke", "ghana": "gh", "ethiopia": "et", "selandia baru": "nz", "new zealand": "nz", "fiji": "fj", "israel": "il", "iran": "ir", "yordania": "jo", "jordan": "jo", "kazakhstan": "kz", "uni eropa": "eu", "eropa": "eu", "europe": "eu", "european union": "eu", "estonia": "ee", "latvia": "lv", "lituania": "lt", "lithuania": "lt", "slovakia": "sk", "slovenia": "si", "kroasia": "hr", "croatia": "hr", "serbia": "rs", "bulgaria": "bg", "luksemburg": "lu", "luxembourg": "lu", "malta": "mt", "siprus": "cy", "cyprus": "cy" };

export function urlLogo(tautan?: string | null): string | null {
  try {
    const u = new URL(tautan ?? "");
    const h = u.hostname.replace(/^www\./, "").toLowerCase();
    if (!/^https?:$/.test(u.protocol) || !h.includes(".") || h.endsWith(".example")) return null;
    if (BUKAN_PENYELENGGARA.some((p) => h === p || h.split(".").includes(p))) return null;
    return `https://www.google.com/s2/favicons?sz=128&domain=${encodeURIComponent(h)}`;
  } catch {
    return null;
  }
}

export function urlBendera(negara: string): string | null {
  const k = KODE[negara.trim().toLowerCase()];
  return k ? `https://flagcdn.com/w80/${k}.png` : null;
}
