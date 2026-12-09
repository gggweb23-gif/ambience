"""Immagine del profilo di un brand LIBRERIA (Gumroad, e quella che compare
nell'anteprima quando si condivide il link del negozio).

Uguale per tutti i brand: cerchio nel colore primario, sottile anello nel
colore di accento, il personaggio del brand a mezzo busto in posa «saluta».
Nessuna scritta: il nome del brand compare già accanto all'immagine.

Uso:  python3 strumenti/avatar_brand.py valeria massimo kao
Esce: brand/<brand>/avatar.png (1000x1000) e avatar_anteprima.png
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

BASE = Path(__file__).resolve().parent.parent

# fondo (primario) e anello (accento) dai BRAND_BOOK; KAO su carta perché la maglia è fucsia
BRAND = {
    "valeria": {"fondo": "#0E9A8A", "anello": "#E8742A", "posa": "personaggi/valeria/pose_belle/saluta.png"},
    "massimo": {"fondo": "#1F3A6B", "anello": "#D4A017", "posa": "personaggi/massimo/pose_belle/saluta.png"},
    "kao":     {"fondo": "#F7F4EF", "anello": "#C0177F", "posa": "personaggi/kao/pose_belle/saluta.png"},
}

S = 1000


def avatar(nome):
    b = BRAND[nome]
    fig = Image.open(BASE / b["posa"]).convert("RGBA")
    fig = fig.crop(fig.getbbox())                       # via il trasparente
    # mezzo busto: la parte alta della figura, larga quanto il cerchio
    w = int(S * 0.78)
    fig = fig.resize((w, int(fig.height * w / fig.width)), Image.LANCZOS)
    fig = fig.crop((0, 0, fig.width, min(fig.height, int(S * 0.92))))

    tela = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    disco = Image.new("RGBA", (S, S), b["fondo"])
    tela.alpha_composite(disco)
    tela.alpha_composite(fig, ((S - fig.width) // 2, int(S * 0.13)))

    # tutto dentro il cerchio (Gumroad e WhatsApp lo mostrano tondo)
    maschera = Image.new("L", (S, S), 0)
    ImageDraw.Draw(maschera).ellipse((0, 0, S - 1, S - 1), fill=255)
    out = Image.new("RGBA", (S, S), b["fondo"])
    out.paste(tela, (0, 0), maschera)
    ImageDraw.Draw(out).ellipse((14, 14, S - 15, S - 15), outline=b["anello"], width=16)

    cartella = BASE / "brand" / nome
    out.convert("RGB").save(cartella / "avatar.png")
    tondo = Image.new("RGB", (S, S), "white")
    tondo.paste(out.convert("RGB"), (0, 0), maschera)
    tondo.resize((300, 300), Image.LANCZOS).save(cartella / "avatar_anteprima.png")
    return cartella / "avatar.png"


if __name__ == "__main__":
    for n in sys.argv[1:] or BRAND:
        print(avatar(n))
