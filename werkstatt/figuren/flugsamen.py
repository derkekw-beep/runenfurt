"""Fliegender Sarg: eisenbeschlagener Eichensarg, den vier Geisterfledermäuse an Ketten durch die Luft schleppen. Unter dem verrutschten Deckel glimmt Seelenlicht, eine Knochenhand krallt sich um den Rand."""
from kit import *
from figuren.teile_d import *

MITTE = .52      # Höhe der Sargmitte
UMRISS = [(-.20, .86), (-.36, -.42), (-.24, -.84), (.24, -.84), (.36, -.42), (.20, .86)]      # (x, y): Kopfende vorn (−y), Schultern breit


def platte(k, z0, z1, rand=.012):
    """Prisma über dem Sargumriss: k = Maßstab (x, y)."""
    p = np.array(UMRISS)[::-1] * k
    fein = np.vstack([np.linspace(p[i], p[(i + 1) % 6], 8)[:-1] for i in range(6)])
    n = umriss(np.c_[-fein[:, 0], fein[:, 1]], z1 - z0, rand)
    return n.gedreht('x', -90).skaliert(1, 1, 1).verschoben(0, 0, (z0 + z1) / 2)


def wanne(h=.36, d=.045):
    """Offener Kasten aus sechs Seitenbrettern und Boden, nach oben etwas weiter."""
    P = np.array(UMRISS)
    T = [platte((.90, .96), -h / 2, -h / 2 + d)]
    for i in range(6):
        a, b = P[i], P[(i + 1) % 6]
        e = norm(b - a)
        q = v3(e[1], -e[0], 0) * (1 if (e[1] * (a + b)[0] - e[0] * (a + b)[1]) > 0 else -1)
        L = np.linalg.norm(b - a)
        k = kasten(L + d * .6, d, h, .010)
        T.append(k.matrix(np.stack([v3(*e, 0), q, v3(0, 0, 1)], 1), v3(*((a + b) / 2), 0) - q * d / 2))
    n = sum(T, LEER())
    n.v[:, :2] *= (.90 + .10 * glattstufe(-h / 2, h / 2, n.v[:, 2]))[:, None]
    return n


def reifen(y, h=.36, breit=.055, ueber=.012):
    """Eisenband quer um die Wanne bei Länge y."""
    x = np.interp(y, (-.84, -.42, .86), (.24, .36, .20)) + ueber
    p = [(-x, h / 2 + .01), (-x * .90, -h / 2 - ueber), (x * .90, -h / 2 - ueber), (x, h / 2 + .01)]
    return gitter(np.array([[(px, y + s * breit / 2, pz) for s in (-1, 1)] for px, pz in p])).verdickt(.014)


def knochenarm():
    """Unterarm und klammernde Hand aus dem Skelett, in Greifhaltung; der Ellbogen liegt im Ursprung, die Hand zeigt nach oben (+z)."""
    s = Mensch('skelett', hoehe=1.5, haut=None, masse={**MASSE, 'hand': 1.75, 'uarm': (1.0, 1.9)})
    h = Haltung()
    h.boden = False
    h.arm('L', vor=0, seit=0, beuge=0, hand=(62, 0, 0)).faust('L', .55, .3)
    R_, t = s.stell(h)
    n = Netz(haut(s.koerper.v, s.koerper.w, R_, t), s.koerper.f, s.koerper.w)
    n = n.teil(s.g('uarm.L', 'hand.L', 'fingA.L', 'fingB.L', 'fingC.L', 'daumA.L', 'daumB.L') > .5)
    a = s.P['uarm.L']
    return Netz((n.v - a) @ rot('x', 180).T, n.f)


def brustkorb():
    """Rippen, Wirbel und Schultern, auf dem Rücken liegend: Hals nach vorn (−y), Brustbein nach oben, Mitte im Ursprung."""
    s = Mensch('skelett', hoehe=1.5, haut=None, masse=MASSE)
    n = s.koerper.teil(s.g('bauch', 'brust', 'hals', 'schluessel.L', 'schluessel.R') > .5)
    return Netz(n.v - (0, 0, s.G['brust'][1][2]), n.f).gedreht('z', 180).gedreht('x', 90)


def fledermaus(w, i, seite, stoff, glimmen):
    """Geisterfledermaus am Knochen f<i>: kleiner Leib mit Ohren, Flügel an fa<i>/fb<i> (außen) und ga<i>/gb<i> (innen)."""
    o = w.G[f'f{i}'][0]
    leib = kapsel(o + (0, .05, -.02), o + (0, -.07, .01), .042, .036, 10, 5) + kugel((.036, .040, .034), 10, 8, o + (0, -.125, .025))
    leib = leib + sum((zylinder(o + (g * .018, -.115, .045), o + (g * .036, -.105, .105), .014, .001, 6) for g in (1, -1)), LEER())
    leib = leib + sum((rohr([o + (g * .02, .03, -.05), o + (g * .02, .01, -.10), o + (g * .012, -.01, -.13)], [.010, .008, .005], 6, 6) for g in (1, -1)), LEER())
    w.starr(f'leib{i}', leib, f'f{i}', stoff)
    w.starr(f'auge{i}', kugel(.006, 6, 5, o + (.018, -.158, .036)) + kugel(.006, 6, 5, o + (-.018, -.158, .036)), f'f{i}', glimmen)
    for g, (na, nb) in ((1, (f'fa{i}', f'fb{i}')), (-1, (f'ga{i}', f'gb{i}'))):
        S0, E = w.G[na]
        H = w.G[nb][1]
        hinten = [S0 + (0, .10, 0), E + (g * -.02, .20, -.01), (E + H) / 2 + (0, .21, -.01), H + (0, .11, 0)]
        vorn = [S0, E, (E + H) / 2 + (0, -.01, .006), H]
        N = LEER()
        W = []
        for (a0, b0), (a1, b1) in zip(zip(vorn, hinten), list(zip(vorn, hinten))[1:]):
            P = np.array([[((a0 * (1 - u) + a1 * u) * (1 - t) + (b0 * (1 - u) + b1 * u) * t) - (0, .05 * np.sin(np.pi * u) * t ** 1.5, .012 * np.sin(np.pi * u)) for t in np.linspace(0, 1, 6)] for u in np.linspace(0, 1, 6)])
            N = N + gitter(P)
        knochen = rohr([S0, E], [.012, .009], 6) + rohr([E, H], [.009, .004], 6) + sum((rohr([a, b], [.006, .002], 5) for a, b in list(zip(vorn, hinten))[1:3]), LEER())
        N = N.verdickt(.004) + knochen
        t = glattstufe(-.05, .05, (N.v[:, 0] - E[0]) * g)
        innen = glattstufe(.05, .0, (N.v[:, 0] - S0[0]) * g)
        N.w = np.zeros((len(N.v), len(w.namen)), np.float32)
        N.w[:, w.ix[f'f{i}']] = innen * .6
        N.w[:, w.ix[na]] = (1 - t) * (1 - innen * .6)
        N.w[:, w.ix[nb]] = t * (1 - innen * .6)
        w.teil(f'schwinge{i}{g}', N, stoff, kante=0)


FL = [(1, (.62, -.52, 1.02)), (2, (-.62, -.52, 1.02)), (3, (.52, .62, .92)), (4, (-.52, .62, .92))]      # Ort jeder Fledermaus


def bau():
    M = v3(0, 0, MITTE)
    kn = [('sarg', None, M, M + (0, -.5, 0)), ('deckel', 'sarg', M + (-.34, 0, .20), M + (.34, 0, .20)), ('arm', 'sarg', M + (.10, -.28, .02), M + (.34, -.30, .22)), ('arm2', 'sarg', M + (.05, .10, .02), M + (.30, .10, .22)), ('schaedel', 'sarg', M + (.0, -.50, .02), M + (0, -.6, .2))]
    for i, o in FL:
        o = np.array(o)
        kn += [(f'f{i}', 'sarg', o, o + (0, -.12, 0))]
        for g, (na, nb) in ((1, ('fa', 'fb')), (-1, ('ga', 'gb'))):
            kn += [(f'{na}{i}', f'f{i}', o + (g * .03, -.03, .02), o + (g * .17, -.09, .05)), (f'{nb}{i}', f'{na}{i}', o + (g * .17, -.09, .05), o + (g * .40, -.02, .05))]
    w = Wesen(kn)
    w.h = 1.3
    eiche, eis = S.holz('#4a3322', '#1a100a', achse=1, alt=.55), S.eisen(rost=1.2, dunkel='#3c3632')
    team, seelen = S.tuch(team='haupt'), S.glut('#16352d', '#47796a', .6, 4.)

    # Wanne mit Beschlag, Seelenlicht im Inneren
    w.starr('wanne', wanne().verschoben(*M), 'sarg', eiche)
    w.starr('licht', platte((.86, .92), .02, .06).genarbt(.03, 5, 1).verschoben(*M), 'sarg', seelen)
    w.starr('reifen', sum((reifen(y) for y in (-.62, -.10, .52)), LEER()).verschoben(*M), 'sarg', eis)
    niet = sum((kugel(.016, 7, 5, (g * (np.interp(y, (-.84, -.42, .86), (.24, .36, .20)) + .012) * (.95 + .05 * z / .18), y, z)) for y in (-.62, -.10, .52) for g in (1, -1) for z in (-.10, .10)), LEER())
    w.starr('nieten', niet.verschoben(*M), 'sarg', eis)

    # Deckel: gestuft, in der Mitte das Bahrtuch in Teamfarbe mit eisernem Totenkopf
    d = v3(0, 0, .20)
    w.starr('deckel', (platte((1.08, 1.03), 0, .045, .014) + platte((.86, .90), .045, .095, .022)).verschoben(*(M + d)), 'deckel', eiche)
    u, q = np.linspace(-1, 1, 25), np.linspace(-.50, .56, 22)
    P = np.zeros((25, 22, 3))
    for a, y in enumerate(q):
        br = np.interp(y, (-.84, -.42, .86), (.24, .36, .20)) * 1.08 + .022
        x = u * (br + .16)
        ueber = np.maximum(np.abs(x) - br, 0)
        saum = .10 * np.sin(y * 23) * .35 + .05 * np.sin(y * 41 + 1)
        P[:, a] = np.stack([np.sign(x) * (np.minimum(np.abs(x), br) + ueber * .12), np.full(25, y) + .012 * np.sin(u * 5 + a), .124 - .050 * glattstufe(br * .80, br * .92, np.abs(x)) - ueber * (1.35 + saum * 2.2) + .006 * np.sin(u * 9 + y * 11)], 1)
    n = gitter(P).verdickt(.012)
    w.starr('bahrtuch', n.verschoben(*(M + d)), 'deckel', team, schwung=saumwehen())
    s = np.load(HIER + '/basis/schaedel.npz')
    toten = Netz(s['v'].astype(float), [tuple(int(i) for i in t if i >= 0) for t in s['f']])
    w.starr('zeichen', toten.skaliert(1.55, .75, 1.55).gedreht('x', -90).verschoben(*(M + d + (0, -.16, .140))), 'deckel', S.knochen('#b7a47e', '#5a452c'))
    griffe = sum((rohr([(g * .37, -.30, -.02), (g * .43, -.28, -.05), (g * .43, -.12, -.05), (g * .37, -.10, -.02)], .012, 7, 14) for g in (1, -1)), LEER())
    w.starr('griffe', griffe.verschoben(*M), 'sarg', eis)

    # Bewohner: eine Hand am Rand, eine zweite und der Schädel kommen erst beim Aufspringen heraus
    bein = S.knochen('#c6b48e', '#66502f')
    arm = knochenarm()
    a0 = M + v3(.10, -.28, .02)
    w.starr('arm', arm.skaliert(.92).gedreht('y', 40).verschoben(*a0), 'arm', bein, schwung=heben(w))
    w.starr('arm2', arm.skaliert(.92).gedreht('y', 30).verschoben(*(M + v3(.05, .10, .02))), 'arm2', bein, schwung=heben(w))
    w.starr('schaedel', toten.skaliert(1.35).verschoben(*(M + (0, -.50, .0))), 'schaedel', bein, schwung=heben(w))
    w.starr('gerippe', brustkorb().verschoben(*(M + v3(0, -.36, .0))), 'sarg', bein)
    w.starr('blick', sum((kugel(.014, 8, 6, M + v3(g * .042, -.530, .051)) for g in (1, -1)), LEER()), 'schaedel', S.glut('#e8480e', '#ff9440', 2.6), schwung=heben(w))

    # Fledermäuse, Ketten, Seelenrauch
    geist = S.geist('#a8d8cc', .8, .75)
    for i, o in FL:
        fledermaus(w, i, 1 if i % 2 else -1, geist, S.glut('#d8543a', '#ff9a60', 2.))
        anker = M + v3(np.sign(o[0]) * (np.interp(o[1], (-.84, -.42, .86), (.24, .36, .20)) + .03), o[1] * .92, .10)
        z = np.array(o) + (0, 0, -.12)
        k = int(np.linalg.norm(z - anker) / .036)
        kette = sum((ring(.021, .0065, 10, 5).skaliert(1.35, 1, 1).gedreht('x', 90 * (j % 2)).matrix(ausrichten((1, 0, 0), z - anker), anker + (z - anker) * (j + .5) / k) for j in range(k)), LEER())
        kette.w = w.w_starr(len(kette.v), 'sarg')
        t = np.clip((kette.v[:, 2] - anker[2]) / (z[2] - anker[2]), 0, 1)
        kette.w[:, w.ix['sarg']], kette.w[:, w.ix[f'f{i}']] = 1 - t, t
        w.teil('kette', kette, eis)
    rauch(w, M)

    ruhe = Haltung().dreh('sarg', 'x', -5).dreh('deckel', 'y', -7)
    offen = Haltung(ruhe).dreh('sarg', 'x', 12).dreh('deckel', 'y', -4)
    auf = Haltung(ruhe).dreh('sarg', 'x', 26).dreh('deckel', 'y', -98).dreh('arm', 'x', 30).dreh('arm2', 'x', 24).dreh('schaedel', 'x', -34)
    auf.extra['auf'] = 1
    schlag = A.folge((0, ruhe), (1, offen)), A.folge((0, offen), (.35, auf), (.75, auf), (1, misch(auf, ruhe, .4)))
    return Einheit(w, 1.3, {'idle': (4, fliegen(lambda t: ruhe, .04, 3)), 'walk': (8, fliegen(lambda t: ruhe, .05, 4, 9)), 'windup': (4, fliegen(schlag[0], .02, 1)), 'strike': (6, fliegen(schlag[1], .02, 1)), 'die': (6, stuerzen(ruhe))}, flug=2.6)


def heben(w, hoch=.24):
    """Der Bewohner richtet sich auf, sobald der Deckel springt (h.extra['auf'])."""
    return lambda ruhe, v, h, phase: np.ones((len(v), 1)) * (w.R['sarg'] @ v3(0, 0, hoch)) * h.extra.get('auf', 0.)


def saumwehen():
    return lambda ruhe, v, h, phase: np.stack([.02 * np.sin(TAU * phase + ruhe[:, 1] * 14), .015 * np.sin(TAU * phase * 2 + ruhe[:, 1] * 9), 0 * phase * ruhe[:, 0]], 1) * np.clip((np.abs(ruhe[:, 0]) - .30) / .1, 0, 1)[:, None]


def rauch(w, M):
    """Drei Schwaden, die unter dem Sarg hervorquellen und nach hinten ausfasern."""
    st = S.geist('#8fb0a8', .32, .18)
    for i, (x, l, r) in enumerate(((-.16, 1.05, .11), (.04, 1.35, .14), (.18, .95, .10))):
        t = np.linspace(0, 1, 22)
        P = np.stack([x + .10 * np.sin(t * 6 + i * 2) * t, -.45 + l * 1.2 * t, -.20 - .13 * np.sin(np.pi * t * .9) + .05 * np.sin(t * 9 + i)], 1) + M
        rr = r * np.sin(np.pi * np.clip(t * .95 + .04, 0, 1)) ** .7 * (1 - .55 * t)
        n = rohr(P, rr, 14, None, 1.5).genarbt(.035, 5, i)

        def schwung(ruhe, v, h, phase, i=i):
            q = np.clip((ruhe[:, 1] + .45) / 1.5, 0, 1)
            return np.stack([.06 * np.sin(TAU * phase - q * 6 + i * 2) * q, 0 * q, .05 * np.sin(TAU * phase - q * 5 + i) * q], 1)
        w.starr('rauch', n, 'sarg', st, schwung=schwung)


def fliegen(fn, hub, wiegen, vor=0):
    """Schwerer, schaukelnder Flug; die vier Fledermäuse schlagen versetzt."""
    def f(t):
        k = Haltung(fn(t))
        s, c = np.sin(TAU * t), np.cos(TAU * t)
        k.ort = k.ort + v3(0, 0, hub * s)
        k.dreh('sarg', 'x', vor + wiegen * .4 * c).dreh('sarg', 'y', wiegen * s)
        for i, _ in FL:
            p = TAU * t + (0, 1.1, 2.3, 3.6)[i - 1]
            k.dreh(f'f{i}', 'y', -wiegen * s).dreh(f'f{i}', 'x', -vor)
            for g, (na, nb) in ((-1, ('fa', 'fb')), (1, ('ga', 'gb'))):
                k.dreh(f'{na}{i}', 'y', g * (12 + 40 * np.cos(p))).dreh(f'{nb}{i}', 'y', g * 34 * np.cos(p - 1.1))
        return k
    return f


def stuerzen(h):
    """Tod: die Ketten reißen hoch, der Sarg kippt über das Kopfende, der Deckel springt auf."""
    g = fliegen(lambda t: h, 0, 0)

    def f(t):
        k = g(t * .5)
        a = A.weg(t)
        k.dreh('sarg', 'x', 34 * a).dreh('sarg', 'y', 40 * a).dreh('deckel', 'y', -115 * a).dreh('arm', 'x', 40 * a).dreh('schaedel', 'x', -20 * a)
        k.extra['auf'] = a
        for i, o in FL:
            k.dreh(f'f{i}', 'x', -34 * a).dreh(f'f{i}', 'y', -40 * a)
        return k
    return f
