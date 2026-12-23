"""Aus dem gerenderten Bild wird Handarbeit. stich(): kolorierter Holzschnitt mit Tuschelinien und Schraffur (Karten, Porträts, Menü) – male(): Ölgemälde (Pinselstriche folgen den Formen)."""
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates, convolve, zoom

def fluss(l, weit=2.6):
    """Richtung der Kanten (Einheitsvektoren tx, ty) und Ausgeprägtheit 0..1 aus dem Strukturtensor."""
    gy, gx = np.gradient(gaussian_filter(l, .7)); E, F, G = (gaussian_filter(q, weit) for q in (gx * gx, gx * gy, gy * gy)); d = np.sqrt((E - G) ** 2 + 4 * F * F); w = .5 * np.arctan2(2 * F, E - G) + np.pi / 2; return np.cos(w), np.sin(w), d / (E + G + 1e-5)
def kuwahara(b, r=5, q=7.):
    """Verallgemeinerter Kuwahara-Filter mit acht Sektoren: glättet Flächen zu Farbflecken, Kanten bleiben scharf."""
    y, x = np.mgrid[-r:r + 1, -r:r + 1]; a = np.arctan2(y, x); g = np.exp(-(x * x + y * y) / (2 * (r * .5) ** 2)) * (x * x + y * y <= r * r + .5); S = 0; W = 0
    for i in range(8):
        d = np.abs((a - i * np.pi / 4 + np.pi) % (2 * np.pi) - np.pi); k = g * np.clip(1.25 - d / (np.pi / 8), 0, 1); k[r, r] = g[r, r] * .5; k = k / k.sum(); m = np.stack([convolve(b[..., c], k, mode='nearest') for c in range(3)], -1); v = np.stack([convolve(b[..., c] ** 2, k, mode='nearest') for c in range(3)], -1) - m * m; w = 1 / (1 + (np.sqrt(np.maximum(v, 0).sum(-1)) * 26) ** q); S = S + m * w[..., None]; W = W + w
    return S / W[..., None]
def striche(n, tx, ty, lang=9):
    """Verwischt n entlang der Richtung: gibt Borstenspuren."""
    h, b = n.shape[:2]; Y, X = np.mgrid[0:h, 0:b].astype(float); s = np.zeros_like(n, float); g = 0
    for z in (1, -1):
        y, x = Y.copy(), X.copy(); px, py = tx * z, ty * z
        for i in range(lang):
            w = 1 - i / lang; s += w * (map_coordinates(n, [y, x], order=1, mode='reflect') if n.ndim == 2 else np.stack([map_coordinates(n[..., c], [y, x], order=1, mode='reflect') for c in range(n.shape[2])], -1)); g += w
            vx, vy = (map_coordinates(q, [y, x], order=1, mode='reflect') for q in (tx, ty)); f = np.sign(vx * px + vy * py) + 1e-9; px, py = vx * f, vy * f; l = np.hypot(px, py) + 1e-6; px /= l; py /= l; x += px; y += py
    return s / g
def male(b, saat=0, staerke=1., wichtig=None):
    """b: Bild 0..1 (h, b, 3). wichtig: Maske 0..1, wo Einzelheiten bleiben sollen (Gesicht). Gibt das Gemälde zurück."""
    rg = np.random.default_rng(saat); h, w = b.shape[:2]; l = b @ [.3, .59, .11]; tx, ty, k = fluss(l); u = -.7 + zoom(rg.uniform(-.75, .75, (6, 5)), (h / 6, w / 5), order=3)[:h, :w]; ruhig = np.clip(1 - k * 1.6, 0, 1)[..., None]
    ux, uy = np.cos(u), np.sin(u); f = np.sign(ux * tx + uy * ty); tx, ty = tx * (1 - ruhig[..., 0]) + ux * f * ruhig[..., 0], ty * (1 - ruhig[..., 0]) + uy * f * ruhig[..., 0]; q = np.hypot(tx, ty) + 1e-6; tx, ty = tx / q, ty / q
    fein = kuwahara(b, 3); grob = kuwahara(b, 7); grob = striche(grob, tx, ty, 7); det = np.clip(gaussian_filter(np.abs(l - gaussian_filter(l, 3)), 4) * 22, 0, 1); det = np.maximum(det, wichtig if wichtig is not None else 0)[..., None]; m = fein * det + grob * (1 - det); m = striche(m, tx, ty, 3)
    n = striche(rg.normal(size=(h, w)), tx, ty, 11); n = n / n.std(); n2 = striche(gaussian_filter(rg.normal(size=(h, w)), 1.1), tx, ty, 14); n2 = n2 / n2.std(); lm = (m @ [.3, .59, .11])[..., None]; m = m * (1 + (.022 * n + .024 * n2)[..., None] * staerke) + (.004 * n2)[..., None] * staerke
    # Farbauftrag: Kanten der Striche fangen Licht
    gx = np.gradient(gaussian_filter(n2, .8), axis=1) + np.gradient(gaussian_filter(n2, .8), axis=0); m = m + (gx * .007 * staerke)[..., None] * (.4 + lm); m = m + (b - gaussian_filter(b, (1.2, 1.2, 0))) * (.35 + .5 * det); return np.clip(m, 0, 1)
def _entlang(f, tx, ty, lang, weit):
    """Glättet f entlang der Formen: aus Kantenresten werden zusammenhängende Striche."""
    h, b = f.shape; Y, X = np.mgrid[0:h, 0:b].astype(np.float32); s = f.copy(); g = 1.
    for z in (1, -1):
        y, x = Y.copy(), X.copy(); px, py = tx * z, ty * z
        for i in range(1, lang):
            x = x + px; y = y + py; w = np.exp(-i * i / (2 * weit * weit)); s += w * map_coordinates(f, [y, x], order=1, mode='nearest'); g += w
            vx, vy = (map_coordinates(q, [y, x], order=1, mode='nearest') for q in (tx, ty)); k = np.sign(vx * px + vy * py) + 1e-9; px, py = vx * k, vy * k
    return s / g
def stich(b, saat=0, staerke=1., nah=None, linie=1., schraffur=.85, satt=.78, hell=.9):
    """Kolorierter Stich: Tuschelinien entlang der Formen, Schraffur, die sich um die Körper biegt, darunter gedämpfte Lasurfarben auf rauem Papier.
    b: Bild 0..1 (h, b, 3). nah: Karte 0..1 (1 = vorn): Ferne wird zarter gezeichnet. staerke: alles zusammen. linie, schraffur: Deckung; satt: Farbkraft; hell unter 1 hebt die Mitten, damit die Karte auch klein in der Hand lesbar bleibt."""
    b = np.clip(b, 0, 1); rg = np.random.default_rng(saat); h, w = b.shape[:2]; W = np.array([.3, .59, .11]); l = (b @ W).astype(np.float32); G = gaussian_filter; e = h / 546
    l = np.clip(l + .55 * (l - G(l, 16 * e)) + .35 * (l - G(l, 3 * e)), 0, 1); nah = np.ones((h, w)) if nah is None else np.clip(nah, 0, 1); tx, ty, _ = (q.astype(np.float32) for q in fluss(l, 2.2))
    d = _entlang((G(l, .75) - .985 * G(l, 1.25)).astype(np.float32), tx, ty, 7, 2.6); tusche = np.clip(np.where(d > .004, 0., -np.tanh(130 * (d - .004))), 0, 1) * linie * (.35 + .65 * nah)
    y, x = np.mgrid[0:h, 0:w]; t = G(l, 1.2); form = G(l, 5) * 9.; zittern = zoom(rg.normal(size=(9, 8)), (h / 9, w / 8), order=3)[:h, :w] * .5
    def lage(winkel, abstand, ab, voll): p = (x * np.cos(winkel) + y * np.sin(winkel)) * 2 * np.pi / abstand + form + zittern; br = np.clip((ab - t) / (ab - voll), 0, 1); return np.clip((np.sin(p) * .5 + .5 - (1 - br * .8)) * 3.2, 0, 1)
    s = np.clip(lage(.72, 3.6, .40, .06) * .55 + lage(-.62, 3.9, .22, .02) * .55, 0, 1) * schraffur * np.clip(nah * 1.25 - .12, .06, 1)
    f = kuwahara(b, 3); fl = (f @ W)[..., None]; f = fl + (f - fl) * satt; f = np.clip(f * (1 + .5 * (l[..., None] - fl)), 0, 1); papier = 1 + (.10 * G(rg.normal(size=(h, w)), .6) + .05 * zoom(rg.normal(size=(12, 10)), (h / 12, w / 10), order=3)[:h, :w])[..., None]
    f = f * np.array([1.03, 1., .93]) * papier; a = np.clip(tusche * .92 + s * .62, 0, 1)[..., None]; r = np.clip(f * (1 - a) + np.array([.055, .045, .045]) * a, 0, 1) ** hell; return r * staerke + b * (1 - staerke) if staerke < 1 else r
def nachziehen(s, a, staerke=.55):
    """Dieselbe Handschrift für die kleinen Bilder im Spiel: Tuschelinien und kräftigere Zeichnung, ohne Schraffur. s: Farbe (h, b, 3), a: Deckung (h, b)."""
    p = 10; q = np.pad(np.where(a[..., None] > .5, s, .12), ((p, p), (p, p), (0, 0)), constant_values=.12); r = stich(q, 1, 1., None, staerke, 0., .95, 1.)[p:-p, p:-p]; k = np.clip((a[..., None] - .5) * 4, 0, 1); return s * (1 - k) + r * k
