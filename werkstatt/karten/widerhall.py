"""Widerhall: eine gewaltige Bronzeglocke schwingt, bleiche Abbilder ihres Schlags hängen noch in der Luft, der Boden wirft Ringe;
ein Skelett hängt am Seil, ein Goblin hält sich die Ohren zu."""
from karten import *
from figuren.teile_zauber2 import *
from figuren.teile_g import RUNEN

JOCH = np.array([.12, 1.15, 2.92])      # Drehpunkt der Glocke
SCHWUNG = 24                             # Grad, um die sie ausschlägt
UNTER = np.array([-.35, 1.0])            # Mitte der Wellen im Boden


def glocke():
    """Glocke mit der Krone im Ursprung, Mündung nach unten; Rippen, Runenband, Sprung. → [(Netz, Stoff)]"""
    profil = [(.02, -.10), (.30, -.10), (.44, -.16), (.51, -.30), (.545, -.55), (.60, -.90), (.70, -1.22), (.86, -1.50), (.93, -1.62), (.90, -1.68)]
    p = kurve(np.array([(r, 0, z) for r, z in profil]), 46)[:, (0, 2)]
    mantel = drehteil(p[::-1], 90, deckel=False).verdickt(.075).genarbt(.010, 4., 3)
    reifen = summe(ring(r, .022, 80, 8, 1.1).verschoben(0, 0, z) for r, z in ((.535, -.42), (.555, -.62), (.655, -1.10), (.905, -1.58)))
    krone = summe(rohr([(np.cos(a) * .07, np.sin(a) * .07, -.12), (np.cos(a) * .22, np.sin(a) * .22, .02), (np.cos(a) * .16, np.sin(a) * .16, .20), (0, 0, .24)], .045, 8, 14) for a in np.arange(0, TAU, TAU / 5))
    zeichen = []
    for i in range(16):
        for x0, z0, x1, z1 in RUNEN[(i * 3) % len(RUNEN)]:
            q = np.array([(x0, z0), (x1, z1)]) * (.066, .125) + (0, -.86)
            zeichen.append(rohr([(x, -(.605 + .055 * (-z - .74) / .24), z) for x, z in q], .015, 6).gedreht('z', i * 22.5 + 6))
    kloeppel = rohr([(0, 0, -.3), (0, 0, -1.4)], .035, 8, 8) + kugel((.13, .13, .16), 18, 12, (0, 0, -1.52)) + rohr([(0, 0, -1.6), (0, 0, -1.86)], .045, 8, 4)
    return [(mantel, S.bronze(farbe='#b08a50', dunkel='#5a7862', rost=.2)), (reifen + krone, S.bronze(farbe='#a88350', dunkel='#4a4a34')), (summe(zeichen), S.glut('#d8892c', '#ffd890', 2.6)), (kloeppel.gedreht('y', 16), S.eisen(rost=.9))]


def schwebt(teile, grad, zurueck=0.):
    return [(n.gedreht('x', -25).gedreht('y', grad).verschoben(*JOCH + (0, zurueck, 0)), st) for n, st in teile]


def wellen(x, y):
    """Der Schlag hebt die Erde in Ringen."""
    r = np.hypot(x - UNTER[0], y - UNTER[1])
    return .12 * np.exp(-r / 2.4) * np.cos(r * TAU / .58) * glattstufe(.15, .6, r)


def geruest():
    holz_ = S.holz('#4a3526', '#1a100a')
    b = [balken((-1.75, 1.15, 3.12), (1.95, 1.15, 3.12), .24)]
    for x in (-1.55, 1.75):
        b += [balken((x, 1.15, -.1), (x, 1.15, 3.1), .20), balken((x, 1.15, 2.3), (x + (.62 if x < 0 else -.62), 1.15, 3.05), .13), balken((x, 1.9, -.1), (x, 1.2, 1.9), .13)]
    beschlag = summe(ring(.15, .025, 24, 6, 2.).gedreht('y', 90).verschoben(x, 1.15, 3.12) for x in (-.18, .42))
    return [(summe(b), holz_), (beschlag, S.eisen(rost=1.))]


def szene():
    k, g = fig('kiesel'), fig('wicht')
    leere_haende(k.fig)
    leere_haende(g.fig)
    guss = glocke()
    nachhall = [(schwebt(guss[:2], SCHWUNG - 20 * i, .34 * i), erscheinung('#d8b880', '#6a6a50', d, (-1., 0, 0), a, a + .9, i, .4, .04)) for i, d, a in ((1, .80, -1.75), (2, .55, -2.05))]
    geister = [(n, st) for teile, st in nachhall for n, _ in teile]
    seil_oben, griff_ = JOCH + (-1.0, -.45, .30), np.array([-1.02, -.42, 1.42])
    seil = rohr([seil_oben, seil_oben * .5 + griff_ * .5 + (.05, 0, 0), griff_, griff_ + (.03, -.02, -.5), griff_ + (-.05, 0, -1.3)], .022, 7, 30)
    rad = [(balken(JOCH + (-1.05, -.35, .30), JOCH + (.1, -.05, .1), .09), S.holz('#4a3526', '#1a100a'))]
    haengt = Haltung(k.anims['idle'][1](0)).rumpf(-10, dreh=10).kopf(-14, dreh=16, neig=-10).greif('R', (.42, -.40, .80), (0, .1, 1)).mitgreifen('L', -.16).bein('L', vor=46, knie=74, seit=8).bein('R', vor=14, knie=52, seit=8)
    haengt.boden = False
    haelt = Haltung(g.anims['idle'][1](0)).rumpf(40, dreh=-14, neig=8).kopf(-12, neig=-12).frei('R').frei('L')
    for q in 'LR':
        haelt.greif(q, (.06, -.36, .34), (-.2, .5, .8), pol=(1, -.3, .1)).faust(q, .25, .2)
    haelt.bein('L', vor=66, knie=96, seit=18).bein('R', vor=40, knie=104, seit=18)
    staub = dunst(saum((*UNTER, 0), 1.75, .30, 9, 0, 200, saat=5), '#a8a48c', 1.8, 2., .6, .6, 5)
    erde = abgrundfels('#8a8064', '#565038', '#1a1810', oben=-5., unten=-6., skala=.8)
    gruppe = [(k.fig, haengt, (-.74, -.22, .29), -14, 1.05), (g.fig, haelt, (.98, -.25), -22, 1.)]
    return gehoben(1.0, gruppe, [himmel('glocke', (.6, .5), .5, 5)] + schwebt(guss, SCHWUNG) + geister + geruest() + rad + [
                   (seil, S.tuch('#8a7450')), (flugsteine((*UNTER, .15), 60, 1.7, (.02, .06), 4, (0, 0, .5), .5), erde), staub, huegel(erde, 5, 6., 190, .25, wellen)],
                   1.62, stimmung='glocke', el=9, hoehe=3.5, fuell=1.3, dunst=.3)
