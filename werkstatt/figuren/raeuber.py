"""Barbar: bloßer, rußbemalter Oberkörper, wilde Mähne, Fell und Kilt um die Hüften; führt ein schartiges Breitschwert, das er im Laufen hinter sich herzieht."""
from figuren.teile_i import *


def breitschwert():
    """Altes, oft geschliffenes Breitschwert mit kurzer Parierstange und schwerem Knauf."""
    eisen, zier = S.eisen('#9a9da0', '#4c4e52', rost=.7), S.eisen('#6e655a', '#2d2924', rost=.8)
    kl = klinge(.80, .092, .016, .14, 18, verjuengung=.86)
    rg = np.random.default_rng(3)
    rand = np.abs(kl.v[:, 0]) > .034
    kl.v[rand, 0] *= 1 - .07 * (rg.uniform(size=rand.sum()) < .22)
    parier = kasten(.17, .034, .030, .008).verschoben(0, 0, .085)
    knauf = kugel((.036, .024, .028), 12, 8, (0, 0, -.115))
    griff = zylinder((0, 0, -.10), (0, 0, .08), .0155, .014, 10) + R.wickel(-.09, .07, .0155, 11)
    return [('klinge', kl.verschoben(0, 0, .09), eisen), ('parier', parier + knauf, zier), ('griff', griff, S.leder('#33221a'))]


def russ(fig, haut_):
    """Kriegsbemalung: schwarzer Balken über den Augen, Fingerstriche über Brust und Oberarm."""
    m, h = kopfmass(fig)
    f, brust = fig.h / 1.8, fig.z(.735)

    def muster(b, x, y, z):
        balken = b.math('MULTIPLY', band(b, z, m[2] - .01 * f, .021 * f, .003), b.stufe(y, m[1] - .05 * f, m[1] - .07 * f))
        quer = b.math('ADD', z, b.math('MULTIPLY', x, .55))
        r = balken
        for i in range(3):
            strich = b.math('MULTIPLY', band(b, quer, brust - .040 * f * i, .0095 * f), b.stufe(b.math('ABSOLUTE', b.math('SUBTRACT', x, -.05 * f)), .115 * f, .095 * f))
            r = b.math('MAXIMUM', r, b.math('MULTIPLY', strich, b.stufe(y, .0, -.03)))
        a, c = fig.G['oarm.L']
        d = norm(c - a)
        lang = b.math('ADD', b.math('ADD', b.math('MULTIPLY', x, d[0]), b.math('MULTIPLY', y, d[1])), b.math('MULTIPLY', z, d[2]))
        for i in range(3):
            r = b.math('MAXIMUM', r, b.math('MULTIPLY', band(b, lang, a @ d + (.12 + .042 * i) * f, .010 * f), b.stufe(x, a[0] + .02 * f, a[0] + .04 * f)))
        return r
    return bemalt(haut_, muster)


def bau():
    zuege = Gesicht().kantig(.6).braue(1.0, .8).nase(.12, .3, .18).wangen(.55, .7).mund(0, .1, .8)
    fig = Mensch('mann', hoehe=1.80, haut=S.haut('#b08468', '#96553f', '#54342a', .5, .75, falten=.25), formen=zuege, masse={
        'kopf': 1.14, 'hals': (.78, 1.38), 'schluessel': (1.22, 1.25), 'oarm': (1., 1.42), 'uarm': (1., 1.40), 'hand': 1.38,
        'brust': (1.02, 1.20, 1.22), 'bauch': (.96, 1.05, 1.08), 'huefte': (1., 1.08), 'oschenkel': (.88, 1.22), 'uschenkel': (.90, 1.24), 'fuss': 1.24})
    finger_eng(fig)
    f = fig.h / 1.8
    team, leder, pelz = S.tuch(team='haupt'), S.leder('#4a3020', '#1f130b'), S.fell('#54422f', '#93795a', '#1c130c')
    fig.teil('augen', fig.augen, S.auge('#6e8a90', '#c4b8a2'))
    fig.t_haut.stoff = russ(fig, fig.t_haut.stoff)
    haar = S.haar('#4a3420', '#8a6a42')
    maehne(fig, haar, .30, 330, wild=.8, voll=.12)
    vollbart(fig, haar, .13, 380)
    brauen(fig, haar, .10, .06, .0045, 110)
    hose(fig, S.tuch('#4f4334', '#251d15', boden=.3), .014, 1.7)
    # Kilt in Teamfarbe, Fellstreifen über der Hüfte, breiter Gurt
    kilt = fig.rock(.585, .30, weite=.10, falten=11, tiefe=.022, ab=.024, zipfel=.06, nu=80, nv=14)
    fig.teil('kilt', kilt, team, schwung=faellt(fig, .03))
    hueftfell = fig.rock(.600, .490, weite=.05, falten=5, ab=.030, tiefe=.012, zipfel=.03, nu=56, nv=8)
    fig.teil('hueftfell', hueftfell, pelz)
    fell(fig, pelz, hueftfell, .085, .0095, 480, (0, 0, -1), None, 3, .35, .4, 'hueftzotteln')
    fig.teil('gurt', fig.guertel(.602, .075, .018, ab=.034), leder)
    trage(fig, 'huefte', [('schnalle', ring(.040, .010, 18, 7).gedreht('x', 90) + kasten(.085, .012, .014, .003), S.eisen(rost=.8))], vorn(fig, .602, .060), f)
    riemen(fig, 'wehrgehaenge', [(.15, -.02, 1.47), (.08, -.16, 1.34), (-.03, -.17, 1.20), (-.15, -.08, 1.08)], leder, .044, .016)
    # Armreif, Unterarmwickel
    t = fig.laengs('oarm.R')
    fig.teil('armreif', fig.huelle((fig.g('oarm.R') > .5) & (np.abs(t - .55) < .07), .012, .010, 4), S.bronze())
    wadenwickel(fig, S.tuch('#6a5a45', '#352a1e'), .30, .98, 5, .016, knochen='uarm')
    fellstiefel(fig, S.leder('#33221a', boden=.12), pelz)
    haut_weg(fig, fuesse(fig) | (fig.g('oschenkel.L', 'oschenkel.R', 'uschenkel.L', 'uschenkel.R') > .6))
    gib_fest(fig, 'R', breitschwert(), 1.30)

    ruhe = Haltung().rumpf(18, dreh=-16).kopf(-16, dreh=14).bein('L', vor=30, knie=34, seit=11, ein=-8).bein('R', vor=-12, knie=28, seit=12, ein=-24)
    ruhe.greif('R', (.46, -.36, -.52), (.30, -.42, .86), pol=(1, .6, -.3)).arm('L', vor=36, seit=32, beuge=68, ein=10).faust('R')
    geballt(ruhe, 'L')
    schleift = Haltung(ruhe).greif('R', (.50, .20, -.66), (.38, .80, -.10), pol=(1, .6, .1))
    gang = A.gehen(schleift, 38, 62, arme=30, vorlage=14, dreh=12, wiegen=4, beuge=20, rahmen=.10)
    # Weit aus der Schulter: Klinge liegt hinten am Rücken, dann schräg durch bis zum Knie
    schlag = A.hieb(ruhe, hoch=(.30, .22, .72), tief=(-.34, -.76, -.46), stiel_hoch=(.10, .80, .30), stiel_tief=(-.45, -.70, -.50), dreh=38, vor=26, schritt=20)
    tod = liegt(fig, ruhe, 'hinten', ((.90, -.10, -.12), (.6, -1, 0)))
    return Einheit(fig, 2.1, satz(ruhe, gang, schlag, tod, (4, 8, 4, 6, 6)), schritt=.68)
