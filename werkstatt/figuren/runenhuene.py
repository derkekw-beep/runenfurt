"""Runenriesin: hochgewachsene, grauhaarige Hünin mit Tätowierungen, einem Runenstein auf der Rückentrage und einem mannslangen Steinmeißel, den sie beidhändig ins Mauerwerk treibt."""
from kit import *
from figuren.teile_g import *


def zopf(punkte, r, n=70, windungen=9):
    """Dreisträhnig geflochtener Zopf entlang einer Kurve."""
    P = kurve(punkte, n)
    t = np.linspace(0, 1, n)
    T = norm(np.gradient(P, axis=0))
    q = norm(np.cross(T, np.tile([0., 1., 0.], (n, 1))))
    d = np.cross(T, q)
    dick = r * np.interp(t, [0, .1, .85, .93, 1], [.8, 1, .72, .5, .75])
    r_ = leer()
    for k in range(3):
        f = TAU * (windungen * t + k / 3)
        r_ = r_ + rohr(P + q * (np.sin(f) * dick * .62)[:, None] + d * (np.sin(2 * f) * dick * .36)[:, None], dick * .58, 6)
    return r_


def meissel(gr):
    """Schwerer Steinmeißel: Eisenstange mit breiter Schneide unten (−z) und Schlagkopf oben. Griffpunkt im Ursprung."""
    stange = rohr([(0, 0, z) for z in np.linspace(-.62, .78, 9)], .027, 8)
    klinge_ = gitter(np.array([[(x * b, y * d, z) for x, y in ((1, 0), (.8, 1), (0, 1.15), (-.8, 1), (-1, 0), (-.8, -1), (0, -1.15), (.8, -1))] for z, b, d in ((-.55, .034, .034), (-.64, .052, .045), (-.78, .082, .040), (-.96, .120, .026), (-1.03, .128, .004))]).transpose(1, 0, 2), True, False, True)
    kopf = drehteil([(.030, .74), (.066, .77), (.070, .92), (.078, .97), (.060, 1.0), (0, 1.0)], 10)
    ringe = summe(ring(.030, .010, 14, 6, 1.6).verschoben(0, 0, z) for z in (-.52, .30, .70))
    return [('stange', stange, S.schwarzstahl(rost=.5)), ('schneide', klinge_, S.eisen(rost=.4)), ('kopf', kopf + ringe, S.eisen(rost=.8, dunkel='#403c39')), ('wickel', R.wickel(-.12, .14, .030, 13) + R.wickel(.36, .60, .030, 12), gr)]


def bau():
    fig = Mensch('frau', hoehe=1.8, haut=S.haut('#a3866c', '#8c5f4c', '#574437', .45, .55, falten=.5), formen=formen(Gesicht().kantig(.9).nase(.25, .1, .2).wangen(.6, .8).braue(.7, .5).mund(-.3, -.2, 2.1).kinn(.3, .3)),
                 masse={'huefte': (1., 1.18, 1.2), 'bauch': (1., 1.22, 1.22), 'brust': (1.06, 1.3, 1.2), 'hals': (1.1, 1.3), 'kopf': .92, 'schluessel': (1.35, 1.35), 'oarm': (1.10, 1.6), 'uarm': (1.10, 1.6), 'hand': 1.55,
                        'oschenkel': (1.08, 1.25), 'uschenkel': (1.08, 1.3), 'fuss': 1.35})
    finger_eng(fig)
    f, v = fig.h / 1.8, fig.koerper.v / fig.h
    fig.teil('augen', fig.augen, S.auge('#7f93a0', '#c0b8a8'))
    wolle, leder, dunkel = S.tuch('#4a4038', '#211b17', boden=.2), S.leder('#5a4029', '#24170d'), S.leder('#2c2019', '#120c08')
    team, licht = S.tuch(team='haupt'), S.glut('#6a5ca8', '#a99fd0', 1.0, 4.)
    # Kleid, Mieder, Überrock in Teamfarbe, Fellkragen
    hose(fig, S.tuch('#38302a', '#191410'), .014, 1.8)
    hemd(fig, wolle, .022, .30, .47, .02, 12)
    fig.teil('robe', fig.rock(.62, .05, weite=.15, falten=9, tiefe=.024, zipfel=.06, ab=.030, nu=80, nv=18, beine=.95), wolle, schwung=wehe(.03))
    fig.teil('ueberrock', fig.rock(.62, .16, weite=.15, falten=8, tiefe=.024, zipfel=.10, bogen=(28, 332), ab=.050, nu=72, nv=16, beine=.95), team, schwung=wehe(.035))
    mieder = (fig.g('bauch', 'brust', 'huefte') > .5) & (v[:, 2] > .585) & (v[:, 2] < .775)
    fig.teil('mieder', fig.huelle(mieder, .040, .014, 24), leder, fein=1)
    fig.teil('gurt', fig.guertel(.605, .065, .018, ab=.062), dunkel)
    stiefel(fig, leder, .6, .02)
    schultern = (fig.g('brust', 'schluessel.L', 'schluessel.R', 'oarm.L', 'oarm.R', 'hals') > .5) & (v[:, 2] > .775) & (v[:, 2] < fig.G['hals'][0][2] / fig.h) & (fig.laengs('oarm.L') < .30) & (fig.laengs('oarm.R') < .30)
    kragen = fig.huelle(schultern, .040, .02, 14)
    fell = S.fell('#55493c', '#96876e', '#1c1610')
    fig.teil('kragen', kragen, fell)
    fig.teil('kragenfell', pelz(kragen, .085 * f, .0065 * f, 800, (0, .1, -1), .35, None, 3, .3), fell, kante=0)
    # Tätowierungen: Bänder und Runen auf den Armen, Strich im Gesicht
    tinte = S.glatt('#20283a', .7)
    for q, g in (('L', 1), ('R', -1)):
        for k, lagen in (('oarm.', ((.52, .56), (.60, .615), (.88, .92))), ('uarm.', ((.16, .19), (.23, .31), (.70, .73)))):
            t = fig.laengs(k + q)
            for j, (von, bis) in enumerate(lagen):
                m = (fig.g(k + q) > .5) & (t > von - .035) & (t < bis + .035)
                fig.teil(f'band{k}{q}{j}', fig.huelle(m, .0022, .001, 0), tinte)
        for k, (kn, t) in enumerate((('oarm.', .74), ('uarm.', .50))):
            a, b = fig.G[kn + q]
            aus = norm(v3(g, -.55, .1))
            ax = norm(b - a)
            aus = norm(aus - ax * (aus @ ax))
            c = a + (b - a) * t
            nah = fig.koerper.v[fig.g(kn + q) > .5]
            dist = ((nah - c) @ aus)[np.linalg.norm(np.cross(nah - c, aus), axis=1) < .03 * f].max()
            M = np.stack([np.cross(-aus, -ax), -aus, -ax], 1)
            fig.starr(f'rune{kn}{q}', rune(k * 3 + (q == 'R'), .055 * f, .20, .012 * f).matrix(M, c + aus * dist), kn + q, licht)
    m, h = kopfmass(fig)
    haut_z = lambda x, z: m[1] + (fig.koerper.v[np.argmin(np.abs(fig.koerper.v[:, 0] - (m[0] + x * h[0])) + np.abs(fig.koerper.v[:, 2] - (m[2] + z * h[2])) + 9 * (fig.koerper.v[:, 1] > m[1])), 1] - m[1])
    striche = summe(kasten(.010, .006, .016).verschoben(m[0] + x * h[0], haut_z(x, z) - .001, m[2] + z * h[2]) for x in (-.10, .10) for z in (-1.0, -.92, -.84)) + summe(kasten(.012, .006, .020).verschoben(m[0] + x * h[0], haut_z(x, .45) - .001, m[2] + .45 * h[2]) for x in (-.16, 0, .16))
    fig.starr('gesichtsstriche', striche, 'kopf', tinte)
    # Haar: straff zurück, zwei schwere Zöpfe über der Brust
    grau = S.haar('#6d665c', '#b8b0a0')
    haarboden(fig, S.haar('#4c463e', '#7d7568'), -.45, .50, .018)
    haare(fig, grau, .13, .0045, 420, 'hinten', 'kopf', krause=.12, schwer=1.2)
    for q, g in (('L', 1), ('R', -1)):
        P = [(g * .070, .03, m[2] - .10 * h[2]), (g * .120, .01, m[2] - 1.3 * h[2]), (g * .165, -.150, .79 * fig.h), (g * .130, -.245, .69 * fig.h), (g * .125, -.235, .57 * fig.h)]
        z = zopf([np.array(p) * (f, f, 1) for p in P], .036 * f)
        w = fig.w_starr(len(z.v), 'brust')
        u = glattstufe(.80 * fig.h, m[2] - .5 * h[2], z.v[:, 2])
        w[:, IX['brust']], w[:, IX['kopf']] = 1 - u, u
        z.w = w
        fig.teil('zopf.' + q, z, grau)
        fig.starr('spange.' + q, ring(.028, .012, 14, 6, 1.6).verschoben(g * .126, -.238, .61 * fig.h), 'brust', S.bronze())
    # Runenstein auf der Rückentrage
    hinten = fig.koerper.v[(np.abs(v[:, 2] - .72) < .03) & (fig.g('brust', 'bauch') > .5), 1].max()
    stein_ = block(.40, .17, .86, 5, .06, .20, 11).verformt(lambda p: p * np.stack([1 - .22 * np.clip(p[:, 2] / .43, 0, 1) ** 2, 1 + 0 * p[:, 0], 1 + 0 * p[:, 0]], 1))
    fels = S.fels('#6d6a66', '#33312e', .25, 1.6)
    ort, kipp = np.array([.02, hinten + .150, .80 * fig.h]), rot('y', 7) @ rot('x', -6)
    runen = summe(rune(i, .085, .17, .03).gedreht('z', 180).verschoben(x, .088, z) for i, (x, z) in enumerate(((-.08, .20), (.085, .16), (-.085, -.03), (.08, -.07), (0, -.27))))
    gestell = summe(rohr([(x, -.105, -.52), (x, -.10, .42)], .020, 7) for x in (-.15, .15)) + summe(rohr([(-.21, -.10, z), (.21, -.10, z)], .017, 7) for z in (-.48, -.05, .30))
    seil = summe(ring(1, .055, 30, 6).skaliert(.225, .125, .22).gedreht('y', w).verschoben(0, -.01, z) for z, w in ((-.17, 3), (.09, -4), (.12, -2)))
    trage(fig, 'brust', [('runenstein', stein_, fels), ('steinrunen', runen, licht), ('gestell', gestell, S.holz('#4d3724')), ('seil', seil, S.tuch('#8a7650', '#453620'))], ort, f, kipp)
    for q, g in (('L', 1), ('R', -1)):
        rumpf = (fig.g('bauch', 'brust', 'schluessel.' + q) > .5) & (np.abs(v[:, 0] - g * .066) < .020) & (v[:, 2] > .62)
        fig.teil('traggurt.' + q, fig.huelle(rumpf, .064, .012, 8), dunkel, fein=1)
    # kleine Runensteine am Gürtel
    for i, (x, y) in enumerate(((.185, -.10), (-.17, -.13), (-.225, .0))):
        k = block(.085, .045, .12, 20 + i, .05, .2, 6) + rohr([(0, 0, .05), (0, .005, .13)], .006, 5)
        trage(fig, 'huefte', [(f'guertelstein{i}', k, fels), (f'guertelrune{i}', rune(i + 4, .036, .2, .012).verschoben(0, -.024, 0), licht)], v3(x * 1.05, y * 1.15, .545 * fig.h / f) * f, f, rot('z', np.degrees(np.arctan2(x, -y))))
    gib_fest(fig, 'R', meissel(dunkel), 1.05)

    ruhe = Haltung().rumpf(2, dreh=-8).kopf(-2, dreh=6).bein('L', vor=10, knie=8, seit=7).bein('R', vor=-6, knie=6, seit=8, ein=-15).faust('R')
    geballt(ruhe, 'L')
    fig.stell(ruhe)
    fass_an(fig, ruhe, 'R', (-.50, -.28, 1.09 * f), (-.04, -.05, 1), pol=(1, .5, -.6))
    fass_an(fig, ruhe, 'L', (.40, -.10, .82 * f), (.05, -.95, .2), pol=(1, .6, -.2))
    hoch = Haltung(ruhe).rumpf(-16, dreh=-20).kopf(12, dreh=14).bein('L', vor=20, knie=16, seit=8).bein('R', vor=-18, knie=20, seit=9, ein=-20)
    fig.stell(hoch)
    fass_an(fig, hoch, 'R', fig.P['oarm.R'] + v3(.14, -.26, .40) * f, (.10, .42, .9), pol=(1, .2, -.1)).mitgreifen('L', .27).faust('L')
    stoss = Haltung(ruhe).rumpf(34, dreh=14).kopf(-18, dreh=-8).bein('L', vor=32, knie=34, seit=8).bein('R', vor=-26, knie=24, seit=9, ein=-20)
    fig.stell(stoss)
    fass_an(fig, stoss, 'R', (-.14, -.64, .96 * f), (-.10, .74, .66), pol=(1, .2, .1)).mitgreifen('L', .27).faust('L')
    hoch_frei, stoss_frei = (freihaendig(fig, h, 'L', (.7, .2, -1)) for h in (hoch, stoss))
    zu, weg = A.folge((0, hoch), (.36, stoss), (.60, stoss)), A.folge((.60, stoss_frei), (1, misch(stoss_frei, ruhe, .7)))
    schlag = A.folge((0, ruhe), (1, hoch_frei)), lambda t: zu(t) if t < .60 else weg(t)
    return Einheit(fig, 3.4, satz(ruhe, A.gehen(ruhe, 28, 36, vorlage=4, dreh=6, wiegen=3, seit=6, beuge=8, rahmen=.10), schlag, aufliegen(fig, A.fallen(ruhe, 'vorn'), fuesse=55)), schritt=.52, ppu=48)
