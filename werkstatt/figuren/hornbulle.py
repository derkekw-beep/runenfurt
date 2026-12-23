"""Lanzenreiter: Ritter in vollem Harnisch auf gerüstetem Schlachtross. Hundsgugel, lange Lanze mit Wimpel, Rossdecke in Teamfarbe."""
from kit import *
from figuren.teile_b import *


def hundsgugel(fig, st, zier):
    """Beckenhaube mit spitzem Schnabelvisier, Sehschlitz und Atemlöchern, dazu Helmbusch in Teamfarbe."""
    schale = drehteil([(1.0, -.70), (1.04, -.35), (1.0, .10), (.88, .48), (.62, .84), (.26, 1.10), (.02, 1.24)], 30, deckel=False).verdickt(.06)
    U, T = np.radians(np.linspace(-88, 88, 21)), np.linspace(0, 1, 9)
    P = np.zeros((21, 9, 3))
    for j, t in enumerate(T):   # Schnabel: vom Gesichtsrand nach vorn zusammenlaufend
        r = (1.09 * (1 - t) ** .72 + .05)
        P[:, j] = np.stack([np.sin(U) * r, -1.0 * np.cos(U) * r * (1 - .3 * t) - 1.08 * t ** .9 + .02, -.22 - .20 * t + (np.cos(U) * .0) + 0 * U], 1)
    # oben und unten verschieden weit: das Visier ist ein Keil
    oben, unten = P.copy(), P.copy()
    oben[..., 2] += .42 * (1 - T[None]) ** .8
    unten[..., 2] -= .52 * (1 - T[None]) ** .9
    visier = gitter(np.concatenate([unten, oben[:, ::-1]], 1))
    if (visier.normalen()[:, 1]).sum() > 0:
        visier.f = [t[::-1] for t in visier.f]
    schwarz = S.glatt('#050505', .9)
    schlitz = sum((kasten(.52, .10, .075, .02).gedreht('z', -g * 28).verschoben(g * .40, -.97, .07) for g in (1, -1)), LEER)
    loch = sum((kugel(.030, 6, 4, (g * (.30 + .07 * i), -1.30 + .13 * i, -.42 - .10 * k)) for g in (1, -1) for i in range(4) for k in range(3)), LEER)
    kamm = rohr([(0, -1.0, .24), (0, -.80, .72), (0, -.2, 1.16), (0, .5, 1.0), (0, .98, .30)], .045, 6, 24)
    bolzen = sum((zylinder((g * .98, -.12, .05), (g * 1.16, -.12, .05), .13, .10, 12) for g in (1, -1)), LEER)
    R._helm(fig, [('helm', schale + bolzen, st), ('visier', visier.verdickt(.05), st), ('schlitz', schlitz, schwarz), ('loecher', loch, schwarz), ('kamm', kamm, zier)], 1.16)
    m, h = kopfmass(fig)
    n = schnur((0, m[1] + .1 * h[1], m[2] + 1.38 * h[2]), (0, m[1] + .5 * h[1], m[2] + 1.22 * h[2]), .34, (0, .85, .95), .010, 70, 2, .010, .18, 1.25, 7)
    n.w = fig.w_starr(len(n.v), 'kopf')
    fig.teil('busch', n, S.tuch(team='haupt'), schwung=wehen(.03), kante=0)


def lanze(l=2.55):
    """Reiterlanze mit Brechscheibe."""
    hz, ei = S.holz('#7a5a38', '#3a2616'), S.eisen()
    schaft = rohr([(0, 0, z) for z in (-.62, -.45, -.12, -.06, .10, .16, .6, l)], [.034, .038, .024, .019, .019, .036, .034, .016], 10)
    scheibe = drehteil([(.020, .30), (.075, .22), (.125, .14), (.120, .13), (.070, .20), (.018, .28)], 20, deckel=False)
    spitze = klinge(.26, .062, .022, .8, 8, verjuengung=1.).verschoben(0, 0, l - .02) + zylinder((0, 0, l - .12), (0, 0, l + .02), .022, .014, 10)
    return [('schaft', schaft, hz), ('scheibe', scheibe, ei), ('spitze', spitze, ei)]


def wimpel(l=2.55):
    """Gespaltener Wimpel unter der Spitze; hängt für sich am Schaft, damit er in jeder Lage nach hinten weht."""
    U, T = np.linspace(0, 1, 9), np.linspace(-1, 1, 5)
    tuch = gitter(np.array([[(0, t * (.12 - .02 * u) + .07 * t * glattstufe(.55, 1, u), -.02 - .52 * u) for t in T] for u in U]))
    spalt = [q for q in tuch.f if not (q[0] >= 5 * 6 and q[0] % 5 in (1, 2))]
    return Wimpel('w', [('wimpel', Netz(tuch.v, spalt).verdickt(.006), S.tuch(team='haupt'))], ort=(0, 0, l - .30))


def ross():
    """Schlachtross mit Rossdecke, Rossstirn, Halsgeschiebe, Fürbug und Kriegssattel."""
    w = pferd(S.haut('#2e231b', '#241a14', '#120d0a', .2, .4, falten=0.))
    st, zier, le = S.eisen(), S.bronze(), S.leder('#3a2618')
    rot_, dunkel = S.tuch(team='haupt'), S.tuch(team='dunkel')
    hinten = [(.06, 0, 0), (.34, 0, 0), (.50, 12, 0), (.55, 42, 0), (.56, 70, 8)]
    vorn = [(-.10, 0, 0), (-.28, 0, 0), (-.40, -14, 34), (-.42, -45, 62), (-.42, -74, 74)]
    for n, sp, sa in (('decke_h', hinten, 1), ('decke_v', vorn, 2)):
        saum = lambda u, a=sa: .66 + .04 * np.sin(u * 9 + a)
        tuch = w.decke(sp, saum, 1.16, .034, 30, 20, .022, 5, .02, saat=sa)
        w.teil(n, tuch, rot_, schwung=w.faltenwurf(tuch))
        borte = w.decke(sp, saum, 1.16, .040, 30, 20, .022, 5, .02, saat=sa, dicke=.022)
        borte = borte.teil(borte.v[:, 2] < .75)
        w.teil(n + '_borte', borte, dunkel, schwung=w.faltenwurf(borte))
    # Fürbug: Brustpanzer aus drei Platten
    for i, (g0, g1) in enumerate(((-34, 34), (30, 84), (-84, -30))):
        g, h = np.radians(np.linspace(g0, g1, 9)), np.radians(np.linspace(74, 113, 7))
        ri = np.stack([np.sin(g)[:, None] * np.sin(h)[None], -np.cos(g)[:, None] * np.sin(h)[None], np.repeat(np.cos(h)[None], 9, 0)], -1)
        p, r = w.schuppe(np.array([0, -.36, 1.14]), ri, .070 if i else .084, knochen='brust', ohne=('kopf', 'kiefer'))
        w.teil(f'fuerbug{i}', p, st)
        w.teil(f'fuerbug_rand{i}', r, zier)
    M = ausrichten((0, 0, 1), (0, -1, .1))
    w.starr('buckel', drehteil([(.075, 0), (.060, .022), (.022, .040), (.012, .10), (0, .16)], 16).matrix(M, (0, -.735, 1.10)), 'brust', st)
    w.halsplatten(st, zier, 6, .22, .93, 100)
    # Rossstirn mit Dorn
    M, o = w.kopf_M, w.kopf_ort
    v, a = np.linspace(-.02, .50, 12), np.radians(np.linspace(-86, 86, 13))
    ri = (np.sin(a)[None, :, None] * M[:, 0] + np.cos(a)[None, :, None] * M[:, 2]) * np.ones((12, 1, 1))
    von = (o + M[:, 1] * v[:, None])[:, None] + M[:, 2] * -.01
    p, r = w.schuppe(von, ri, .012, .008, .008, 'kopf')
    w.starr('rossstirn', p, 'kopf', st)
    w.starr('rossstirn_rand', r, 'kopf', zier)
    w.starr('stirndorn', zylinder(o + M @ v3(0, .17, .09), o + M @ v3(0, .10, .34), .026, .001, 10) + drehteil([(.05, 0), (.03, .02)], 14).matrix(M @ ausrichten((0, 0, 1), (0, 0, 1)), o + M @ v3(0, .17, .092)), 'kopf', st)
    blenden = sum((kugel((.045, .055, .012), 12, 6).matrix(M @ rot('y', g * 62), o + M @ v3(g * .086, .185, .062)) for g in (1, -1)), LEER)
    w.starr('augenblenden', blenden, 'kopf', st)
    for g in (1, -1):
        w.starr(f'ohr{g}', ohr(.15, .040).gedreht('x', -10).gedreht('y', g * 12).verschoben(*(o + M @ v3(g * .055, -.01, .06))), 'kopf', S.fell('#241a14', '#3a2c20'))
    sattel(w, le, st)
    zaumzeug(w, S.leder('#2a1a10'), zier)
    w.verdeckt(lambda v: (v[:, 1] > -.22) & (v[:, 1] < .48) & (v[:, 2] > 1.16))
    return w


def bau():
    w = ross()
    fig = Mensch('mann', hoehe=1.88, haut=S.haut(), masse={'kopf': 1.10, 'hand': 1.25, 'oarm': (.98, 1.2), 'uarm': (.98, 1.2), 'brust': (1., 1.16, 1.18), 'schluessel': (1.15, 1.15), 'oschenkel': (.92, 1.1), 'uschenkel': (.92, 1.12), 'fuss': 1.12})
    st, ket, zier = S.eisen(), S.kette(), S.bronze()
    hemd(fig, ket, .014, 1.95, .47, .03)
    hose(fig, ket, .012, 1.1)
    brustplatte(fig, st, .030, True)
    schienen(fig, st, ('oschenkel',), .030, .18, .90)
    schienen(fig, st, ('uschenkel',), .026, .05, .92)
    schienen(fig, st, ('uarm',), .026, .10, .92)
    stiefel(fig, st, .25, .016, .03)
    handschuh(fig, S.eisen(rost=.5), .18, .012)
    schulterplatte(fig, st, .122, 4)
    for q, g in (('L', 1), ('R', -1)):   # Knie- und Ellbogenkacheln
        for k, r in (('uschenkel', .078), ('uarm', .062)):
            p = fig.G[f'{k}.{q}'][0]
            fig.starr(f'kachel_{k}{q}', kugel((r, r * 1.05, r * 1.1), 14, 10, p + v3(0, -.012 if k == 'uschenkel' else .010, 0)), {f'{k}.{q}': .5, f"{'oschenkel' if k == 'uschenkel' else 'oarm'}.{q}": .5}, st)
    fig.teil('schoss', fig.rock(.60, .47, weite=.10, falten=9, ab=.040, nu=60, nv=8, beine=1.), S.tuch(team='haupt'))
    fig.teil('gurt', fig.guertel(.60, .05, ab=.050), S.leder('#33221a'))
    hundsgugel(fig, st, zier)
    nur_sichtbar(fig, 'hals', grenze=.5)
    gib(fig, 'R', lanze(), 1.)
    # Haltungen
    sitz = reitsitz(56, 34, 66, 20).rumpf(2, dreh=4).kopf(2, dreh=-4).greif('L', (-.10, -.55, -.42), (-.5, -.4, .8), pol=(.9, .3, -.7)).faust('L').faust('R')
    hoch = schwung(Haltung(sitz).greif('R', (.22, -.42, -.50), (.06, -.20, 1), pol=(1, .4, -.6)), 'w', (.15, 1, -.35))
    schwung(sitz, 'w', (.25, 1, -.60))
    fell = Haltung(sitz).rumpf(16, dreh=12).kopf(-10, dreh=-10).greif('R', (.10, -.22, -.52), (.02, -1, .04), 'welt', (1, .6, -.1))
    fig.stell(hoch)
    c = fig.griff('L')[0]
    for n, z, s, *o in R.dreieckschild(.40, .52, rand=S.eisen(rost=.4)):
        fig.an_pose(n, z.gedreht('x', -6).gedreht('z', 42).verschoben(*(c + (.10, -.055, .10))), 'uarm.L', s, hoch, **(o[0] if o else {}))
    g = Gespann(w, fig, (0, -.03, 1.46 - .87 * 1.88 / 1.8), 'brust', [wimpel()], 2.44)
    ruhe = Haltung().dreh('hals1', 'x', -4).dreh('kopf', 'x', 8)

    def pferd_ruhe(t):
        s = np.sin(TAU * t)
        return Haltung(ruhe).dreh('hals2', 'x', 3 * s).dreh('kopf', 'x', 5 * s).dreh('hals1', 'z', 3 * np.sin(TAU * t + 1))

    steig = Haltung(ruhe).dreh('schweif1', 'x', 26).dreh('huefte', 'x', -17).dreh('hals1', 'x', -4).dreh('kopf', 'x', 14)
    for q, a in (('L', 1.), ('R', .7)):
        steig.dreh('vl1.' + q, 'x', -46 * a).dreh('vl2.' + q, 'x', 80 * a).dreh('vl3.' + q, 'x', 30)
        steig.dreh('hl1.' + q, 'x', 9).dreh('hl2.' + q, 'x', 14).dreh('hl3.' + q, 'x', -12).dreh('hl4.' + q, 'x', 6)
    satz_ = Haltung(ruhe).dreh('huefte', 'x', 5).dreh('hals1', 'x', 14).dreh('kopf', 'x', -8).wurzel(0, -.34, 0)
    for q, a in (('L', 1.), ('R', .55)):
        satz_.dreh('vl1.' + q, 'x', -30 * a).dreh('vl2.' + q, 'x', 6).dreh('vl3.' + q, 'x', 20 * a)
        satz_.dreh('hl1.' + q, 'x', 24 * a).dreh('hl2.' + q, 'x', 4).dreh('hl3.' + q, 'x', -4).dreh('hl4.' + q, 'x', 18)
    zurueck = Haltung(sitz).rumpf(4, dreh=-20).kopf(4, dreh=16).greif('R', (.10, .16, -.40), (.0, -1, -.16), 'welt', (1, .8, .1))
    stoss = Haltung(sitz).rumpf(24, dreh=26).kopf(-16, dreh=-20).greif('R', (.05, -.80, -.34), (-.02, -1, .0), 'welt', (1, .3, -.2))
    trab = gang(w, ruhe, 'trab', (25, 22), (22, 24), (74, 58), 3, .035)
    lauf = gang(w, Haltung(ruhe).dreh('hals1', 'x', 22).dreh('kopf', 'x', -26), 'galopp', (50, 40), (42, 44), (92, 80), 6, ruecken=11, hub=.16, wind=.20)

    def reiter(h, nick, hub):
        def fn(t):
            k, s = Haltung(h), np.sin(TAU * t)
            k.dreh('huefte', 'x', nick * s).dreh('brust', 'x', -nick * .6 * s)
            k.extra['wind'] = .06 if nick < 4 else .14
            return k.wurzel(0, 0, hub * abs(np.sin(TAU * t)) if nick < 4 else hub * s)
        return fn
    F = A.folge
    anims = {'idle': (4, mit_reiter(pferd_ruhe, A.stehen(hoch, 1.))), 'walk': (8, mit_reiter(trab, reiter(hoch, 2, .03))),
             'windup': (4, mit_reiter(F((0, ruhe), (1, steig)), F((0, hoch), (1, zurueck)))),
             'strike': (6, mit_reiter(F((0, steig), (.38, satz_), (.6, satz_), (1, ruhe)), F((0, zurueck), (.36, stoss), (.6, stoss), (1, misch(fell, hoch, .5))))),
             'run': (8, mit_reiter(lauf, reiter(fell, -5, .03))), 'die': (6, mit_reiter(sturz(w, ruhe, 1), abwurf(hoch, (1.25, -.1), 200, ende=schwung(liegend(), 'w', (.6, .8, .02)))))}
    return Einheit(g, 2.6, anims, schritt=.95)
