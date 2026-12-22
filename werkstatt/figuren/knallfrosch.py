"""Raketengoblin: rußig, Lederkappe mit Stirneisen und Nackenleder, eisenbeschlagenes Abschussrohr auf der Schulter, Raketenbündel im Tragkorb."""
from kit import *
from figuren.teile_f import *


def rakete(l=.30, r=.042, stab=.50):
    """Pulverrakete entlang z: Papphülse, bemalte Kappe in Teamfarbe, Leitstab, Lunte."""
    huelse = drehteil([(r * .7, 0), (r, .012), (r, l), (r * .9, l + .005)], 14)
    baender = sum((ring(r * 1.02, r * .13, 16, 6).verschoben(0, 0, z) for z in (.05, .07, l * .55, l * .60)), LEER)
    kappe = drehteil([(r * 1.22, l - .012), (r * 1.25, l + .005), (r * .9, l + .05), (r * .45, l + .10), (0, l + .15)], 14)
    return [('huelse', huelse, S.leder('#7a5a3a', '#3c2616')), ('kappe', kappe, S.teammetall()), ('schnur', baender, S.leder('#2a1c12')),
            ('stab', zylinder((r * 1.1, 0, -stab), (r * 1.1, 0, l * .8), .008, .008, 6), S.holz('#6a4c30')), ('lunte', rohr([(0, 0, .01), (.004, .01, -.03), (-.01, .02, -.07)], .005, 5, 6), S.tuch('#8a7a5a'))]


def stichflamme(n, laenge, saat):
    """Bündel spitzer Feuerzungen, die entlang z aus dem Rohr schießen."""
    rg = np.random.default_rng(saat)
    N = LEER
    for i in range(n):
        w, weit = i * 2.4, .62 * np.sqrt(i / n)
        d = norm(v3(np.cos(w) * weit, np.sin(w) * weit, 1))
        l = laenge * rg.uniform(.65, 1.1) * (1 - .55 * weit)
        quer = rg.normal(size=3) * .05 * l / .4
        N = N + rohr([d * .0, d * l * .3 + quer, d * l * .65 - quer, d * l], [.045, .040, .022, .001], 7, 10)
    return N


def schutzkappe(fig):
    """Versengte Lederkappe mit genietetem Stirneisen und Nackenleder gegen den Feuerstrahl."""
    m, h = kopfmass(fig)
    kappe(fig, S.leder('#4a3120', '#1f130b'), S.leder('#2a1c12'), 1.08, -15)
    w = np.linspace(-62, 62, 25)
    eisen_ = gitter(np.array([[(1.13 * np.sin(np.radians(x)), -1.13 * np.cos(np.radians(x)), z) for z in (-.10, .04, .17 + .16 * np.cos(np.radians(x * 1.45)) ** 2)] for x in w])).verdickt(.05)
    niete = sum((kugel(.045, 7, 5, (1.18 * np.sin(np.radians(x)), -1.18 * np.cos(np.radians(x)), .05)) for x in np.linspace(-54, 54, 7)), LEER)
    a, t = np.linspace(112, 248, 30), np.linspace(0, 1, 9)
    falte = lambda x, u: 1.10 + .34 * u + .05 * u * np.sin(np.radians(x) * 11)
    nacken = gitter(np.array([[(falte(x, u) * np.sin(np.radians(x)), -falte(x, u) * np.cos(np.radians(x)), -.05 - (1.02 + .10 * np.sin(x * .9)) * u) for u in t] for x in a])).verdickt(.045)
    for n, z, st in (('stirneisen', eisen_.gedreht('x', -15), S.eisen(rost=.9, dunkel='#2c2a28')), ('stirnniete', niete.gedreht('x', -15), S.eisen(rost=.4)), ('nackenleder', nacken, S.leder('#54402a', '#1a100a'))):
        fig.starr(n, z.skaliert(*(h * 1.08)).verschoben(*m), 'kopf', st)


def bau():
    platt = Gesicht().nase(-.10, 1.5, 0, 1.3).braue(1.1, .7).stirn(.8).wangen(.6, .9).mund(.7, 1., .5).unterkiefer(.8).ohren(.80, .10, .55)
    haut_ = wichthaut('#5f5a34', '#8a7e4c', '#282814', '#84402a', russ=.55)
    fig = goblin(1.3, haut_, platt, {'kopf': (1.32, 1.42, 1.5), 'bauch': (.92, 1.04, 1.12), 'oschenkel': (.70, 1.0), 'uschenkel': (.72, 1.05), 'oarm': (1.04, 1.0), 'uarm': (1.12, 1.12)}, auge=('#d08a20', '#a88a58', 1.), saat=7, zaehne=6, hauer=.05)
    f = fig.h / 1.3
    hose(fig, S.leder('#3f2e20', boden=.14), .016, 1.55)
    hemd(fig, S.leder('#54402a', '#221509'), .014, .55, .52)
    for nm, bogen, tief in (('schurz', (-52, 52), .31), ('schurz_h', (128, 232), .30)):
        fig.teil(nm, fig.rock(.60, tief, weite=.09, falten=5, zipfel=.05, bogen=bogen, nu=34, ab=.034), S.tuch(team='haupt'), schwung=ueber_bein(fig, .025))
    fig.teil('gurt', fig.guertel(.585, .055, ab=.040), S.leder('#33221a'))
    lederriemen(fig, 'L', breite=.05, ab=.034)
    for q in 'LR':
        binden(fig, 'uarm.' + q, S.tuch('#6a5c48', '#2a221a'), .20, .95, 8, .008, 4)
    schutzkappe(fig)
    # Abschussrohr auf der rechten Schulter: liegt fest am Brustkorb, Mündung nach vorn
    S0 = fig.G['schluessel.R'][1]
    mitte = np.array([S0[0] - .012 * f, S0[1], S0[2] + .115 * f])
    vorn = rot('x', -14) @ ausrichten((0, 0, 1), (0, -1, 0))
    r = .078
    lauf_ = drehteil([(r * .8, -.44), (r * 1.25, -.44), (r * 1.18, -.38), (r, -.34), (r, .42), (r * 1.1, .46), (r * 1.32, .54), (r * 1.18, .54), (r * .86, .44), (r * .84, .30)], 22, deckel=False)
    reifen = sum((ring(r * 1.05, .012, 24, 6, 1.6).verschoben(0, 0, z) for z in (-.30, -.10, .12, .34)), LEER)
    niete = sum((kugel(.010, 6, 4, (r * 1.14 * np.cos(a), r * 1.14 * np.sin(a), z)) for z in (-.30, -.10, .12, .34) for a in np.linspace(0, TAU, 9)[:8]), LEER)
    griffe = zylinder((0, -.07, .06), (0, -.19, .06), .016, .020, 9) + zylinder((0, -.07, .30), (0, -.18, .30), .016, .020, 9)
    polster = kasten(.13, .05, .24, .02).verschoben(0, -.080, -.06)
    teile = [('rohr', lauf_, S.schwarzstahl(rost=.7)), ('seele', drehteil([(0, .30), (r * .84, .30)], 20), S.glatt('#060504', .95)), ('rohrreifen', reifen + niete, S.bronze()), ('rohrgriffe', griffe, S.holz()), ('polster', polster, S.leder('#5a4028'))]
    trage(fig, 'brust', teile, mitte, f, vorn)
    trage(fig, 'brust', fluechtig([(n, z.verschoben(0, 0, .23), st) for n, z, st in rakete(.24, .058, .3)], 'leer'), mitte, f, vorn)
    # Mündungsfeuer vorn, Rückstrahl hinten
    feuer = stichflamme(16, .42, 2).verschoben(0, 0, .46) + stichflamme(9, .26, 4).gedreht('x', 180).verschoben(0, 0, -.42)
    trage(fig, 'brust', [('feuer', feuer, S.glut('#e04808', '#ffa040', 2.2), dict(schwung=nur_wenn('schuss')))], mitte, f, vorn)
    # Tragkorb mit Raketen
    ruecken = fig.koerper.v[fig.g('brust') > .5][:, 1].max()
    ort, neigung = np.array([.045 * f, ruecken + .085 * f, S0[2] - .17 * f]), rot('y', 10) @ rot('x', 8)
    korb = kasten(.24, .15, .26, .02)
    latten = sum((kasten(.030, .165, .30, .006).verschoben(x, 0, .01) for x in (-.105, 0, .105)), LEER) + sum((kasten(.262, .172, .026, .006).verschoben(0, 0, z) for z in (-.10, .11)), LEER)
    trage(fig, 'brust', [('korb', korb, S.leder('#4a3422')), ('latten', latten, S.holz('#5a4028'))], ort, f, neigung)
    for x, y, z in ((-.075, .035, .10), (.0, .04, .16), (.078, .035, .08), (-.045, -.035, .19), (.045, -.035, .22)):
        lage = [(n, t.gedreht('y', x * 150).gedreht('x', -y * 120).verschoben(x, y, z), st) for n, t, st in rakete(.24, .040, .22)]
        trage(fig, 'brust', lage, ort, f, neigung)
    greifen = [mitte + f * vorn @ v3(0, -.150, z) for z in (.06, .30)]

    def am_rohr(h):
        for q, p in zip('RL', greifen):
            lege(fig, h, q, ablage(fig, h, 'brust', p), fig.R['brust'] @ rot('x', -14) @ v3(0, 0, 1), pol=(1, .1, -.9) if q == 'R' else (.5, -.1, -1))
        return h.faust('R').faust('L')
    ruhe = am_rohr(Haltung().rumpf(16, dreh=10).kopf(-16, neig=6, dreh=-6).bein('L', vor=26, knie=30, seit=14).bein('R', vor=-6, knie=30, seit=16, ein=-20))
    ziel = Haltung(ruhe).rumpf(6, dreh=8).kopf(-6, neig=10, dreh=-4).bein('L', vor=76, knie=80, seit=10).bein('R', vor=4, knie=92, seit=8)
    stoss = Haltung(ziel).rumpf(-26, dreh=-4).kopf(18, neig=10).bein('L', vor=88, knie=46, seit=16).wurzel(0, .16, 0)
    halt = Haltung(ziel).rumpf(-8, dreh=4).kopf(8, neig=8).wurzel(0, .10, 0)
    for h, leer, schuss in ((ruhe, 0, 0), (ziel, 0, 0), (stoss, 1, 1), (halt, 1, 0)):
        h.extra['leer'], h.extra['schuss'] = leer, schuss
    ende = misch(halt, ruhe, .75)
    ende.extra['leer'] = 1
    gang = A.gehen(Haltung(ruhe).rumpf(22, dreh=0).kopf(-20, neig=4), 32, 56, vorlage=6, wiegen=6, beuge=24, dreh=5, rahmen=0)
    return Einheit(fig, 1.50, satz(ruhe, gang, (A.folge((0, ruhe), (1, ziel)), A.folge((0, ziel), (.22, stoss), (.45, stoss), (.65, halt), (1, ende))), tod(fig, ruhe, 'seite', 0, 'leer'), (4, 6, 4, 6, 6)), schritt=.60)
