"""Stachelriese: Hüne in schwarzem, über und über mit Eisendornen besetztem Plattenpanzer, der Kopf tief zwischen den Schultern. Rammt mit der linken Schulter."""
from kit import *
from figuren.teile_g import *


def helm_teile():
    """Schwerer Stechhelm (Einheitskopf): vorgewölbtes Kinn, schmaler Schlitz, Dornenkranz."""
    def vor(v):
        r = v.copy()
        vorn = np.clip(-v[:, 1], 0, None)
        r[:, 1] -= vorn * (.32 * glattstufe(.25, -.35, v[:, 2]) - .10 * glattstufe(-.7, -1.1, v[:, 2]))
        r[:, 0] *= 1 - .20 * vorn * glattstufe(.1, -.6, v[:, 2])
        return r
    topf = drehteil([(1.16, -1.25), (1.18, -1.05), (1.16, -.4), (1.12, .10), (1.04, .48), (.84, .80), (.50, .99), (0, 1.05)], 36, deckel=False).verdickt(.07).verformt(vor)
    schlitz = gitter(np.array([[(np.sin(a) * 1.14, -np.cos(a) * 1.15, z) for z in (.05, .16)] for a in np.radians(np.linspace(-62, 62, 16))])).verdickt(.03)
    lippe = rohr([(np.sin(a) * 1.18, -np.cos(a) * 1.24, .03) for a in np.radians(np.linspace(-72, 72, 14))], .055, 7)
    grat = rohr([(0, -1.16, .20), (0, -.92, .66), (0, -.3, 1.06), (0, .5, .98), (0, 1.10, .30)], .07, 7, 18)
    kranz = summe(richte(dorn(.62 + .16 * (i % 2), .085, i), (np.sin(a) * 1.04, -np.cos(a) * 1.04, .42), (np.sin(a) * .85, -np.cos(a) * .85, 1.)) for i, a in enumerate(np.radians(np.arange(20, 360, 40))))
    band = ring(1.10, .06, 36, 7, 1.7).verschoben(0, 0, .40)
    return topf, schlitz, lippe + grat + band, kranz


def bau():
    fig = Mensch('mann', hoehe=1.8, masse={'huefte': (1., 1.35, 1.45), 'bauch': (1., 1.5, 1.6), 'brust': (1.08, 1.62, 1.7), 'hals': (.35, 1.8), 'kopf': (.92, .96, 1.), 'schluessel': (1.55, 1.7), 'oarm': (1.08, 1.75), 'uarm': (1.12, 1.95), 'hand': 1.8,
                                                'oschenkel': (.72, 1.6), 'uschenkel': (.72, 1.75), 'fuss': (1.35, 1.6)})
    finger_eng(fig)
    f, v = fig.h / 1.8, fig.koerper.v / fig.h
    schwarz = S.schwarzstahl(farbe='#4b4a49', dunkel='#211f1e', rost=1.1, rauh=.62, kante=.6)
    kante, stachel, kette = S.eisen(rost=.9, dunkel='#47433f'), S.eisen('#8d8f92', '#4a4a4c', rost=.55), S.kette('#5a5c60')
    hemd(fig, kette, .018, 1.95, .42, .03, 7)
    hose(fig, kette, .016, 1.95)
    stiefel(fig, schwarz, .30, .022, breit=1.15)
    handschuh(fig, schwarz, .12, .016)
    brustplatte(fig, schwarz, .046, True, 26)
    schienen(fig, schwarz, ('uarm',), .034, .10, .95)
    schienen(fig, schwarz, ('uschenkel',), .036, .04, .86)
    schienen(fig, schwarz, ('oschenkel',), .036, .26, .80)
    # Waffenrock in Teamfarbe, Plattengurt
    tuch = S.tuch(team='haupt')
    for name, bogen in (('rock_v', (-42, 42)), ('rock_h', (138, 222))):
        fig.teil(name, fig.rock(.56, .20, weite=.10, falten=7, zipfel=.13, bogen=bogen, nu=30, nv=16, ab=.060), tuch, schwung=wehe(.03))
    for i, z in enumerate((.595, .635, .675)):
        fig.teil(f'geschuebe{i}', fig.guertel(z, .082, .016, ab=.050 + .003 * i), schwarz)
    fig.teil('gurt', fig.guertel(.555, .10, .026, ab=.062), kante)
    for q, g in (('L', 1), ('R', -1)):
        hoch, tief = fig.G['oschenkel.' + q]
        tasche = drehteil([(.18, -.24), (.17, -.12), (.14, 0)], 24, 170, False).gedreht('z', -85 if g > 0 else 95).verdickt(-.014)
        fig.starr('beintasche.' + q, tasche.skaliert(1.15 * f, 1.0 * f, f).verschoben(hoch[0] + g * .075 * f, 0, hoch[2] + .03 * f), {'huefte': .5, 'oschenkel.' + q: .5}, schwarz)
    # Schulterberge in Teamfarbe
    lack = S.teammetall()
    for q, g in (('L', 1), ('R', -1)):
        S0 = fig.G['oarm.' + q][0] + v3(g * .03, .0, .03) * f
        gw = {'oarm.' + q: .6, 'schluessel.' + q: .4}
        for i, (r, tz) in enumerate(((.215, 0.), (.19, -.085), (.165, -.16))):
            n = drehteil([(1.02, -.38), (1.05, -.28), (1.0, .02), (.82, .52), (.48, .85), (0, .98)], 26, deckel=False).verdickt(.08).skaliert(r * f, r * 1.15 * f, r * .95 * f)
            fig.starr(f'schulter{i}.{q}', n.matrix(ausrichten((0, 0, 1), v3(g * (.62 + .2 * i), 0, .8 - .25 * i)), S0 + v3(g * .035 * i, 0, tz) * f), gw if i == 0 else 'oarm.' + q, lack if i == 0 else schwarz)
        dornen = [richte(dorn(l * f, .030 * f, k), S0 + norm(np.array(d)) * (g, 1, 1) * .185 * f, np.array(d) * (g, 1, 1)) for k, (l, d) in enumerate(((.34, (.55, 0, 1)), (.26, (1, -.55, .75)), (.26, (1, .55, .75)), (.24, (.15, -.75, 1)), (.24, (.15, .75, 1)), (.24, (1.2, 0, .25))))]
        fig.starr('schulterdornen.' + q, summe(dornen), gw, stachel)
    # Dornen auf Rücken, Brust, Armen, Beinen
    rumpf = fig.g('bauch', 'brust') > .8
    a = fig.koerper.normalen()
    stellen = [(rumpf & (a[:, 1] > .5) & (v[:, 2] > .60) & (v[:, 2] < .82), 13, .125, .29, .030, (0, .4, .55)), (rumpf & (a[:, 1] < -.5) & (v[:, 2] > .60) & (v[:, 2] < .79), 9, .125, .13, .024, (0, 0, .1)),
               *[((fig.g('uarm.' + q) > .7) & (fig.laengs('uarm.' + q) > .2) & (fig.laengs('uarm.' + q) < .85) & (a[:, 0] * g > .1), 5, .085, .17, .022, (0, 0, .5)) for q, g in (('L', 1), ('R', -1))],
               *[((fig.g('uschenkel.' + q) > .7) & (fig.laengs('uschenkel.' + q) < .65) & (a[:, 1] < .2) & (a[:, 0] * g > -.3), 4, .10, .13, .022, (0, 0, .3)) for q, g in (('L', 1), ('R', -1))]]
    alle = []
    for k, (m, n, ab, l, r, auf) in enumerate(stellen):
        alle += [aufsetzen(richte(dorn(l * f, r * f, 10 * k + j), p + b * .038 * f, b + np.array(auf)), w) for j, (p, b, w) in enumerate(besatz(fig, m, n, ab * f, 3 + k))]
    fig.teil('dornen', sum(alle[1:], alle[0]), stachel)
    for q in 'LR':
        knie = fig.G['uschenkel.' + q][0] + v3(0, -.095, .01) * f
        fig.starr('kniekachel.' + q, kugel((.085 * f, .06 * f, .09 * f), 16, 10, knie), {'uschenkel.' + q: .6, 'oschenkel.' + q: .4}, kante)
        fig.starr('kniedorn.' + q, richte(dorn(.20 * f, .030 * f), knie - v3(0, .04, 0) * f, (0, -1, .35)), {'uschenkel.' + q: .6, 'oschenkel.' + q: .4}, stachel)
        c, b = fig.G['hand.' + q]
        faust_ = summe(richte(dorn(.11 * f, .018 * f, j), c + (b - c) * .75 + v3(0, (j - 1) * .035, 0) * f, (1 if q == 'L' else -1, 0, 0)) for j in range(3))
        fig.starr('faustdorn.' + q, faust_, 'hand.' + q, stachel)
    m, h = kopfmass(fig)
    topf, schlitz, zier, kranz = helm_teile()
    trage(fig, 'kopf', [('helm', topf, schwarz), ('schlitz', schlitz, S.glatt('#040303', .9)), ('zier', zier, kante), ('kranz', kranz, stachel)], m - v3(0, .01, .01) * f, tuple(h * 1.30))

    ruhe = Haltung().rumpf(20, dreh=8).kopf(-16, dreh=-8).bein('L', vor=20, knie=24, seit=13, ein=-8).bein('R', vor=-8, knie=20, seit=14, ein=-14)
    geballt(geballt(ruhe, 'L'), 'R')
    beide(fig, ruhe, (.60, -.24, .72), (-.35, -.9, .2), (1, .7, .1))
    gespannt = Haltung(ruhe).rumpf(14, dreh=46).kopf(-8, dreh=-44).bein('L', vor=6, knie=44, seit=14).bein('R', vor=-14, knie=50, seit=16, ein=-24)
    gespannt.greif('L', (.18, .12, -.62), (-.3, -.9, .3), pol=(1, .5, .2)).greif('R', (.30, -.40, -.10), (-.4, -.5, .8), pol=(1, .6, 0))
    gespannt.wurzel(0, .14, 0)
    ramme = Haltung(ruhe).rumpf(44, dreh=-54).kopf(-30, dreh=46).bein('L', vor=58, knie=56, seit=12).bein('R', vor=-38, knie=16, seit=14, ein=-20)
    fig.stell(ramme)
    fass_an(fig, ramme, 'L', fig.P['oarm.L'] + v3(-.34, .06, -.30) * f, (-.8, -.2, .5), pol=(.3, -1, .2))
    fass_an(fig, ramme, 'R', fig.P['oarm.R'] + v3(-.20, .42, -.42) * f, (0, -.8, -.3), pol=(1, .3, .3))
    ramme.wurzel(0, -.34, 0)
    schlag = A.folge((0, ruhe), (1, gespannt)), A.folge((0, gespannt), (.38, ramme), (.62, ramme), (1, misch(ramme, ruhe, .7)))
    gang = A.gehen(ruhe, 22, 30, vorlage=5, dreh=9, wiegen=9, seit=13, beuge=16, rahmen=.12, wind=.02)
    return Einheit(fig, 3.4, satz(ruhe, gang, schlag, aufliegen(fig, A.fallen(ruhe, 'knie'), fuesse=55), atmen=2.), schritt=.40, ppu=48)
