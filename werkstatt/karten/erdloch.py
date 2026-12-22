"""Goblinhütte: Behausung aus Ästen, Häuten und Schädeln, davor brennt ein Feuer und ein Speergoblin tritt heraus."""
from karten import *
from figuren.teile_f import totenschaedel, zweig, blaetter, laub
from figuren.pulverwicht import flamme


def huette():
    """Kegel aus krummen Stangen, darüber zusammengenähte Häute; vorn der dunkle Eingang."""
    rg = np.random.default_rng(3)
    r, h = 1.35, 2.35
    stangen, haeute, naehte = [], [], []
    for i in range(15):
        w = np.radians(i / 15 * 360 + rg.uniform(-5, 5))
        aus = v3(np.sin(w), -np.cos(w), 0)
        o = -aus * rg.uniform(.10, .34) + (rg.normal() * .05, 0, h + rg.uniform(.25, .75))
        if abs((i / 15 * 360 + 180) % 360 - 180) < 14:
            continue
        stangen.append(rohr([aus * r + (0, 0, -.1), aus * r * .52 + rg.normal(size=3) * .05 + (0, 0, h * .5), aus * .06 + (0, 0, h), o], [.050, .046, .036, .018], 8, 16).genarbt(.008, 9, i))
    kegel = lambda w, t, k=1.: v3(np.sin(w) * (r * (1 - t) * k + .07), -np.cos(w) * (r * (1 - t) * k + .07), h * t)
    for j, (t0, t1) in enumerate(((.0, .42), (.34, .70), (.62, .93))):
        n = 7 - j
        for i in range(n):
            w0, w1 = (i / n + .07 * j) * TAU, ((i + 1.12) / n + .07 * j) * TAU
            g = []
            for u in np.linspace(w0, w1, 12):
                x = (u - w0) / (w1 - w0)
                rand = .05 * np.sin(u * 9 + j) + .03 * np.sin(u * 23)
                g.append([kegel(u, t0 + rand * (1 - s) + (t1 - t0) * s, 1.03 + .05 * np.sin(np.pi * x) * np.sin(np.pi * s) - .02 * i % 2) for s in np.linspace(0, 1, 9)])
            g = np.array(g)
            offen = np.abs((g[..., 0])) < .36 - .30 * glattstufe(.75, 1.30, g[..., 2])
            N = gitter(g)
            N = N.teil(~(offen.reshape(-1) & (g[..., 1].reshape(-1) < 0) & (g[..., 2].reshape(-1) < 1.25)))
            haeute.append(((i + j) % 3, N.genarbt(.018, 5, i + 9 * j).verdickt(.014)))
            naehte += [kapsel(g[-1, s] * (1.02, 1.02, 1) - (.03, 0, 0), g[-1, s] * (1.02, 1.02, 1) + (.03, 0, .02), .008, n=6, m=3) for s in range(0, 9)]
    stoffe = (S.leder('#7a6044', '#33241a', '#a08058'), S.fell('#5a4632', '#8a7050', '#20160e'), S.leder('#5c4632', '#241811', '#8a6a4a'))
    T = [(summe(stangen), S.holz('#5a4530', '#20150c')), (summe(naehte), S.tuch('#8a7a5a', '#3a2e1e'))]
    T += [(summe([n for s, n in haeute if s == k]), stoffe[k]) for k in range(3) if any(s == k for s, _ in haeute)]
    innen = drehteil([(r * .93, 0), (r * .5, h * .46), (0, h * .92)], 30, deckel=False)
    T.append((innen.teil(~((np.abs(innen.v[:, 0]) < .42) & (innen.v[:, 1] < -.6))), S.glatt('#0a0806', .95)))
    bogen = rohr([(-.40, -1.36, 0), (-.36, -1.12, .62), (-.12, -.88, 1.22), (.12, -.88, 1.22), (.36, -1.12, .62), (.40, -1.36, 0)], .040, 8, 30).genarbt(.008, 9)
    T.append((bogen, S.holz('#6a5236')))
    T.append((totenschaedel().skaliert(1.35).gedreht('x', 14).verschoben(0, -.98, 1.38), S.knochen()))
    return T


def pfahl(x, y, h, saat):
    """Schiefer Pfahl mit aufgespießtem Schädel und Lumpen in Teamfarbe."""
    lumpen = gitter(np.array([[(u * .10 + .02 * np.sin(t * 5), -.05 + .02 * np.sin(u * 4 + t * 6), -.42 * t * (1 - .2 * abs(u))) for t in np.linspace(0, 1, 9)] for u in np.linspace(-1, 1, 7)])).verdickt(.006)
    kipp = lambda n: n.gedreht('y', (-6, 7)[saat % 2]).verschoben(x, y, 0)
    return [(kipp(stamm((0, 0, -.1), (0, 0, h), .035, .1, saat)), S.holz('#4a3826')), (kipp(totenschaedel().skaliert(1.05).gedreht('z', -x * 14).verschoben(0, -.02, h)), S.knochen()), (kipp(lumpen.verschoben(0, 0, h - .14)), S.tuch(team='haupt'))]


def szene():
    e, w = fig('dornwerfer'), fig('wicht')
    k = lambda teile, o: [(n.verschoben(*o), s) for n, s in teile]
    scheite = summe([stamm((np.cos(a) * .30, np.sin(a) * .30, .02), (-np.cos(a) * .05, -np.sin(a) * .05, .24), .040, 0, i) for i, a in enumerate(np.linspace(0, TAU, 7)[:6])])
    feuer = [(scheite, S.holz('#2e2018', '#0e0906')), (summe([stein(.075, i, .5, 12).verschoben(.40 * np.cos(a), .40 * np.sin(a), .03) for i, a in enumerate(np.linspace(0, TAU, 11)[:10])]), S.fels('#5a544a', '#24201c')), (flamme(2.4, 2) + flamme(1.7, 5).verschoben(.08, .05, 0), S.glut('#ff6a14', '#ffe6a0', 12.))]
    extra = k(huette(), (.10, 1.95, 0)) + pfahl(-1.02, .55, 1.35, 0) + pfahl(1.12, .75, 1.55, 1) + k(feuer, (.78, -.42, 0))
    vorn = Haltung(e.anims['idle'][1](.2)).rumpf(16, dreh=-20).kopf(-14, dreh=20)
    gruppe = [(e.fig, vorn, (-.30, .10), -10), (w.fig, Haltung(w.anims['walk'][1](.35)), (.42, 1.15), -24)]
    return dict(gruppe=gruppe, stimmung='wald', el=5, hoehe=2.65, mitte=1.18, extra=extra, fuell=1.6)
