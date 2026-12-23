"""Gesichter: aus dem Menschenkopf werden alte Frauen, Orks, Goblins, Zwerge … Kopfmaße normiert: x/y/z in halben Kopfgrößen um die Kopfmitte,
vorn = -y (Nasenspitze etwa (0,-1.1,-.42), Kinn (0,-.9,-1.1), Brauen (±.36,-.92,.04), Wangen (±.55,-.75,-.5), Ohren (±1,0,-.1))."""
import numpy as np
from .netz import glattstufe
class Gesicht:
    """Sammlung von Zügen. Benutzen: Mensch(..., formen=Gesicht().nase(1.2, haken=.4).alt()). zug(ort, radien, verschiebung) formt frei; x≠0 wirkt gespiegelt auf beide Seiten."""
    def __init__(s, *andere): s.z = [x for a in andere for x in a.z]; s.o = next((a.o for a in andere if a.o), None); s.eck = 0.
    def zug(s, ort, radien, weg, spiegel=True):
        s.z.append((ort, radien, weg))
        if ort[0] and spiegel: s.z.append(((-ort[0], *ort[1:]), radien, (-weg[0], *weg[1:])))
        return s
    # ---- fertige Züge (Stärke 1 = deutlich)
    def nase(s, lang=0., breit=0., haken=0., stups=0.): s.zug((0, -1.12, -.42), (.24, .4, .28), (0, -.42 * lang, -.40 * haken + .22 * stups)); s.zug((0, -1.02, -.16), (.20, .36, .26), (0, -.30 * haken - .10 * lang, 0)); return s.zug((.13, -1.05, -.44), (.18, .35, .16), (.16 * breit, 0, 0))
    def kinn(s, vor=0., breit=0., tief=0.): s.zug((0, -.88, -1.10), (.34, .42, .26), (0, -.34 * vor, -.18 * tief)); return s.zug((.50, -.50, -.95), (.42, .6, .34), (.26 * breit, 0, -.05 * breit))
    def wangen(s, hohl=0., knochen=0.): s.zug((.52, -.72, -.62), (.26, .4, .26), (-.18 * hohl, .16 * hohl, 0)); return s.zug((.58, -.78, -.28), (.26, .36, .15), (.14 * knochen, -.14 * knochen, .04 * knochen))
    def braue(s, wulst=0., schraeg=0.): s.zug((.36, -.93, .06), (.36, .32, .13), (0, -.24 * wulst, -.06 * wulst)); return s.zug((.16, -.98, .06), (.16, .3, .12), (0, -.05, -.14 * schraeg))
    def stirn(s, fliehend=0., hoch=0.): return s.zug((0, -.55, .95), (.9, .8, .6), (0, .30 * fliehend, -.18 * fliehend + .22 * hoch))
    def mund(s, vor=0., breit=0., herab=0.): s.zug((0, -1.0, -.76), (.34, .36, .18), (0, -.22 * vor, 0)); return s.zug((.26, -.92, -.76), (.16, .3, .14), (.12 * breit, 0, -.10 * herab))
    def unterkiefer(s, k=1.): s.zug((0, -.92, -.88), (.44, .45, .22), (0, -.30 * k, 0)); return s.zug((.55, -.45, -.95), (.45, .7, .4), (.24 * k, 0, -.06 * k))
    def ohren(s, laenge=1., hoch=.42, zurueck=.55): s.o = (laenge, hoch, zurueck); return s
    def kantig(s, k=1.): s.kinn(.1 * k, .5 * k, .1 * k).braue(.6 * k).wangen(.4 * k, .5 * k); return s
    def alt(s, k=1.): s.wangen(1.0 * k, .9 * k).braue(.6 * k, .4 * k).nase(.25 * k, .1, .35 * k).mund(-.5 * k, 0, 1.2 * k); s.zug((.33, -.86, -.12), (.26, .3, .11), (0, .10 * k, -.03 * k)); s.zug((.30, -.98, -.60), (.07, .3, .22), (.02, .10 * k, 0)); return s
    def __call__(s, fig, v):
        from .ruestung import kopfmass
        w = fig.g('kopf', 'kiefer', 'hals'); m, h = kopfmass(fig); v = v.copy(); q = (v - m) / h
        for ort, r, weg in s.z: d = np.linalg.norm((q - np.array(ort)) / np.array(r), axis=1); v += (np.exp(-d * d * 2.2) * (w > .5))[:, None] * np.array(weg) * h
        if s.o:
            L, H, Z = s.o; k = fig.koerper
            for grp, g in ((4, 1), (5, -1)):   # Ohren: Flächengruppen 4 und 5 des Grundkörpers
                i = np.unique([j for t, a in zip(k.f, fig.sets) if a == grp for j in t]); e = v[i]; wz = np.array([g * h[0] * .92, e[:, 1].mean(), e[:, 2].mean()]); d = e - wz; hh = np.clip((d[:, 2] / np.ptp(e[:, 2])) + .5, 0, 1); a = np.clip(np.abs(d[:, 0]) / h[0] * 1.2 + hh * .9, 0, 1.6); neu = wz + d * np.array([1 + .3 * L, 1 + .5 * L, 1 + .25 * L]) + (a ** 1.6)[:, None] * np.array([g * 1.25, Z, H]) * h[0] * L; t = glattstufe(.0, .4, np.abs(e[:, 0]) / h[0] - .86)[:, None]; v[i] = e * (1 - t) + neu * t
        return v
def goblingesicht(): return Gesicht().zug((0, -1.12, -.42), (.30, .42, .34), (0, -.72, -.46)).zug((0, -1.0, -.12), (.26, .4, .34), (0, -.30, .10)).zug((.42, -.95, .02), (.40, .35, .16), (0, -.26, .0)).zug((.62, -.72, -.38), (.32, .4, .26), (.20, -.12, .06)).zug((.55, -.35, -1.0), (.5, .7, .35), (.22, -.10, -.04)).kinn(.9, 0, .7).stirn(.9).wangen(.7).ohren(1.)
def orkgesicht(): return Gesicht().unterkiefer(1.3).nase(-.55, 1.2, 0, .5).braue(1.3, .8).stirn(1.1).wangen(.3, .8).mund(.8, .9, .6).ohren(.45, .25, .6)
def altegesicht(): return Gesicht().alt(1.1).nase(.40, 0, .60).kinn(1.1, 0, .4)
def zwergengesicht(): return Gesicht().nase(.45, 1.3).braue(1.1, .5).wangen(0, 1.).kinn(.3, .8)
def elfengesicht(): return Gesicht().wangen(.6, .8).kinn(-.1, -.5, .2).nase(.05, -.4).ohren(.55, .75, .55)
def hagergesicht(): return Gesicht().wangen(1.2, .7).braue(.8, .8).nase(.3, -.2, .35).mund(-.2, 0, .8)
