"""Goblintunnel: der Boden bricht auf, unter einem Bohrgestell klettern Goblins aus dem Stollen."""
from karten import *
from figuren.teile_f import lege


def erdwall(r=1.05, hoch=.52, saat=2):
    """Aufgeworfener Erdring mit Loch in der Mitte, vorn niedergetreten."""
    a = np.linspace(0, TAU, 90, endpoint=False)
    q = np.linspace(.36, 1.75, 34)
    g = []
    for w in a:
        vorn = glattstufe(.75, .1, abs((w + np.pi / 2 + np.pi) % TAU - np.pi) / np.pi * 2)
        g.append([(np.cos(w) * r * s, np.sin(w) * r * s, hoch * (1 - .62 * vorn) * np.exp(-((s - .86) / .36) ** 2) - 1.3 * glattstufe(.60, .36, s)) for s in q])
    N = gitter(np.array(g), True)
    N.v += fraktal(N.v, 2.6, 5, saat)[:, None] * np.array([.05, .05, .16])
    return N


def bohrgestell():
    """Dreibein aus Stämmen, daran die eiserne Bohrschnecke mit Kurbelrad."""
    spitze = v3(.05, .75, 2.55)
    holz_ = [stamm(p, spitze + d, .075, 0, i) for i, (p, d) in enumerate((((-1.05, .35, -.1), (.06, 0, .12)), ((1.15, .45, -.1), (-.06, .02, .10)), ((.10, 1.85, -.1), (0, -.08, .14))))]
    holz_ += [balken((-.70, .52, 1.05), (.76, .58, 1.10), .09), balken((-.45, .45, 1.72), (.50, .62, 1.70), .08)]
    seil = [ring(.12, .022, 16, 6).gedreht('x', 14 * i).verschoben(*(spitze + (0, 0, -.05 + .035 * i))) for i in range(4)]
    t = np.linspace(0, 1, 120)
    r = .30 * (1 - t) ** .75 + .03
    a = t * TAU * 5
    P = np.stack([np.stack([.03 * np.cos(a), .03 * np.sin(a), 1.75 - 1.6 * t], 1), np.stack([r * np.cos(a), r * np.sin(a), 1.71 - 1.6 * t], 1)], 1)
    schnecke = gitter(P).verdickt(.022) + rohr([(0, 0, 2.45), (0, 0, .8), (0, 0, .05)], [.05, .05, .004], 10, 12)
    rad = ring(.34, .030, 30, 8).verschoben(0, 0, 1.98) + summe([zylinder((0, 0, 1.98), (.34 * np.cos(w), .34 * np.sin(w), 1.98), .018) for w in np.linspace(0, TAU, 7)[:6]])
    hin = lambda n: n.gedreht('y', 5).verschoben(.02, .72, .10)
    return [(summe(holz_), S.holz('#5a4028')), (summe(seil), S.tuch('#7a6a50', '#2c2318')), (hin(schnecke), S.eisen(rost=.9, dunkel='#3a322c')), (hin(rad), S.schwarzstahl())]


def szene():
    w, d = fig('wicht'), fig('dornwerfer')
    steigt = Haltung(w.anims['idle'][1](0)).rumpf(44, dreh=-14).kopf(-46, dreh=10).bein('L', vor=100, knie=96, seit=20).bein('R', vor=10, knie=60, seit=12)
    steigt.boden = False
    lege(w.fig, steigt, 'R', (-.36, -.12, 1.14), (-.05, .30, 1), pol=(1, .8, -.3))
    lege(w.fig, steigt, 'L', (.36, -.52, .46), (.2, -.9, .2), pol=(1, .2, .3)).faust('L', .45, .4)
    draengt = Haltung(d.anims['idle'][1](.4)).rumpf(26, dreh=-10).kopf(-26, dreh=12)
    draengt.boden = False
    late = Haltung(w.anims['windup'][1](1)).kopf(-8, dreh=16)
    gruppe = [(w.fig, steigt, (.0, -.18, -.02), -4), (d.fig, draengt, (.50, .52, -.28), -26), (w.fig, late, (-.66, 1.45, .16), -2)]
    laterne = v3(.62, -.42, .30)
    licht_ = [(stein((.045, .045, .075), 2, .2, 10).verschoben(*laterne), S.glut('#ff8a2a', '#ffe0a0', 16.)), (summe([zylinder(laterne + (x, y, -.10), laterne + (x, y, .12), .007) for x in (-.07, .07) for y in (-.07, .07)]) + kasten(.18, .18, .03, .008).verschoben(*(laterne + (0, 0, -.11))) + drehteil([(.13, .12), (.05, .20), (0, .21)], 4, deckel=False).verschoben(*laterne) + ring(.05, .008, 14, 5).gedreht('x', 90).verschoben(*(laterne + (0, 0, .25))), S.schwarzstahl())]
    zimmerung = summe([balken((-.62, .06, -.5), (-.52, .02, .62), .10), balken((.66, .06, -.5), (.56, .02, .60), .10)])
    extra = [(erdwall(), S.fels('#54422e', '#231a10', 0., 2.2, .3)), (steine((0, 0), 1.5, 46, (.04, .13), 7, .12), S.fels('#6e6456', '#2e2820')), (zimmerung, S.holz('#5a4028'))] + bohrgestell() + licht_
    return dict(gruppe=gruppe, stimmung='nacht', el=7, hoehe=2.05, mitte=.98, extra=extra, fuell=1.6)
