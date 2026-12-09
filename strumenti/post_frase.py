"""Post immagine «frase» per i brand LIBRERIA (1080x1350).

Una frase tratta dal video più virale della settimana, il personaggio del brand
in una posa della sua libreria, e in fondo sempre la banda con l'invito
«Scrivi EBOOK nei commenti». Font del brand book: Playfair Display (frase,
seconda parte in corsivo colore primario) e Montserrat (occhiello e banda).
Impaginazione che cambia da un post all'altro (personaggio a destra/sinistra,
frase in alto/al centro), come previsto dallo stile MANO LIBERA.

Uso: python3 strumenti/post_frase.py piano.json cartella_uscita
piano.json = {"brand": "kao", "post": [{"frase": "...", "corsivo": "...",
              "sotto": "...", "posa": "calma", "schema": "destra"}, ...]}
"""
import json, sys, base64, html
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = Path(__file__).resolve().parent.parent
FONT_PF = BASE / 'fonts_libreria'

BRAND = {
    "kao": {"nome": "KAO PSICOLOGIA", "primario": "#C0177F", "fondo": "#F7F4EF",
            "ink": "#24201D", "soft": "#615851", "oro": "#B8892F"},
    "valeria": {"nome": "VALERIA FITNESS", "primario": "#0E9A8A", "fondo": "#FFF4E6",
                "ink": "#1F2A2A", "soft": "#5B6666", "oro": "#E8742A"},
    "massimo": {"nome": "MASSIMO LAVORO", "primario": "#1F3A6B", "fondo": "#F4F1EA",
                "ink": "#1C2230", "soft": "#5A6070", "oro": "#D4A017"},
}


def b64(p):
    return base64.b64encode(Path(p).read_bytes()).decode()


def pagina(brand, p):
    b = BRAND[brand]
    posa = BASE / "personaggi" / brand / "pose_belle" / f"{p['posa']}.png"
    lato = p.get("schema", "destra")           # destra | sinistra | basso
    font = "".join(
        f"@font-face{{font-family:PF;font-style:{st};font-weight:{w};src:url(data:font/woff2;base64,{b64(FONT_PF / f'playfair-display-latin-{w}-{st}.woff2')})}}"
        for w in (400, 700) for st in ("normal", "italic"))
    frase = html.escape(p["frase"])
    corsivo = html.escape(p.get("corsivo", ""))
    sotto = html.escape(p.get("sotto", ""))
    if lato == "basso":
        corpo = f"""
        <div class="testo centro" style="top:150px;left:80px;right:80px">
          <div class="frase">{frase} <em>{corsivo}</em></div>
          <div class="sotto">{sotto}</div>
        </div>
        <img class="pg" src="data:image/png;base64,{b64(posa)}" style="height:700px;left:50%;transform:translateX(-50%);bottom:196px">"""
    else:
        dx = lato == "destra"
        corpo = f"""
        <div class="testo" style="top:190px;{'left:90px' if dx else 'right:90px'};width:560px">
          <div class="frase">{frase} <em>{corsivo}</em></div>
          <div class="linea"></div>
          <div class="sotto">{sotto}</div>
        </div>
        <img class="pg" src="data:image/png;base64,{b64(posa)}" style="height:820px;{'right:70px' if dx else 'left:70px'};bottom:200px">"""
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{font}
    *{{margin:0;padding:0;box-sizing:border-box}}
    body{{width:1080px;height:1350px;background:{b['fondo']};position:relative;overflow:hidden;font-family:Montserrat,sans-serif}}
    .cornice{{position:absolute;inset:34px 34px 184px 34px;border:2px solid {b['oro']};opacity:.55}}
    .occhiello{{position:absolute;top:84px;left:0;right:0;text-align:center;font-weight:600;font-size:22px;letter-spacing:.42em;color:{b['oro']}}}
    .testo{{position:absolute}}
    .testo.centro{{text-align:center}}
    .frase{{font-family:PF;font-weight:700;font-size:64px;line-height:1.14;color:{b['ink']}}}
    .frase em{{font-weight:400;font-style:italic;color:{b['primario']};display:block;margin-top:6px}}
    .linea{{width:90px;height:4px;background:{b['primario']};margin:44px 0 30px}}
    .centro .sotto{{margin-top:30px}}
    .sotto{{font-size:30px;line-height:1.5;color:{b['soft']};font-weight:500}}
    .pg{{position:absolute;filter:drop-shadow(0 18px 24px rgba(0,0,0,.10))}}
    .banda{{position:absolute;left:0;right:0;bottom:0;height:150px;background:{b['primario']};color:#fff;text-align:center;padding-top:30px}}
    .banda .cta{{font-weight:800;font-size:44px;letter-spacing:.02em}}
    .banda .cta b{{background:#fff;color:{b['primario']};padding:2px 16px;border-radius:10px;margin:0 6px}}
    .banda .sub{{font-size:23px;margin-top:10px;opacity:.92;font-weight:500}}
    </style></head><body>
    <div class="cornice"></div>
    <div class="occhiello">{b['nome']}</div>
    {corpo}
    <div class="banda"><div class="cta">Scrivi <b>EBOOK</b> nei commenti</div>
      <div class="sub">e ti mando in privato l'ebook che ti aiuta davvero</div></div>
    </body></html>"""


def main(piano, cartella):
    d = json.loads(Path(piano).read_text())
    out = Path(cartella); out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        pg = br.new_page(viewport={"width": 1080, "height": 1350})
        for i, p in enumerate(d["post"], 1):
            pg.set_content(pagina(d["brand"], p)); pg.wait_for_timeout(400)
            f = out / f"{d['brand']}_frase_{i:02d}.png"
            pg.screenshot(path=str(f)); print(f)
        br.close()


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
