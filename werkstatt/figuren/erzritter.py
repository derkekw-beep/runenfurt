"""Schwarzer Ritter: Hüne in schwarzem Plattenpanzer, gehörnter geschlossener Helm mit glimmendem Sehschlitz,
zerfetzter Umhang, Zweihänder auf der Schulter."""
from kit import *
from figuren.teile_a import *


def helmwand(winkel, z, k=1.):
    """Punkte auf der Helmwand (Einheitskopf) beim Winkel in Grad (0 = vorn) und der Höhe z."""
    w, z = np.broadcast_arrays(np.radians(np.asarray(winkel, float)), np.asarray(z, float))
    r = np.interp(z, [-1.25, -1.1, -.1, .35], [.92, 1.02, 1.10, 1.05]) * k
    return schnabel(np.stack([np.sin(w) * r, -np.cos(w) * r, z], -1).reshape(-1, 3))


def schnabel(v):
    """Zieht das Visier zu einem stumpfen Schnabel nach vorn."""
    r = v.copy()
    weit = .34 * np.exp(-((v[:, 2] + .42) / .48) ** 2) + .05
    r[:, 1] -= np.clip(-v[:, 1], 0, 1.2) * np.exp(-(v[:, 0] / .42) ** 2) * weit
    return r


def hoernerhelm():
    """Geschlossener Hörnerhelm im Einheitskopf: Schnabelvisier, schräge Sehschlitze, ein Horn abgebrochen."""
    dunkel, zier, schwarz = S.schwarzstahl(rost=.35), S.bronze(farbe='#5e4a34', dunkel='#241a12'), S.glatt('#050505', .9)
    profil = [(.92, -1.28), (1.02, -1.12), (1.09, -.55), (1.10, -.1), (1.05, .35), (.94, .70), (.66, .98), (.30, 1.12), (0, 1.16)]
    schale = drehteil(profil, 48, deckel=False).verdickt(.06).verformt(schnabel)
    w = np.linspace(6, 54, 13)
    s = w / 54
    schlitz, lider = [], []
    for g in (1, -1):
        schlitz.append(gitter(np.stack([helmwand(g * w, .02 + .16 * s ** .8 + d * (1 - .35 * s), 1.015) for d in (.070, -.055)], 1)))
        lider.append(rohr(helmwand(g * w, .115 + .17 * s ** .8, 1.03), [.065, .055, .03], 7))
        lider.append(rohr(helmwand(g * w, -.085 + .12 * s, 1.02), [.045, .035, .02], 6))
    kamm = [helmwand(0, z, 1.02)[0] for z in np.linspace(-1.2, .34, 9)] + [(0, -.80, .86), (0, -.35, 1.16), (0, .2, 1.20), (0, .8, .88),
        (0, 1.08, .3)]
    luft = [kasten(.045, .12, .20, .015).verschoben(helmwand(g * a, z)[0]) for g in (1, -1) for a,
            z in ((17, -.52), (26, -.50), (35, -.48), (22, -.80), (31, -.78))]
    hoerner = horn([(.80, .05, .48), (1.50, .10, .60), (2.25, .0, 1.10), (2.60, -.12, 1.95), (2.42, -.25, 2.80)], [.29, .28, .23, .15, .01])
    hoerner = hoerner + horn([(-.80, .05, .48), (-1.50, .10, .60), (-2.25, .0, 1.10), (-2.58, -.10, 1.80)], [.29, .28, .23, .17])
    fassung = [ring(.27, .07, 20, 7).gedreht('y', g * 80).verschoben(g * .98, .06, .44) for g in (1, -1)]
    return [('helm', schale, dunkel), ('schlitz', summe(schlitz), S.glut('#c0330c', '#ff8a3a', 3.2)),
            ('lider', summe(lider) + rohr(kamm, [.05, .07, .05, .05, .04], 7), dunkel), ('luft', summe(luft), schwarz),
            ('hoerner', hoerner, S.knochen('#5a4a38', '#2c2118', '#120c08')), ('fassung', summe(fassung), zier)]


def bidenhaender():
    """Zweihänder mit lederumwickelter Fehlschärfe und Parierhaken; Griff im Ursprung."""
    eis, zier, leder = S.eisen(farbe='#6f7276', dunkel='#2c2d30', rost=.5), S.schwarzstahl(rost=.4), S.leder('#2a1c14')
    haken = umriss([(-.055, 0), (.055, 0), (.12, .085), (.05, .055), (-.05, .055), (-.12, .085)], .016, .005)
    riemen = summe(ring(.040, .006, 14, 5).skaliert(1, .5, 1).verschoben(0, 0, z) for z in np.linspace(.17, .38, 9))
    parier = rohr([(-.24, 0, .20), (-.12, 0, .145), (0, 0, .15), (.12, 0, .145), (.24, 0, .20)], [.012, .017, .024, .017, .012], 8, 18)
    parier = parier + kugel(.024, 10, 7, (.24, 0, .20)) + kugel(.024, 10, 7, (-.24, 0, .20))
    knauf = drehteil([(0, -.05), (.030, -.045), (.044, 0), (.030, .035), (.018, .045)], 12).verschoben(0, 0, -.40)
    return [('klinge', klinge(1.42, .118, .020, .12, 18, verjuengung=.86, hohl=.5).verschoben(0, 0, .15), eis),
            ('haken', haken.verschoben(0, 0, .40), eis), ('fehlschaerfe', kasten(.075, .030, .24, .008).verschoben(0, 0, .27) + riemen,
                                                          leder),
            ('parier', parier, zier), ('griff', zylinder((0, 0, -.36), (0, 0, .14), .018, .020, 10) + R.wickel(-.34, .12, .019, 20), leder),
            ('knauf', knauf, zier)]


def dornen(fig, stoff):
    """Drei Eisendornen auf jeder Schulter."""
    f = fig.h / 1.8
    for q, g in (('L', 1), ('R', -1)):
        s, alle = fig.G['oarm.' + q][0], []
        for ort, weg in (((.035, -.10, .135), (.05, -.08, .10)), ((.060, 0, .165), (.09, 0, .12)), ((.035, .10, .14), (.05, .08, .10))):
            p, a = s + v3(*ort) * (g * f, f, f), v3(*weg) * (g * f, f, f)
            alle.append(rohr([p, p + a * .5, p + a], [.030, .018, .001], 8))
        fig.starr('dorn' + q, summe(alle), {'oarm.' + q: .75, 'schluessel.' + q: .25}, stoff)


def bau():
    fig = Mensch('mann', hoehe=1.9, masse={
        'kopf': 1.02, 'hals': (.75, 1.2), 'schluessel': (1.28, 1.25), 'oarm': (.98, 1.35), 'uarm': (.98, 1.35), 'hand': 1.28,
        'brust': (1.02, 1.28, 1.25), 'bauch': (.95, 1.2, 1.15), 'huefte': (1., 1.15), 'oschenkel': (.88, 1.25), 'uschenkel': (.90, 1.30),
        'fuss': 1.3})
    st, kt, stoff = S.schwarzstahl(rost=.3), S.kette('#3a3b3e'), S.tuch(team='haupt')
    zier, f = S.bronze(farbe='#5e4a34', dunkel='#241a12'), fig.h / 1.8
    # Panzer von innen nach außen (der Körper darunter ist nirgends zu sehen und fehlt)
    hemd(fig, kt, .014, 1.95, .42, .02)
    hose(fig, kt, .012, 1.9)
    stiefel(fig, st, .30, .020, spitz=.02)
    kuerass(fig, st, .036, .030, .30)
    halsberge(fig, st, .125, .13, .165, .06)
    reifen(fig, st, .605, .47, 4, .07, ab=.040, beine=.35, nu=60, name='bauchreifen')
    for g in (1, -1):
        reifen(fig, st, .50, .325, 4, .045, (min(g * 14, g * 88), max(g * 14, g * 88)), .070, .92, 20, f'beintasche{g}', zier)
    schienen(fig, st, ('oschenkel', 'uschenkel'), .024, .10, .92)
    schienen(fig, st, ('oarm', 'uarm'), .024, .15, .90)
    buckel(fig, st, 'knie', .076, .062)
    buckel(fig, st, 'ellbogen', .062, .055)
    handschuh(fig, st, .12, .010)
    stulpen(fig, st, .056, .095, .17)
    schulterplatte(fig, st, .178, 4, hoch=.035)
    dornen(fig, st)
    m, h = kopfmass(fig)
    trage(fig, 'kopf', hoernerhelm(), m, h * 1.20)
    # Tuch in Teamfarbe
    mantel(fig, stoff, .85, .045, .50, 1.02, .16, .085, .034, (.42, .18), .05, 3, falten=7, ftiefe=.035, zipfel=.20)
    schurz = fig.rock(.60, .20, weite=.15, falten=5, ab=.060, bogen=(-20, 20), nu=20, nv=20, zipfel=.10)
    fig.teil('schurz', zerfetzt(schurz, fig.z(.35), 1, .12), stoff, schwung=faellt(fig, .03, .045))
    fig.teil('gurt', fig.guertel(.605, .06, .016, ab=.055), S.leder('#241812'))
    trage(fig, 'huefte', [('schnalle', kasten(.10, .03, .085, .012), zier)], vorn(fig, .605, .075), f)
    gib(fig, 'R', bidenhaender(), 1.12, dreh=50)
    ruhe = Haltung().rumpf(5, dreh=-6).kopf(-1, dreh=6).bein('L', vor=12, knie=14, seit=11, ein=-14).bein('R', vor=-10, knie=12, seit=11,
        ein=-20)
    ruhe.greif('R', (.06, -.50, -.40), (.16, .50, .85)).arm('L', vor=8, seit=26, beuge=34).faust('R').faust('L', .7, .7)
    gang = A.hinken(ruhe, schritt=20, heben=24, wiegen=6, dreh=9, vorlage=6, arme=14)
    tod = sterben(fig, ruhe, 'vorn', ((.55, -.55, -.10), (.35, -1, 0)))
    return Einheit(fig, 3.3, satz(ruhe, gang, A.zweihand(ruhe), tod, (4, 8, 4, 6, 6)), schritt=.42, ppu=48)
