"""Donnerkeil: aus kreisenden Gewitterwolken fahren drei Blitze zugleich herab; der stärkste trifft den Oger in der Mitte, die beiden anderen einen Ritter und die Ruine."""
from karten import *
from figuren.teile_zauber1 import *


def gewitter():
    """Schwere Wolkendecke hinter den Blitzen, von unten zerrissen."""
    q = Raum((-4.4, 4.2, 3.4), (4.4, 9.2, 8.4), .09)
    n = q.verzerrt(q.rauschen(1.6, 5, 7, .54, (1.2, 1., .8), ballig=True), 1.1, .24, 3)
    d = glattstufe(3.5, 5.6, q.Z + .08 * np.abs(q.X) ** 1.5) * 1.35 - n
    return q.wolke(glattstufe(.0, .30, d), rauchstoff('#6a5f80', 3.6))


def einschlag(ort, r=.35, saat=0):
    """Glühende Spritzer und Erdbrocken am Fußpunkt."""
    rg = np.random.default_rng(saat)
    d = norm(rg.normal(size=(40, 3)) * (1, 1, .6) + (0, 0, .7))
    p = np.asarray(ort, float)
    glut_ = summe(rohr([p + a * r * .2, p + a * l], [.013, .003], 5) for a, l in zip(d[:26], rg.uniform(.3, 1.5, 26) * r * 2))
    brocken = summe(stein(k, i, .5, 9).verschoben(*(p + a * l)) for i, (a, k, l) in enumerate(zip(d, rg.uniform(.02, .085, 40), rg.uniform(.3, 1.3, 40) * r * 2)))
    return glut_, brocken


def ruine(x, y):
    """Stumpf eines Wehrturms, oben zerschlagen."""
    rg = np.random.default_rng(6)
    hoch = [3.3, 2.5, 1.9, 2.9, 3.6, 2.7, 1.6]
    N = [kasten(.44, .42, .345, .035).verschoben(0, -.95 + rg.normal() * .015, .18 + i * .36).gedreht('z', w + (i % 2) * 11 + rg.normal())
         for w, h in zip(np.linspace(-70, 70, 7), hoch) for i in range(int(h / .36))]
    return summe(N).verschoben(x, y, 0)


def szene():
    st = stimmung('gewitter', '#0c0a14', '#3a3450', '#201c24', ('#c0b4d8', 1.4), ('#a08af0', 5.))
    o, r = fig('astriese'), fig('eisenwaechter')
    oger = o.fig.g[0][0]      # ohne die Goblins im Rückenkorb
    h = Haltung(o.anims['windup'][1](1.).glied[0]).rumpf(-12, dreh=-6).kopf(-20, dreh=6).bein('L', vor=26, knie=34, seit=20).bein('R', vor=-10, knie=36, seit=20)
    h.greif('R', (-.12, -.16, .96), (.06, .06, 1), pol=(1, .2, .2)).mitgreifen('L', -.17, pol=(1, .2, .2))
    faellt = r.anims['die'][1](.42)
    gruppe = [(oger, h, (.0, .30), -6), (r.fig, faellt, (-1.42, -.20), 30), (r.fig, A.gehen(Haltung(r.anims['idle'][1](0)), 48, 88, vorlage=24)(.3), (1.30, -.45), 26)]
    oger.stell(h)
    c, M = oger.griff('R')
    keule = welt(gruppe[0], c + M @ v3(0, 0, 1.05))
    ritter = gelenk_im_bild(gruppe[1], 'brust', True)
    turm = v3(1.95, 3.4, 2.95)
    ziele = [(v3(.45, 1.2, 7.2), keule, .100), (v3(-1.25, 1.2, 7.0), ritter, .058), (v3(1.9, 3.0, 8.2), turm, .062)]
    haupt = summe(blitz(a, b, d, .11, 6, 21 + i * 4, duenn=.8) for i, (a, b, d) in enumerate(ziele))
    fuss = [gelenk_im_bild(gruppe[0], f'fuss.{q}', True) for q in 'LR']
    ellbogen, huefte = gelenk_im_bild(gruppe[0], 'uarm.L') + (.10, -.25, .0), gelenk_im_bild(gruppe[0], 'huefte') + (.45, -.55, .1)
    ueber = summe([blitz(keule - (0, .1, .1), ellbogen, .028, .16, 4, 41, 1), blitz(ellbogen, huefte, .024, .20, 4, 47, 1),
                   blitz(fuss[0], fuss[0] + (.7, -.5, -.05), .018, .22, 4, 43, 1),
                   blitz(fuss[1], fuss[1] + (-.7, -.4, -.05), .018, .22, 4, 45, 1)])
    gewitter()
    q = Raum((-2.6, -.9, -.1), (2.8, 3.6, 7.4), .08)
    hof = q.abstand(np.vstack([haupt.v[::4], ueber.v[::4]]), 1.2)
    q.wolke(.5 * np.exp(-hof / .20), rauchstoff('#8a80a0', .9, [(0., '#5a2c78', 0.), (.30, '#8a58c0', .30), (1., '#ffd8a0', 2.2)]), np.exp(-hof / .30))
    for a, b, _ in ziele:
        licht(b + (0, -.40, .2), 560, '#ffe8c0', .15)
        licht((a + b) / 2 + (0, .3, 1.2), 420, '#b8a0ff', .4)
    paare = [einschlag(b, k, i) for i, (b, k) in enumerate(((keule, .30), (ritter, .32), (turm, .45)))]
    extra = [(haupt, S.glut('#ffcc70', '#fff0c8', 3.4)), (ueber, S.glut('#ffb850', '#ffe8b0', 2.6)), (summe(p[0] for p in paare), S.glut('#ff8a30', '#ffd890', 3.)),
             (summe(p[1] for p in paare[1:]), S.fels('#4a4450', '#1c1820')), (ruine(1.95, 3.9), S.fels('#5e5a64', '#26232c'))]
    extra += himmelswand('#0a0812', '#443a60', '#8a78b8', 9, schein=(0, 3.5, 6.)) + nebelbank(5.5, '#3a3252', .55, 3.4, 6)
    return dict(gruppe=gruppe, stimmung=st, el=2, hoehe=6.3, mitte=2.85, extra=extra, dunst=0, blass=.9, fuell=.6, team=(.30, .10, .08))
