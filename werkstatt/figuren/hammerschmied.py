"""Henker: massiger Scharfrichter mit rußschwarzer Sackmaske, bloßem Oberkörper, Lederschürze und gewaltiger Richtaxt."""
from kit import *
from figuren.teile_a import *


def kapuzenmaske(fig, stoff, kragenstoff):
    """Henkersmaske: grob vernähter, runder Sack über dem Kopf mit ausgeschnittenen Augenlöchern, darunter der Schulterkragen."""
    m, h = kopfmass(fig)
    v, f = fig.koerper.v, fig.h / 1.8
    # Kragen auf Schultern und Brust
    kragen = fig.g('hals', 'schluessel.L', 'schluessel.R', 'brust', 'oarm.L', 'oarm.R') > .5
    kragen &= (v[:, 2] > fig.G['hals'][0][2] - .115 * f + .018 * f * np.sin(v[:, 0] / f * 60)) & (np.abs(v[:, 0]) < .265 * f)
    n = fig.huelle(kragen, .026, .007, 22, lambda p: p + norm(p - m) * .012 * f * fraktal(p, 13, 3, 4)[:, None])
    fig.teil('kapuzenkragen', n, kragenstoff, fein=1)
    # Sack über dem Kopf (Einheitskopf): Halbmesser je Höhe, oben schlaff nach hinten gesackt
    hoch = np.array([-1.62, -1.45, -1.2, -.9, -.6, -.3, 0, .3, .6, .82, .98, 1.08, 1.13, 1.15])
    weit = np.array([1.40, 1.32, 1.16, 1.07, 1.06, 1.09, 1.12, 1.09, .98, .80, .58, .36, .18, .02])
    z = np.r_[np.linspace(-1.62, .9, 40), np.linspace(.93, 1.15, 12)]
    r = np.interp(z, hoch, weit)
    w = np.linspace(0, TAU, 72, endpoint=False)
    P = np.stack([np.sin(w)[:, None] * r, -np.cos(w)[:, None] * r, np.broadcast_to(z, (72, 52))], -1)
    N = gitter(P, True)
    p, oben = N.v, np.clip(N.v[:, 2] - .45, 0, 2)
    vorn_ = np.clip(-p[:, 1], 0, 2)
    p[:, 1] += oben ** 2 * .30 - .16 * vorn_ * np.exp(-(p[:, 0] / .20) ** 2 - ((p[:, 2] + .40) / .34) ** 2)          # Zipfel, Nase
    falten = np.sin(np.arctan2(p[:, 0], -p[:, 1]) * 9 + 1.5 * p[:, 2]) * .035 * glattstufe(-.55, -1.45, p[:, 2])
    p[:, :2] *= (1 + falten + .035 * fraktal(p, 2.6, 3, 5))[:, None]
    loch = np.zeros(len(p), bool)
    loch |= (p[:, 1] > .2) & (p[:, 2] < -1.30)               # hinten endet der Sack im Kragen
    for g in (1, -1):
        loch |= (((p[:, 0] - g * .37) / .235) ** 2 + ((p[:, 2] - .02 - g * .16 * (p[:, 0] - g * .37)) / .115) ** 2 < 1) & (p[:, 1] < 0)
    naht = rohr([(0, -1.12 * np.cos(a) + .10 * np.sin(a) ** 2, .30 + .92 * np.sin(a)) for a in np.linspace(.1, 2.9, 40)], .014, 6)
    sack = (N.teil(~loch) + naht).skaliert(*(h * 1.13)).verschoben(m).verdickt(.007 * f)
    fig.teil('kapuze', kopfgewicht(fig, sack, 1.15, .12), stoff)


def richtaxt():
    """Breite Richtaxt mit Bartschneide, geschliffene Schneide, altes Blut."""
    hz, eis = S.holz('#4a3524', '#1c110a'), S.eisen(farbe='#8b8f94', dunkel='#3a3c40', rost=.6)
    z = .74
    blatt = [(-.02, -.045), (.07, -.060), (.15, -.16), (.235, -.265), (.300, -.20), (.330, -.10), (.340, 0), (.332, .10), (.305, .19),
             (.255, .265), (.16, .13), (.07, .060), (-.02, .045)]
    n = umriss(blatt, .036, .010)
    n.v[:, 1] *= np.clip(1.05 - n.v[:, 0] / .34, .08, 1)
    auge = zylinder((0, 0, -.075), (0, 0, .075), .036, .034, 14, .008) + kasten(.075, .050, .085, .012).verschoben(-.050, 0, 0)
    ringe = summe(ring(.027, .007, 16, 6, 1.5).verschoben(0, 0, a) for a in (.12, .52, -.50))
    dunkel = S.schwarzstahl(rost=.6)
    return [('blatt', n.verschoben(0, 0, z), eis), ('auge', auge.verschoben(0, 0, z), dunkel), ('ringe', ringe, dunkel),
            ('stiel', stiel_(), hz), ('wickel', R.wickel(-.40, -.14, .024, 14) + R.wickel(-.06, .10, .025, 9), S.leder('#2a1a10'))]


def stiel_():
    return R.stiel(-.56, .84, .023, .012, 10)


def schuerze(fig, leder):
    """Schwere Lederschürze: Latz über Brust und Bauch, breite Bahn bis unters Knie."""
    v, f = fig.koerper.v, fig.h / 1.8
    x, z = np.abs(v[:, 0]) / f, v[:, 2]
    bis = fig.G['brust'][1][2] - .055 * f
    breit = .135 + .06 * glattstufe(bis, fig.z(.62), z)
    latz = (fig.g('brust', 'bauch', 'huefte') > .6) & (v[:, 1] < .0) & (x < breit) & (z < bis) & (z > fig.z(.52))
    fig.teil('latz', fig.huelle(latz, .030, .008, 8), leder, fein=1)
    bahn = fig.rock(.60, .235, weite=.13, falten=4, tiefe=.012, ab=.032, bogen=(-72, 72), nu=44, nv=20, zipfel=.03, beine=.95)
    fig.teil('schuerze', bahn, leder, schwung=faellt(fig, .02, .034))
    for g in (1, -1):   # Nackenriemen
        riemen(fig, f'riemen{g}', [(g * .115, -.16, bis / f - .02), (g * .11, -.14, 1.36), (g * .09, 0, 1.47), (g * .02, .10, 1.44)], leder,
               .026, .018)


def bau():
    fig = Mensch('mann', hoehe=1.85, haut=S.haut('#a97c60', '#8d4f3e', '#4d2f22', .55, .75, falten=.22), masse={
        'kopf': 1.06, 'hals': (.62, 1.5), 'schluessel': (1.18, 1.35), 'oarm': (1., 1.50), 'uarm': (1., 1.48), 'hand': 1.32,
        'brust': (1., 1.32, 1.40),
        'bauch': (.95, 1.34, 1.58), 'huefte': (1., 1.26, 1.28), 'oschenkel': (.84, 1.22), 'uschenkel': (.86, 1.28), 'fuss': 1.28})
    f, leder, eis = fig.h / 1.8, S.leder('#4a2f1e', '#1d110a', '#7d5a3c', boden=.12), S.schwarzstahl(rost=.6)
    fig.teil('augen', fig.augen, S.auge('#5a4a30', '#b9ab94'))
    haut_weg(fig, fuesse(fig))
    hose(fig, S.tuch('#3b342c', '#1c1814', boden=.3), .020, 1.9)
    stiefel(fig, S.leder('#2c1d13', boden=.12), .62, .018, stulpe=.05)
    schuerze(fig, leder)
    # Hüfttuch in Teamfarbe unter dem Gürtel, hinten lang
    team = S.tuch(team='haupt')
    fig.teil('hüfttuch', fig.rock(.60, .30, weite=.10, falten=9, ab=.022, bogen=(62, 298), nu=60, nv=18, zipfel=.08), team,
             schwung=faellt(fig, .035))
    fig.teil('gurt', fig.guertel(.600, .085, .016, ab=.032), S.leder('#26170f'))
    trage(fig, 'huefte', [('schnalle', ring(.045, .010, 20, 7).gedreht('x', 90) + kasten(.10, .012, .012, .003), eis)],
          vorn(fig, .60, .060), f)
    kapuzenmaske(fig, S.tuch('#2b2725', '#0f0d0c', dreck=.8), team)
    # Armschienen, Strick und Schlüsselring
    schienen(fig, S.leder('#2c1d13'), ('uarm',), .014, .30, .92)
    for q in 'LR':
        a, b = fig.G['uarm.' + q]
        reif = summe(ring(.052, .006, 24, 6, 2.2).verschoben(0, 0, t) for t in (.075, .150))
        fig.starr('reif' + q, reif.skaliert(f).matrix(ausrichten((0, 0, 1), b - a), a + (b - a) * .06), 'uarm.' + q, eis)
    strick = summe(ring(.075, .010, 26, 7).skaliert(.75, 1, 1).gedreht('x', 90).gedreht('z', 78 + 5 * i).verschoben(.012 * i, .004 * i,
        -.07 - .006 * i) for i in range(3))
    trage(fig, 'huefte', [('strick', strick.genarbt(.002, 90), S.tuch('#8a7554', '#4a3c28'))], (.200 * f, -.03 * f, fig.z(.59)), f)
    gib(fig, 'R', richtaxt(), 1.12)
    ruhe = Haltung().rumpf(10, dreh=10).kopf(6, dreh=-8).bein('L', vor=16, knie=16, seit=10, ein=-12).bein('R', vor=-10, knie=16, seit=10,
        ein=-22)
    ruhe.greif('R', (.42, -.42, -.42), (.10, -.12, 1), pol=(.8, .7, -.6)).arm('L', vor=14, seit=30, beuge=42, ein=-10).faust('R').faust('L',
        .8, .8)
    gang = A.gehen(ruhe, 38, 58, arme=26, vorlage=16, dreh=11, wiegen=4, beuge=14)
    schlag = A.zweihand(ruhe, -.34, hoch=(-.06, .02, .92), tief=(-.22, -.80, -.55), dreh=14, vor=30, schritt=18, stiel_hoch=(.05, .90, .10),
                        stiel_tief=(0, -.90, -.42))
    tod = sterben(fig, ruhe, 'hinten', ((.95, .10, -.12), (.15, -1, 0)))
    return Einheit(fig, 2.35, satz(ruhe, gang, schlag, tod, (4, 8, 4, 6, 6)), schritt=.72)
