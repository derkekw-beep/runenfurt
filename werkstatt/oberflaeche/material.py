"""Rechnet die Materialbilder der Oberfläche: Schieferkachel, Eisenrahmen, Knöpfe, Pergament und die Kartenrahmen je Seltenheit.
Alles entsteht aus Rauschen und Abstandsfeldern, keine fremden Vorlagen. Aufruf: python material.py  →  ../../ui/stil/*.webp"""
import os
import numpy as np
from PIL import Image
ZIEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'ui', 'stil')
rng = np.random.default_rng(7)
def glatt(a, s):
    if s <= 0: return a
    fy = np.fft.fftfreq(a.shape[0])[:, None]; fx = np.fft.fftfreq(a.shape[1])[None]
    return np.fft.ifft2(np.fft.fft2(a) * np.exp(-2 * (np.pi * s) ** 2 * (fx * fx + fy * fy))).real
def rausch(h, w, s, sx=None):   # nahtloses Rauschen, 0…1
    a = rng.standard_normal((h, w))
    if sx is None: a = glatt(a, s)
    else:
        fy = np.fft.fftfreq(h)[:, None]; fx = np.fft.fftfreq(w)[None]; a = np.fft.ifft2(np.fft.fft2(a) * np.exp(-2 * np.pi ** 2 * ((s * fy) ** 2 + (sx * fx) ** 2))).real
    a -= a.mean(); return np.clip(0.5 + a / (a.std() * 4.5), 0, 1)
def fraktal(h, w, s): return sum(rausch(h, w, s / 2 ** i) / 2 ** i for i in range(4)) / 1.875
def licht(hoehe, k=1.0, l=(-0.45, -0.75, 0.6)):   # Beleuchtung aus einem Höhenbild: diffus, Glanz
    gy, gx = np.gradient(hoehe); n = np.stack([-gx * k, -gy * k, np.ones_like(hoehe)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    l = np.array(l); l = l / np.linalg.norm(l); d = np.clip((n * l).sum(-1), 0, 1); hv = l + np.array([0, 0, 1]); hv /= np.linalg.norm(hv)
    return d, np.clip((n * hv).sum(-1), 0, 1) ** 28
hx = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)])
def speichern(name, rgb, a=None, q=88):
    im = (np.clip(rgb, 0, 1) * 255).astype(np.uint8)
    if a is not None: im = np.dstack([im, (np.clip(a, 0, 1) * 255).astype(np.uint8)])
    p = os.path.join(ZIEL, name + '.webp'); Image.fromarray(im).save(p, quality=q, method=6, alpha_quality=95); print(name, im.shape[1], 'x', im.shape[0], os.path.getsize(p))
def kachel(name, dunkel, hell, n=384, rauh=1.6, streif=0.0, q=70):
    f = fraktal(n, n, 26); g = rausch(n, n, 1.1); r = np.abs(fraktal(n, n, 40) - 0.5) < 0.006
    h = f * 9 * rauh + g * 1.5 + (rausch(n, n, 0.6, 24) * streif); d, _ = licht(h, 1.0)
    c = hx(dunkel) + (hx(hell) - hx(dunkel)) * (0.25 + 0.75 * f[..., None]); c = c * (0.55 + 0.6 * d[..., None]) * (1 - 0.25 * r[..., None]); speichern(name, c, None, q)
def abstand(h, w, r, fase=True):   # Abstand nach innen vom Rand eines Rechtecks mit abgeschrägten Ecken (r Bildpunkte)
    y, x = np.mgrid[0:h, 0:w] + 0.5; d = np.minimum(np.minimum(x, w - x), np.minimum(y, h - y))
    e = (np.minimum(x, w - x) + np.minimum(y, h - y) - r) / np.sqrt(2); return np.minimum(d, e) if fase else d
def metall(h, w, hoehe, farbe, rost=0.35, kratz=0.5, tief='#0b0d0e'):
    d, s = licht(hoehe + rausch(h, w, 0.7) * 0.5 + fraktal(h, w, 9) * 2.2, 1.0); f = fraktal(h, w, 14); kr = rausch(h, w, 0.5, 16); c = hx(farbe) * (0.5 + 0.9 * d[..., None]) + s[..., None] * 0.35 * (0.4 + hx(farbe) * 0.9)
    m = np.clip((f - 0.54) * 5, 0, 1)[..., None] * rost; c = c * (1 - m) + (hx('#3b2416') * (0.5 + 0.8 * d[..., None])) * m
    return np.clip(c * (1 - kratz * 0.25 * (kr[..., None] - 0.5)), 0, 1)
def nieten(hoehe, orte, r):
    h, w = hoehe.shape; y, x = np.mgrid[0:h, 0:w] + 0.5; o = hoehe.copy()
    for cx, cy in orte: d = np.hypot(x - cx, y - cy); o = np.where(d < r, o + np.sqrt(np.clip(r * r - d * d, 0, None)) * 0.9, o - np.exp(-((d - r - 1.2) / 1.1) ** 2) * 1.4)
    return o
def leiste(d, b, hoch):   # Querschnitt einer Rahmenleiste der Breite b: außen und innen gerundet, in der Mitte eine Kehle
    t = np.clip(d / b, 0, 1); return hoch * (np.clip(t * 5, 0, 1) * np.clip((1 - t) * 5, 0, 1)) - hoch * 0.45 * np.exp(-((t - 0.5) / 0.13) ** 2)
def rahmen(name, n=144, b=15, r=17, farbe='#6c7478', rost=0.45, niete=True):
    d = abstand(n, n, r * 2); h = leiste(d, b, 5.5); o = 19
    if niete: h = nieten(h, [(o, o), (n - o, o), (o, n - o), (n - o, n - o)], 5.2)
    c = metall(n, n, h, farbe, rost); a = np.clip(d + 0.5, 0, 1) * np.clip(b - d + 0.5, 0, 1); innen = np.exp(-np.clip(d - b, 0, None) / 6) * 0.55 * (d > b)
    speichern(name, c * (a[..., None] > 0), np.maximum(a, innen))
def knopf(name, farbe, w=240, h=120, r=14, rost=0.25, rand='#1a1512'):
    d = abstand(h, w, r * 2); y, x = np.mgrid[0:h, 0:w]; hoehe = np.clip(d - 4, 0, 5) * 1.5 - 1.6 * np.exp(-((d - 13) / 1.4) ** 2); c = metall(h, w, hoehe, farbe, rost, 0.8)
    c *= (1.12 - 0.42 * (y / h))[..., None]; c = np.where((d < 3.2)[..., None], hx(rand), c); speichern(name, c, np.clip(d + 0.5, 0, 1))
def karte(name, farbe, zier=None, rost=0.3, w=420, h=546):
    d = abstand(h, w, 34); b = 17; H = leiste(d, b, 7); y, x = np.mgrid[0:h, 0:w] + 0.5
    e = (np.minimum(x, w - x) + np.minimum(y, h - y)); eck = np.clip((86 - e) / 3, 0, 1) * (d > 0); H = np.maximum(H, eck * 6.0) ; H = nieten(H, [(31, 31), (w - 31, 31), (31, h - 31), (w - 31, h - 31)], 6)
    band = np.clip((y - (h - 78)) / 2, 0, 1) * (d > b - 3); H = np.where(band > 0, 3 + 2.2 * np.exp(-((y - (h - 76)) / 2.5) ** 2), H)   # Namensleiste
    c = metall(h, w, H, farbe, rost); c = np.where(((band > 0) & (e > 86) & (y > h - 72))[..., None], c * 0.32 + hx('#0d0f10') * 0.5, c)
    if zier: k = np.exp(-((d - b * 0.5) / 2.0) ** 2) * (e > 80); c = c * (1 - k[..., None] * 0.85) + hx(zier) * k[..., None]
    a = np.clip(d + 0.5, 0, 1) * np.maximum(np.maximum(np.clip(b - d + 0.5, 0, 1), eck), band); innen = np.exp(-np.clip(d - b, 0, None) / 13) * 0.6 * (d > b)
    speichern(name, c * a[..., None], np.maximum(a, innen * (1 - a)), 86)
os.makedirs(ZIEL, exist_ok=True)
kachel('schiefer', '#121618', '#2a3134'); kachel('leder', '#1d1612', '#3a2c22', rauh=1.1); kachel('pergament', '#8d7a58', '#d9c79e', rauh=0.5, q=66)
rahmen('rahmen'); rahmen('rahmen_messing', farbe='#8d6a3a', rost=0.2); rahmen('rahmen_duenn', n=96, b=7, r=9, niete=False)
knopf('knopf', '#4a5257', rost=0.4); knopf('knopf_messing', '#8f6733', rost=0.15); knopf('knopf_siegel', '#74281f', rost=0.2); knopf('knopf_rune', '#463a68', rost=0.15); knopf('knopf_moos', '#4c5a34', rost=0.2)
karte('k_gewoehnlich', '#6a7276', rost=0.55); karte('k_selten', '#7d5636', rost=0.4); karte('k_episch', '#5b5f6c', '#7d55c4', rost=0.1); karte('k_legendaer', '#9a7638', '#e6bd66', rost=0.1); karte('k_held', '#a08146', '#8c2a22', rost=0.08); karte('k_turm', '#5c625f', rost=0.35)
