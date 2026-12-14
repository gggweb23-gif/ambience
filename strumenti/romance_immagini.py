"""Immagini AI per la copertina del romanzo «La sposa del profumo» (fal Seedream 4.5, ~0,04 $ l'una)."""
import os, json, requests, fal_client
OUT = 'annunci/copertine_romanzi/ai'; os.makedirs(OUT, exist_ok=True)
STILE = ('Luxury romance novel cover photograph, cinematic editorial fashion photography, shot on medium format, '
         'warm golden candlelight and deep shadows, rich film color grading, sensual but elegant, mysterious, dreamy atmosphere, '
         'haute couture clothing, impeccable sleek hairstyles, flawless anatomy, natural hands with five fingers, '
         'top area and lower third kept darker and uncluttered for title text, absolutely no text, no typography, no title, no letters, no watermark, no logo. ')
IDEE = {
 'vino': 'Candlelit ancient wine cellar in the Langhe hills at night, oak barrels and stone arches; a woman in a flowing emerald-green silk gown, auburn hair loosely pinned, leans against a barrel holding a glass of red wine, looking down with a secret smile; behind her, in the shadows, a tall man in an open white shirt and dark waistcoat, face half hidden, watches her. Emerald and amber tones.',
 'venezia': 'Venice at night in winter fog, a deserted canal with a black gondola and lanterns; a woman in a silver-blue satin gown and an ornate Venetian lace mask, standing on a small stone bridge, looking back over her shoulder; a tall man in a long black coat and tuxedo stands at the foot of the bridge, face in shadow. Silver, deep blue and candlelight tones.',
 'proibita': 'Florence at night in the rain, wet cobblestones reflecting golden street lamps; a woman in a crimson silk gown under a black umbrella, dark hair in a sleek low bun, holding a sealed envelope with red wax; a man in a dark overcoat stands very close behind her, his hand touching her wrist, his face hidden by the umbrella edge. Crimson and black tones, forbidden tension.',
 'ultima': 'Abandoned Tuscan villa at night, dust and moonlight, dozens of candles; a young woman in a vintage ivory lace wedding gown with a long veil stands with her back to us before a tall gilded mirror, holding an old torn black-and-white photograph; in the mirror reflection a man stands in the doorway, only his silhouette visible. Ivory, sepia and gold tones, haunting mystery.',
}
spesa = 0
for nome, p in IDEE.items():
    for i in range(2):
        r = fal_client.subscribe('fal-ai/bytedance/seedream/v4.5/text-to-image',
                                 arguments={'prompt': STILE + p, 'image_size': {'width': 1600, 'height': 2560}, 'num_images': 1})
        open(f'{OUT}/{nome}_{i+1}.jpg', 'wb').write(requests.get(r['images'][0]['url'], timeout=120).content); spesa += 0.04
        print(nome, i + 1, 'ok')
print(f'spesa circa {spesa:.2f} $')
