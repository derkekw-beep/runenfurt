"""Giftwolke: aus einem zerschlagenen Tonkrug quillt schwefelgrüner Dunst; ein Spießträger ist in die Knie gebrochen und ringt nach Luft, hinter ihm verschlingt die Wolke die anderen."""
from karten import *
from figuren.teile_zauber1 import *
from figuren.teile_f import lege
from figuren.teile_g import ast


def giftwolke():
    """Quellende Bäusche: vorn flach am Boden, hinten haushoch."""
    q = Raum((-2.3, -.9, -.1), (2.3, 3.9, 3.7), .045)
    ball = q.verzerrt(q.rauschen(1.15, 5, 4, .52, ballig=True), .7, .12, 2)
    weit = q.rauschen(1.8, 2, 11)
    hoch = .28 + 2.55 * glattstufe(-.2, 2.2, q.Y - .35 * np.abs(q.X)) + .55 * weit
    d = (hoch - q.Z) * .55 - (ball - .42) * 1.05
    gasse = np.exp(-(((q.X + .05) / .62) ** 2 + ((q.Y + .35) / .75) ** 2))
    d = d - 1.1 * gasse
    dichte = glattstufe(.0, .16, d) * (.55 + .45 * glattstufe(.1, .6, d))
    # Der Dunst schimmert von selbst: Buckel und obere Ränder hell, Kehlen und Fuß dunkel
    schimmer = np.clip(.10 + .20 * q.Z + 1.25 * (.55 - ball) - .35 * glattstufe(.1, .9, d), 0, 1)
    return q.wolke(dichte, rauchstoff('#8c9a3e', 9., [(0., '#3a4612', .20), (.45, '#7c8c2c', .50), (1., '#ccd078', 1.0)], .62, .35), schimmer)


def krug(ort):
    """Zerbrochener Tonkrug mit Scherben."""
    rg = np.random.default_rng(2)
    k = drehteil([(.13, 0), (.20, .10), (.235, .24), (.20, .37), (.115, .45), (.11, .49), (.135, .53)], 26, deckel=False).verdickt(.018)
    w, z = np.arctan2(k.v[:, 1], k.v[:, 0]), k.v[:, 2]
    k = k.teil(~((np.abs(w + 1.2 + .25 * np.sin(z * 30)) < .75) & (z > .10 + .06 * np.sin(w * 9))))
    scherben = summe(kasten(rg.uniform(.05, .11), .014, rg.uniform(.04, .10), .003).gedreht('x', rg.uniform(60, 110)).gedreht('z', rg.uniform(0, 360)).verschoben(rg.normal() * .22, -.20 + rg.normal() * .10, .03) for _ in range(12))
    return (k.gedreht('x', 62).gedreht('z', -52).verschoben(0, 0, .20) + scherben).skaliert(.95).verschoben(*ort)


def szene():
    st = stimmung('dunst', '#14180c', '#5c622c', '#22240f', ('#ffe6b0', 3.4), ('#b0c860', 6.))
    s, k = fig('speerwache'), fig('kiesel')
    ohne(s.fig, 'schild', 'rand', 'band', 'buckel', 'spitze', 'fuss', 'stiel', 'wickel')
    wuergt = Haltung().rumpf(52, dreh=-8, neig=4).kopf(-46, dreh=16, neig=-10).bein('L', vor=40, knie=126, seit=18, fuss=-160).bein('R', vor=26, knie=114, seit=14, fuss=-160)
    s.fig.stell(wuergt)
    aufliegen(s.fig, wuergt)
    s.fig.stell(wuergt)
    hals = s.fig.punkt('hals', s.fig.G['hals'][0])
    lege(s.fig, wuergt, 'R', hals + (-.05, -.13, .0), (.25, .1, 1), pol=(1, -.1, -.6)).faust('R', .55, .5)
    lege(s.fig, wuergt, 'L', (.44, hals[1] - .22, .10), (.95, -.2, .10), pol=(1, .5, .2)).faust('L', .15, .1)
    aufliegen(s.fig, wuergt)
    ohne(k.fig, 'klinge', 'parier', 'griff', 'knauf')
    steht = Haltung(k.anims['walk'][1](.3)).rumpf(18, dreh=-16).kopf(8, neig=14).greif('R', (-.24, -.40, -.10), (-.4, -.2, .8), pol=(1, .1, -.8))
    r = fig('eisenwaechter')
    taumelt = Haltung(r.anims['idle'][1](0)).rumpf(18, dreh=20, neig=-14).kopf(16, neig=-16).bein('L', vor=20, knie=34, seit=12).bein('R', vor=-14, knie=40, seit=14).arm('R', vor=40, seit=60, beuge=20)
    gruppe = [(s.fig, wuergt, (.14, -.10), -40), (r.fig, taumelt, (-.98, 1.30), 20), (k.fig, steht, (1.02, 1.15), -30)]
    giftwolke()
    licht((1.6, 2.2, 3.6), 300, '#d0dc78', .8)
    licht((-1.8, -.6, 2.6), 90, '#ffe2a8', .5)
    rg = np.random.default_rng(6)
    kahl = ast((1.75, 3.4, -.2), (-.15, 0, 1), 1.5, .13, 4, rg)
    extra = [(krug((-.44, -.62, .02)), S.fels('#8a5a3a', '#3a2214', 0., 2.)), (kahl, S.holz('#3a3222', '#14100a'))]
    extra += himmelswand('#0e1208', '#2c3416', '#4e5a26', 4, schein=(.9, 3.4, 4.5))
    return dict(gruppe=gruppe, stimmung=st, el=4, hoehe=2.15, mitte=.92, extra=extra, dunst=0, blass=.9, fuell=1.2)
