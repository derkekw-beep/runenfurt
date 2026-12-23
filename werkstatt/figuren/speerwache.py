"""Grenzwache: Speerträger mit Turmschild und Kesselhut, genietete Brigantine über Kettenzeug und Steppschoß."""
from kit import *
from figuren.teile_a import *


def brigantine(fig, st, eisen_):
    """Stoffbezogener Plattenrock: gerade Nietreihen verraten die Platten darunter."""
    v, f = fig.koerper.v, fig.h / 1.8
    m = fig.g('brust', 'bauch', 'huefte', 'schluessel.L', 'schluessel.R') > .55
    m &= (v[:, 2] < fig.G['hals'][0][2] - .035 * f) & (v[:, 2] > fig.z(.535))
    n = fig.huelle(m, .034, .012, 26)
    fig.teil('brigantine', n, st, fein=1)
    winkel, hoch = np.meshgrid(np.arange(-172, 180, 17), np.linspace(fig.z(.555), fig.G['hals'][0][2] - .13 * f, 7))
    p, a = auf_rumpf(n, winkel, hoch)
    frei = ~((np.abs(np.abs(winkel.ravel()) - 90) < 38) & (hoch.ravel() > fig.G['brust'][0][2] + .04 * f))   # Armlöcher
    p = (p + a * .002)[frei]
    koepfe = nieten(p, .0095 * f)
    koepfe.w = np.repeat(fig.mit_gewicht(Netz(p, []), 3).w, len(koepfe.v) // len(p), 0)      # jede Niete bleibt starr
    fig.teil('nieten', koepfe, eisen_)


def spiess():
    """Langer Spieß mit Flügelklinge."""
    eis, hz = S.eisen(rost=.45), S.holz('#75563a', '#33200f')
    spitze = klinge(.34, .072, .020, .80, 9, verjuengung=1.)
    tuelle = zylinder((0, 0, -.12), (0, 0, .04), .021, .016, 12, .004)
    fluegel = umriss([(-.075, .0), (-.020, -.030), (.020, -.030), (.075, .0), (.020, .008), (-.020, .008)], .014, .004)
    fuss = zylinder((0, 0, -.93), (0, 0, -1.03), .018, .003, 10)
    return [('spitze', (spitze + tuelle + fluegel.verschoben(0, 0, -.05)).verschoben(0, 0, 1.16), eis), ('fuss', fuss, eis),
            ('stiel', R.stiel(-.94, 1.10, .0165, .010, 9), hz), ('wickel', R.wickel(-.11, .11, .0175, 14), S.leder('#33221a'))]


def schild_vor(fn, weit):
    """Schiebt den Schild während einer Bewegung nach vorn, damit der Schritt nicht hindurchgeht. weit(t): Armlängen."""
    def neu(t):
        k = fn(t)
        k.ik['L'] = {**k.ik['L'], 'ort': k.ik['L']['ort'] + np.array([.04, -weit(t), -.04])}
        return k
    return neu


def bau():
    zuege = Gesicht().kantig(.5).wangen(.5, .3).nase(.1, .2, .15)
    fig = Mensch('mann', hoehe=1.8, haut=S.haut('#b08468', '#95553f', '#54382a', .5, .7, falten=.3), formen=zuege, masse={
        'kopf': 1.16, 'hals': (.8, 1.1), 'hand': 1.3, 'oarm': (.97, 1.18), 'uarm': (.97, 1.18), 'brust': (.98, 1.10,
            1.12), 'schluessel': (1.08, 1.1),
        'oschenkel': (.88, 1.14), 'uschenkel': (.88, 1.18), 'fuss': 1.22})
    f = fig.h / 1.8
    kt, eis = S.kette(), S.eisen(farbe='#8f9398', dunkel='#474a4e', rost=.65)
    leder, leinen = S.leder('#3d291b'), S.tuch('#8a7c62', '#4a3f2e', boden=.4)
    fig.teil('augen', fig.augen, S.auge('#4a4236', '#b9ae98'))
    # Beine, Steppschoß, Kettenärmel
    hose(fig, S.tuch('#4a4136', '#231d16', boden=.3), .014, 1.9)
    stiefel(fig, S.leder('#33221a', boden=.14), .50, .015, stulpe=.045)
    buckel(fig, eis, 'knie', .064, .045)
    schoss = fig.rock(.60, .325, weite=.07, falten=22, tiefe=.011, ab=.034, nu=150, nv=14, zipfel=.01, beine=.9)
    fig.teil('steppschoss', schoss, leinen, schwung=faellt(fig, .015, .036))
    hemd(fig, kt, .016, 1.30, .55, .02)
    brigantine(fig, S.tuch(team='haupt'), S.bronze())
    schienen(fig, eis, ('uarm',), .022, .16, .92)
    handschuh(fig, S.leder('#4a3322'), .15, .010)
    schulterplatte(fig, eis, .100, 2, hoch=.004)
    fig.teil('gurt', fig.guertel(.590, .050, .014, ab=.046), leder)
    trage(fig, 'huefte', [('schnalle', kasten(.060, .014, .060, .006), S.bronze())], vorn(fig, .59, .062), f)
    trage(fig, 'huefte', [('tasche', kasten(.13, .06, .12, .02), leder),
                          ('lasche', kasten(.135, .020, .070, .008).verschoben(0, .035, .030), S.leder('#55392a'))],
                          (-.09 * f, .165 * f, fig.z(.545)), f)
    # Kettenhaube und Kesselhut
    helm(fig, 'haube', kt, zu=1.1)
    haube, (m, h) = fig.teile[-1], kopfmass(fig)
    haube.netz = haube.netz.teil(haube.netz.v[:, 2] < m[2] + .30 * h[2])   # unter dem Hut fehlt sie, sonst sticht sie durch
    helm(fig, 'kessel', eis, S.leder('#33221a'), 1.17, hebe=.10)
    haare(fig, S.haar('#3d2c1e', '#6b5238'), .035, .005, 90, 'unten', 'schnauz', krause=.2)
    haut_weg(fig, fuesse(fig) | (fig.g('brust', 'bauch', 'huefte', 'oschenkel.L', 'oschenkel.R') > .6))
    gib(fig, 'R', spiess(), 1.12)
    ruhe = Haltung().rumpf(5, dreh=16).kopf(2, dreh=-12).bein('L', vor=16, knie=16, seit=7).bein('R', vor=-12, knie=14, seit=9, ein=-24)
    ruhe.greif('R', (.36, -.40, -.36), (.06, -.10, 1)).greif('L', (-.02, -.68, -.26), (0, 0, 1), pol=(1., .3, -.8)).faust('R').faust('L')
    # Schild am linken Arm: in der Ruhehaltung an seinen Platz gestellt
    fig.stell(ruhe)
    c, _ = fig.griff('L')
    for n, z, s, *o in R.turmschild(.52, .98):
        fig.an_pose(n, z.skaliert(1.10).gedreht('x', 5).gedreht('z', 10).verschoben(c + (.03, -.120, -.13)), 'hand.L', s, ruhe)
    gang = A.gehen(ruhe, 28, 40, vorlage=4, wiegen=2, rahmen=.02)
    stoss = A.stich(ruhe, zurueck=(.28, .20, .12), vor_=(.02, -.96, .12), stiel=(-.04, -1, -.10), dreh=22)
    stoss = schild_vor(stoss[0], lambda t: .04 * t), schild_vor(stoss[1], lambda t: .04 + .20 * np.sin(np.pi * min(1, t * 1.1)))
    sturm = Haltung(ruhe).rumpf(12, dreh=10).kopf(-6, dreh=-8).greif('R', (.30, -.22, -.30), (-.04, -1, .06)).greif('L', (.02, -.88, -.18),
        (0, .10, 1), pol=(1., .3, -.8))
    lauf = A.gehen(sturm, 42, 78, vorlage=14, dreh=8, rahmen=.05, wind=.09)
    tod = sterben(fig, ruhe, 'hinten', ((.90, .05, -.12), (.10, -1, 0)), ((.80, -.10, .16), (.15, 1, -.05)))
    return Einheit(fig, 2.15, satz(ruhe, gang, stoss, tod, (4, 8, 4, 5, 6), lauf), schritt=.55)
