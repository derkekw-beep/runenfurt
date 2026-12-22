"""Katapult: schwerer Onager auf vier Bohlenrädern. Der Wurfarm steckt in einem verdrillten Sehnenbündel und schlägt gegen ein gepolstertes Joch;
ein Knecht treibt mit dem Schlägel den Sperrbolzen heraus. Ringsum Felsbrocken, vorn ein Flechtzaun mit angespitzten Pfählen."""
from figuren.teile_geraet import *

ANGEL = v3(0, -.02, .46)                                         # Mitte des Sehnenbündels, darum schwingt der Arm
ARM = 1.10
STAND, BLICK = v3(-.86, .50, 0), 82
GELADEN, OBEN = 9., 93.


def gestell():
    """Schwellen, Joch, Streben. → Hölzer"""
    H = [kasten(.14, 1.78, .18, .018).verschoben(g * .37, .04, .30) for g in (1, -1)]
    H += [kasten(.94, .13, .14, .016).verschoben(0, y, .30) for y in (-.74, .86)] + [kasten(.62, .11, .12, .014).verschoben(0, .40, .30)]
    H += [kasten(.13, .14, 1.06, .016).verschoben(g * .37, -.32, .90) for g in (1, -1)]
    for g in (1, -1):
        H += [balken((g * .37, -.82, .36), (g * .37, -.36, 1.18), .095), balken((g * .37, .46, .36), (g * .37, -.28, 1.14), .095)]
        H += [kasten(.09, .13, .30, .012).verschoben(g * .30, .80, .50)]
    return H + [kasten(1.02, .16, .17, .02).verschoben(0, -.33, 1.42)]


def beschlag():
    """Eisen: Bänder ums Joch, Spannscheiben mit Hebeln, Bolzen."""
    T = [kasten(.155, .165, .07, .006).verschoben(g * .37, -.32, z) for g in (1, -1) for z in (.52, 1.24)]
    T += [kasten(.155, .06, .195, .006).verschoben(g * .37, y, .30) for g in (1, -1) for y in (-.60, .62)]
    for g in (1, -1):
        s = zylinder((g * .44, *ANGEL[1:]), (g * .50, *ANGEL[1:]), .155, None, 18, .01) + zylinder((g * .50, *ANGEL[1:]), (g * .54, *ANGEL[1:]), .06, None, 10, .006)
        s = s + summe([zylinder((g * .47, *ANGEL[1:]), (g * .47, ANGEL[1] + .27 * np.cos(w), ANGEL[2] + .27 * np.sin(w)), .017, None, 8) for w in (.5, .5 + np.pi)])
        T += [s, niete([(g * .505, ANGEL[1] + .11 * np.cos(w), ANGEL[2] + .11 * np.sin(w)) for w in np.linspace(0, TAU, 7)[:6]], .015)]
        T.append(niete([(g * .45, y, z) for y, z in ((-.32, .62), (-.32, 1.36), (-.74, .30), (.86, .30))], .022))
    return summe(T)


def wurfarm():
    """Arm entlang +z ab der Angel, oben die eisengefasste Schale. → (Holz, Eisen, Seil)"""
    z = np.linspace(-.16, ARM, 12)
    d = np.interp(z, [-.16, 0, .30, ARM], [.060, .068, .060, .044])
    arm = rohr([(0, 0, q) for q in z], d, 8).skaliert(.9, 1.15, 1)
    schale = drehteil([(0, -.055), (.10, -.045), (.165, .0), (.190, .065), (.168, .068), (.14, .02), (.08, -.012), (0, -.018)], 22, deckel=False)
    schale = schale.gedreht('x', 90).verschoben(0, -.045, ARM + .10)       # öffnet sich nach oben, wenn der Arm unten liegt (-y am Arm)
    reif = ring(.184, .016, 26, 7).gedreht('x', 90).verschoben(0, -.112, ARM + .10) + kasten(.05, .02, .46, .004).verschoben(0, .062, ARM - .02) + ring(.032, .010, 12, 6).gedreht('y', 90).verschoben(0, .085, ARM - .32)
    return arm + schale, reif, summe([wicklung((0, 0, a), (0, 0, b), r, n, .013) for a, b, r, n in ((.34, .46, .062, 5), (.74, .84, .056, 4))])


def brocken(saat=3, r=.165): return stein((r, r * .92, r * .88), saat, .55, 18)


def lage(phi):
    """Der Arm um phi Grad über die Waagerechte gehoben (0 = nach hinten gestreckt)."""
    return rot('x', phi - 90)


def katapult():
    """Geraet mit h = {phi: Armwinkel, last: 0/1 Fels in der Schale, spann: 0/1 Zugseil gespannt}."""
    arm_lage = lambda h: (lage(h['phi']), ANGEL)
    holz, eisen, seile = wurfarm()
    r_h, r_e = scheibenrad(.20, .10)
    raeder = lambda n: summe([n.verschoben(g * .51, y, .20) for g in (1, -1) for y in (-.56, .66)])
    w_h, w_e, w_s = haspel(.44, .045, 4, .19)
    winde = lambda n: n.verschoben(0, .80, .58)
    haken = ANGEL + lage(GELADEN) @ v3(0, .085, ARM - .32)
    st = [(n, s) for n, s in gezimmert(gestell())]
    st += [(beschlag(), S.eisen('#6d6862', '#332f2b', rost=.9)), (raeder(r_h), S.holz('#5a4028', '#20130a', achse=1)), (raeder(r_e), S.eisen(rost=.9))]
    st += [(spannbuendel((-.44, *ANGEL[1:]), (.44, *ANGEL[1:]), .125, 13, 2.2), S.tuch('#a08a60', '#54432a'))]
    st += [(holz, S.holz('#7a5a38', '#2c1b0f'), arm_lage), (eisen, S.eisen(rost=.8), arm_lage), (seile, S.tuch('#a08a60', '#54432a'), arm_lage)]
    st += [(winde(w_h), S.holz(*EICHE, achse=0)), (winde(w_e), S.eisen(rost=.8)), (winde(w_s), S.tuch('#a08a60', '#54432a'))]
    st.append((seil([haken, (haken + (0, .80, .60)) / 2 * (1, 1, 1) - (0, 0, .015), (0, .80, .62)], .014), S.tuch('#a08a60', '#54432a'), lambda h: None if h['spann'] else WEG))
    st.append((brocken().verschoben(0, -.16, ARM + .10), S.fels('#7d776d', '#3a372f', .15, 2.2), lambda h: arm_lage(h) if h['last'] else WEG))
    # Polster am Joch, Schilde und Tuch in Teamfarbe
    polster = zylinder((-.27, -.225, 1.40), (.27, -.225, 1.40), .115, None, 20, .03).genarbt(.012, 7, 2)
    st += [(polster, S.tuch(team='haupt')), (summe([wicklung((x, -.225, 1.40), (x + .05, -.225, 1.40), .118, 3, .011) for x in (-.24, -.02, .19)]), S.tuch('#a08a60', '#54432a'))]
    st += banner((0, -.42, 1.36), .62, .56, 0, saat=1)
    for g in (1, -1):
        for y, w in ((-.30, 4), (.26, -5)):
            schild = [(n.skaliert(.66).gedreht('y', w).gedreht('x', -8).gedreht('z', g * 90).verschoben(g * .475, y + .10, .44), s) for _, n, s in R.dreieckschild(.46, .62)]
            st += schild if y > 0 else []
    return Geraet(st)


def mann():
    """Knecht mit dem Schlägel. → (Figur, warten, ausholen, zuschlagen)"""
    fig = knecht('bund', ('#8f7f62', '#483c2a'), schuerze=True)
    gib(fig, 'R', R.hammer(1.15, (.36, .20, .20), .52, S.holz('#6b5238', '#2a1b10', achse=0), r=.021))
    warten = Haltung().rumpf(8, dreh=6).kopf(6, dreh=-6).bein('L', vor=14, seit=11, knie=14).bein('R', vor=-10, seit=11, knie=12, ein=-16).greif('R', (.06, -.52, -.16), (.55, .40, .75), pol=(1, .3, -.7)).mitgreifen('L', -.30)
    aus = Haltung(warten).greif('R', (.02, -.16, .78), (.05, .82, .55)).mitgreifen('L', -.30).rumpf(-10, dreh=-14).kopf(12)
    schlag = Haltung(warten).greif('R', (-.22, -.72, -.36), (-.06, -1, -.12)).mitgreifen('L', -.30).rumpf(34, dreh=10).kopf(-10).bein('L', vor=34, seit=11, knie=40).bein('R', vor=-22, seit=11, knie=26)
    return fig, warten, aus, schlag


def felsen(orte):
    return summe([stein((r, r * .93, r * .86), i + 4, .6, 16).gedreht('z', i * 67).verschoben(x, y, z) for i, (x, y, z, r) in enumerate(orte)])


def stellung(z):
    """Gleis, Flechtzaun, Felsbrocken, Fahne."""
    T = [(dreck(1.42, 8, .06), ERDE())]
    st = S.fels('#7d776d', '#3a372f', .25, 2.2)
    if z == 'truemmer':
        T += bruchholz(.85, 20, 7, .26, (.5, 1.35), (.09, .14), .35)
        h, e = scheibenrad(.20, .10)
        for (x, y, q, a, b) in ((.72, .42, .10, 80, 20), (-.70, -.48, .12, 74, 130), (.30, -.85, .16, 20, 60)):
            T += [(n.gedreht('y', a).gedreht('z', b).verschoben(x, y, q), s) for n, s in ((h, S.holz('#5a4028', '#20130a', achse=1)), (e, S.eisen(rost=.9)))]
        holz, eisen, _ = wurfarm()
        liegt = lambda n: n.gedreht('x', 84).gedreht('z', 148).verschoben(-.18, -.40, .40)
        T += [(liegt(holz), S.holz('#7a5a38', '#2c1b0f')), (liegt(eisen), S.eisen(rost=.8))]
        T.append((spannbuendel((-.35, .22, .34), (.40, .05, .22), .10, 11, 2.), S.tuch('#8a7650', '#3c2f1d')))
        T.append((felsen(((-.95, .55, .12, .17), (-.62, .80, .12, .16), (.95, -.20, .10, .15), (.10, .55, .42, .15), (-1.05, .15, .09, .12))), st))
        return T + lappen((.32, -.36, .36), .62, .55, -20, 6, .16)
    kaputt = z == 'schaden'
    gleis = [kasten(.17, 1.9, .06, .012).gedreht('z', g * 1.5).verschoben(g * .50, .05, .06) for g in (1, -1)] + [kasten(1.5, .16, .05, .012).verschoben(rg_, y, .045) for y, rg_ in ((-.62, .03), (-.10, -.04), (.42, .02), (.90, -.02))]
    T += gezimmert(gleis[1:] if kaputt else gleis, ('#4a3726', '#1a110a'))
    T.append((felsen(((-1.02, .62, .15, .19), (-1.10, .24, .14, .17), (-.74, .92, .14, .18), (-1.00, .52, .42, .16), (-.36, 1.12, .11, .14))), st))
    T.append((felsen(((1.10, .40, .12, .15), (.98, .72, .13, .16), (1.18, .12, .08, .10), (1.06, .56, .34, .13))), st))
    flecht, pfaehle = flechtzaun(1.16, 212, 328, .37, 3, (252, 284) if kaputt else None)
    T += [(flecht, S.holz('#806a45', '#3a2a19', 1.2, achse=0, alt=.5)), (pfaehle, S.holz('#7a5a3a', '#2e1d11'))]
    T += wimpel((.66, 1.04, 0), 1.60, .70, .46, 8, 5, .2 if kaputt else .08)
    if kaputt:
        T += [brandfleck((-.35, -.72), .46, 5)] + versetzt(bruchholz(.5, 9, 8, .06, (.25, .6), (.05, .09)), (-.45, -.92, 0))
        # Ein Wagenrad des Gestells ist abgesprengt, ein Holm angekohlt
        h, e = scheibenrad(.20, .10)
        T += [(n.gedreht('y', 78).gedreht('z', 25).verschoben(.88, -.52, .12), s) for n, s in ((h, S.holz(*KOHLE, achse=1, alt=.1)), (e, S.eisen(rost=.9)))]
        T.append((balken((.62, -.86, .10), (1.12, -.10, .16), .11), S.holz(*KOHLE, alt=.1)))
    return T


def bau():
    fig, warten, aus, schlag = mann()
    k = katapult()
    bereit = {'phi': GELADEN, 'last': 1, 'spann': 1}
    def holen(t): return [None, bereit, misch(warten, aus, A.weg(min(1, t / .27))) if t < .5 else misch(aus, schlag, min(1, (t - .5) / .25))]
    def werfen(t): return [None, {'phi': np.interp(t, [0, .10, .24, .5, 1], [30, 74, OBEN, OBEN - 4, 40]), 'last': 0, 'spann': 0}, schlag if t < .5 else misch(schlag, warten, (t - .5) * 1.6)]
    top = Mannschaft((Geraet([schatten(.72, 1.05, (0, .05))]), 1, 0, (0, 0, .07)), (k, 1, 0, (0, 0, 0)), (fig, MENSCH, BLICK, STAND))
    return Bauwerk(stellung, 2.0, Oben(top, {'idle': (1, lambda t: [None, bereit, warten]), 'windup': (2, holen), 'strike': (5, werfen)}, (0, 0, .08), 1.), feuer=[(-.4, -.6, .3), (.4, .4, .4)])
