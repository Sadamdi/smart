/**
 * Animasi pembuka web: Nyala naik, huruf "smart" muncul satu per satu, lalu jejak cahaya. Murni CSS, tidak menahan
 * klik, tampil sekali per sesi peramban, dan dilewati bila pengguna mengurangi gerak.
 */
const SEKALI = "try{if(sessionStorage.getItem('smart.pembuka'))document.documentElement.dataset.pembuka='sudah';sessionStorage.setItem('smart.pembuka','1')}catch(e){}";

export function LayarPembuka() {
  return (
    <>
      <script type={typeof window === "undefined" ? "text/javascript" : "text/plain"} suppressHydrationWarning dangerouslySetInnerHTML={{ __html: SEKALI }} />
      <div className="pembuka" aria-hidden>
        <img src="/nyala.svg" alt="" className="pembuka-nyala" />
        <div className="pembuka-tulisan">
          {(["terang", "gelap"] as const).map((tema) => (
            <div key={tema} className={`tulisan-${tema} pembuka-lapis`}>
              <img src="/merek/jejak.svg" alt="" className="pembuka-jejak" />
              {[0, 1, 2, 3, 4].map((i) => (
                <img key={i} src={`/merek/huruf${tema === "gelap" ? "-putih" : ""}-${i}.svg`} alt="" className="pembuka-huruf" style={{ animationDelay: `${0.35 + i * 0.09}s` }} />
              ))}
            </div>
          ))}
        </div>
      </div>
    </>
  );
}
