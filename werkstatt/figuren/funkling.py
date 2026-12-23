"""Blitzschädel: geschmiedeter Schädel aus dunklem Eisen mit bemalter Schädelplatte und Kupferdornen, Funken springen über. Ruckt und zuckt."""
from kit import *
from figuren.teile_e import *


def bau():
    stahl = S.schwarzstahl(farbe='#4a4c52', dunkel='#1a1b1f', rost=1., rauh=.46)
    cu = kupfer()
    w, oben, unten, ort = schaedelwesen(stahl, gross=.78, mitte=.48, hoehe=1.35, wuchs=(1.06, 1., .98))
    w.starr('augen', sum((kugel((.015, .012, .012), 9, 7, ort((g * .132, -.245, -.002))) for g in (1, -1)), LEER), 'kopf', S.glut('#c4d0ff', '#ffffff', 7.))
    w.starr('augenschein', sum((kugel((.068, .050, .058), 14, 10, ort((g * .137, -.262, .0))) for g in (1, -1)), LEER), 'kopf', schein('#6d8cff', 1.6, .75))
    # aufgenietete, bemalte Schädelplatte: zerbeult, mit Reif und gekreuzten Spangen
    rost = S.eisen(rost=.9, farbe='#7d7a76', dunkel='#403c38')
    P = haube_um(oben, ort((0, .06, .0)), lambda a: 23 - 9 * np.cos(a) + 5 * np.cos(2 * a), ab=.016, nu=72, nv=18, glatt=1)
    kappe = gitter(P, True)
    kappe.f = [f[::-1] for f in kappe.f]
    w.starr('kappe', kappe.genarbt(.016, 5, 3).verdickt(.02), 'kopf', S.teammetall())
    rand = gitter(P[:, :3], True)
    rand.f = [f[::-1] for f in rand.f]
    w.starr('rand', rand.aufgeblasen(.014).verdickt(.03), 'kopf', rost)
    for i in (0, 18):
        k = np.vstack([P[i], P[(i + 36) % 72][::-1]])
        w.starr('spange', rohr(k, .024, 8, 40, .55, False), 'kopf', rost)
    m = ort((0, .06, .0))
    niete = lambda q: kugel(.014, 7, 5, m + (q - m) * (1 + .034 / np.linalg.norm(q - m)))
    w.starr('nieten', sum((niete(P[i, 1]) for i in range(3, 72, 6)), LEER) + sum((niete(P[i, j]) for i in (0, 18, 36, 54) for j in (5, 9, 13)), LEER), 'kopf', S.eisen(rost=.4))
    # Kamm aus Kupferdornen mit Wicklung: die Blitze springen von Spitze zu Spitze
    spitzen = []
    for y, z, l, kipp in ((-.24, .40, .24, -16), (-.06, .47, .36, -4), (.13, .47, .44, 10), (.31, .39, .34, 28), (.43, .24, .24, 52)):
        R_ = rot('x', -kipp)
        fuss = ort((0, y, z))
        dorn = drehteil([(.050, -.03), (.050, .015), (.026, .03), (.022, l * .72), (.004, l)], 10)
        spule = sum((ring(.034, .011, 14, 6).verschoben(0, 0, .05 + .024 * i) for i in range(int((l - .12) / .024 * .6))), LEER)
        w.starr('dorn', (dorn + spule).matrix(R_, fuss), 'kopf', cu)
        spitzen.append(fuss + R_ @ v3(0, 0, l))
    # Nasenschiene, Schläfenbolzen, Kieferscharnier
    schiene = [P[0, 0] + v3(0, -.02, .02), ort((0, -.405, .045)), ort((0, -.420, -.06))]
    w.starr('nasenschiene', rohr(schiene, [.030, .024, .016], 8, 12, 1.5), 'kopf', rost)
    for g in (1, -1):
        w.starr('bolzen', zylinder(ort((g * .27, .02, -.02)), ort((g * .42, .02, -.02)), .045, .038, 12, .008) + kugel(.045, 10, 8, ort((g * .44, .02, -.02))), 'kopf', cu)
        w.starr('scharnier', zylinder(ort((g * .24, .0, -.10)), ort((g * .33, .0, -.10)), .055, .055, 14, .008), 'kiefer', S.eisen(rost=.8))
    # Überschläge zwischen den Dornen, zu den Bolzen und ins Freie
    strecken = [('kopf', p, 'kopf', q, .0055, .022, .75) for p, q in zip(spitzen, spitzen[1:])]
    for g in (1, -1):
        b = ort((g * .45, .02, -.02))
        strecken += [('kopf', b, 'kopf', spitzen[2], .005, .045, .5), ('kopf', b, None, b + (g * .30, -.10, -.22), .0045, .03, .6), ('kopf', ort((g * .14, -.30, .0)), None, ort((g * .30, -.52, .10)), .004, .025, .45)]
    strecken += [('kopf', spitzen[1], None, spitzen[1] + (.10, -.20, .22), .0045, .035, .5), ('kopf', spitzen[3], None, spitzen[3] + (-.12, .22, .16), .0045, .035, .5), ('kiefer', ort((0, -.40, -.47)), None, ort((.05, -.45, -.75)), .0045, .03, .5)]
    blitze(w, strecken, saat=5)

    ruhe = Haltung().dreh('kopf', 'x', -18).dreh('kiefer', 'x', 6)
    ruck = np.random.default_rng(12).uniform(-1, 1, (8, 5))

    def zittern(h, t, k):
        """Ruckartige Lage: alle Achtel ein neuer Stoß."""
        a, b, c, d, e = ruck[int(t * 8 + .01) % 8] * k
        h.ort = h.ort + np.array([a * .05, b * .03, c * .05])
        return h.dreh('kopf', 'y', d * 9).dreh('kopf', 'z', e * 10).dreh('kiefer', 'x', 4 + 6 * abs(a))

    def stehen(t): return zittern(Haltung(ruhe).wurzel(0, 0, .08 + .02 * np.sin(TAU * t)), t, .45)

    def zucken(t):
        """Zwei kurze Sätze im Zickzack."""
        halb = (t * 2) % 1
        seite = 1 if t < .5 else -1
        satz_ = glattstufe(0, .45, halb)
        h = Haltung(ruhe).wurzel(seite * (.14 - .28 * satz_) * -1, 0, .05 + .17 * np.sin(np.pi * min(1, halb / .6)))
        h.dreh('kopf', 'x', 14).dreh('kopf', 'z', seite * (20 - 40 * satz_)).dreh('kopf', 'y', seite * 10)
        h.extra.update(blitz=1.2)
        return zittern(h, t, .5)

    def laden(t):
        h = misch(ruhe, Haltung(ruhe).dreh('kopf', 'x', 26).dreh('kiefer', 'x', -4).wurzel(0, .14, .22), glattstufe(0, 1, t))
        h.extra.update(blitz=1 + .7 * t)
        return zittern(h, t, .4 + .9 * t)

    entladen = Haltung(ruhe).dreh('kopf', 'x', -8).dreh('kiefer', 'x', 34).wurzel(0, -.48, .16)
    entladen.extra.update(blitz=2.4)
    voll = laden(1.)

    def sterben(t):
        b = np.clip((t - .25) / .6, 0, 1) ** 2
        h = Haltung(ruhe).wurzel(.04 * b, 0)
        h.dreh('kopf', 'x', 26 * b).dreh('kopf', 'z', 38 * b).dreh('kopf', 'y', 74 * b).dreh('kiefer', 'x', 20 * b)
        h.extra.update(fall=t * .7)
        absetzen(w, h, .10 * (1 - b))
        return h if t > .4 else zittern(h, t, 1.2)

    return Einheit(w, 1.35, {'idle': (4, stehen), 'walk': (8, zucken), 'windup': (4, laden), 'strike': (5, A.folge((0, voll), (.35, entladen), (.6, entladen), (1, misch(entladen, ruhe, .8)))), 'die': (6, sterben)}, schritt=1.0)
