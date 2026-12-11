#!/usr/bin/env python3
"""Trova da solo, nella prima pagina di un ebook, il riquadro dell'illustrazione e il sigillo «EBOOK PRATICO»
(le copertine KAO hanno titoli di lunghezza diversa, quindi il riquadro non e' sempre nello stesso punto)."""
import numpy as np
from PIL import Image


def riquadro(im):
    a = np.asarray(im.convert('RGB')).astype(int); H, W, _ = a.shape
    bg = np.median(a[int(H * .02):int(H * .04), int(W * .2):int(W * .8)].reshape(-1, 3), axis=0)
    diff = np.abs(a - bg).sum(axis=2) > 60
    x0, x1 = int(W * .08), int(W * .92)
    righe = diff[:, x0:x1].mean(axis=1) > 0.55
    # blocco di righe consecutive piu' lungo = illustrazione
    best, cur, start = (0, 0), 0, 0
    for y, v in enumerate(righe):
        if v:
            if cur == 0: start = y
            cur += 1
            if cur > best[1] - best[0]: best = (start, y + 1)
        else:
            cur = 0
    y0, y1 = best
    col = diff[y0:y1].mean(axis=0) > 0.55
    bc, cur, st = (0, 0), 0, 0                                 # colonne consecutive piu' lunghe (non i bordi della pagina)
    for x, v in enumerate(col):
        if v:
            if cur == 0: st = x
            cur += 1
            if cur > bc[1] - bc[0]: bc = (st, x + 1)
        else:
            cur = 0
    return int(bc[0]), int(y0), int(bc[1]), int(y1)


def sigillo(im, box):
    """Il sigillo sta sempre nella stessa posizione rispetto al riquadro (misurato su «Figli che si confidano con te»)."""
    x0, y0, x1, y1 = box; k = (x1 - x0) / 1344
    return int(x1 - 76 * k), int(y1 - 95 * k), int(188 * k)
