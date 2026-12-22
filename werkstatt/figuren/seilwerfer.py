"""Kerkermeister: feister Koloss mit genieteter Ledermaske, Schergenrock in Teamfarbe, Schlüsselbund und langer Kette mit Fleischerhaken, die er über dem Kopf kreisen lässt."""
from .teile_c import *

GLIEDER, KETTE = 62, 2.35      # Zahl der Kettenglieder und Länge der Kette (Meter bei 1,8 m Körpergröße)


def ledermaske(fig, leder, eisen):
    """Vollmaske: Leder um den ganzen Kopf, Augenlöcher, Eisengitter vor dem Mund, Schnallenbänder."""
    m, h = kopfmass(fig)
    q = (fig.koerper.v - m) / h
    augen = (np.abs(np.abs(q[:, 0]) - .36) < .21) & (np.abs(q[:, 2] + .10) < .13) & (q[:, 1] < -.5)
    w = (fig.g('kopf', 'kiefer', 'hals') > .5) & ~augen & (q[:, 2] > -1.75)
    fig.teil('maske', fig.huelle(w, .017, .010, 7), leder, fein=1)
    baender = ring(1.12, .035, 44, 6, 3.2).verschoben(0, 0, .30) + ring(1.10, .035, 44, 6, 3.2).verschoben(0, 0, -.72) + ring(1.20, .032, 44, 6, 3.4).gedreht('y', 90)
    niete = sum((kugel(.045, 7, 5, (1.17 * np.sin(a), -1.17 * np.cos(a), z)) for z in (.30, -.72) for a in np.radians((-75, -45, -18, 18, 45, 75))), LEER)
    gitter_ = sum((rohr([(x, -1.02 - .10 * (1 - x * x * 4), -.50), (x, -1.20 - .10 * (1 - x * x * 4), -.76), (x, -1.02 - .10 * (1 - x * x * 4), -1.02)], .036, 6, 8) for x in (-.30, -.15, 0, .15, .30)), LEER) + sum((rohr([(-.42, -.94, z), (0, -1.20, z), (.42, -.94, z)], .036, 6, 10) for z in (-.52, -1.0)), LEER)
    trage(fig, 'kopf', [('maskenbaender', baender, S.leder('#1d1410', abrieb='#5a4634')), ('maskennieten', niete, eisen), ('mundgitter', gitter_, eisen), ('mundloch', kugel((.30, .10, .22), 12, 8, (0, -1.02, -.76)), S.glatt('#070504', .95))], m, h)


def schluesselbund(n=6):
    """Großer Eisenring, daran grobe Schlüssel; Ringmitte im Ursprung, hängt in der x-z-Ebene."""
    k = ring(.082, .0085, 32, 7).gedreht('x', 90)
    for i in range(n):
        a = np.radians(-90 + (i - (n - 1) / 2) * 17)
        L = .19 + .035 * np.sin(i * 2.3)
        s = ring(.024, .0065, 14, 5).gedreht('x', 90).verschoben(0, 0, -.026) + zylinder((0, 0, -.05), (0, 0, -L), .0075, .0075, 7) + kasten(.042, .008, .018, .002).verschoben(.024, 0, -L + .012) + kasten(.030, .008, .014, .002).verschoben(.018, 0, -L + .042)
        k = k + s.gedreht('z', 35 * (-1) ** i + 8 * i).gedreht('y', -(i - (n - 1) / 2) * 7).verschoben(np.cos(a) * .082, .006 * (-1) ** i, np.sin(a) * .082)
    return k


def haken(s=1.):
    """Fleischerhaken: Öse im Ursprung, hängt nach -z, Spitze nach -y."""
    P = [(0, 0, -.03), (0, 0, -.12), (0, .015, -.20), (0, -.02, -.285), (0, -.095, -.30), (0, -.145, -.235), (0, -.150, -.165)]
    return (rohr(P, [.016, .017, .019, .020, .018, .013, .002], 9, 30) + ring(.026, .010, 16, 7).gedreht('y', 90) + zylinder((0, -.115, -.275), (0, -.165, -.31), .011, .001, 6)).skaliert(s)


def kette_mit_haken(fig):
    """Kette von der linken über die rechte Faust zum Haken. extra: hx, hy, hz Haken von der rechten Faust aus (Meter), lang: Länge des freien Endes, bausch: Ausbauchung nach hinten, drall: wohin die Hakenspitze zeigt (Grad)."""
    f = fig.h / 1.8
    eisen = S.eisen('#7d7b78', '#35322f', rost=.85)

    def linie(h, phase):
        fall = h.extra.get('fall', 0.)
        L_, R_ = fig.griff('L')[0], fig.griff('R')[0]
        ziel = R_ + v3(*(h.extra.get(k, d) for k, d in (('hx', 0), ('hy', -.05), ('hz', -.6)))) * f
        ziel[2] = max(ziel[2] * (1 - fall), .06 * f)
        frei = min(max(h.extra.get('lang', .62), np.linalg.norm(ziel - R_) / f * 1.01), KETTE - np.linalg.norm(L_ - R_) / f * 1.02)
        a = haengelinie(L_, R_, (KETTE - frei) * f, n=30, boden=.02)
        b = haengelinie(R_, ziel, frei * f, (0, h.extra.get('bausch', 0.), -1 + abs(h.extra.get('bausch', 0.)) * .7), n=40, boden=.02)
        return np.vstack([a, b[1:]])
    kette_an(fig, 'kette', linie, GLIEDER, eisen, .0085 * f, .027 * f)

    def hakenform(h, phase):
        P = linie(h, phase)
        z = -norm(P[-1] - P[-4])
        y = rot('z', h.extra.get('drall', 35.)) @ v3(0, 1, .2)
        y = norm(y - z * (y @ z))
        return P[-1] + haken(1.65 * f).v @ np.stack([np.cross(y, z), y, z])
    beweglich(fig, 'haken', haken(1.65 * f), hakenform, S.eisen('#8e8c88', '#3c3835', rost=.6))


def bau():
    fig = Mensch('mann', hoehe=1.80, haut=S.haut('#a87a64', '#8e5244', '#4e2e24', fleck=.6, falten=.25, dreck=.75),
                 masse={'kopf': 1.08, 'hals': (.70, 1.45), 'hand': 1.45, 'oarm': (.98, 1.42), 'uarm': (.98, 1.42), 'brust': (1., 1.26, 1.34), 'bauch': (1.05, 1.42, 1.85), 'huefte': (1.02, 1.28, 1.30), 'schluessel': (1.24, 1.2), 'oschenkel': (.84, 1.36), 'uschenkel': (.86, 1.38), 'fuss': 1.32})
    nur_haut(fig, 'kopf', 'uarm.L', 'uarm.R', 'oarm.L', 'oarm.R', *HAENDE)
    fig.teil('augen', fig.augen, S.auge('#5a4a3a', '#c8b49a'))
    eisen, leder = S.eisen(rost=.7), S.leder('#4a3120', '#1f130b')
    ledermaske(fig, S.leder('#3a261a', '#170e08', '#7a5a3e'), eisen)

    # Beine: speckige Lederhose, Stiefel mit Eisenkappen
    hose(fig, S.leder('#3c2c20', '#1b120b', boden=.25), .018, 1.7)
    stiefel(fig, S.leder('#33231a', boden=.12), .55, .026, breit=1.05)
    schienen(fig, S.leder('#33231a'), ('uarm',), .020, .30, .95)

    # Schergenrock in Teamfarbe, Lederkoller mit Nieten, breiter Gurt unter dem Bauch
    rock = S.tuch(team='haupt')
    hemd(fig, rock, .022, .62, .50, .0)
    fig.teil('schoss', fig.rock(.565, .30, weite=.11, falten=7, ab=.030, tiefe=.016, zipfel=.07, nu=84), rock, schwung=wehen(.025))
    schulterkragen(fig, S.leder('#4e3524', '#24170d'), .85, .705, .035, .040, 5, 0, 0, .75, 'koller', .010)
    niete = sum((kugel(.013, 7, 5, koerperpunkt(fig, w, .730, .062)) for w in range(-60, 61, 20)), LEER)
    fig.starr('kollernieten', niete, 'brust', eisen)
    fig.teil('gurt', fig.guertel(.575, .085, .016, .046), S.leder('#241810'))
    trage(fig, 'huefte', [('schnalle', kasten(.12, .024, .10, .010) + kasten(.018, .036, .08, .004), eisen)], koerperpunkt(fig, 0, .575, .068))
    for q in 'LR': fig.teil('armband.' + q, fig.huelle((fig.g('oarm.' + q) > .5) & (np.abs(fig.laengs('oarm.' + q) - .72) < .07), .012, .008, 3), S.leder('#241810'))

    # Schlüsselbund, Handfesseln, Knüppel am Gurt
    trage(fig, 'huefte', [('schluessel', schluesselbund(), S.eisen('#9a948a', '#4a453e', rost=.5))], koerperpunkt(fig, 52, .555, .085) - (0, 0, .055), 1.42, rot('z', 52) @ rot('x', -8))
    fessel = sum((ring(.052, .012, 24, 7, 1.8).gedreht('x', 70 + 40 * i).verschoben(0, 0, -.16 - .15 * i) for i in (0, 1)), LEER) + sum((ring(.017, .005, 10, 5).skaliert(.8, 1.3, 1).gedreht('x', 90).gedreht('z', 90 * (i % 2)).verschoben(0, 0, -.02 - .036 * i) for i in range(3)), LEER)
    trage(fig, 'huefte', [('fessel', fessel, S.eisen(rost=.9))], koerperpunkt(fig, -70, .565, .10), 1.3, rot('z', -70))
    kette_mit_haken(fig)

    # Ruhe: Haken pendelt vor dem Knie
    ruhe = Haltung().rumpf(-4, dreh=10).kopf(12, dreh=-10).bein('L', vor=8, seit=15, knie=8, ein=-6).bein('R', vor=-6, seit=14, knie=8, ein=-20)
    ruhe.greif('R', (.30, -.52, -.52), (-.10, -.35, 1), pol=(1, .3, -.4)).greif('L', (.18, -.50, -.60), (-.2, -.5, 1), pol=(1, .3, -.4)).faust('R').faust('L')
    ruhe.extra.update(hx=0, hy=-.02, hz=-.56, lang=.58, bausch=0)

    def pendeln(t):
        k = A.stehen(ruhe, 2.0)(t)
        k.extra.update(hx=.10 * np.sin(TAU * t), hy=-.02 + .04 * np.cos(TAU * t))
        return k

    def watscheln(t):
        k = A.gehen(ruhe, 24, 30, vorlage=3, dreh=12, wiegen=9, seit=11, beuge=12)(t)
        k.extra.update(hx=.10 * np.sin(TAU * t - .8), hy=-.02 + .16 * np.sin(2 * TAU * t))
        return k

    # Angriff: die Kette kreist über dem Kopf und schlägt dann nach vorn aus
    hoch = Haltung(ruhe).rumpf(-8, dreh=-26).kopf(6, dreh=20).greif('R', (.10, -.10, .90), (0, -.1, 1), pol=(1, .2, 0)).greif('L', (.10, -.62, -.15), (-.3, -.2, 1)).bein('R', vor=-14, seit=16, knie=16, ein=-24).bein('L', vor=12, seit=14, knie=12)
    wurf = Haltung(ruhe).dreh('huefte', 'z', 10).rumpf(26, dreh=24).kopf(-10, dreh=-18).greif('R', (-.12, -.94, .08), (-.1, -.7, .7), pol=(1, .2, -.2)).greif('L', (.32, -.10, -.55), (-.2, -.6, .8)).bein('L', vor=36, seit=14, knie=38)
    aufsetzen(fig, wurf, 'R', -28, 15, -20)
    zug = Haltung(ruhe).rumpf(-6, dreh=-16).kopf(8, dreh=14).greif('R', (.22, -.36, -.18), (-.1, -.8, .5), pol=(1, .3, -.3)).greif('L', (.10, -.52, -.30), (-.2, -.7, .6)).bein('L', vor=24, seit=14, knie=20).bein('R', vor=-16, seit=16, knie=26, ein=-24)

    def kreisen(t):
        k = A.folge((0, ruhe), (.30, hoch), (1, hoch))(t)
        w, r = np.radians(-60 + 400 * t), 1.02 * glattstufe(0, .4, t)
        k.extra.update(hx=r * np.cos(w), hy=-r * np.sin(w), hz=-.56 * (1 - glattstufe(0, .35, t)) + .10 * np.sin(w), lang=.58 + .52 * glattstufe(0, .4, t), bausch=.3)
        return k

    def schleudern(t):
        k = A.folge((0, hoch), (.24, wurf), (.52, wurf), (1, misch(zug, ruhe, .35)))(t)
        bahn = [(0, (.96, .34, .06)), (.10, (.62, -.50, .55)), (.24, (.12, -1.42, .10)), (.42, (.04, -1.50, -.78)), (.62, (.03, -1.22, -1.02)), (1, (.02, -.30, -.70))]
        z = [b[0] for b in bahn]
        k.extra.update({n: np.interp(t, z, [b[1][i] for b in bahn]) for i, n in enumerate(('hx', 'hy', 'hz'))}, lang=np.interp(t, [0, .24, .6, 1], [1.10, 1.52, 1.55, .75]), bausch=0)
        return k

    def tod(t):
        k = A.fallen(ruhe, 'hinten')(t)
        k.extra.update(hx=0, hy=-.55 * t, hz=-.6, lang=.9)
        return k
    a = satz(ruhe, watscheln, (kreisen, schleudern), tod)
    a['idle'] = (4, pendeln)
    return Einheit(fig, 2.35, a, 'idle', .44)
