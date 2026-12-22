"""Axtkriegerin: nordische Kämpferin im Kettenhemd mit Fellkragen und schwerem Zopf; zwei Bartäxte, Rundumschlag um 360°."""
from kit import *
from figuren.teile_a import *


def bartaxt(laenge=.72, griff=.20):
    """Bartaxt: nach unten gezogenes Blatt, geschwungener Stiel."""
    eis, hz, z = S.eisen(farbe='#94989c', dunkel='#44464a', rost=.55), S.holz('#6a4c30', '#2a1a0e'), laenge - griff - .08
    rand = [(-.014, -.030), (.045, -.030), (.075, -.085), (.105, -.150), (.150, -.135), (.172, -.075), (.180, 0), (.174, .055),
            (.150, .098), (.085, .060), (.045, .034), (-.014, .030)]
    n = umriss(rand, .024, .007)
    n.v[:, 1] *= np.clip(1.1 - n.v[:, 0] / .18, .10, 1)
    auge = zylinder((0, 0, -.045), (0, 0, .050), .025, .023, 12, .005) + kasten(.040, .032, .050, .008).verschoben(-.028, 0, 0)
    stiel = [(-.012, 0, -griff), (.004, 0, -griff * .3), (0, 0, laenge * .35), (0, 0, laenge - griff + .03)]
    return [('blatt', n.verschoben(0, 0, z) + auge.verschoben(0, 0, z), eis), ('stiel', rohr(stiel, [.019, .015, .015, .016], 9, 18, 1.25), hz),
            ('wickel', R.wickel(-griff * .7, griff * .45, .0165, 10), S.leder('#2f1e13'))]


def haartracht(fig, haar):
    """Streng zurückgekämmtes Haar, ein dicker Zopf über den Rücken, zwei dünne an den Schläfen."""
    m, h = kopfmass(fig)
    gekaemmt(fig, haar, 270, .52)
    p = lambda x, y, z: m + v3(x, y, z) * h
    dick = zopf([p(0, .95, .35), p(0, 1.35, -.2), p(.05, 1.55, -1.1), p(.15, 1.75, -2.2), p(.10, 1.95, -3.4), p(.12, 1.75, -4.4)], .024, 8,
                90, .5)
    band = [(p(.12, 1.76, -4.15), .017), (p(0, 1.30, -.12), .027)]
    fig.teil('zopf', kopfgewicht(fig, dick, .9, .22), haar)
    fig.teil('zopfband', kopfgewicht(fig, summe(ring(r, .007, 14, 6, 2.).verschoben(o) for o, r in band), .9, .22), S.leder('#2f1e13'))
    for g in (1, -1):
        duenn = zopf([p(g * .80, -.42, .30), p(g * 1.10, -.55, -.35), p(g * 1.12, -.75, -1.1), p(g * .95, -1.05, -2.0),
                      p(g * .85, -1.20, -2.7)], .010, 8, 60, .6)
        fig.teil(f'schlaefenzopf{g}', kopfgewicht(fig, duenn, 1.0, .14), haar)


def wirbel(ruhe):
    """Rundumschlag: Körper zurückdrehen, dann eine volle Drehung mit beiden Äxten waagerecht außen."""
    aus = Haltung(ruhe).rumpf(12, dreh=-26).kopf(-8, dreh=34).bein('L', vor=18, knie=34, seit=14).bein('R', vor=-14, knie=40, seit=16)
    aus.greif('R', (.82, .10, -.05), (.75, .60, .12)).greif('L', (.05, -.72, .02), (-.85, -.45, .15))
    weit = Haltung(ruhe).rumpf(10, dreh=20).kopf(-6, dreh=16).bein('L', vor=6, knie=38, seit=16).bein('R', vor=-18, knie=18, seit=26)
    weit.greif('R', (.88, -.36, -.06), (.93, -.35, -.05)).greif('L', (.90, -.10, .02), (.95, -.10, .10))

    def ausholen(t):
        a = A.weg(t)
        return misch(ruhe, aus, a).dreh('huefte', 'z', -48 * a)

    def schlag(t):
        a = np.clip(t / .92, 0, 1)
        a = a ** .85 * (1 - .12 * a) / .88                       # schnell anlaufen, weich auslaufen
        k = misch(aus, weit, A.weg(min(1, t / .16))) if t < .72 else misch(weit, ruhe, A.weg((t - .72) / .28) * .8)
        k.extra['wind'] = .10 * np.sin(np.pi * t)
        return k.dreh('huefte', 'z', -48 + 408 * a)
    return ausholen, schlag


def kriegsbemalung(fig):
    """Geschwärzte Augenhöhlen, der Ruß läuft in einem breiten Strich über die Wange."""
    m, h = kopfmass(fig)
    v, a = fig.koerper.v, np.abs(fig.augen.v).mean(0)
    x, z = (np.abs(v[:, 0]) - a[0]) / h[0], (v[:, 2] - a[2]) / h[2]
    hoehle = np.hypot(x / .34, (z - .01) / (.17 + .03 * np.sin(x * 17))) < 1
    strich = (np.abs(x + .02) < .15) & (z < 0) & (z > -.52)
    vorn_ = (v[:, 1] < m[1] - .25 * h[1]) & (fig.g('kopf', 'kiefer') > .5)
    fig.teil('bemalung', fig.huelle(vorn_ & (hoehle | strich), .0012, .0008, 0), S.haut('#2a1f1b', '#33211c', '#120d0b', .3, .3))


def bau():
    zuege = Gesicht().wangen(.45, .5).braue(.45, .35).kinn(.05, .15, .05).nase(.05, 0, .1)
    fig = Mensch('frau', hoehe=1.75, haut=S.haut('#bf957a', '#a5604c', '#5d3d2d', .45, .6), formen=zuege, masse={
        'kopf': 1.18, 'hals': (.85, 1.15), 'schluessel': (1.10, 1.1), 'oarm': (.98, 1.22), 'uarm': (.98, 1.22), 'hand': 1.32,
        'brust': (1., 1.08, 1.08), 'bauch': (.94, 1.10, 1.10), 'oschenkel': (.90, 1.12), 'uschenkel': (.90, 1.15), 'fuss': 1.22})
    f = fig.h / 1.8
    leder, team, pelz = S.leder('#4a3020', '#1f130b'), S.tuch(team='haupt'), S.fell('#4c4036', '#8d7f6c', '#17110c')
    fig.teil('augen', fig.augen, S.auge('#6d8894', '#c2b8a6'))
    kriegsbemalung(fig)
    # Wollhose, Unterkleid, Kettenhemd
    hose(fig, S.tuch('#463c30', '#1f1a14', boden=.25), .014, 1.9)
    hemd(fig, S.tuch('#6d5d48', '#33291e'), .010, 1.45, .50, .012)
    hemd(fig, S.kette('#73767a'), .020, .72, .43, -.004)
    for a in (90, 270):   # Kettensaum an den Seiten, vorn und hinten liegen die Schurzbahnen
        fig.teil(f'kettensaum{a}', fig.rock(.56, .385, weite=.05, falten=12, tiefe=.010, ab=.034, bogen=(a - 52, a + 52), nu=28, nv=12,
                                            zipfel=.012), S.kette('#73767a'), schwung=faellt(fig, .012, .022))
    # Schurzbahnen in Teamfarbe, Schärpe, Wehrgehänge
    for a, b in ((-52, 52), (128, 232)):
        bahn = fig.rock(.585, .215, weite=.10, falten=6, tiefe=.020, ab=.054, bogen=(a, b), nu=40, nv=20, zipfel=.07, beine=.95)
        fig.teil(f'bahn{a}', bahn, team, schwung=faellt(fig, .04, .034))
    fig.teil('schaerpe', fig.guertel(.610, .085, .014, ab=.040), team)
    fig.teil('gurt', fig.guertel(.600, .042, .016, ab=.052), leder)
    trage(fig, 'huefte', [('schnalle', ring(.034, .008, 18, 7).gedreht('x', 90) + kasten(.012, .012, .06, .003), S.bronze())],
          vorn(fig, .60, .070), f)
    riemen(fig, 'schultergurt', [(-.14, -.05, 1.44), (-.04, -.15, 1.33), (.08, -.16, 1.18), (.16, -.08, 1.06)], leder, .040, .034)
    pelzkragen(fig, pelz, .235, .125, .036, n=800)
    # Unterarme: Lederschienen, Wadenfelle über den Stiefeln
    schienen(fig, leder, ('uarm',), .017, .22, .95)
    stiefel(fig, S.leder('#33221a', boden=.12), .52, .014)
    v = fig.koerper.v
    wade = (v[:, 2] < fig.G['uschenkel.L'][0][2] * .86) & (v[:, 2] > fig.G['uschenkel.L'][0][2] * .42) & (fig.g('uschenkel.L',
        'uschenkel.R') > .5)
    fell(fig, pelz, fig.koerper, .085, .0095, 330, (0, 0, -1), wade, 5, .3, .5, 'wadenfell')
    for q in 'LR':
        a, b = fig.G['uschenkel.' + q]
        schnur = summe(ring(.062, .006, 22, 6, 1.6).skaliert(.92, 1.05, 1).verschoben(0, 0, z) for z in (.14, .19, .25))
        fig.starr('schnur' + q, schnur.skaliert(f).matrix(ausrichten((0, 0, 1), b - a), a), 'uschenkel.' + q, leder)
    haartracht(fig, S.haar('#4f341f', '#80603c'))
    haut_weg(fig, fuesse(fig))
    gib(fig, 'R', bartaxt(), 1.28)
    gib(fig, 'L', bartaxt(), 1.22)
    ruhe = Haltung().rumpf(14, dreh=-12).kopf(-10, dreh=10).bein('L', vor=24, knie=30, seit=13, ein=-8).bein('R', vor=-14, knie=26, seit=13,
        ein=-24)
    ruhe.greif('R', (.52, -.34, -.38), (.42, -.40, .82)).greif('L', (.40, -.62, -.20), (.30, -.52, .80)).faust('R').faust('L')
    gang = A.gehen(ruhe, 36, 56, vorlage=10, dreh=10, wiegen=4, beuge=20, rahmen=.09)
    tod = sterben(fig, ruhe, 'seite', ((.85, -.30, -.10), (.4, -1, 0)), ((.75, -.45, -.10), (-.5, -1, 0)))
    return Einheit(fig, 2.1, satz(ruhe, gang, wirbel(ruhe), tod, (4, 8, 4, 6, 6)), schritt=.66)
