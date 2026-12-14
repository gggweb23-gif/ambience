"""Immagini AI per la copertina del romanzo «La sposa del profumo» (fal Seedream 4.5, ~0,04 $ l'una)."""
import os, json, requests, fal_client
OUT = 'annunci/copertine_romanzi/ai'; os.makedirs(OUT, exist_ok=True)
STILE = ('Luxury romance novel cover photograph, cinematic editorial fashion photography, shot on medium format, '
         'warm golden candlelight and deep shadows, rich film color grading, sensual but elegant, mysterious, dreamy atmosphere, '
         'haute couture clothing, impeccable sleek hairstyles, flawless anatomy, natural hands with five fingers, '
         'top area and lower third kept darker and uncluttered for title text, no text, no letters, no watermark. ')
IDEE = {
 'balcone': 'Night terrace of a Renaissance palazzo in Florence, the illuminated Duomo softly blurred in the background. A woman seen from behind in a backless champagne silk gown, low elegant chignon, bare shoulders; a tall dark-haired man in a perfectly tailored black tuxedo stands behind her, fastening a diamond necklace on her neck, his lips almost touching her neck, his face half in shadow.',
 'anello': 'Intimate close-up of two hands at night: a woman\'s elegant hand holding a small antique crystal perfume bottle with gold details, a man\'s hand in a black tuxedo sleeve with a cufflink sliding a diamond engagement ring onto her finger; in soft focus behind, a signed contract on dark wood and a gold fountain pen, candlelight, velvet and silk.',
 'sguardo': 'A beautiful woman in the foreground in a midnight-blue satin evening gown and diamond drop earrings, sleek dark hair, looking over her shoulder at the viewer with a mysterious half smile; behind her, out of focus, a tall man in a black tuxedo watches her from the marble staircase of a lit Tuscan villa at night.',
 'ballo': 'Grand ballroom of a Florentine palace with crystal chandeliers and golden light; a tall man in a black tuxedo holds a woman close in a waltz, she wears a flowing deep burgundy silk gown, head tilted back, eyes closed, lips parted; his face turned toward her neck, partly hidden; dreamy, intoxicating, romantic.',
}
spesa = 0
for nome, p in IDEE.items():
    for i in range(2):
        r = fal_client.subscribe('fal-ai/bytedance/seedream/v4.5/text-to-image',
                                 arguments={'prompt': STILE + p, 'image_size': {'width': 1600, 'height': 2560}, 'num_images': 1})
        open(f'{OUT}/{nome}_{i+1}.jpg', 'wb').write(requests.get(r['images'][0]['url'], timeout=120).content); spesa += 0.04
        print(nome, i + 1, 'ok')
print(f'spesa circa {spesa:.2f} $')
