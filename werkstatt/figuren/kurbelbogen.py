"""Belagerungsballiste: zwei Wurfarme in stehenden Sehnenbündeln, Vorrat an Bolzen in eisernen Bügeln über der Rinne, hinten drehen zwei Knechte die Winde.
Dreht sich auf einem festen Bock hinter einer Brustwehr aus Stämmen mit angelehnten Schilden."""
from figuren.teile_geraet import *

BOCK = .46                                                       # Höhe des Drehzapfens
RINNE = .88                                                      # Höhe der Bolzenrinne über dem Boden
FEDER = v3(.35, -.52, RINNE)                                     # linkes Sehnenbündel
ARM, SEHNE = .72, 1.06                                           # Länge des Wurfarms, halbe Länge der Sehne
WINDE = v3(0, .92, RINNE + .03)
BOLZEN = 1.34


def arm_winkel(zug): return 4 + 44 * zug


def arm_spitze(zug):
    a = np.radians(arm_winkel(zug))
    return FEDER + v3(np.cos(a), np.sin(a), 0) * ARM


def nuss(zug):
    """Ort, an dem die Sehne über der Rinne liegt."""
    p = arm_spitze(zug)
    return p[1] + np.sqrt(max(0, SEHNE ** 2 - p[0] ** 2))


def sehne(h):
    p, y = arm_spitze(h['zug']), nuss(h['zug'])
    z = RINNE + .115
    return rohr(np.array([p + (0, 0, .02), (.045, y, z), (-.045, y, z), p * (-1, 1, 1) + (0, 0, .02)]), .016, 7).v


def rahmen():
    """Spannrahmen vorn und Rinnenbalken. → Hölzer"""
    H = [kasten(.17, 2.02, .15, .016).verschoben(0, .05, RINNE), kasten(.10, 1.60, .05, .008).verschoben(0, -.10, RINNE + .085)]
    H += [kasten(1.16, .25, .085, .014).verschoben(0, -.52, z) for z in (RINNE - .29, RINNE + .29)]
    H += [kasten(.075, .21, .52, .012).verschoben(g * x, -.52, RINNE) for g in (1, -1) for x in (.17, .53)]
    H += [balken((g * .42, -.46, RINNE - .24), (g * .10, .30, RINNE - .02), .07) for g in (1, -1)]
    H += [umriss([(-.14, -.10), (.14, -.10), (.09, .11), (-.09, .11)], .07, .01).gedreht('z', 90).verschoben(g * .13, WINDE[1], RINNE) for g in (1, -1)]
    return H


def rahmen_eisen():
    T = [kasten(.10, .262, .10, .006).verschoben(g * x, -.52, z) for g in (1, -1) for x in (.17, .53) for z in (RINNE - .29, RINNE + .29)]
    T += [drehteil([(.085, 0), (.125, 0), (.125, .035), (.075, .05)], 18, deckel=False).verschoben(g * FEDER[0], FEDER[1], RINNE + .33) for g in (1, -1)]
    T += [kasten(.03, .20, .02, .004).verschoben(g * FEDER[0], FEDER[1], RINNE + .385) for g in (1, -1)]
    T += [kasten(.19, .05, .17, .005).verschoben(0, y, RINNE) for y in (-.90, -.20, .30, .72)]
    for y in (-.16, .30):                                        # Bügel, die den Bolzenvorrat halten
        T.append(rohr([(-.075, y, RINNE + .05), (-.085, y, RINNE + .30), (-.06, y, RINNE + .46), (.06, y, RINNE + .46), (.085, y, RINNE + .30), (.075, y, RINNE + .05)], .014, 7, 24))
    T += [zylinder((-.16, 0, 0), (.16, 0, 0), .035, None, 12, .006).verschoben(0, 0, RINNE - .10), zylinder((0, 0, BOCK - .02), (0, 0, RINNE - .05), .075, .10, 16)]
    return summe(T)


def balliste(schilde=(1, -1)):
    """schilde: Seiten mit Schutzschild. Geraet mit h = {zug: Spannung 0..1, kurbel: Grad, bolzen: 0/1}."""
    eisen = S.eisen('#6d6862', '#332f2b', rost=.85)
    tau = S.tuch('#a89268', '#58462c')
    schwenk = lambda g: lambda h: (rot('z', g * arm_winkel(h['zug'])), FEDER * (g, 1, 1))
    st = [(n, s) for n, s in gezimmert(rahmen(), ('#6e5033', '#28190e'))] + [(rahmen_eisen(), eisen)]
    for g in (1, -1):
        arm = rohr([(-.14, 0, 0), (0, 0, 0), (.36, 0, 0), (ARM, 0, 0)], [.040, .052, .044, .028], 9, 12, 1.15)
        kappe = zylinder((ARM - .10, 0, 0), (ARM + .02, 0, 0), .034, .030, 10, .006) + rohr([(ARM - .02, -.03, 0), (ARM + .02, -.05, .01), (ARM + .05, -.02, .02)], .012, 6, 8) + kasten(.05, .11, .11, .006).verschoben(.14, 0, 0)
        spiegel = (lambda n: n.gedreht('z', 180).skaliert(1, -1, 1)) if g < 0 else (lambda n: n)
        st += [(spiegel(arm), S.holz('#7a5a38', '#2c1b0f', achse=0), schwenk(g)), (spiegel(kappe), eisen, schwenk(g))]
        st.append((spannbuendel(FEDER * (g, 1, 1) - (0, 0, .33), FEDER * (g, 1, 1) + (0, 0, .36), .088, 11, 1.5 * g), tau))
    st.append((Netz(sehne({'zug': 1.}), rohr(np.zeros((4, 3)) + np.arange(4)[:, None], .016, 7).f), S.tuch('#c0ab82', '#6b5638'), sehne))
    # Bolzen auf der Rinne und Vorrat darüber
    schaft, spitze, federn = speerbolzen(BOLZEN, .021)
    lade = lambda h: (np.eye(3), (0, nuss(h['zug']), RINNE + .135)) if h['bolzen'] else WEG
    stoffe = (S.holz('#8a6c48', '#3a2616', achse=1), S.eisen('#8d8f92', '#45413d', rost=.4), S.tuch('#8f3a2a', '#3a1610'))
    st += [(n, s, lade) for n, s in zip((schaft, spitze, federn), stoffe)]
    vorrat = [(-.032, .20), (.030, .235), (-.028, .29), (.032, .325), (0, .385)]
    st += [(summe([n.skaliert(1, .94, 1).gedreht('y', 35 * i).verschoben(x, .56 + .02 * (i % 2), RINNE + z) for i, (x, z) in enumerate(vorrat)]), s) for n, s in zip((schaft, spitze, federn), stoffe)]
    # Winde mit Seil zur Sehne
    w_h, w_e, w_s = haspel(.42, .050, 4, .24)
    dreht = lambda h: (rot('x', h['kurbel']), WINDE)
    st += [(w_h, S.holz(*EICHE, achse=2), dreht), (w_e, eisen, dreht), (w_s, tau, dreht)]
    zugseil = lambda h: rohr(np.array([(0, nuss(h['zug']) + .02, RINNE + .115), (0, (nuss(h['zug']) + WINDE[1]) / 2, RINNE + .10), WINDE + (0, -.02, .05)]), .015, 6).v
    st.append((Netz(zugseil({'zug': 1.}), rohr(np.zeros((3, 3)) + np.arange(3)[:, None], .015, 6).f), tau, zugseil))
    # Schildtafeln vor dem Spannrahmen
    for g in schilde:
        tafel = [(n.skaliert(1.02, 1, .92).gedreht('x', -16).gedreht('z', g * 6).verschoben(g * .37, -.73, RINNE - .02), s) for _, n, s in R.turmschild(.42, .72)]
        st += tafel
    return Geraet(st)


def kurbler(g):
    """Knecht an der Winde (g = 1 rechts vom Betrachter, -1 links). → (Figur, Stand, Blick, Haltung(kurbelwinkel))"""
    fig = knecht('kessel' if g < 0 else 'bund', ('#7d6b50', '#3f3222') if g < 0 else ('#85765a', '#43382a'))
    stand, blick = v3(g * .66, .90, .07), -g * 78
    def haltung(w):
        k = w % 90 - 45                                          # die Griffstangen folgen einander alle 90 Grad
        h = Haltung().rumpf(20 + k * .10, dreh=0).kopf(4, dreh=g * 26).bein('L', vor=22, seit=10, knie=24).bein('R', vor=-14, seit=10, knie=16, ein=-14).faust('R').faust('L')
        a = np.radians(90 + k * .8)                               # Griff oben an der Winde
        for q, r in (('L', .24), ('R', .16)):
            p = WINDE + (g * .27, np.cos(a) * r * (1 if q == 'L' else .5), np.sin(a) * r)
            setze(fig, h, q, rot('z', -blick) @ ((p - stand) / MENSCH), rot('z', -blick) @ v3(0, np.cos(a), np.sin(a)), pol=(1, .4, -.5))
        return h
    return fig, stand, blick, haltung


def bock():
    """Feststehender Kreuzbock mit Drehzapfen."""
    H = [kasten(.20, 1.5, .17, .02).gedreht('z', w).verschoben(0, 0, .12) for w in (45, 135)] + [kasten(.26, .26, .42, .02).verschoben(0, 0, .26)]
    H += [balken(np.r_[.55 * np.array([np.cos(a), np.sin(a)]), .20], np.r_[.12 * np.array([np.cos(a), np.sin(a)]), .42], .10) for a in np.radians((45, 135, 225, 315))]
    e = summe([kasten(.28, .28, .06, .008).verschoben(0, 0, .42), drehteil([(.17, .44), (.17, .48), (.09, .49)], 20)] + [kasten(.22, .10, .18, .008).verschoben(.62, 0, .12).gedreht('z', w) for w in (45, 135, 225, 315)])
    return gezimmert(H, ('#523a26', '#1e120a')) + [(e, S.eisen(rost=.95))]


def brustwehr(kaputt=False):
    """Stämme zwischen Pfahlpaaren im Bogen vor dem Geschütz, daran Rundschilde."""
    """Zwei Lagen Stämme im Bogen, von Pflöcken gehalten, davor drei Rundschilde."""
    T, r = [], 1.12
    ecken = [(np.cos(np.radians(w)) * r, np.sin(np.radians(w)) * r) for w in (192, 228, 252, 288, 312, 348)]
    for i, (a, b) in enumerate(zip(ecken, ecken[1:])):
        for j in range(3):
            if kaputt and (i, j) in ((3, 1), (3, 2), (1, 2), (4, 2)):
                continue
            d = np.array(b) - a
            p, q = np.array(a) - d * .10, np.array(b) + d * .10
            T.append(stamm((*p, .07 + .125 * j), (*q, .07 + .125 * j), .068, 0, i * 5 + j, 9))
    pfl = summe([stamm((x * k, y * k, -.1), (x * k, y * k, .46), .036, .06, i, 7) for i, (x, y) in enumerate(ecken) for k in (.93, 1.08)])
    t = [(summe(T), S.holz('#6b4e34', '#271910', achse=0, alt=.5)), (pfl, S.holz('#5a4028', '#20130a'))]
    for i, w in enumerate((240, 270, 300)):
        if kaputt and i == 2:
            continue
        schild = [(n.gedreht('x', -20).verschoben(0, -(r + .06), .25).gedreht('z', w - 270), s) for _, n, s in R.rundschild(.23, .062)]
        t += schild
    return t


def stellung(z):
    """Bettung, Bock, Brustwehr, Bolzenkiste, Fass."""
    T = [(dreck(1.42, 11, .06), ERDE())]
    if z == 'truemmer':
        T += bock() + bruchholz(.95, 17, 9, .20, (.4, 1.15), (.07, .12), .35)
        liegt = lambda n: n.gedreht('x', -8).gedreht('y', 12).gedreht('z', 55).verschoben(-.35, .05, .42)
        arm = rohr([(-.14, 0, 0), (0, 0, 0), (.36, 0, 0), (ARM, 0, 0)], [.040, .052, .044, .028], 9, 12, 1.15)
        T += [(liegt(arm), S.holz('#7a5a38', '#2c1b0f', achse=0)), (spannbuendel((.15, -.55, .22), (.62, -.20, .30), .09, 11, 1.5), S.tuch('#8a7650', '#3c2f1d'))]
        b = speerbolzen(1.1, .021)
        for i, (x, y, w) in enumerate(((.72, .38, 30), (-.78, -.52, 100), (.10, -.95, 74))):
            T += [(n.gedreht('x', 5).gedreht('z', w).verschoben(x, y, .14 + .04 * i), s) for n, s in zip(b, (S.holz('#8a6c48', '#3a2616', achse=1), S.eisen(rost=.6), S.tuch('#8f3a2a', '#3a1610')))]
        for x, y, w, q in ((-.35, -.88, 20, 74), (.80, -.45, -30, 82)):
            T += [(n.gedreht('x', -q).gedreht('z', w).verschoben(x, y, .20), s) for _, n, s in R.rundschild(.23, .062)]
        return T + lappen((-.10, .52, .30), .6, .55, 15, 8, .16)
    kaputt = z == 'schaden'
    T += [(rundbohlen(.86, .07, .19, .05, 4, (0, 6, 7) if kaputt else (), 90), S.holz('#4a3726', '#1a110a', achse=0, alt=.35))]
    T += bock() + brustwehr(kaputt)
    # Kiste mit Bolzen, Fass
    b = speerbolzen(1.0, .019)
    kiste = [kasten(.05, .62, .24, .008).verschoben(g * .16, 0, .16) for g in (1, -1)] + [kasten(.36, .05, .24, .008).verschoben(0, y, .16) for y in (-.30, .30)] + [kasten(.32, .60, .04, .006).verschoben(0, 0, .06)]
    T += versetzt(gezimmert(kiste), (-1.08, .52, 0), 24)
    T += [(summe([n.gedreht('y', 40 * i).gedreht('x', 7 + i).verschoben(-.10 + .05 * i, .42, .16 + .02 * (i % 2)) for i in range(5)]).gedreht('z', 24).verschoben(-1.08, .52, 0), s) for n, s in zip(b, (S.holz('#8a6c48', '#3a2616', achse=1), S.eisen(rost=.5), S.tuch('#8f3a2a', '#3a1610')))]
    T += versetzt([(n, s) for _, n, s in R.fass(.55, .20)], (1.12, .38, .19), 0, .68)
    if kaputt:
        T += [brandfleck((.52, -.78), .42, 6)] + versetzt(bruchholz(.42, 8, 12, .06, (.25, .6), (.05, .09)), (.72, -.92, 0))
    return T


def bau():
    L, R_ = kurbler(1), kurbler(-1)
    k = balliste()

    def bild(zug, w, bolzen=1):
        return [None, {'zug': zug, 'kurbel': w, 'bolzen': bolzen}, L[3](w), R_[3](w)]

    top = Mannschaft((Geraet([schatten(.95, .95, (0, .05))]), 1, 0, (0, 0, .09 - BOCK)), (k, 1, 0, (0, 0, -BOCK)), *((f, MENSCH, b, s - (0, 0, BOCK)) for f, s, b, _ in (L, R_)))
    anims = {'idle': (1, lambda t: bild(1., 45)), 'windup': (2, lambda t: bild(.45 + .55 * min(1, t * 1.25), 45 + 90 * t, 1)), 'strike': (3, lambda t: bild(np.interp(t, [0, .16, .5, 1], [.35, 0, .05, .45]), 45 - 60 * t, 0))}
    return Bauwerk(stellung, 1.9, Oben(top, anims, (0, 0, BOCK), 1.), feuer=[(.6, -.8, .3), (-.5, .4, .4)])
