"""Flammenturm: um das Gerippe eines echten Drachen gemauert. Die Rippen umklammern den verrußten Steinturm, oben glüht eine eiserne Feuerschale,
darüber dreht sich der Drachenschädel in seiner Gabel und speit das Feuer aus."""
from figuren.teile_geraet import *
from figuren.teile_e import flamme

TURM = 1.42                                                      # Oberkante des Mauerwerks
SCHALE = .24                                                     # Höhe der Feuerschale
KIEFERLAGER = v3(0, .14, -.08)
KOPF = v3(0, .02, .62)                                           # Lage des Schädels über dem Sitz
KOPFMASS = 1.12


def gebein(): return S.knochen('#b7a582', '#5a4630', '#1c140c', .8)


def russstein(): return S.fels('#5d5851', '#23201c', .0, 1.8, .6)


@S._merk
def flammenstoff(): return flamme(staerke=3.0)


# ---------------------------------------------------------------- Schädel
def schaedel():
    """Drachenschädel, Schnauze nach -y, Länge etwa 1. → (Oberschädel, Hörner, Zähne)"""
    def fn(p):
        q = p * (1, 1, 1)
        q = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)
        d = sdf_kugel(q, (0, .06, .09), (.19, .23, .16))
        for f in (sdf_kapsel(q, (.13, -.20, .125), (.195, .14, .185), .036, .055), sdf_kapsel(q, (.17, -.16, -.02), (.225, .17, -.05), .030, .046), sdf_kugel(q, (0, -.36, .015), (.125, .34, .088)), sdf_kapsel(q, (0, -.05, .175), (0, -.66, .085), .050, .034),
                  sdf_kugel(q, (0, -.68, -.002), (.098, .115, .072)), sdf_kapsel(q, (.085, -.14, -.055), (.062, -.70, -.050), .034, .030), sdf_kapsel(q, (.12, .12, .20), (.17, .26, .27), .06, .055)):
            d = weich(d, f, .035)
        for m, r in (((.170, -.045, .075), (.066, .085, .062)), ((.052, -.755, .058), (.024, .040, .020)), ((.118, -.305, .035), (.040, .100, .026)), ((.185, .155, .060), (.060, .062, .045)), ((0, -.30, -.125), (.080, .46, .070)), ((0, .28, .02), (.07, .08, .06))):
            d = weich_weg(d, sdf_kugel(q, m, r), .018)
        return d
    kopf = sdf_netz(fn, (-.34, -.88, -.20), (.34, .40, .40), .0135, 1).genarbt(.006, 14, 3)
    def horn(P, r):
        t = np.linspace(0, 1, 34)
        return rohr(P, r * (1 - t) ** .8 * (1 + .07 * np.sin(t * 60)) + .004, 10, 34)
    hoerner = summe([horn([(g * .15, .20, .24), (g * .28, .38, .34), (g * .38, .60, .34), (g * .36, .82, .46)], .070) + horn([(g * .20, .18, .02), (g * .34, .30, .02), (g * .42, .48, .08)], .042) + horn([(g * .22, .10, -.10), (g * .33, .20, -.14), (g * .38, .32, -.13)], .030) for g in (1, -1)])
    hoerner = hoerner + summe([horn([(0, y, z), (0, y + .05, z + h * .7), (0, y + .12, z + h)], h * .32) for y, z, h in ((-.60, .10, .12), (-.44, .13, .09), (-.28, .16, .08))])
    rg = np.random.default_rng(6)
    zahn = []
    for g in (1, -1):
        for i, y in enumerate(np.linspace(-.17, -.74, 12)):
            l = (.060 if i not in (7, 10) else .125) * rg.uniform(.8, 1.2)
            if i in (3, 6):
                continue
            x = g * np.interp(y, [-.80, -.70, -.17], [.028, .062, .090])
            zahn.append(rohr([(x, y, -.060), (x * 1.06, y - .010, -.060 - l * .6), (x * .98, y + .012, -.060 - l)], [.017, .012, .002], 7, 6))
    return kopf, hoerner, summe(zahn)


def unterkiefer():
    """→ (Knochen, Zähne); Gelenk bei KIEFERLAGER."""
    def fn(p):
        q = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1)
        d = sdf_kapsel(q, (.195, .15, -.085), (.135, -.22, -.175), .034, .044)
        for f in (sdf_kapsel(q, (.135, -.22, -.175), (.060, -.62, -.165), .044, .032), sdf_kugel(q, (0, -.67, -.160), (.075, .070, .036)), sdf_kapsel(q, (.185, .13, -.09), (.17, .02, -.10), .05, .03)):
            d = weich(d, f, .03)
        return d
    k = sdf_netz(fn, (-.30, -.80, -.26), (.30, .26, .0), .0135, 1).genarbt(.005, 14, 8)
    rg = np.random.default_rng(9)
    zahn = []
    for g in (1, -1):
        for i, y in enumerate(np.linspace(-.16, -.69, 10)):
            l = (.055 if i != 8 else .105) * rg.uniform(.8, 1.2)
            if i in (2, 5):
                continue
            x = g * np.interp(y, [-.72, -.62, -.22, -.1], [.028, .056, .130, .15])
            zahn.append(rohr([(x, y, -.150), (x, y - .008, -.150 + l * .6), (x * .96, y + .012, -.150 + l)], [.016, .011, .002], 7, 6))
    return k, summe(zahn)


def zungen(liste, saat=0, nu=9, nv=16):
    """Flammenzungen als ein Netz mit eigener Formfunktion. liste: [(Ort, Richtung, Länge, Breite)] → (Netz, form(stärke, phase, lage))"""
    rg = np.random.default_rng(saat)
    zufall = rg.uniform(0, TAU, (len(liste), 3))
    T, W = np.linspace(0, 1, nv), np.linspace(0, TAU, nu, endpoint=False)
    netz = summe([gitter(np.array([[(np.cos(a) * .5 + i * 3.1, np.sin(a) * .5, t) for t in T] for a in W]), True) for i in range(len(liste))])
    dick = ((T + .04) ** .5) * (1 - T) ** 1.05 * 2.05
    def form(kraft, phase=0., lage=(np.eye(3), np.zeros(3)), auftrieb=.35):
        r = []
        for (o, d, L, B), (a, b, c) in zip(liste, zufall):
            o, d = lage[0] @ np.asarray(o, float) + lage[1], norm(lage[0] @ np.asarray(d, float))
            l = L * kraft * (1 + .22 * np.sin(TAU * phase + a))
            welle = l * .14 * T ** 1.2
            mitte = o + d * (l * T)[:, None] + np.stack([welle * np.sin(TAU * (phase - T) + b), welle * .5 * np.sin(TAU * (phase - T * .8) + c), auftrieb * l * T ** 2 * (1 - abs(d[2]))], 1)
            e1 = norm(np.cross(d, (.2, .3, .9) if abs(d[2]) < .8 else (1, .2, 0)))
            e2 = np.cross(d, e1)
            k = B * dick * min(1.15, .3 + .7 * kraft) * (kraft > .02)
            r.append((mitte[None] + (np.cos(W)[:, None, None] * e1 + np.sin(W)[:, None, None] * e2) * k[None, :, None]).reshape(-1, 3))
        return np.vstack(r)
    return netz, form


def drachenmaul():
    """Geraet mit h = {maul: Öffnung in Grad, feuer: Stärke des Strahls 0..1, phase: Flackern 0..1}."""
    kopf_lage = lambda h: (rot('x', -h['maul'] * .28) * KOPFMASS, KOPF)
    kiefer_lage = lambda h: nach(um(KIEFERLAGER, 'x', h['maul']), kopf_lage(h))
    kopf, hoerner, zaehne = schaedel()
    kiefer, k_zaehne = unterkiefer()
    zahnbein = S.knochen('#cfc0a0', '#7a6242', '#2a1c10', 1.4)
    st = [(kopf, gebein(), kopf_lage), (hoerner, S.knochen('#5f5142', '#2a2119', '#120c08', 1.2), kopf_lage), (zaehne, zahnbein, kopf_lage), (kiefer, gebein(), kiefer_lage), (k_zaehne, zahnbein, kiefer_lage)]
    # Glut im Schlund und tief in den Augenhöhlen
    st.append((kugel((.075, .20, .050), 14, 10, (0, -.12, -.085)) + summe([kugel((.016, .026, .022), 10, 8, (g * .146, -.040, .066)) for g in (1, -1)]), S.glut('#ff4a0a', '#ffb850', 5., 9.), kopf_lage))
    # Gabel, Drehkranz, Schellen und Ketten
    eisen = S.schwarzstahl(rost=.8)
    lager = KOPF + KIEFERLAGER * KOPFMASS + (0, 0, .03)
    gabel = summe([rohr([(g * .07, lager[1], .10), (g * .24, lager[1], .20), (g * .315, lager[1], .36), (g * .305, lager[1], lager[2] + .05)], [.050, .046, .042, .046], 9, 20, 1.3) + zylinder((g * .24, *lager[1:]), (g * .36, *lager[1:]), .062, None, 14, .010) for g in (1, -1)])
    gabel = gabel + zylinder((0, lager[1], .0), (0, lager[1], .16), .10, .08, 16) + kasten(.10, .10, .34, .012).gedreht('x', 28).verschoben(0, .30, .30)
    band = summe([rohr([(np.cos(a) * rx, y, np.sin(a) * rz + z0) for a in np.linspace(np.radians(-8), np.radians(188), 20)], .020, 6, None, 1.9, auf=(0, 1, 0)) for y, rx, rz, z0 in ((-.52, .130, .118, -.005), (.235, .225, .220, .06))])
    platten = niete([(np.cos(a) * .137, -.52, np.sin(a) * .124 - .005) for a in np.radians((10, 50, 90, 130, 170))], .013)
    st += [(gabel, eisen), (band + platten, eisen, kopf_lage)]
    kette = lambda g: kettenstrang([(g * .30, .28, .12), (g * .36, .10, .30), (g * .26, -.10, .52)], .05, .010)
    st.append((kette(1) + kette(-1), eisen))
    # Flammen: aus der Schale hoch, und der Strahl aus dem Maul
    rg = np.random.default_rng(4)
    ringsum = [((.36 * np.cos(a), .36 * np.sin(a) + .02, .06), (.12 * np.cos(a), .12 * np.sin(a) + .06, 1), rg.uniform(.30, .52), rg.uniform(.055, .085)) for a in np.linspace(0, TAU, 12)[:11] + .3]
    n1, f1 = zungen(ringsum, 3)
    strahl = [((0, -.30, -.10), (x, -1, z), l, b) for x, z, l, b in ((0, -.10, 1.30, .125), (.12, -.04, 1.02, .095), (-.13, -.08, 1.08, .095), (.03, .06, .84, .080), (-.04, -.22, .92, .080))]
    n2, f2 = zungen(strahl, 5)
    n2 = n2.skaliert(1, 1, .45)                                  # Ruhelage gestaucht: der Strahl bleibt fast bis zur Spitze heiß
    st += [(n1, flammenstoff(), lambda h: f1(1. - .25 * h['feuer'], h['phase'])), (n2, flammenstoff(), lambda h: f2(h['feuer'], h['phase'], kopf_lage(h), .18))]
    return Geraet(st)


# ---------------------------------------------------------------- Turm
def rippe(w, saat, ab=1.):
    """Eine Drachenrippe, die am Boden ansetzt und sich um den Turm nach oben krümmt; ab < 1: abgebrochen."""
    P = kurve([(0, -.66, -.10), (0, -1.00, .22), (0, -1.03, .72), (0, -.86, 1.25), (0, -.58, TURM + .34)], 40)
    t = np.linspace(0, 1, 40)
    r = np.interp(t, [0, .15, .55, 1], [.085, .070, .055, .016]) * (1 + .05 * np.sin(t * 17 + saat))
    n = int(40 * ab)
    k = rohr(P[:n], r[:n], 10, None, 1.35, auf=(0, 1, 0))
    if ab < 1:
        k.v[-1] = k.v[-1] - (0, .01, .06)
    return k.genarbt(.010, 9, saat).gedreht('z', w)


def turm(z):
    """Rußiger Steinturm in der Umklammerung der Rippen, oben die Feuerschale; der Schädel selbst dreht sich als Oberteil."""
    st, T = russstein(), [(dreck(1.24, 6, .06), ERDE()), (dreck(.95, 9, .03).verschoben(0, 0, .035), S.fels('#1a1613', '#0a0807', 0., 3., .3))]
    rippen = [(22, 1.), (66, 1.), (114, 1.), (158, 1.), (202, 1.), (246, 1.), (290, .52), (338, 1.)]      # Winkel, Länge
    if z == 'truemmer':
        T += [(quaderschutt(1.0, 44, 15, .38, (.36, .20, .20)), st), (rundmauer(.72, .60, .20, .36, saat=4, fehlt=lambda a, q: q > .10 + .45 * (np.sin(np.radians(a * 2 + 100)) * .5 + .5)), st)]
        T.append((summe([rippe(w, i, a) for i, (w, a) in enumerate(((66, .34), (158, .28), (246, .36), (338, .22)))] + [rippe(0, i, a).verschoben(0, .9, -.85).gedreht('y', 90 - k).gedreht('z', w).verschoben(*o) for i, (a, k, w, o) in enumerate(((.95, 14, 40, (-.30, .52, .34)), (.8, 10, -65, (.30, -.55, .30))))]), gebein()))
        kopf, hoerner, zaehne = schaedel()
        liegt = lambda n: n.skaliert(.95).gedreht('x', 14).gedreht('y', 24).gedreht('z', -34).verschoben(-.10, .02, .56)
        T += [(liegt(n), s) for n, s in ((kopf, gebein()), (hoerner, S.knochen('#5f5142', '#2a2119', '#120c08', 1.2)), (zaehne, S.knochen('#cfc0a0', '#7a6242', '#2a1c10', 1.4)))]
        glut_ = summe([stein((.07, .06, .045), i, .6, 9).verschoben(x, y, h) for i, (x, y, h) in enumerate(((.38, .15, .34), (.50, .02, .30), (.25, .30, .38), (.55, .28, .26), (.10, .10, .40), (.42, -.18, .28)))])
        return T + [(glut_, S.glut('#ff4a0c', '#ffb04a', 3.5, 12.))] + lappen((.40, -.72, .18), .5, .5, 20, 3, .14)
    kaputt = z == 'schaden'
    nah = lambda a, m, b: abs((a - m + 180) % 360 - 180) < b
    loch = (lambda a, q: (nah(a, 312, 25) and .50 < q < 1.25) or (nah(a, 222, 20) and q > 1.05)) if kaputt else None
    T += [(rundmauer(.80, .30, .15, .36, .26, saat=1), st), (rundmauer(.72, TURM - .16, .178, .36, .24, saat=2, verj=.075, z0=.02, fehlt=loch), st), (rundmauer(.72, .16, .16, .30, .30, saat=7, z0=TURM - .16, fehlt=(lambda a, q: nah(a, 222, 20)) if kaputt else None), st)]
    T.append((drehteil([(.56, 0), (.46, TURM - .02)], 30), S.lava('#1d1512', '#ff4a0c', 6., 3.5, .08) if kaputt else S.fels('#1c1916', '#0b0908')))
    T.append((drehteil([(.70, TURM - .03), (.0, TURM - .02)], 34, deckel=False), S.fels('#26221e', '#0e0c0a')))
    # glühende Scharten und eiserner Reif
    scharten = [(w, .92) for w in (240, 300, 0, 180)]
    T.append((summe([kasten(.055, .06, .26, .006).verschoben(0, -.645, q).gedreht('z', w - 270) for w, q in scharten]), S.glut('#ff4208', '#ffa040', 2.6, 8.)))
    eisen = S.eisen('#4c4a48', '#1f1d1c', rost=.95)
    T.append((summe([kasten(.11, .035, .03, .005).verschoben(0, -.675, q + e).gedreht('z', w - 270) for w, q in scharten for e in (-.14, .14)]) + summe([drehteil([(r, q - .03), (r + .016, q - .028), (r + .016, q + .028), (r, q + .03)], 40, deckel=False) for r, q in ((.735, .46), (.655, 1.24))]), eisen))
    # Feuerschale mit Glut
    schale = drehteil([(.30, TURM - .02), (.44, TURM + .05), (.52, TURM + .17), (.545, TURM + SCHALE), (.515, TURM + SCHALE), (.49, TURM + .16), (.0, TURM + .12)], 34, deckel=False)
    rg = np.random.default_rng(3)
    kohlen = summe([stein((.075, .065, .055), i, .6, 9).verschoben(q * np.cos(a), q * np.sin(a), TURM + .17 + .05 * (1 - q / .46)) for i, (a, q) in enumerate(zip(rg.uniform(0, TAU, 46), .46 * np.sqrt(rg.uniform(0, 1, 46))))])
    T += [(schale, S.schwarzstahl(rost=.8)), (summe([ring(.54, .018, 36, 7).verschoben(0, 0, TURM + SCHALE)] + [umriss([(-.05, -.02), (.05, -.02), (.035, .12), (0, .17), (-.035, .12)], .03, .008).verschoben(0, -.55, TURM + SCHALE - .02).gedreht('z', w) for w in range(0, 360, 45)]), eisen)]
    T += [(kohlen, S.glut('#ff4208', '#ffb04a', 3.6, 14.))]
    T.append((summe([stein((.07, .06, .05), i + 60, .6, 9).verschoben(q * np.cos(a), q * np.sin(a), TURM + .21) for i, (a, q) in enumerate(zip(rg.uniform(0, TAU, 18), rg.uniform(.05, .44, 18)))]), S.fels('#1d1917', '#0a0807')))
    T.append((summe([rippe(w, i, .55 if kaputt and i in (1, 5) else l) for i, (w, l) in enumerate(rippen)]), gebein()))
    # Wirbel am Fuß, Banner zwischen den Rippen
    wirbel = summe([(kugel((.075, .085, .07), 12, 8) + summe([kasten(.04, .05, .16, .01).gedreht('y', w).verschoben(.09 * np.sin(np.radians(w)), 0, .09 * np.cos(np.radians(w))) for w in (0, 75, -75)])).gedreht('x', 12 * i).gedreht('z', 60 + 22 * i).verschoben(*o) for i, o in enumerate(((.88, -.62, .06), (.76, -.80, .06), (.60, -.94, .05)))])
    T.append((wirbel, gebein()))
    for w, b, l in ((0, .52, .92 if not kaputt else .36), (44, .42, .76), (314, .42, .80), (92, .42, .70), (268, .42, .70), (180, .50, .80)):
        if kaputt and w == 44:
            continue                                             # abgebrannt: gibt den Blick auf das glühende Loch frei
        T += [(n.gedreht('z', w), s) for n, s in banner((0, -.70, 1.30), b, l, 0, saat=w % 7)]
    if kaputt:
        T += [(quaderschutt(.36, 8, 8, .08, (.34, .20, .18)).verschoben(.62, -.86, 0), st), (steine((-.72, -.72), .34, 8, (.05, .12), 4, .08), st)]
    return T


def bau():
    k = drachenmaul()
    top = Oben(k, {'idle': (2, lambda t: {'maul': 9., 'feuer': 0., 'phase': t}), 'strike': (4, lambda t: {'maul': np.interp(t, [0, .25, .75, 1], [22, 34, 32, 18]), 'feuer': np.interp(t, [0, .2, .7, 1], [.7, 1, .9, .45]), 'phase': t * 2})}, (0, 0, TURM + .16), 1.)
    return Bauwerk(turm, 2.7, top, feuer=[(.45, -.72, .8), (-.5, -.4, 1.35)], licht=[(0, 0, TURM + .5, 1.1)])
