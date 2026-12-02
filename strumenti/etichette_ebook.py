"""Etichette della copertina "Cornice" per i due tipi di ebook (1 dic 2026, Giorgio).
2 dic (Giorgio): linguaggio unico ovunque, sempre "ebook" (mai manuale o guida)."""


def ETICHETTE(ap):
    if ap:   # approfondimento: si scopre il perche', niente risultati da raggiungere
        return {'{{L2}}': 'RIFLESSIONI<br>GUIDATE', '{{N3}}': '7', '{{L3}}': 'GIORNI PER<br>CONOSCERTI',
                '{{SIGILLO}}': 'EBOOK<b>PRATICO</b>NON SOLO<br>DA LEGGERE', '{{PIEDE}}': 'UN VIAGGIO PER CONOSCERTI MEGLIO, PASSO DOPO PASSO'}
    return {'{{L2}}': 'ESERCIZI<br>PRATICI', '{{N3}}': '2', '{{L3}}': 'SETTIMANE<br>PRIMI RISULTATI',
            '{{SIGILLO}}': 'EBOOK<b>PRATICO</b>NON SOLO<br>DA LEGGERE', '{{PIEDE}}': 'UN EBOOK PER MIGLIORARE, PASSO DOPO PASSO'}
