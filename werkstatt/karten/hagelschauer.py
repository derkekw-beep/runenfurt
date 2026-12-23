"""Pfeilhagel: unter fahlem Himmel gehen Hunderte Pfeile schräg auf eine Goblinrotte nieder; der vorderste duckt sich unter ein gespicktes Brett von Schild."""
from karten import *
from figuren.teile_zauber1 import *

RICHTUNG = norm(v3(.46, -.20, -.86))


def pfeile(orte, richtungen, lang=.92, saat=0):
    """Schwere Kriegspfeile, Spitze am Ort. → [(Netz, Stoff)]"""
    schaft, spitze, feder = [], [], []
    vorlage = [zylinder((0, 0, -lang), (0, 0, -.05), .0105, .0105, 6), klinge(.13, .052, .018, .9, 4, verjuengung=1.).verschoben(0, 0, -.13),
               summe(umriss([(.008, -lang + .02), (.055, -lang - .02), (.055, -lang + .13), (.008, -lang + .20)], .006).gedreht('z', a) for a in (0, 120, 240))]
    rg = np.random.default_rng(saat)
    for o, d in zip(orte, richtungen):
        M = ausrichten((0, 0, 1), d) @ rot('z', rg.uniform(0, 360))
        for liste, n in zip((schaft, spitze, feder), vorlage):
            liste.append(n.matrix(M, o))
    return [(summe(schaft), S.holz('#6a5034', '#2a1c10')), (summe(spitze), S.eisen(rost=.6)), (summe(feder), S.tuch('#8a8070', '#3a342c'))]


def szene():
    st = stimmung('pfeile', '#5a646c', '#c4b89c', '#4a4032', ('#fff0d4', 4.4), ('#c8d4e0', 5.))
    w = fig('wicht')
    a = w.anims
    rg = np.random.default_rng(12)

    # Der Vorderste kauert und hält den Schild über den Kopf, einer wird getroffen, einer rennt
    kauert = Haltung(a['walk'][1](.1)).rumpf(26, dreh=-6).kopf(-44, dreh=-8, neig=-8).bein('L', vor=62, knie=84, seit=16).bein('R', vor=14, knie=70, seit=14)
    kauert.greif('L', (.10, -.30, .92), (.5, .3, .5), pol=(1, -.2, .2)).faust('L', .9, .8)
    getroffen = Haltung(a['idle'][1](0)).rumpf(-24, dreh=18, neig=8).kopf(-34, dreh=-12).bein('L', vor=34, knie=34, seit=14).bein('R', vor=-10, knie=46, seit=16)
    getroffen.arm('L', vor=60, seit=70, beuge=30).arm('R', vor=30, seit=84, beuge=20).faust('L', .3, .2)
    rennt = A.gehen(Haltung(a['idle'][1](0)), 46, 88, vorlage=26, seit=8, beuge=22)(.68).kopf(-20, dreh=-24)
    gruppe = [(w.fig, kauert, (-.16, -.40), -16), (w.fig, getroffen, (.66, .75), -28), (w.fig, rennt, (-.86, 1.15), 26), (w.fig, a['walk'][1](.5), (.25, 2.5), -10)]

    # Schild aus Brettern über der Faust des Vordersten
    w.fig.stell(kauert)
    faust = welt(gruppe[0], w.fig.griff('L')[0])
    N = norm(v3(-.40, .16, .86))
    M = ausrichten((0, -1, 0), N)
    schild = [(n.skaliert(1.25).matrix(M, faust + N * .06), s) for _, n, s in R.rundschild(.34, .075, False)]

    # Pfeile in der Luft, im Boden, im Schild und in den Getroffenen
    luft = np.c_[rg.uniform(-2.2, 1.5, 95), rg.uniform(-.7, 5.5, 95), rg.uniform(1.0, 4.2, 95)]
    luft = luft[(np.abs(luft[:, 0] + .1) > .5) | (luft[:, 2] > 1.9) | (luft[:, 1] > 1.6)]
    boden_ = np.c_[rg.uniform(-1.7, 1.7, 46), rg.uniform(-1.1, 5., 46), rg.uniform(-.20, -.08, 46)]
    ebene = np.cross(N, (0, 1, 0)), np.cross(N, np.cross(N, (0, 1, 0)))
    im_schild = np.array([faust + N * .05 + ebene[0] * x + ebene[1] * y for x, y in ((.20, .10), (-.16, .20), (.05, -.24), (-.24, -.10))])
    im_leib = np.array([gelenk_im_bild(gruppe[1], 'brust', True) + (.02, .05, -.14), gelenk_im_bild(gruppe[1], 'oschenkel.L') + (.06, -.04, -.10)])
    orte = np.vstack([luft, boden_, im_schild, im_leib])
    richt_ = norm(RICHTUNG + rg.normal(size=(len(orte), 3)) * np.r_[np.full(len(luft), .035), np.full(len(boden_), .13), np.full(6, .07)][:, None])
    extra = pfeile(orte, richt_, 1.0) + schild
    extra += himmelswand('#59646e', '#cfc2a4', '#f0e2bc', 3, schein=(-1.5, 2.5, 7.), wolken=.9) + nebelbank(4.2, '#b8ac92', .55, 2.4, 2) + nebelbank(8., '#c2b698', .7, 4., 5)
    return dict(gruppe=gruppe, stimmung=st, el=4, hoehe=2.55, mitte=1.16, extra=extra, dunst=.35, team=(.36, .12, .08), blass=.8, fuell=1.6)
