"""Assassine: ganz vermummt, Kopftuch mit langen flatternden Enden in Teamfarbe, zwei Krummdolche, lauernd geduckt; Ansturm als Sprunglauf."""
from .teile_c import *


def vermummung(fig, team, innen):
    """Tuch um Kopf und Gesicht: nur ein Sehschlitz bleibt; darüber drei schräge Wickel."""
    m, h = kopfmass(fig)
    q = (fig.koerper.v - m) / h
    schlitz = (np.abs(q[:, 0]) < .74) & (q[:, 2] > -.27) & (q[:, 2] < .10) & (q[:, 1] < -.25)
    w = (fig.g('kopf', 'kiefer', 'hals') > .5) & ~schlitz
    fig.teil('gesichtstuch', fig.huelle(w, .014, .006, 9), innen, fein=1)
    n = kugel((1.08, 1.06, .62), 28, 12, (0, .04, .66))
    for hoch, kippx, kippy, weit, r in ((.36, -9, 6, 1.10, .16), (.55, 7, -8, 1.06, .18), (.80, -4, 5, .88, .20)):
        n = n + ring(weit, r, 44, 9, 1.3).gedreht('x', kippx).gedreht('y', kippy).verschoben(0, .02, hoch)
    n = n.genarbt(.030, 5.)
    trage(fig, 'kopf', [('wickeltuch', n, team)], m, h)
    schal = sum((ring(1.12 + .10 * i, .24, 44, 9, 1.1).gedreht('x', 8 - 7 * i).gedreht('y', 5 - 9 * i).verschoben(0, .02, -1.16 - .26 * i) for i in (0, 1)), LEER).genarbt(.05, 4.).skaliert(*h).verschoben(*m)
    fig.teil('schal', fig.mit_gewicht(schal, 6, ['hals', 'brust', 'kopf']), team)


def tuchbahn(fig, stoff, ort, laenge, breite, seite, name, knochen, schwung):
    """Loses Tuchende: beginnt schmal am Knoten, weht nach hinten unten."""
    u, t = np.linspace(-1, 1, 7), np.linspace(0, 1, 18)
    P = np.array([[(ort[0] + seite * .10 * tt + uu * breite / 2 * (.35 + .65 * glattstufe(0, .35, tt)), ort[1] + laenge * .62 * tt + .018 * np.sin(tt * 9 + uu), ort[2] - laenge * .72 * tt ** 1.2 + .016 * np.sin(tt * 11 + seite) + (.05 * uu * uu * (tt > .95))) for tt in t] for uu in u])
    n = gitter(P).verdickt(.005)
    n.w = fig.w_starr(len(n.v), knochen)
    fig.teil(name, n, stoff, schwung=schwung)


def bau():
    fig = Mensch('frau', hoehe=1.68, haut=S.haut('#8e6a54', '#74503f', '#3c281e', fleck=.2, falten=.15, dreck=.6), formen=Gesicht().braue(.4, 1.).wangen(.3, .4),
                 masse={'kopf': 1.15, 'hand': 1.30, 'oarm': (1.04, 1.02), 'uarm': (1.04, 1.06), 'brust': (1., 1.0, .96), 'schluessel': (1.08, 1.0), 'oschenkel': (.96, 1.06), 'uschenkel': (.98, 1.08), 'fuss': 1.15})
    nur_haut(fig, 'kopf', *HAENDE)
    fig.teil('augen', fig.augen, S.auge('#b58a3a', '#c9bea6'))
    brauen(fig, S.haar('#15100d', '#2c221b'), .12, .13)
    team = S.tuch(team='haupt')
    dunkel, erde = S.tuch('#35302b', '#1a1714'), S.tuch('#6a5c47', '#3b3226', boden=.2)
    leder = S.leder('#4a3222', '#21130b')
    vermummung(fig, team, dunkel)
    m, h = kopfmass(fig)
    knoten = m + h * (.35, 1.08, .30)
    trage(fig, 'kopf', [('knoten', kugel((.050, .040, .042), 12, 8).genarbt(.008, 20), team)], knoten)
    tuchbahn(fig, team, knoten, .92, .15, .8, 'tuchende1', {'kopf': .8, 'brust': .2}, liegend(wehen(.11, richtung=(.25, .9, .30), wellen=4.)))
    tuchbahn(fig, team, knoten, .70, .13, -1.0, 'tuchende2', {'kopf': .8, 'brust': .2}, liegend(wehen(.09, richtung=(-.3, .9, .35), wellen=5.)))

    # Weite Hose, in Wickel gestopft; Jacke überkreuz gewickelt; Schärpe mit Lendentuch
    hose(fig, erde, .040, 1.42, 16)
    wadenwickel(fig, S.tuch('#4b4238', '#292219', boden=.3), .18, 1.0, 8, .015)
    stiefel(fig, S.leder('#33241a', boden=.1), .06, .014, spitz=.015)
    hemd(fig, dunkel, .019, 1.55, .50, .03)
    wadenwickel(fig, S.tuch('#5d5142', '#33291f'), .28, .98, 5, .014, knochen='uarm')
    schienen(fig, leder, ('uarm',), .030, .16, .74)
    riemen(fig, (-.07, .83), (.085, .63), S.tuch('#5a4e3f', '#30281f'), .085, .008, .030, 'wickelbahn1')
    riemen(fig, (.07, .83), (-.085, .63), S.tuch('#51463a', '#2c241c'), .085, .008, .034, 'wickelbahn2')
    fig.teil('schaerpe', fig.guertel(.625, .105, .016, .030), team)
    for name, bogen, tief in (('lende', (-24, 24), .31), ('lende_h', (152, 208), .28)): fig.teil(name, fig.rock(.60, tief, weite=.07, falten=4, ab=.050, bogen=bogen, zipfel=.06, nu=18, nv=16), team, schwung=wehen(.05))
    fig.teil('gurt', fig.guertel(.612, .032, .010, .055), leder)
    trage(fig, 'huefte', tasche(.085, .095, .045, leder), koerperpunkt(fig, -98, .605, .075), 1.05, rot('z', -98))
    scheiden = sum((kasten(.055, .020, .28, .008).verschoben(0, 0, -.14).matrix(rot('z', 180) @ rot('y', g * 38), v3(g * .06, 0, 0) + koerperpunkt(fig, 180, .635, .085)) for g in (1, -1)), LEER)
    fig.starr('scheiden', scheiden, 'huefte', leder)
    schulterplatte(fig, leder, .088, 3, 'L')

    # Zwei Krummdolche: rechts mit der Spitze voran, links verkehrt gefasst
    klingen = lambda: R.schwert(.40, .056, .085, .13, kruemmung=.13, verjuengung=.95, knauf=.020, eis=S.eisen('#a4a8ac', '#4e5054', rost=.25), zier=S.bronze(), gr=S.leder('#1d1410'))
    gib_los(fig, 'R', klingen(), 1.38)
    gib_los(fig, 'L', klingen(), 1.38, kipp=180)

    # Lauern: tief geduckt, Klingen offen
    ruhe = Haltung().dreh('huefte', 'x', 10).rumpf(26, dreh=12).kopf(-30, dreh=-10).bein('L', vor=62, seit=17, knie=74, ein=-14)
    aufsetzen(fig, ruhe, 'R', 14, 18, -26)
    ruhe.greif('R', (.38, -.52, -.42), (.10, -.95, .32), pol=(1, .5, -.3)).greif('L', (.20, -.62, -.10), (.25, .10, 1), pol=(1, .4, -.4)).faust('R').faust('L')

    def huschen(t):
        k = A.gehen(ruhe, 40, 62, vorlage=8, dreh=8, wiegen=2, seit=9, beuge=30, rahmen=.10, wind=.16)(t)
        return k

    def sprung(t):
        """Ansturm: ein weiter Satz je Bein, dazwischen kurz am Boden."""
        k = Haltung(ruhe)
        for q, p in (('L', 0.), ('R', .5)):
            w = TAU * (t + p)
            vor = 58 * np.sin(w)
            k.bein(q, vor=vor + 14, seit=7, knie=16 + 88 * max(0., np.cos(w - .55)) ** 1.6 + 10 * max(0., -np.sin(w)), fuss=-26 * max(0., -np.sin(w)))
        s = np.sin(TAU * t)
        k.dreh('huefte', 'z', -10 * s)
        k.rumpf(40, dreh=16 * s).kopf(-46, dreh=-10 * s)
        k.greif('R', (.42, .30 - .22 * s, -.55), (.15, .75, .55), pol=(1, .3, .2)).greif('L', (.42, .30 + .22 * s, -.55), (.20, .1, 1), pol=(1, .3, .2))
        k.wurzel(z=.20 * abs(s) ** 1.2)
        k.extra['wind'] = .34
        return k

    # Angriff: beide Klingen hinter die Schulter, dann Ausfall mit gekreuztem Doppelschnitt
    spannung = Haltung(ruhe).rumpf(12, dreh=-38).kopf(-18, dreh=34).greif('R', (.46, .30, .30), (.35, .80, .55), pol=(1, .4, .2)).greif('L', (-.05, -.55, .30), (-.55, .20, .95), pol=(1, .3, 0))
    aus = Haltung(ruhe).dreh('huefte', 'z', 14).rumpf(34, dreh=30).kopf(-32, dreh=-24).bein('L', vor=74, seit=12, knie=66, ein=-4)
    aufsetzen(fig, aus, 'R', -38, 14, -18)
    mitte = Haltung(aus).greif('R', (.05, -.92, .22), (-.15, -.92, .40), pol=(1, .3, .1)).greif('L', (.05, -.80, .05), (.5, .2, .9), pol=(1, .3, 0))
    schnitt = Haltung(aus).greif('R', (-.45, -.80, -.22), (-.75, -.70, -.10), pol=(1, .3, .1)).greif('L', (.62, -.52, .02), (.95, .30, .55), pol=(1, .3, .2))
    schlag = A.folge((0, ruhe), (1, spannung)), A.folge((0, spannung), (.18, mitte), (.42, schnitt), (.58, schnitt), (1, misch(schnitt, ruhe, .8)))
    return Einheit(fig, 2.05, satz(ruhe, huschen, schlag, A.fallen(ruhe, 'vorn'), lauf=sprung), 'idle', .78)
