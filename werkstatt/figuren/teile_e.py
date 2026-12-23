"""Gemeinsames der Magier-Gruppe: Flammen, Blitze, Eiskristalle, Schädel, Geweih, Fledermäuse, Pelz.
Flammen und Blitze hängen mit einem Ankerpunkt an einem Knochen, richten sich aber nach der Welt aus (Feuer brennt immer nach oben).
Dafür setzt ihr 'schwung' die Punkte vollständig neu; ihre Ruhelage trägt nur Angaben für den Werkstoff (z = Weg entlang der Zunge, 0 bis 1)."""
from kit import *

LEER = Netz(np.zeros((0, 3)), [])


# ---------------------------------------------------------------- Werkstoffe
def leuchtmaske(m, wert):
    """Leuchtmaske nur so stark setzen, wie das Leuchten deckt (sonst strahlt der unsichtbare Rand einer Flamme mit)."""
    k = m.node_tree.nodes
    aus = next(x for x in k if x.bl_idname == 'ShaderNodeOutputAOV')
    farbe = k.new('ShaderNodeCombineXYZ')
    m.node_tree.links.new(wert, farbe.inputs[2])
    m.node_tree.links.new(farbe.outputs[0], aus.inputs[0])
    return m


@S._merk
def flamme(kern='#ffb452', mitte='#ea520c', rand='#8a1804', staerke=3.0, dicht=.95):
    """Flammenzunge: innen heiß, zur Spitze rot und durchsichtig, von senkrechten Schlieren zerrissen."""
    b = S.Bau('flamme')
    p = b.ort()
    t = b.n('ShaderNodeSeparateXYZ', {0: p}).outputs[2]
    flach = b.n('ShaderNodeLayerWeight', {'Blend': .5}).outputs['Facing']
    tief = b.math('SUBTRACT', 1., flach)
    grob = b.rausch(1., 3, .55, 1.3, b.n('ShaderNodeMapping', {0: p, 3: (2.2, 2.2, 1.9)}).outputs[0])
    fein = b.rausch(1., 4, .6, .7, b.n('ShaderNodeMapping', {0: p, 3: (9., 9., 2.4)}).outputs[0])
    s = b.math('ADD', b.math('MULTIPLY', b.math('SUBTRACT', grob, .5), 1.7), b.math('MULTIPLY', b.math('SUBTRACT', fein, .5), .75))
    hitze = b.math('ADD', b.math('SUBTRACT', b.math('MULTIPLY', tief, .90), b.math('MULTIPLY', t, .80)), b.math('ADD', s, .16))
    farbe = b.misch(b.stufe(hitze, .18, .66), rand, mitte)
    farbe = b.misch(b.stufe(hitze, .84, 1.35), farbe, kern)
    deckt = b.math('MULTIPLY', b.stufe(hitze, .02, .74), dicht, klemm=True)
    glanz = b.math('MULTIPLY', b.stufe(hitze, .05, 1.15, .28, 1.), staerke)
    return leuchtmaske(b.fertig('#050201', 1., glut=glanz, glutfarbe=farbe, alpha=deckt), deckt)


@S._merk
def schein(farbe='#7f9cff', staerke=1.6, dicht=.5):
    """Weicher Lichtschein: in der Mitte dicht, am Rand durchsichtig."""
    b = S.Bau('schein')
    flach = b.n('ShaderNodeLayerWeight', {'Blend': .5}).outputs['Facing']
    a = b.math('MULTIPLY', b.math('POWER', b.math('SUBTRACT', 1., flach), 3.6), dicht, klemm=True)
    return leuchtmaske(b.fertig('#020204', 1., glut=staerke, glutfarbe=farbe, alpha=a), a)


@S._merk
def versengt(farbe='#4a372b', z0=.0, z1=.9, glimmt=2.5):
    """Grobes Tuch, zum Saum hin verkohlt (z0 ganz schwarz, z1 heil), mit glimmenden Brandrändern."""
    b = S.Bau('versengt')
    p = b.ort()
    z = b.n('ShaderNodeSeparateXYZ', {0: p}).outputs[2]
    n = b.rausch(6, 6, .68)
    fein = b.rausch(34, 5, .7)
    c = b.misch(b.stufe(b.rausch(5, 5, .6), .35, .72), farbe, '#241a14')
    brand = b.math('ADD', b.stufe(z, z1, z0), b.math('MULTIPLY', b.math('SUBTRACT', n, .5), 1.3))
    c = b.misch(b.stufe(brand, .22, .62), c, '#0c0908')
    c = b.misch(b.math('MULTIPLY', b.stufe(brand, .50, .80), b.stufe(fein, .55, .75, 0, .5)), c, '#5c5650')
    ring_ = b.math('MULTIPLY', b.stufe(brand, .60, .74), b.stufe(brand, .92, .78))
    g = b.math('MULTIPLY', b.math('MULTIPLY', ring_, b.stufe(fein, .56, .72)), glimmt)
    falten = b.rausch(1., 3, .5, 1.6, b.n('ShaderNodeMapping', {0: p, 3: (17, 17, 3.2)}).outputs[0])
    c = b.misch(b.stufe(falten, .52, .30, 0, .5), c, '#080605')
    m = b.fertig(c, .92, relief=b.math('ADD', b.math('MULTIPLY', falten, 8.), fein), relief_staerke=.4, relief_weit=.005, glut=g, glutfarbe='#ff5a14')
    return leuchtmaske(m, b.math('MINIMUM', g, 1.))


@S._merk
def brandhaut(farbe='#a5785c', narbe='#6e2f22', kohle='#17100d', ab=.35, bis=.75, achse=2, glimmt=3.):
    """Haut mit Brandnarben; jenseits von ab → bis (entlang einer Achse, vom Körper weg gemessen) verkohlt mit glühenden Rissen."""
    b = S.Bau('brandhaut')
    p = b.ort()
    weg = b.math('ABSOLUTE', b.n('ShaderNodeSeparateXYZ', {0: p}).outputs[achse])
    n = b.rausch(9, 6, .65)
    wulst = b.zellen(26, 'DISTANCE_TO_EDGE', 0, b.n('ShaderNodeVectorMath', {0: p, 1: b.n('ShaderNodeVectorMath', {0: b.n('ShaderNodeTexNoise', {'Vector': p, 'Scale': 12}).outputs[1], 1: (.10, .10, .10)}, operation='MULTIPLY').outputs[0]}, operation='ADD').outputs[0])
    c = b.misch(b.stufe(b.rausch(24, 4), .5, .75, 0, .5), farbe, '#5a3626')
    narbig = b.stufe(n, .50, .60)
    c = b.misch(b.math('MULTIPLY', narbig, .85), c, narbe)
    c = b.misch(b.math('MULTIPLY', narbig, b.stufe(wulst, .10, .0, 0, .7)), c, '#c08a72')
    k = b.stufe(b.math('ADD', weg, b.math('MULTIPLY', b.math('SUBTRACT', n, .5), .20)), ab, bis)
    c = b.misch(k, c, kohle)
    riss = b.stufe(wulst, .045, .0)
    g = b.math('MULTIPLY', b.math('MULTIPLY', riss, b.stufe(k, .55, 1.)), glimmt)
    ao = b.hoehlung(.05)
    c = b.misch(b.stufe(ao, .75, .2, 0, .6), c, '#1a0d08')
    m = b.fertig(c, .62, haut=.08, relief=b.math('ADD', b.math('MULTIPLY', b.stufe(wulst, 0, .12), .8), n), relief_staerke=.35, relief_weit=.006, glut=g, glutfarbe='#ff6a1c')
    return leuchtmaske(m, b.math('MINIMUM', g, 1.))


def ernst(zuege, k=1., lider=1.):
    """Mundwinkel herab, Oberlippe schmal, Brauen zur Nasenwurzel gezogen, Oberlider gesenkt. Orte am Grundkörper gemessen: Augen z = .06, Mundspalt z = -.54."""
    zuege.zug((.47, -.92, .15), (.26, .3, .075), (0, -.035 * lider, -.075 * lider))
    zuege.zug((.24, -1.0, -.55), (.16, .35, .12), (0, 0, -.09 * k)).zug((0, -1.12, -.46), (.20, .3, .08), (0, .05 * k, -.02 * k))
    return zuege.zug((.20, -1.0, .20), (.16, .3, .10), (0, -.05 * k, -.09 * k))


def bemalen(fig, flecken):
    """Schatten, Schlamm oder Farbe auf der Gesichtshaut: flecken = [((x, y, z), (rx, ry, rz), Farbe, Stärke)] in halben Kopfgrößen um die Kopfmitte, x gilt für beide Seiten."""
    m = fig.t_haut.stoff.copy()
    b = object.__new__(S.Bau)
    b.m, b.t = m, m.node_tree
    ziel = next(k for k in b.t.nodes if k.bl_idname == 'ShaderNodeBsdfPrincipled').inputs['Base Color']
    c = ziel.links[0].from_socket
    mitte, halb = kopfmass(fig)
    rechne = lambda art, x, y: b.n('ShaderNodeVectorMath', {0: x, 1: y}, operation=art).outputs['Value' if art == 'LENGTH' else 'Vector']
    q = rechne('DIVIDE', rechne('SUBTRACT', b.ort(), tuple(mitte)), tuple(halb))
    q = b.n('ShaderNodeVectorMath', {0: q}, operation='ABSOLUTE').outputs['Vector']      # Vorderseite: y < 0 wird mit |y| verglichen
    z = b.n('ShaderNodeSeparateXYZ', {0: rechne('SUBTRACT', b.ort(), tuple(mitte))}).outputs[2]
    q = b.n('ShaderNodeSeparateXYZ', {0: q})
    q = b.n('ShaderNodeCombineXYZ', {0: q.outputs[0], 1: q.outputs[1], 2: b.math('DIVIDE', z, float(halb[2]))}).outputs[0]
    franse = b.math('MULTIPLY', b.math('SUBTRACT', b.rausch(38, 5, .65), .5), .9)
    for (x, y, z), r, farbe, staerke in flecken:
        d = rechne('LENGTH', rechne('DIVIDE', rechne('SUBTRACT', q, (abs(x), abs(y), z)), r), (0, 0, 0))
        c = b.misch(b.stufe(b.math('ADD', d, franse), 1.1, .55, 0, staerke), c, farbe)
    b.t.links.new(c, ziel)
    fig.t_haut.stoff = m


def kupfer(**k): return S.eisen(**{'farbe': '#a8623a', 'dunkel': '#4e2a1a', 'rost': .12, 'rauh': .36, **k})


# ---------------------------------------------------------------- Dinge, die sich nach der Welt ausrichten
def kraft_von(h, schluessel, grund):
    """Stärke einer Erscheinung aus der Haltung; beim Sterben erlischt sie."""
    return h.extra.get(schluessel, grund) * (1 - min(1., h.extra.get('fall', 0.) * 1.6))


def feuer(fig, zungen, stoff=None, name='feuer', schluessel='feuer', grund=1., saat=0, nu=9, nv=16, lehnen=7., flackern=.22):
    """Flammenzungen. zungen: [(knochen, ort in Ruhelage, höhe, breite, richtung vom Körper weg)]. h.extra[schluessel] regelt die Stärke."""
    rg = np.random.default_rng(saat)
    n = len(zungen)
    zufall = rg.uniform(0, TAU, (n, 4))
    neig = rg.uniform(-1, 1, (n, 2))
    T = np.linspace(0, 1, nv)
    W = np.linspace(0, TAU, nu, endpoint=False)
    netz, wt = LEER, []
    for i, (knochen, ort, *_) in enumerate(zungen):
        P = np.array([[(np.cos(a) * .5 + i * 3.1, np.sin(a) * .5, t) for t in T] for a in W])
        netz = netz + gitter(P, True)
        wt.append(fig.w_starr(nu * nv, knochen))
    netz.w = np.vstack(wt)
    dick = ((T + .04) ** .50) * (1 - T) ** 1.05 * 2.05
    dick[-1] = 0

    def schwung(ruhe, v, h, phase):
        ziel = np.zeros((n, nu, nv, 3))
        kraft = kraft_von(h, schluessel, grund)
        wind = h.extra.get('wind', 0.) * lehnen
        for i, (knochen, ort, hoch, breit, aus) in enumerate(zungen):
            a, b, c, d = zufall[i]
            A = fig.punkt(knochen, ort)
            aus_w = fig.R[knochen] @ norm(np.asarray(aus, float))
            L = hoch * kraft * (1 + flackern * np.sin(TAU * phase + a))
            B = breit * min(1.2, .35 + .65 * kraft) * (kraft > .02)
            welle = L * .13 * T ** 1.2
            x = welle * np.sin(TAU * (phase - T * .95) + b) + welle * .45 * np.sin(TAU * (phase - T * 2.1) + d) + neig[i, 0] * L * .14 * T
            y = welle * np.sin(TAU * (phase - T * .80) + c) + neig[i, 1] * L * .12 * T + wind * L * T ** 1.35
            mitte = A + aus_w * (L * .30 * np.sin(T * 1.9))[:, None] + np.stack([x, y, L * T * (1 - .25 * min(1, wind))], 1)
            r = (B * dick)[None, :]
            ziel[i, :, :, 0] = mitte[:, 0] + np.cos(W + d)[:, None] * r
            ziel[i, :, :, 1] = mitte[:, 1] + np.sin(W + d)[:, None] * r
            ziel[i, :, :, 2] = mitte[:, 2]
        return ziel.reshape(-1, 3) - v
    return fig.teil(name, netz, stoff or flamme(), schwung=schwung, kante=0)


def ballen(mitte_knochen, ort, r, n, hoch, breit, saat=0, unten=-.3):
    """Zungen rund um einen Punkt (Feuerball, brennende Hand, Fackel)."""
    rg = np.random.default_rng(saat)
    aus = []
    for d in R._verteilt(n):
        if d[2] < unten: continue
        aus.append((mitte_knochen, np.asarray(ort, float) + d * r, hoch * rg.uniform(.6, 1.15), breit * rg.uniform(.75, 1.2), d))
    return aus


def funken(fig, knochen, ort, n=14, weit=.3, hoch=.7, r=.008, stoff=None, name='funken', schluessel='feuer', grund=1., saat=0):
    """Aufsteigende Glutstückchen (läuft im Kreis)."""
    rg = np.random.default_rng(saat)
    g = stein(1., 3, .2, 6)
    m = len(g.v)
    start = rg.uniform(-1, 1, (n, 3)) * weit
    ab, gross, dreh_ = rg.uniform(0, 1, n), rg.uniform(.6, 1.4, n) * r, rg.uniform(0, TAU, n)
    netz = sum((g.verschoben(i, 0, 0) for i in range(n)), LEER)

    def schwung(ruhe, v, h, phase):
        A, k = fig.punkt(knochen, ort), kraft_von(h, schluessel, grund)
        wind = h.extra.get('wind', 0.) * 7
        ziel = []
        for i in range(n):
            t = (phase + ab[i]) % 1
            p = A + start[i] * (1, 1, .3) + np.array([np.sin(t * 5 + dreh_[i]) * .07, wind * t * hoch, t * hoch])
            ziel.append(p + g.v * gross[i] * (1 - t) ** .5 * (k > .05))
        return np.vstack(ziel) - v
    return fig.starr(name, netz, knochen, stoff or S.glut('#ff7a1e', '#ffd890', 9.), schwung=schwung)


def schwebend(fig, name, netz, stoff, knochen, ort, schluessel=None, grund=1., versatz=(0, 0, 0), dreh=None, **kw):
    """Netz (um den Ursprung gebaut) hängt mit seiner Mitte an einem Punkt, dreht sich aber nicht mit. h.extra[schluessel] regelt die Größe."""
    def schwung(ruhe, v, h, phase):
        k = kraft_von(h, schluessel, grund) if schluessel else 1.
        p = netz.v if dreh is None else netz.v @ dreh(phase, h).T
        return fig.punkt(knochen, ort) + np.asarray(versatz, float) + p * k - v
    return fig.starr(name, netz, knochen, stoff, schwung=schwung, **kw)


def blitze(fig, strecken, farbe='#e4ebff', hof='#6d8cff', name='blitz', schluessel='blitz', grund=1., saat=0, nv=23, takt=16, staerke=7.):
    """Zuckende Entladungen, jedes Bild eine neue Bahn. strecken: [(knochen, ort, knochen2, ort2, dicke, zacken, häufigkeit)].
    knochen2 = None: freies Ende (am ersten Knochen, zittert um das Dreifache der Zacken); 'welt': ort2 ist der Abstand vom Anfang in Weltrichtung."""
    n, nu = len(strecken), 5
    T = np.linspace(0, 1, nv)
    W = np.linspace(0, TAU, nu, endpoint=False)
    netz, wt = LEER, []
    for i, s in enumerate(strecken):
        netz = netz + gitter(np.array([[(np.cos(a) * .1 + i, np.sin(a) * .1, t) for t in T] for a in W]), True)
        wt.append(fig.w_starr(nu * nv, s[0]))
    netz.w = np.vstack(wt)

    def bahn(weite):
        def schwung(ruhe, v, h, phase):
            kraft = kraft_von(h, schluessel, grund)
            ziel = np.zeros((n, nu, nv, 3))
            for i, (ka, a, kb, b, dicke, zacken, oft) in enumerate(strecken):
                rg = np.random.default_rng(saat + i * 131 + int(phase * takt + .5) * 17)
                A = fig.punkt(ka, a)
                B = A + np.asarray(b, float) if kb == 'welt' else fig.punkt(kb or ka, b)
                an = rg.uniform() < oft * min(1.5, kraft) and kraft > .05
                if not kb: B = A + (B - A) * min(1.6, kraft) + rg.normal(size=3) * zacken * 3
                L = np.linalg.norm(B - A)
                aus = sum(np.stack([np.interp(T, np.linspace(0, 1, m), x) for x in rg.normal(size=(3, m)) * g], 1) for m, g in ((5, 1.), (10, .50), (nv, .20)))
                aus = aus * zacken * np.minimum(1, np.sin(np.pi * T) * 2.2)[:, None] * min(1., L / .3)
                bogen = rg.normal(size=3) * zacken * 1.6
                M = A + (B - A) * T[:, None] + aus + bogen * np.sin(np.pi * T)[:, None]
                z = norm(B - A + 1e-6)
                e1 = norm(np.cross(z, v3(.31, .82, .48)))
                e2 = np.cross(z, e1)
                r = dicke * weite * (1 - .55 * T) * (an * (.6 + .4 * min(1.5, kraft)))
                ziel[i] = M[None] + (np.cos(W)[:, None, None] * e1 + np.sin(W)[:, None, None] * e2) * r[None, :, None]
            return ziel.reshape(-1, 3) - v
        return schwung
    fig.teil(name, netz, S.glut(farbe, '#ffffff', staerke), schwung=bahn(1.), kante=0)
    return fig.teil(name + '_hof', netz.kopie(), schein(hof, 1.8, .30), schwung=bahn(5.5), kante=0)


# ---------------------------------------------------------------- Eis
@S._merk
def gletschereis(farbe='#9dbccb', tief='#2b5268', schnee=.6):
    """Trübes Eis in Kristallen: Schlieren statt Zellen, ausgeblichene Kanten, Reif auf den oberen Flächen."""
    b = S.Bau('gletschereis')
    p = b.ort()
    n = b.rausch(5, 5, .6, 1.2)
    fein = b.rausch(38, 4, .65)
    c = b.misch(b.stufe(n, .36, .66), farbe, tief)
    c = b.misch(b.math('MULTIPLY', b.kante(.012), .75), c, '#e6f1f5')
    oben = b.n('ShaderNodeSeparateXYZ', {0: b.n('ShaderNodeNewGeometry').outputs['Normal']}).outputs[2]
    reif = b.math('MULTIPLY', b.stufe(b.math('ADD', oben, b.math('MULTIPLY', b.math('SUBTRACT', fein, .5), 1.5)), .45, 1.), schnee)
    c = b.misch(reif, c, '#e2eaee')
    c = b.misch(b.stufe(b.hoehlung(.08), .8, .2, 0, .7), c, '#122a38')
    return b.fertig(c, b.math('ADD', .16, b.math('MULTIPLY', reif, .6)), relief=b.math('ADD', n, b.math('MULTIPLY', fein, .3)), relief_staerke=.35, relief_weit=.015, haut=.2, glanz=.4)


def kristall(l=.3, r=.04, saat=0, schief=.25):
    """Sechseckiger Kristall, Fuß im Ursprung, Spitze nach oben, unregelmäßig gewachsen (glatt=False verwenden)."""
    rg = np.random.default_rng(saat)
    w = np.linspace(0, TAU, 6, endpoint=False) + rg.uniform(-.22, .22, 6)
    k = rg.uniform(.72, 1.15, 6)
    spitze = rg.uniform(.62, .80, 6)
    kipp = rg.uniform(-schief, schief, 2) * r
    P = np.zeros((6, 4, 3))
    for i in range(6):
        c, s = np.cos(w[i]) * r * k[i], np.sin(w[i]) * r * k[i]
        P[i] = [(c * .8, s * .8, 0), (c, s, l * .22), (c * .82, s * .82, l * spitze[i]), (kipp[0], kipp[1], l)]
    return gitter(P, True, False, True)


def kristallbusch(n=7, l=.3, r=.045, spreiz=40, saat=0):
    """Gewachsene Kristallgruppe um die z-Achse, der größte in der Mitte."""
    rg = np.random.default_rng(saat)
    N = kristall(l, r, saat)
    for i in range(n - 1):
        k = rg.uniform(.38, .78)
        N = N + kristall(l * k, r * (.55 + .5 * k), saat + i + 1).gedreht('x', rg.uniform(.45, 1.) * spreiz).gedreht('z', i * 360 / (n - 1) + rg.uniform(-20, 20))
    return N


def zapfen(punkte, laenge=.10, r=.012, saat=0):
    """Eiszapfen, die von Punkten nach unten hängen."""
    rg = np.random.default_rng(saat)
    N = LEER
    for p in punkte:
        l = laenge * rg.uniform(.45, 1.2)
        q = r * rg.uniform(.7, 1.2)
        N = N + drehteil([(.001, -l), (q * .35, -l * .62), (q * .7, -l * .25), (q, 0), (.001, q * .6)], 7, deckel=False).verschoben(*p)
    return N


# ---------------------------------------------------------------- Schädel, Horn, Pelz
def schaedel():
    """Menschenschädel als (Oberschädel, Unterkiefer): Höhe 1, Mitte im Ursprung, Blick nach -y. Kiefergelenk bei KIEFERGELENK."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    d = np.load(HIER + '/basis/schaedel.npz')
    n = Netz((d['v'].astype(float) - (0, .045, .041)) / .214, [tuple(int(i) for i in t if i >= 0) for t in d['f']])
    e = n.kanten()
    _, art = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(n.v), len(n.v))))
    zahl = np.bincount(art)
    hoehe = np.bincount(art, n.v[:, 2]) / zahl
    unten = (hoehe < -.32) & (zahl > 1)
    return n.teil(~unten[art]), n.teil(unten[art])


KIEFERGELENK = (0, .0, -.10)


def tierschaedel(laenge=.34):
    """Schädel eines Hirsches: Schnauze nach -y, Mitte des Hirnschädels im Ursprung. → (Knochen, Zähne, Augenhöhlen)"""
    def fn(p):
        q = p.copy()
        q[:, 0] = np.abs(q[:, 0])
        d = sdf_kugel(q, (0, .06, .02), (.150, .20, .135))
        d = weich(d, sdf_kapsel(q, (0, -.05, .015), (0, -.74, -.12), .118, .050), .09)
        d = weich(d, sdf_kapsel(q, (.045, -.42, -.11), (.030, -.80, -.17), .040, .030), .04)
        d = weich(d, sdf_kapsel(q, (.135, .02, .045), (.120, -.16, .055), .040, .035), .04)
        d = weich(d, sdf_kapsel(q, (.150, .02, -.06), (.100, -.34, -.07), .022, .030), .03)
        d = weich_weg(d, sdf_kugel(q, (.150, -.085, .005), (.060, .070, .058)), .02)
        d = weich_weg(d, sdf_kugel(q, (.022, -.70, -.055), (.030, .13, .045)), .02)
        return weich_weg(d, sdf_kugel(q, (0, -.35, -.24), (.055, .40, .10)), .03)
    k = laenge / 1.05
    knochen = sdf_netz(fn, (-.28, -.92, -.30), (.28, .34, .24), .019, 1).skaliert(k)
    zaehne = sum((kasten(.022, .045, .05, .008).verschoben(g * (.052 - .012 * i / 5), -.26 - .058 * i, -.185 - .006 * i) for g in (1, -1) for i in range(6)), LEER).skaliert(k)
    hoehlen = (kugel(.045, 10, 8, (.112, -.085, .005)) + kugel(.045, 10, 8, (-.112, -.085, .005))).skaliert(k)
    return knochen, zaehne, hoehlen


def geweih(laenge=.5, r=.018, enden=4, saat=0, auslage=.5):
    """Rechte und linke Geweihstange (Rosenstock im Ursprung ±x), nach außen, oben und vorn geschwungen."""
    rg = np.random.default_rng(saat)
    N = LEER
    for g in (1, -1):
        stange = kurve([(0, 0, 0), (g * auslage * .45, .10, .28), (g * auslage * .95, .10, .62), (g * auslage * .85, -.10, 1.)], 26) * laenge
        stange += np.cumsum(rg.normal(size=stange.shape) * .004 * laenge, 0)
        N = N + rohr(stange, [r * 1.35, r, r * .85, r * .6, r * .12], 9)
        for i in range(enden):
            j = int(3 + (i + .4) * 18 / enden)
            d = norm(v3(g * (.25 - .1 * i) + rg.normal() * .12, -.85 + .22 * i, .55 + .12 * i))
            l = laenge * (.36 - .035 * i) * rg.uniform(.8, 1.15)
            p = stange[j]
            N = N + rohr([p, p + d * l * .5 + (0, 0, -.02 * laenge), p + d * l + (0, 0, .10 * laenge)], [r * .85, r * .6, r * .06], 7, 9)
        N = N + ring(r * 1.45, r * .5, 12, 6).verschoben(0, 0, r)
    return N


def baender(wurzeln, richtung, laenge, dicke, ringe=5, krause=.2, schwer=.4, saat=0, klumpen=0, zug=.65):
    """Haare als flache, spitz zulaufende Bänder (sparsamer als Schläuche). klumpen: Zahl der Büschel, zu deren Spitzen sich die Haare neigen (zug 0..1)."""
    rg = np.random.default_rng(saat)
    n = len(wurzeln)
    L = laenge * rg.uniform(.65, 1.2, n)
    t = np.linspace(0, 1, ringe)[None, :, None]
    d = norm(richtung + rg.normal(size=(n, 3)) * krause * .5)
    P = wurzeln[:, None] + d[:, None] * L[:, None, None] * t * (1 - .35 * t * schwer)
    P = P + v3(0, 0, -1) * L[:, None, None] * t ** 1.8 * schwer * .75
    P = P + rg.normal(size=(n, 1, 3)) * krause * L[:, None, None] * .30 * np.sin(t * np.pi * 1.5)
    if klumpen:
        from scipy.spatial import cKDTree
        mitten = rg.choice(n, min(klumpen, n), replace=False)
        nah = mitten[cKDTree(wurzeln[mitten]).query(wurzeln)[1]]
        P = P + (P[nah, -1:] - P[:, -1:]) * t ** 1.6 * zug * rg.uniform(.6, 1.1, (n, 1, 1))
    T = norm(np.gradient(P, axis=1))
    quer = norm(np.cross(T, norm(rg.normal(size=(n, 1, 3)))))
    r = dicke * rg.uniform(.7, 1.25, (n, 1, 1)) * (1 - t ** 2.2 * .94)
    V = np.stack([P - quer * r, P + quer * r], 2)
    b = (np.arange(n)[:, None] * ringe * 2 + np.arange(ringe - 1)[None] * 2).ravel()
    return Netz(V.reshape(-1, 3), np.stack([b, b + 1, b + 3, b + 2], 1))


def pelz(fig, netz, stoff, laenge=.06, dicke=.004, zahl=1500, richtung=(0, 0, -1), stehen=.55, krause=.3, saat=0, name='pelz', wo=None, anliegend=False, schwer=.4, innen=False, klumpen=None):
    """Zottelhaare auf einem Kleidungsstück (Netz mit Gewichten; bei verdickten Schalen zählt die Außenseite); anliegend: gekämmt statt struppig, innen: das Netz zeigt mit den Normalen nach innen (Kapuze)."""
    rg = np.random.default_rng(saat)
    halb = len(netz.v) // 2
    a = netz.normalen()[:halb] * (-1 if innen else 1)
    dichte = np.ones(halb) if wo is None else np.clip(np.asarray(wo(netz.v[:halb]), float), 0, 1)
    i = rg.choice(halb, zahl, p=dichte / dichte.sum())
    f = fig.h / 1.8
    d = np.tile(norm(np.asarray(richtung, float)), (zahl, 1))
    if anliegend: d = norm(d - a[i] * (d * a[i]).sum(1, keepdims=True))
    N = baender(netz.v[i] + rg.normal(size=(zahl, 3)) * .006 * f, norm(a[i] * stehen + d), laenge * f, dicke * f, 4, krause, schwer, saat, zahl // 9 if klumpen is None else klumpen)
    N.w = np.repeat(netz.w[i], 8, 0)
    return fig.teil(name, N, stoff, kante=0)


def nur_sichtbar(fig, *knochen, ab_elle=1.):
    """Haut nur dort behalten, wo sie zu sehen ist (Kopf, Hals, Hände, dazu knochen; ab_elle: ab welchem Anteil der Unterarm bloß liegt).
    Spart Punkte, und unter der Kleidung kann nichts Nacktes hervorstoßen."""
    frei = fig.g('kopf', 'kiefer', 'hals', *knochen) > .02
    for q in 'LR': frei |= (fig.g(*[f'{k}.{q}' for k in ('hand', 'fingA', 'fingB', 'fingC', 'daumA', 'daumB')]) > .02) | ((fig.g('uarm.' + q) > .3) & (fig.laengs('uarm.' + q) > ab_elle))
    fig.t_haut.netz = fig.koerper.teil(frei)


def kopflage(fig):
    """Punkte des Körpers in halben Kopfgrößen um die Kopfmitte (wie in gesicht.py) und die Maske 'gehört zum Kopf'."""
    m, h = kopfmass(fig)
    return (fig.koerper.v - m) / h, fig.g('kopf', 'kiefer') > .5


def schopf(fig, stoff, wo, laenge, dicke, zahl, richtung, schwer=.1, krause=.2, streben=.35, saat=0, name='schopf', klumpen=0, haengt=False):
    """Haar oder Bart in Büscheln. wo(q) → Maske über Kopfpunkte q (halbe Kopfgrößen), richtung: Strich, streben: Anteil der Hautnormalen, haengt: liegt unten auf der Brust auf."""
    q, kopf = kopflage(fig)
    rg = np.random.default_rng(saat)
    i = rg.choice(np.where(wo(q) & kopf)[0], zahl)
    f = fig.h / 1.8
    d = norm(fig.koerper.normalen()[i] * streben + norm(np.asarray(richtung, float)))
    N = baender(fig.koerper.v[i] + rg.normal(size=(zahl, 3)) * .004 * f, d, laenge * f, dicke * f, 7, krause, schwer, saat, klumpen or zahl // 14)
    m, h = kopfmass(fig)
    t = np.clip((m[2] - 1.1 * h[2] - N.v[:, 2]) / (.18 * f), 0, 1) * .7 * haengt
    N.w = np.zeros((len(N.v), len(NAMEN)), np.float32)
    N.w[:, IX['kopf']], N.w[:, IX['brust']] = 1 - t, t
    return fig.teil(name, N, stoff, kante=0)


BART = lambda q: (q[:, 2] < -.50) & (q[:, 1] < .05) & (q[:, 2] > -1.30) & ~((np.abs(q[:, 0]) < .26) & (q[:, 2] > -.66) & (q[:, 1] < -.6))
SCHNAUZ = lambda q: (q[:, 2] > -.48) & (q[:, 2] < -.30) & (np.abs(q[:, 0]) < .40) & (q[:, 1] < -.55)
BRAUEN = lambda q: (np.abs(q[:, 0]) < .70) & (np.abs(q[:, 0]) > .12) & (q[:, 2] > .19) & (q[:, 2] < .31) & (q[:, 1] < -.55)


def haarkappe(fig, stoff, ansatz=.50):
    """Eng anliegendes Haar über dem Schädel mit spitzem Ansatz in der Stirnmitte; Gesicht und Ohren bleiben frei."""
    q, kopf = kopflage(fig)
    x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]
    wo = kopf & ((z > ansatz - .12 * x + .10 * np.exp(-((x - .30) / .16) ** 2)) | (y > .02) & (z > -.55)) & ~((x > .82) & (z < .02) & (y < .35))
    return fig.teil('haarkappe', fig.huelle(wo, .014, .010, 3), stoff, fein=1)


def zum_knoten(fig, stoff, ziel=(0, .80, .66), zahl=90, ansatz=.46, dicke=.0050, saat=0):
    """Vom Haaransatz straff über den Schädel zum Knoten gekämmte Strähnen. ziel, ansatz: in halben Kopfgrößen."""
    rg = np.random.default_rng(saat)
    m, h = kopfmass(fig)
    T = np.linspace(0, 1, 12)[:, None]
    netz = LEER
    for w in np.radians(np.linspace(-135, 135, zahl) + rg.normal(size=zahl) * 1.2):
        a = v3(np.sin(w), -np.cos(w), ansatz + .10 * np.exp(-((abs(w) - .3) / .16) ** 2) - .30 * abs(w) / 2)
        P = norm(norm(a) * (1 - T) + norm(np.asarray(ziel, float)) * T)
        P = m + P * h * (1.10 + .012 * rg.uniform(-1, 1)) + (0, .035 * h[1], 0)
        netz = netz + rohr(P, dicke * fig.h / 1.8 * np.interp(T[:, 0], [0, .1, 1], [.4, 1, .8]) * rg.uniform(.8, 1.3), 5, deckel=False)
    return fig.starr('gekaemmt', netz, 'kopf', stoff, kante=0)


def langhaar(fig, stoff, zahl=260, tief=.55, dicke=.009, scheitel=38, saat=0, straehnig=.5, name='langhaar', vorn=.30):
    """Langes, schwer fallendes Haar: vom Scheitel eng am Schädel herab, hinten über den Rücken, seitlich vor die Schultern. Das Gesicht bleibt frei.
    tief: Höhe der Spitzen (Anteil der Körpergröße), scheitel: Grad links und rechts der Nase, die frei bleiben, vorn: Anteil der Strähnen vor den Schultern."""
    rg = np.random.default_rng(saat)
    m, h = kopfmass(fig)
    f = fig.h / 1.8
    schulter = fig.G['oarm.L'][0][2] + .045 * f
    T = np.linspace(0, 1, 14)
    netz, gw = LEER, []
    for i in range(zahl):
        seite = 1 if i % 2 else -1
        nach_vorn = rg.uniform() < vorn
        w = np.radians(rg.uniform(scheitel, 95) if nach_vorn else rg.uniform(80, 180)) * seite
        s, c = np.sin(w), -np.cos(w)
        lage = rg.uniform(.98, 1.16)
        start = m + h * (s * .30 * rg.uniform(.2, 1), c * .35 + .12, .985)
        oben = m + h * (s * 1.02 * lage, c * .98 * lage + .04, .42)
        ohr = m + h * (s * 1.10 * lage, max(c, -.42) * 1.04 * lage + .06, -.35)
        ende = fig.z(tief) + rg.uniform(-.07, .10) * f * (1.6 if nach_vorn else 1)
        if nach_vorn:
            x = seite * rg.uniform(.085, .165)
            a, b = v3(x, -.105, 0) * f, v3(x * .95, -.185, 0) * f
        else:
            x = np.sin(w) * rg.uniform(.10, .19)
            a, b = v3(x, .125 + .02 * rg.uniform(), 0) * f, v3(x * 1.15, .175 + .04 * rg.uniform(), 0) * f
        a[2], b[2] = schulter + rg.uniform(-.02, .02) * f, ende
        P = kurve([start, oben, ohr, a, (a + b) / 2 + rg.normal(size=3) * (.012, .008, 0) * f, b], 14)
        P += np.cumsum(rg.normal(size=(14, 3)) * .0035 * f * straehnig, 0)
        r = dicke * f * rg.uniform(.6, 1.3) * np.clip(np.interp(T, [0, .15, .8, 1], [.6, 1, .8, .12]), 0, 1)
        netz = netz + rohr(P, r, 4, deckel=False)
        gw.append(np.tile(glattstufe(schulter - .02 * f, m[2] - .7 * h[2], P[:, 2]), 4))
    k = np.concatenate(gw)
    netz.w = np.zeros((len(k), len(NAMEN)), np.float32)
    netz.w[:, IX['kopf']], netz.w[:, IX['brust']] = k, 1 - k
    return fig.teil(name, netz, stoff, kante=0)


def fledermaeuse(fig, stoff, knochen='brust', n=3, kreis=.55, hoch=.35, spanne=.30, name='fledermaus', saat=0, schluessel='schwarm'):
    """Kleine Schar, die um die Figur kreist: in einem Umlauf der Bewegung rückt jede auf den Platz der nächsten vor."""
    rg = np.random.default_rng(saat)
    rumpf = kugel((.10, .19, .10), 10, 7) + kugel((.085, .085, .085), 9, 6, (0, -.20, .04))
    ohren = sum((rohr([(g * .04, -.19, .10), (g * .065, -.18, .22)], [.035, .002], 5) for g in (1, -1)), LEER)
    fluegel = LEER
    for g in (1, -1):
        vorn = kurve([(g * .06, -.06, 0), (g * .38, -.20, .0), (g * .70, -.12, .0), (g * 1.0, .14, .0)], 13)
        hinten = np.array([(g * (.06 + .94 * u), .20 - .02 * u + .16 * abs(np.sin(u * np.pi * 3)) * (1 - u * .6) * -1 + .10 * (1 - u), 0) for u in np.linspace(0, 1, 13)])
        P = np.stack([vorn, vorn * .5 + hinten * .5, hinten], 1)
        fl = gitter(P if g < 0 else P[::-1]).verdickt(.012)
        fluegel = fluegel + fl + rohr(vorn, [.030, .022, .012, .004], 5)
    tier = (rumpf + ohren + fluegel).skaliert(spanne / 2)
    m = len(tier.v)
    netz = sum((tier.verschoben(0, 0, i) for i in range(n)), LEER)
    hub = rg.uniform(0, TAU)

    def schwung(ruhe, v, h, phase):
        weit = h.extra.get(schluessel, 1.)
        vor = h.extra.get('stoss', 0.)
        sinkt = h.extra.get('fall', 0.)
        A = fig.punkt(knochen, fig.G[knochen][1])
        ziel = []
        for i in range(n):
            w = TAU * (phase + i) / n + 2.4
            p = tier.v.copy()
            schlag = np.sin(TAU * (phase * 2 + i * .37))
            p[:, 2] += np.abs(p[:, 0]) * schlag * .75
            p = p @ rot('x', 14).T @ rot('y', 16).T @ rot('z', np.degrees(w) + 180).T
            ort = v3(np.cos(w) * kreis * weit, np.sin(w) * kreis * weit * .9 - vor, hoch * (.55 + .65 * np.sin(w * 2 + hub)) + .06 * schlag)
            ziel.append(A * (1, 1, 1 - sinkt * .2) + ort * (1 + sinkt * .8) + p * (1 - sinkt) ** .5)
        return np.vstack(ziel) - v
    return fig.starr(name, netz, knochen, stoff, schwung=schwung, kante=0)


# ---------------------------------------------------------------- Kulissen, die brennen oder blitzen (für Kartenbilder)
def feuerstelle(n=9, hoch=.9, breit=.16, weit=.25, saat=0, stoff=None):
    """Freies Feuer als 'Figur' für eine Kartenszene."""
    w = Wesen([('huefte', None, (0, 0, 0), (0, 0, .1))])
    rg = np.random.default_rng(saat)
    w.h = hoch
    zungen = [('huefte', (rg.normal() * weit, rg.normal() * weit * .6, -.05), hoch * rg.uniform(.45, 1.1), breit * rg.uniform(.7, 1.3), (rg.normal(), rg.normal(), 1.)) for _ in range(n)]
    feuer(w, zungen, stoff, saat=saat)
    funken(w, 'huefte', (0, 0, hoch * .4), 16, weit * 1.6, hoch * 1.3, .010, saat=saat)
    return w


def blitzschlag(von, nach, dicke=.02, zacken=.16, aeste=4, saat=0):
    """Großer Blitz aus dem Himmel als 'Figur' für eine Kartenszene."""
    w = Wesen([('huefte', None, (0, 0, 0), (0, 0, .1))])
    rg = np.random.default_rng(saat)
    von, nach = np.asarray(von, float), np.asarray(nach, float)
    strecken = [('huefte', von, 'huefte', nach, dicke, zacken, 9.)]
    for i in range(aeste):
        a = von + (nach - von) * rg.uniform(.15, .75)
        strecken.append(('huefte', a, 'huefte', a + (nach - von) * rg.uniform(.15, .35) + rg.normal(size=3) * .5 * np.linalg.norm(nach - von) * .3, dicke * .45, zacken * .6, 9.))
    blitze(w, strecken, saat=saat, nv=19)
    return w


# ---------------------------------------------------------------- Schädelgeister (Glutling, Frostling, Funkling)
def schaedelwesen(knochen, zaehne_unten=None, gross=.80, mitte=.54, hoehe=1.35, wuchs=(1., 1., 1.), extra=()):
    """Schwebender Schädel als Wesen in Spielmaß: Knochen 'huefte' (Wurzel), 'kopf', 'kiefer'. → (Wesen, Oberschädel, Unterkiefer, Lage(p) für Orte in Schädelhöhen)"""
    k = np.array(wuchs) * gross
    lage = lambda p: np.asarray(p, float) * k + (0, 0, mitte)
    g = lage(KIEFERGELENK)
    w = Wesen([('huefte', None, (0, 0, mitte), (0, 0, mitte + .3)), ('kopf', 'huefte', (0, 0, mitte), (0, 0, mitte + .4)), ('kiefer', 'kopf', tuple(g), tuple(lage((0, -.40, -.45)))), *extra])
    w.h = hoehe
    oben, unten = schaedel()
    oben, unten = (n.skaliert(*k).verschoben(0, 0, mitte) for n in (oben, unten))
    w.starr('schaedel', oben, 'kopf', knochen)
    w.starr('kiefer', unten, 'kiefer', zaehne_unten or knochen)
    return w, oben, unten, lage


def umfang(netz, winkel, z, breit=.04):
    """Radius eines Netzes je Winkel (0 = vorn) auf Höhe z (Zahl oder je Winkel)."""
    a = np.degrees(np.arctan2(netz.v[:, 0], -netz.v[:, 1]))
    r = np.hypot(netz.v[:, 0], netz.v[:, 1])
    z = np.broadcast_to(np.asarray(z, float), len(winkel))
    aus = []
    for t, zz in zip(np.degrees(winkel), z):
        m = (np.abs((a - t + 180) % 360 - 180) < 9) & (np.abs(netz.v[:, 2] - zz) < breit)
        aus.append(r[m].max() if m.any() else np.nan)
    aus = np.array(aus)
    aus = np.where(np.isnan(aus), np.nanmean(aus), aus)
    return np.convolve(np.r_[aus[-2:], aus, aus[:2]], np.ones(5) / 5, 'valid')


def stirnband(netz, z, breite, neig=0., ab=.02, falten=.012, saat=0, nu=60, nv=7, dicke=.012):
    """Gewickeltes Tuch um einen Schädel: z = Höhe, neig = Schräge nach vorn unten (+)."""
    rg = np.random.default_rng(saat)
    W = np.linspace(0, TAU, nu, endpoint=False)
    ph = rg.uniform(0, TAU, 3)
    P = np.zeros((nu, nv, 3))
    for j, t in enumerate(np.linspace(-.5, .5, nv)):
        zz = z + t * breite * (1 + .18 * np.sin(W * 3 + ph[0])) - neig * np.cos(W)
        r = umfang(netz, W, zz) + ab + falten * np.sin(t * 17 + W * 2 + ph[1]) - (abs(t) > .45) * ab * .5
        P[:, j] = np.stack([np.sin(W) * r, -np.cos(W) * r, zz], 1)
    n = gitter(P, True)
    n.f = [q[::-1] for q in n.f]
    return n.verdickt(dicke)


def zipfelband(ort, richtung, laenge, breite, nu=5, nv=14, dicke=.010, saat=0, zacken=.05):
    """Loses Stoffende ab einem Knoten: läuft in eine Richtung aus und hängt durch; ausgefranst."""
    rg = np.random.default_rng(saat)
    d = norm(np.asarray(richtung, float))
    q = norm(np.cross(d, v3(.3, .1, 1)))
    P = np.zeros((nu, nv, 3))
    for i, u in enumerate(np.linspace(-.5, .5, nu)):
        ende = 1 + rg.uniform(-1, 1) * zacken * 2
        for j, t in enumerate(np.linspace(0, 1, nv)):
            b = breite * (.45 + .75 * t ** .6) * (1 - .35 * t ** 4)
            P[i, j] = np.asarray(ort) + d * laenge * t * ende + q * u * b + v3(0, 0, -.30 * laenge * t * t) + np.cross(d, q) * .03 * np.sin(t * 7 + u * 4 + saat)
    return gitter(P).verdickt(dicke)


def flatterband(staerke=.07, zug=1.2, richtung=(0, 1, .25)):
    """Schwung für lose Stoffenden an einem Wesen: flattert vom Ansatz weg, der Fahrtwind (extra 'wind') hebt an."""
    d = np.asarray(richtung, float)

    def fn(ruhe, v, h, phase):
        ansatz = ruhe[ruhe[:, 1].argmin()]
        t = np.clip(np.linalg.norm(ruhe - ansatz, axis=1) / .55, 0, 1) ** 1.3
        welle = staerke * np.sin(TAU * phase - t * 4.5 + ansatz[0] * 9)
        w = h.extra.get('wind', 0.) * zug * (1 - h.extra.get('fall', 0.))
        return t[:, None] * (d * w + np.stack([welle, 0 * welle, welle * .6], 1))
    return fn


def haube_um(netz, mitte, unten, grad=(0, 360), ab=.02, nu=56, nv=14, kegel=9., glatt=2):
    """Schale, die sich über einen Schädel legt: Strahlen von mitte aus, vom Rand (unten: Höhenwinkel in Grad, Zahl oder fn(Winkel)) bis zum Scheitel.
    → Punkte (nu, nv, 3); Winkel 0 = vorn. Für Kappen, Reifen und Bänder, die satt anliegen sollen."""
    mitte = np.asarray(mitte, float)
    q = netz.v - mitte
    L = np.linalg.norm(q, axis=1)
    e = q / L[:, None]
    voll = grad[1] - grad[0] >= 360
    W = np.radians(np.linspace(*grad, nu, endpoint=not voll))
    P = np.zeros((nu, nv, 3))
    for i, w in enumerate(W):
        u0 = unten(w) if callable(unten) else unten
        for j, h in enumerate(np.radians(np.linspace(u0, 88, nv))):
            d = v3(np.sin(w) * np.cos(h), -np.cos(w) * np.cos(h), np.sin(h))
            nah = e @ d > np.cos(np.radians(kegel))
            P[i, j] = d * (L[nah].max() if nah.any() else L.mean())
    r = np.linalg.norm(P, axis=2)
    for _ in range(glatt):
        r[:, 1:-1] = (r[:, :-2] + 2 * r[:, 1:-1] + r[:, 2:]) / 4
        r = (np.roll(r, 1, 0) + 2 * r + np.roll(r, -1, 0)) / 4 if voll else r
    return mitte + P / np.linalg.norm(P, axis=2, keepdims=True) * (r + ab)[..., None]


def fallenlassen(fig, waffe, q, richtung, weg=(0, 0), ab=.10, bis=.62):
    """Beim Sterben gleitet die Waffe (Liste von Teilen, z. B. fig.teile[n:]) aus der Hand und liegt am Ende flach. richtung: wohin der Stiel am Boden zeigt (Welt), weg: Versatz zur Hand."""
    ziel = norm(np.asarray([*richtung[:2], 0.], float))

    def los(alt):
        def schwung(ruhe, v, h, phase):
            d = alt(ruhe, v, h, phase) if alt else np.zeros_like(v)
            s = float(glattstufe(ab, bis, h.extra.get('fall', 0.)))
            if s <= 0: return d
            c, M = fig.griff(q)
            stiel_ = M[:, 2]
            dreh = ausrichten(stiel_, norm(stiel_ * (1 - s) + ziel * s + 1e-4))
            ort = c + v3(weg[0] * s, weg[1] * s, (.05 * fig.h / 1.8 - c[2]) * s)
            return (v + d - c) @ dreh.T + ort - v
        return schwung
    for T in waffe: T.schwung = los(T.schwung)


def ueber_den_schenkeln(fig, **abstand):
    """Röcke legen sich über gehobene Schenkel, statt sich durchstechen zu lassen. abstand: Namensanfang der Teile = Luft über der Hose (Meter)."""
    f = fig.h / 1.8

    def gehoben(alt, luft):
        def schwung(ruhe, v, h, phase):
            weg = alt(ruhe, v, h, phase) if alt else np.zeros_like(v)
            for k in ('oschenkel.L', 'oschenkel.R'):
                a, b = (fig.punkt(k, p) for p in fig.G[k])
                achse = b - a
                P = v + weg
                t = np.clip((P - a) @ achse / (achse @ achse), 0, 1)
                c = a + t[:, None] * achse
                r = (np.interp(t, [0, .4, 1], [.130, .112, .086]) + luft) * f
                d = np.linalg.norm(P - c, axis=1)
                innen = (d < r) & (t > .08) & (t < 1)
                e = norm(achse)
                hoch = v3(0, 0, 1) + e * -e[2]       # die obere Seite des Schenkels
                u = norm((P - c)[innen] / np.maximum(d[innen], 1e-4)[:, None] + 1.6 * hoch)
                weg[innen] += c[innen] + u * r[innen, None] - P[innen]
            return weg
        return schwung
    for T in fig.teile:
        for name, luft in abstand.items():
            if T.name.startswith(name): T.schwung = gehoben(T.schwung, luft)
    return fig


def bodenhaftung(fig, saum=.02, schlaff=(), dick=.16):
    """Ganz am Ende aufrufen: nichts taucht in den Boden. Säume liegen auf, ein fallengelassener Stab liegt flach. schlaff: Teile (Namensanfang), die
    über dem Liegenden in sich zusammenfallen, dick: Höhe der Füße dabei (Rückenlage .16, Bauchlage mit angewinkelten Knien .32).
    """
    def fest(alt, sinkt):
        def schwung(ruhe, v, h, phase):
            weg = alt(ruhe, v, h, phase) if alt else np.zeros_like(v)
            z = (v + weg)[:, 2]
            if sinkt and h.extra.get('fall', 0.) > .4:
                hoch = np.interp(ruhe[:, 2] / fig.h, [0, .6, .85], [dick, dick + .12, .65]) * fig.h / 1.8
                weg[:, 2] -= np.maximum(z - hoch, 0) * .75 * glattstufe(.4, 1., h.extra['fall'])
                z = (v + weg)[:, 2]
            unten = z < saum
            weg[unten, 2] = saum * np.exp((z[unten] - saum) / .22) - v[unten, 2]
            return weg
        return schwung
    for T in fig.teile: T.schwung = fest(T.schwung, T.name.startswith(tuple(schlaff)))
    return fig


def absetzen(w, h, hoehe=0.):
    """Schiebt die Haltung so, dass der tiefste feste Punkt auf hoehe liegt (Boden = 0)."""
    R_, t = w.stell(h)
    tief = min((np.einsum('nk,kij,nj->ni', T.netz.w, R_, T.netz.v) + T.netz.w @ t)[:, 2].min() for T in w.teile if not T.schwung)
    h.ort = h.ort + np.array([0, 0, hoehe - tief])
    return h
