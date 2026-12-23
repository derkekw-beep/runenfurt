"""Kraftbrunnen: uralter, ausgetretener Steinbrunnen im Ring aus Runensteinen; unter dem Joch dreht sich violett-blaues Licht im Wasser."""
from figuren.teile_lager import *
STEIN = lambda: S.fels('#7f7a70', '#3a372f', .30, 1.6, .5)
ALTSTEIN = lambda: S.fels('#66635c', '#2c2a26', .42, 1.9, .5)
LICHT = lambda k=2.: S.glut('#3a34d8', '#8f78ff', k, 9.)
ZEICHEN = (   # erfundene Zeichen, Striche (x0, z0, x1, z1) im Feld -1..1
    ((-.5, -1, -.5, 1), (-.5, .1, .5, .8), (.5, .8, .5, -.1), (-.5, -.6, .3, -.9)),
            ((-.6, .9, .6, .9), (0, .9, 0, -1), (-.5, -.2, .5, .2), (0, -1, .5, -.6)),
            ((-.6, -.9, 0, .9), (0, .9, .6, -.9), (-.35, -.2, .35, -.2), (0, .4, 0, -.6)),
    ((-.5, -1, -.5, 1), (.5, -1, .5, .4), (-.5, .5, .5, -.1), (.1, 1, .5, .4)),
            ((-.6, .2, 0, .9), (0, .9, .6, .2), (.6, .2, 0, -.2), (0, -.2, -.6, .2), (0, -.2, 0, -1), (0, -.7, .5, -.7)))


def runenstein(h, b, saat, zeichen):
    """Aufrechter, roh behauener Stein mit eingeschlagenen Runen auf der Vorderseite. → (Stein, Runen)"""
    n = 16
    z = np.linspace(-.12, 1, n)
    a = np.linspace(0, TAU, 20, endpoint=False)
    form = lambda t: (1 - .30 * np.clip(t, 0, 1) ** 2.2) * (1 if t < .93 else .72)
    g = np.array([[(np.sign(np.cos(w)) * abs(np.cos(w)) ** .55 * b / 2 * form(t) + .05 * b * np.sin(t * 5 + saat),
            np.sin(w) * abs(np.sin(w)) ** -.4 * b * .27 * form(t) if abs(np.sin(w)) > 1e-6 else 0, t * h) for t in z] for w in a])
    k = gitter(g, True, False, True).genarbt(.028, 4.5, saat, 4)
    r = []
    for i, zz in enumerate(np.linspace(.76, .34, len(zeichen)) if len(zeichen) > 1 else [.6]):
        m = b * .20
        for x0, z0, x1, z1 in ZEICHEN[zeichen[i]]:
            p, q = np.array([x0 * m * .8, 0, zz * h + z0 * m]), np.array([x1 * m * .8, 0, zz * h + z1 * m])
            t = np.linspace(0, 1, 7)
            P = p + (q - p) * t[:, None]
            for u in P:   # auf die Steinfläche legen
                nah = k.v[(np.abs(k.v[:, 0] - u[0] - .05 * b * np.sin(u[2] / h * 5 + saat)) < b * .16) & (np.abs(k.v[:,
                        2] - u[2]) < h * .09) & (k.v[:, 1] < 0)]
                u[0] += .05 * b * np.sin(u[2] / h * 5 + saat)
                u[1] = (nah[:, 1].min() if len(nah) else -b * .27) - .002
            r.append(rohr(P, .013, 6))
    return k, summe(r)


def becken(fehlt=None, hoch=.62):
    """Brunnenrand: gesetzte Quader, darüber eine ausgetretene Deckplatte aus Keilsteinen."""
    T = [(rundmauer(.70, hoch, .205, .36, .20, 3, 0, 0, fehlt, None, .016), STEIN())]
    rg = np.random.default_rng(5)
    platten = []
    for i in range(12):
        w = i * 30 + 8
        if fehlt and fehlt((w + 90) % 360, hoch + .05): continue
        k = kasten(.375, .30, .13, .035)
        k.v[:, 0] *= 1 + .55 * k.v[:, 1]
        k = k.genarbt(.014, 6, i)
        platten.append(k.gedreht('x', rg.normal() * 2.5).verschoben(0, .615, hoch + .05 + rg.normal() * .012).gedreht('z', w))
    T.append((summe(platten), S.fels('#8f897c', '#4a463c', .22, 1.8, .4)))
    return T


def ring_der_steine(z):
    """Fünf Runensteine; im Schaden sind zwei erloschen und umgestürzt."""
    steine_, runen = [], []
    for i, (w, h, b, ze, kipp) in enumerate(((52, 1.18, .40, (1, 0), 5), (128, 1.36, .44, (0, 4, 2), -4), (178, .92, .36, (3, 1), 9),
            (0, .98, .38, (2, 3), -8), (302, .66, .32, (4,), 12))):
        s, r = runenstein(h, b, i + 3, ze)
        aus = np.array([np.cos(np.radians(w)), np.sin(np.radians(w)), 0]) * 1.04
        faellt = z == 'schaden' and i in (0, 2)
        dreh = {0: 22, 1: -16, 2: -24, 3: 24, 4: -10}[i]
        def hin(n):
            n = n.gedreht('y', kipp)
            if faellt: n = n.teil(n.v[:, 2] < h * .56).geglaettet(1) if len(n.v) > 300 else n.teil(n.v[:, 2] < h * .52)
            return n.gedreht('z', dreh).verschoben(*aus)
        steine_.append(hin(s))
        if not faellt: runen.append(hin(r))
        if faellt: steine_.append(s.teil(s.v[:, 2] > h * .5).verschoben(0, 0, -h * .75).gedreht('x', 78).gedreht('z',
                dreh + 40).verschoben(*(aus * 1.12)).verschoben(0, -.22, .13))
    return [(summe(steine_), ALTSTEIN()), (summe(runen), LICHT(2.2 if z == 'heil' else 1.))]


def joch(z):
    """Zwei Eichenpfosten mit Querbalken, daran Kette und Eimer; im Schaden ist der Balken gebrochen."""
    T = [balken((-.78, .16, 0), (-.76, .12, 1.72), .13), balken((.80, .16, 0), (.77, .12, 1.66 if z == 'heil' else 1.12), .13)]
    if z == 'heil': T += [balken((-1.0, .12, 1.64), (1.0, .12, 1.60), .12), balken((-.77, .12, 1.18), (-.42, .12, 1.58), .07),
            balken((.77, .12, 1.18), (.42, .12, 1.56), .07)]
    else: T += [balken((-.98, .12, 1.64), (.06, .10, 1.50), .12), balken((-.77, .12, 1.18), (-.42, .12, 1.56), .07),
            balken((.95, .62, .06), (.18, -.10, .78), .11)]
    N = [(summe(T).genarbt(.008, 9), ALTHOLZ())]
    N += [(kette((.0, .12, 1.56), (.0, .10, 1.02), 0, .055, .013), ROSTEISEN())]
    eimer = drehteil([(.085, 0), (.115, .17), (.10, .17), (.078, .02)], 16, deckel=False)
    N += [(eimer.verschoben(0, .10, .76), HOLZ()),
            (ring(.108, .010, 20, 6).verschoben(0, .10, .90) + rohr([(-.11, .10, .92), (0, .10, 1.03), (.11, .10, .92)], .008, 6, 9), ROSTEISEN())]
    N += [(summe([wicklung((x, .12, 1.60), .085, (1, 0, 0), 5, .014) for x in ((-.77, .77) if z == 'heil' else (-.77,))]), STRICK())]
    breit = ((-.70, -.22), (.22, .70)) if z == 'heil' else ((-.70, -.22),)
    N += [(summe([haengetuch((x0, .03, 1.60), (x1, .03, 1.59), .92 if z == 'heil' else .60, 4 + i, .25, .035, (0, -.05, 0), .012,
            .02 if z == 'heil' else .14) for i, (x0, x1) in enumerate(breit)]), TEAM())]
    return N


def opfergaben():
    """Was die Leute dalassen: Schädel, Kerzen, eine umgehängte Tuchbahn am Rand."""
    decke = []
    for t in np.linspace(0, 1, 16):   # Bahn liegt über dem Brunnenrand und hängt vorn herab
        w = np.radians(-128 + 46 * t)
        aus = np.array([np.cos(w), np.sin(w), 0])
        decke.append([aus * r + (0, 0, z + .012 * np.sin(t * 17))
                for r, z in ((.47, .60), (.47, .752), (.60, .765), (.755, .760), (.79, .70), (.80 + .015 * np.sin(t * 14), .55),
                (.81 + .02 * np.sin(t * 14), .40), (.82 + .03 * np.sin(t * 14), .24))])
    kerzen = [(np.array([np.cos(np.radians(w)) * .64, np.sin(np.radians(w)) * .64, .73]), h)
            for w, h in ((-60, .10), (-50, .07), (-40, .12), (200, .09), (212, .06))]
    return [(gitterlappen(np.array([kurve(np.array(d), 14) for d in decke]), 3, .22, .014), TEAM()),
            (summe([zylinder(p, p + (0, 0, h), .026, .022, 9) for p, h in kerzen]).genarbt(.004, 20), S.glatt('#b5a583', .6, haut_=.3)),
                    (summe([stein((.012, .012, .026), 1, 0, 8).verschoben(*(p + (0, 0, h + .02))) for p, h in kerzen]),
                    S.glut('#ff9a3a', '#ffe6b0', 9.)),
            (schaedel((-.86, -.62, .09), -24, 1.15) + schaedel((-.66, -.84, .08), 14, 1.05, 8) + schaedel((.70, -.80, .08), 30, 1.1, -6),
                    S.knochen())]


def koerper(z):
    boden_ = [(dreck(1.36, 5, .07), ERDE())]
    wasser = [(drehteil([(0, .40), (.56, .40)], 40), S.glatt('#0b0d1c', .12)), (drehteil([(.56, .36), (.56, .56)], 40, deckel=False), LICHT(.5))]
    if z == 'truemmer':
        k, r = runenstein(1.18, .40, 3, (1, 0))
        k2, r2 = runenstein(1.36, .44, 4, (0, 4, 2))
        liegt = lambda n, w, o: n.verschoben(0, 0, -.6).gedreht('x', 84).gedreht('z', w).verschoben(*o)
        T = boden_ + [(rundmauer(.70, .42, .205, .36, .20, 3, 0, 0, lambda a, q: q > .12 + .34 * (np.sin(np.radians(a * 2 + 70)) * .5 + .5)),
                STEIN()), (quaderschutt(1.05, 26, 9, .16, (.34, .20, .18)), STEIN())]
        T += [(liegt(k, 64, (-.72, .52, .16)) + liegt(k2, -28, (.66, .46, .20)), S.fels('#66635c', '#2c2a26', .08, 1.9, .5)),
                (summe([balken((-.9, -.2, .16), (.2, -.62, .36), .12), balken((.25, .35, .42), (.95, -.45, .14), .11)]), ALTHOLZ())]
        T += [(haengetuch((-.62, -.40, .34), (-.05, -.62, .42), .34, 4, .3, .03, (0, -.26, 0), .012, .1), TEAM()),
                (drehteil([(0, .10), (.5, .10)], 30), S.glatt('#0b0d1c', .12))]
        return T
    fehlt = (lambda a, q: abs((a - 318 + 180) % 360 - 180) < 26 and q > .22) if z == 'schaden' else None
    T = boden_ + becken(fehlt) + wasser + ring_der_steine(z) + joch(z) + opfergaben()
    T.append((steine((0, 0), 1.3, 26, (.03, .07), 3, .03), ALTSTEIN()))
    if z == 'schaden': T.append((quaderschutt(.34, 7, 4, .06, (.30, .20, .18)).verschoben(.78, -.68, 0), STEIN()))
    return T


def strudel():
    """Licht im Wasser: drei Arme, die sich drehen, und Funken, die daraus aufsteigen."""
    arme = []
    for k in range(3):
        for breite, ver, lang in ((.036, 0, 1.), (.018, .55, .85), (.014, 1.3, .7)):
            a = np.linspace(0, 1.55 * lang, 36)
            q = .53 - .46 * (a / 1.55) ** .85 + .016 * np.sin(a * 8 + ver * 5)
            dick = breite * np.interp(a, [0, .3, a[-1]], [.10, 1,
                    .25]) * (.35 + .65 * np.sin(a * 6.5 + ver * 7) ** 2)      # reißt auf wie Glanz auf Wellen
            w = a * 1.5 + ver + k * TAU / 3
            arme.append(rohr(np.stack([np.cos(w) * q, np.sin(w) * q, .425 + 0 * a], 1), dick, 8, None, 1.))
    arme = summe(arme)
    arme.v[:, 2] = .425 + (arme.v[:, 2] - .425) * .35
    funken = [(f'funke{i}', stein((.020, .020, .034), i, 0, 7), LICHT(3.5), i) for i in range(9)]
    rg = np.random.default_rng(2)
    ort = [(rg.uniform(0, TAU), rg.uniform(.06, .42), rg.uniform(0, 1), rg.uniform(.75, 1.15)) for _ in funken]

    def bewegung(g, t):
        if g == 'arme': return rot('z', 120 * t), (0, 0, 0)
        w, r, p, h = ort[g]
        u = (t + p) % 1
        return np.eye(3) * (np.sin(np.pi * u) * 1.15 + .05), (np.cos(w + 1.4 * u) * r * (1 - .3 * u), np.sin(w + 1.4 * u) * r * (1 - .3 * u),
                .46 + h * u)
    kern = drehteil([(0, .43), (.05, .428), (.09, .418)], 24)
    return Ding([('arme', arme, LICHT(1.7), 'arme'), ('kern', kern, S.glut('#5a4cf0', '#a890ff', 2., 9.), 'fest')] + funken, bewegung, 1.7)


def bau():
    return Bauwerk(koerper, 1.9, Oben(strudel(), {'idle': (6, lambda t: t)}, dirs=1), feuer=[(-.77, .1, 1.7), (.2, .1, .8)], licht=[(0, 0, .5, .6)])
