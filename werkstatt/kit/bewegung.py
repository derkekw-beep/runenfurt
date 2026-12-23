"""Bewegungen: jede Funktion nimmt eine Grundhaltung und liefert fn(t) → Haltung. idle/walk laufen im Kreis (t 0..1 ohne Ende), windup/strike/die laufen einmal (t 0..1 mit Ende)."""
import numpy as np
from .figur import Haltung, misch, TAU
def weg(t): return t * t * (3 - 2 * t)
def folge(*schritte):
    """[(zeit, Haltung), …] → weich verbundene Bewegung."""
    def fn(t):
        if t <= schritte[0][0]: return Haltung(schritte[0][1])
        for (a, x), (b, y) in zip(schritte, schritte[1:]):
            if t <= b: return misch(x, y, weg((t - a) / (b - a)))
        return Haltung(schritte[-1][1])
    return fn
def stehen(h, atmen=1.5, wiegen=1.5):
    """Atmen und leichtes Wiegen."""
    def fn(t):
        k = Haltung(h); s = np.sin(TAU * t); k.dreh('brust', 'x', atmen * s); k.dreh('kopf', 'x', -atmen * s * .8); k.dreh('huefte', 'y', wiegen * np.sin(TAU * t) * .5)
        for q in 'LR':
            if q in k.ik and k.ik[q]['art'] == 'ort': k.ik[q]['ort'] = k.ik[q]['ort'] + np.array([0, 0, .012 * s])
        return k
    return fn
def beine(k, t, schritt=30, heben=48, seit=4, beuge=8):
    for q, p in (('L', 0.), ('R', .5)):
        f = TAU * (t + p); vor = schritt * np.sin(f); knie = beuge + heben * max(0., np.cos(f - .25)) ** 1.3; roll = -18 * max(0., -np.sin(f + .5)) + 10 * max(0., np.sin(f)); k.bein(q, vor=vor + beuge * .5, seit=seit, knie=knie, fuss=roll)
    return k
def gehen(h, schritt=30, heben=48, arme=22, vorlage=4, dreh=7, wiegen=3, seit=4, beuge=8, rahmen=.03, wind=.05):
    """Gehen/Laufen. arme: Schwung freier Arme; Arme mit greif() wippen nur mit. vorlage: Neigung nach vorn. Schneller Lauf: schritt 42, heben 80, vorlage 14."""
    def fn(t):
        k = Haltung(h); beine(k, t, schritt, heben, seit, beuge); s, c = np.sin(TAU * t), np.cos(TAU * t); k.dreh('huefte', 'z', -dreh * s * .5).dreh('huefte', 'y', wiegen * c); k.dreh('bauch', 'x', vorlage * .5); k.dreh('brust', 'x', vorlage * .5).dreh('brust', 'z', dreh * s * 1.3).dreh('brust', 'y', -wiegen * c * .8); k.dreh('kopf', 'x', -vorlage * .7).dreh('kopf', 'z', -dreh * s * .6)
        for q, v in (('L', -1), ('R', 1)):
            if q in k.ik:
                if k.ik[q]['art'] == 'ort': k.ik[q]['ort'] = k.ik[q]['ort'] + np.array([0, -rahmen * v * s, .025 * np.sin(2 * TAU * t)])
            else: k.dreh('oarm.' + q, 'x', -arme * v * s); k.dreh('uarm.' + q, 'x', -arme * .5 * (1 + v * s))
        k.extra['wind'] = wind; return k
    return fn
def hinken(h, **a):
    """Schleppender, ungleicher Gang (Untote, Riesen)."""
    g = gehen(h, **{'schritt': 22, 'heben': 26, 'wiegen': 7, 'dreh': 10, 'vorlage': 8, 'beuge': 12, **a}); return lambda t: g(t + .035 * np.sin(TAU * t))
def fallen(h, art='hinten', tief=None):
    """Sterben: einknicken und umfallen. art: 'hinten', 'vorn', 'seite', 'knie'."""
    def fn(t):
        k = Haltung(h); k.ik = {}; a = weg(min(1, t / .45)); b = weg(np.clip((t - .25) / .75, 0, 1)) ** 1.2; w = {'hinten': ('x', -1), 'vorn': ('x', 1), 'seite': ('y', 1), 'knie': ('x', 1)}[art]
        for q in 'LR': g = 1 if q == 'L' else -1; k.arm(q, vor=20 + 50 * a * (1 - b) - 20 * b, seit=14 + 42 * b, beuge=30 + 20 * a - 25 * b); k.bein(q, vor=(24 if art != 'hinten' else 34) * a * (1 - b * .4) + (6 * g), seit=6 + 8 * b, knie=62 * a * (1 - b * .75) + 8); k.faust(q, .5 * (1 - b) + .15)
        k.rumpf((-18 if art == 'hinten' else 26) * a * (1 - b * .6), neig=8 * a, dreh=10 * a); k.kopf((-26 if art == 'hinten' else 24) * a, neig=10 * b, dreh=18 * b); k.setz('huefte'); k.dreh('huefte', w[0], w[1] * 84 * b); k.extra['fall'] = b; k.extra['fallart'] = 0; return k
    return fn
# ---- Angriffe: jeweils (windup, strike)
def hieb(h, hoch=(.45, .10, .75), tief=(-.15, -.80, -.35), stiel_hoch=(.25, .55, .8), stiel_tief=(-.35, -.9, -.25), q='R', dreh=28, vor=12, schritt=14):
    """Einhandhieb von oben außen nach unten innen."""
    a = Haltung(h).greif(q, hoch, stiel_hoch).rumpf(-vor * .5, dreh=-dreh if q == 'R' else dreh).bein('R' if q == 'R' else 'L', vor=-schritt, knie=16).bein('L' if q == 'R' else 'R', vor=schritt * .6, knie=16)
    m = misch(a, Haltung(h).greif(q, tief, stiel_tief), .5).greif(q, (.12, -.88, .28), (-.05, -.75, .65)).rumpf(vor * .4, dreh=0)
    b = Haltung(h).greif(q, tief, stiel_tief).rumpf(vor, dreh=dreh if q == 'R' else -dreh).bein('R' if q == 'R' else 'L', vor=-schritt * 1.4, knie=20).bein('L' if q == 'R' else 'R', vor=schritt * 1.8, knie=26); return folge((0, h), (1, a)), folge((0, a), (.22, m), (.45, b), (1, misch(b, h, .75)))
def zweihand(h, d=-.22, hoch=(-.10, -.10, .82), tief=(-.30, -.78, -.42), dreh=20, vor=22, schritt=16, stiel_hoch=(.05, .85, .5), stiel_tief=(-.10, -.95, -.10)):
    """Überkopfschlag mit beiden Händen (rechts oben am Stiel, links d Meter weiter unten)."""
    a = Haltung(h).greif('R', hoch, stiel_hoch).mitgreifen('L', d).rumpf(-vor * .55, dreh=-dreh).bein('R', vor=-schritt, knie=20).bein('L', vor=schritt, knie=20); m = Haltung(a).greif('R', (-.12, -.72, .45), (-.05, -.35, .94)).rumpf(vor * .2); b = Haltung(h).greif('R', tief, stiel_tief).mitgreifen('L', d).rumpf(vor * 1.3, dreh=dreh * .6).bein('R', vor=-schritt * 1.5, knie=30).bein('L', vor=schritt * 2, knie=40); return folge((0, h), (1, a)), folge((0, a), (.2, m), (.42, b), (.62, b), (1, misch(b, h, .7)))
def rundhieb(h, d=-.22, dreh=62, vor=10, hoehe=-.05):
    """Weiter waagerechter Schwung mit beiden Händen."""
    a = Haltung(h).greif('R', (.35, -.35, hoehe + .05), (.95, .35, .2)).mitgreifen('L', d).rumpf(0, dreh=-dreh).bein('R', vor=-14, knie=20).bein('L', vor=12, knie=18); m = Haltung(a).greif('R', (-.15, -.82, hoehe), (.1, -1, .05)).rumpf(vor); b = Haltung(a).greif('R', (-.65, -.55, hoehe - .05), (-.95, .1, .05)).rumpf(vor, dreh=dreh); return folge((0, h), (1, a)), folge((0, a), (.25, m), (.5, b), (1, misch(b, h, .7)))
def stich(h, q='R', zurueck=(.25, .35, -.10), vor_=(-.02, -.95, .0), stiel=(-.05, -1, .02), dreh=26, zwei=None):
    """Stoß mit Speer oder Klinge."""
    a = Haltung(h).greif(q, zurueck, stiel).rumpf(-4, dreh=-dreh if q == 'R' else dreh).bein('R', vor=-16, knie=20).bein('L', vor=10, knie=16); b = Haltung(h).greif(q, vor_, stiel).rumpf(16, dreh=dreh if q == 'R' else -dreh).bein('R', vor=-30, knie=14).bein('L', vor=34, knie=40)
    if zwei is not None: a.mitgreifen('L' if q == 'R' else 'R', zwei); b.mitgreifen('L' if q == 'R' else 'R', zwei)
    return folge((0, h), (1, a)), folge((0, a), (.3, b), (.5, b), (1, misch(b, h, .75)))
def zaubern(h, q='R', hoch=(.10, -.35, .55), vor_=(-.05, -.95, .15), stiel_hoch=(.1, .25, 1), stiel_vor=(-.05, -.6, .8), frei=True):
    """Stab heben und nach vorn stoßen; die freie Hand formt mit."""
    o = 'L' if q == 'R' else 'R'; a = Haltung(h).greif(q, hoch, stiel_hoch).rumpf(-10, dreh=-14).kopf(-8); b = Haltung(h).greif(q, vor_, stiel_vor).rumpf(14, dreh=16).kopf(2).bein('R', vor=-14, knie=14).bein('L', vor=16, knie=20)
    if frei: a.frei(o).arm(o, vor=95, seit=38, beuge=50).faust(o, .25, .2); b.frei(o).arm(o, vor=40, seit=55, beuge=25).faust(o, .1, .1)
    return folge((0, h), (1, a)), folge((0, a), (.3, b), (.55, b), (1, misch(b, h, .75)))
def werfen(h, q='R', kraft=1.):
    a = Haltung(h).greif(q, (.40, .40, .55), (.2, .6, .8)).rumpf(-12 * kraft, dreh=-34).bein('R', vor=-18, knie=22).bein('L', vor=20, knie=20); b = Haltung(h).greif(q, (-.20, -.90, .10), (-.2, -.9, -.2)).rumpf(18 * kraft, dreh=30).bein('R', vor=-30, knie=20).bein('L', vor=26, knie=30); m = Haltung(a).greif(q, (.12, -.55, .70), (0, -.4, .9)).rumpf(4, dreh=6); return folge((0, h), (1, a)), folge((0, a), (.2, m), (.4, b), (1, misch(b, h, .7)))
def bogenschuss(h):
    """Bogen links, Sehne rechts: Auszug bis zur Wange, Loslassen. (Bogen mit gib(fig,'L',bogen()) anbringen.)"""
    seite = Haltung(h).rumpf(0, dreh=-52).kopf(0, dreh=48); a0 = Haltung(seite).greif('L', (.62, -.62, .02), (0, 0, 1)).greif('R', (-.10, -.72, -.02), (0, 0, 1), pol=(1, .3, 0)); a = Haltung(seite).greif('L', (.68, -.72, .05), (0, 0, 1)).greif('R', (.02, -.30, .10), (0, 0, 1), pol=(1, .4, .1)); b = Haltung(a).greif('R', (.22, .02, .12), (.2, 0, 1), pol=(1, .4, .1)); a0.extra['zug'] = 0; a.extra['zug'] = 1; b.extra['zug'] = 0; return folge((0, a0), (1, a)), folge((0, a), (.12, b), (.6, b), (1, a0))
def schiessen(h, stoss=.12):
    """Armbrust oder Rohr im Anschlag: zielen, Rückstoß."""
    a = Haltung(h).greif('R', (-.10, -.42, .05), (-.02, -1, .02), pol=(1, .3, -.7)).mitgreifen('L', .30).rumpf(4, dreh=-16).kopf(4, neig=6, dreh=12).bein('R', vor=-16, knie=14).bein('L', vor=14, knie=16); b = Haltung(a).greif('R', (-.10, -.42 + stoss, .10), (-.02, -.97, .20), pol=(1, .3, -.7)).rumpf(-6, dreh=-22); return folge((0, h), (.6, a), (1, a)), folge((0, a), (.12, b), (1, a))
def faustschlag(h, q='R', dreh=36):
    o = 'L' if q == 'R' else 'R'; g = 1 if q == 'R' else -1; a = Haltung(h).greif(q, (.30, .25, -.05), (0, -.3, 1)).greif(o, (.05, -.55, .10), (0, -.2, 1)).rumpf(0, dreh=-g * dreh); b = Haltung(h).greif(q, (-.15, -.98, .10), (0, -.1, 1)).greif(o, (.25, -.15, -.10), (0, -.3, 1)).rumpf(14, dreh=g * dreh).bein('R', vor=-20, knie=18).bein('L', vor=24, knie=28); return folge((0, h), (1, a)), folge((0, a), (.25, b), (.5, b), (1, misch(b, h, .75)))
