"""Elfenschützin: hochgewachsene strenge Waldelfe, beinblasse Blattrüstung über langem geschlitztem Rock, geschwungener Langbogen."""
from .teile_c import *


def blatt(b, h, dick=.010, bauch=.35):
    """Blattförmige Platte mit Mittelrippe: Stiel im Ursprung, Spitze bei -z, Außenseite -y."""
    t = np.linspace(0, 1, 11)
    r = b / 2 * np.sin(np.pi * np.clip(t * .86 + .14, 0, 1)) ** .8 * (1 - .25 * t)
    r[-1] = .001
    x = np.linspace(-1, 1, 9)
    P = np.array([[(xx * rr, bauch * (xx * rr) ** 2 / b * 2.2 - .10 * np.sin(np.pi * tt * .9) * h * .5 - .012 * np.exp(-(xx / .16) ** 2), -tt * h) for tt, rr in zip(t, r)] for xx in x])
    return gitter(P).verdickt(-dick)


def kranz(fig, stoff, hoehe, n, b, h, ab, winkel=(0, 360), knochen='huefte', kipp=10, versatz=0., name='blaetter'):
    """Reihe hängender Blattplatten um die Hüfte."""
    netz = LEER
    for i in range(n):
        w = winkel[0] + (winkel[1] - winkel[0]) * (i + .5 + versatz) / n
        netz = netz + blatt(b, h * (1 + .08 * (-1) ** i)).gedreht('x', -kipp).matrix(rot('z', w), koerperpunkt(fig, w, hoehe, ab))
    netz.w = fig._rockgewicht(netz.v, fig.z(hoehe), fig.z(hoehe) - h, .55)
    fig.teil(name, netz, stoff)


def glatte_brust(netz, f):
    """Zieht die Vorderseite des Harnischs zu einer ruhigen, durchgehend gewölbten Schale auf."""
    from scipy.ndimage import gaussian_filter
    from scipy.interpolate import RegularGridInterpolator
    v = netz.v
    achse = v3(0, v[:, 1].mean(), 0)
    winkel, r = np.arctan2(v[:, 0], -(v[:, 1] - achse[1])), np.hypot(v[:, 0], v[:, 1] - achse[1])
    A_, Z = np.radians(np.linspace(-110, 110, 45)), np.linspace(v[:, 2].min(), v[:, 2].max(), 32)
    ri = np.stack([np.sin(A_), -np.cos(A_)], 1)
    R_ = np.array([huellradius((v - achse)[np.abs(v[:, 2] - z) < .022 * f, :2], ri) for z in Z])
    R_ = gaussian_filter(R_, (2.6, 2.), mode='nearest')
    soll = RegularGridInterpolator((Z, A_), R_, bounds_error=False, fill_value=None)(np.stack([v[:, 2], np.clip(winkel, A_[0], A_[-1])], 1))
    halb = len(v) // 2      # erst alle Punkte der einen Seite des Blechs, dann dieselben der anderen
    r_aussen = np.tile(np.maximum(r[:halb], r[halb:]), 2)
    k = glattstufe(95, 60, np.abs(np.degrees(winkel))) * glattstufe(Z[-1] - .01 * f, Z[-1] - .07 * f, v[:, 2])
    schub = np.maximum(soll - r_aussen, -.015 * f) * k
    netz.v = v + schub[:, None] * np.stack([np.sin(winkel), -np.cos(winkel), 0 * r], 1)


def bau():
    gesicht = Gesicht(elfengesicht()).braue(.25, .8).wangen(.35, .3).mund(-.1, -.2, .7).kinn(.12, -.2).ohren(.95, .60, .60)
    fig = Mensch('frau', hoehe=1.84, haut=S.haut('#cdb8a4', '#b18c7a', '#7a6152', fleck=.12, falten=.05, dreck=.35), formen=gesicht,
                 masse={'kopf': (1.12, 1.08), 'hals': (1.18, .95), 'hand': 1.22, 'oarm': (1.02, .98), 'uarm': (1.02, 1.0), 'brust': (1.02, .98, .96), 'bauch': (1.04, .96), 'schluessel': (1.06, 1.0), 'oschenkel': (.98, 1.0), 'uschenkel': (1.0, 1.06), 'fuss': 1.08})
    nur_haut(fig, *KOPF, *HAENDE)
    fig.teil('augen', fig.augen, S.auge('#46604e', '#cfc8b8'))
    m, h = kopfmass(fig)
    asche = S.haar('#8c8270', '#cfc4aa')
    brauen(fig, S.haar('#5e5444', '#857a64'), .15, .13)
    langhaar(fig, asche, .58, 430, .0082)
    for g in (1, -1):
        z = zopf([m + h * (g * .78, -.42, .45), m + h * (g * 1.12, -.30, -.40), m + h * (g * 1.05, -.62, -1.35), m + h * (g * 1.0, -.95, -2.5)], .021, 54, 7)
        z.w = fig.w_starr(len(z.v), 'kopf')
        u = glattstufe(m[2] - .9 * h[2], m[2] - 1.8 * h[2], z.v[:, 2])
        z.w[:, IX['kopf']], z.w[:, IX['brust']] = 1 - u, u
        fig.teil(f'zopf{g}', z, asche)
    bein_ = S.eisen('#dcdacb', '#9a9888', rost=.08, rauh=.40)
    silber = S.eisen('#b9bcc0', '#6a6d72', rost=.08)
    reif = ring(1.05, .030, 44, 6, 1.6).skaliert(1, 1.02, 1) + blatt(.34, .52, .03).gedreht('x', 180).verschoben(0, -1.04, -.02) + sum((blatt(.20, .34, .03).gedreht('x', 180).verschoben(0, -1.04, 0).gedreht('z', g * 30) for g in (1, -1)), LEER)
    trage(fig, 'kopf', [('stirnreif', reif, silber)], m + h * (0, 0, .42), h * 1.03)

    # Unterkleid, enge Beinlinge, Beinschienen
    dunkel = S.tuch('#3c4438', '#1f251e')
    hemd(fig, dunkel, .014, 1.95, .50, .035)
    hose(fig, S.leder('#4a4234', '#2a251c'), .012, 1.6)
    stiefel(fig, S.leder('#5a4c38', '#2f271b', boden=.08), .62, .016, spitz=.02)
    schienen(fig, bein_, ('uschenkel',), .034, .02, .80)
    schienen(fig, bein_, ('uarm',), .026, .16, .92)

    # Geschlitzter Rock in Teamfarbe, Harnisch und Blattschurz darüber
    team = S.tuch(team='haupt')
    for name, bogen in (('rock', (-50, 50)), ('rock_h', (118, 242))): fig.teil(name, fig.rock(.615, .075, weite=.17, falten=6, ab=.038, bogen=bogen, tiefe=.020, nu=40, nv=24, zipfel=.02, beine=.95), team, schwung=wehen(.05))
    glatte_brust(brustplatte(fig, bein_, .034, True, 34).netz, fig.h / 1.7)
    fig.teil('gurt', fig.guertel(.625, .038, ab=.050), S.leder('#2c241a'))
    kranz(fig, bein_, .622, 9, .125, .205, .062, name='blattschurz1')
    kranz(fig, bein_, .626, 9, .110, .135, .076, versatz=.5, kipp=14, name='blattschurz2')
    fig.starr('brustblatt', blatt(.13, .25, .010).gedreht('x', -4).verschoben(*koerperpunkt(fig, 0, .815, .056)), 'brust', silber)
    for q, g in (('L', 1), ('R', -1)):
        ort, ax = fig.G['oarm.' + q][0], richt(*fig.G['oarm.' + q])
        aussen = v3(g, 0, .35)
        aussen = norm(aussen - ax * (aussen @ ax))
        n = LEER
        for lang, dreh, k, ab in ((.045, 0, .92, .070), (.0, 48, .95, .074), (.0, -48, .95, .074), (-.050, 0, 1.12, .088)):
            y = -(rot(ax, dreh) @ aussen)
            n = n + blatt(.150 * k, .235 * k, .009, .7).gedreht('x', -12).matrix(np.stack([np.cross(y, -ax), y, -ax], 1), ort + ax * (lang - .035) - y * ab)
        fig.starr('schulterblaetter' + q, n, {'oarm.' + q: .8, 'schluessel.' + q: .2}, bein_)

    # Köcher an der Hüfte, Bogen
    trage(fig, 'huefte', koecher(.50, .052, 10, S.leder('#6b5a40', '#3a2f1f'), '#d8d2c2', S.leder('#2c241a')), koerperpunkt(fig, -104, .40, .13), 1.15, rot('x', 20) @ rot('y', -10))
    bogen_an(fig, 1.92, .27, .15, (.021, .008), 1.6, S.holz('#a08a66', '#5c4a30'), silber, (.10, .34, .60, .92), pfeil=.88, feder='#d8d2c2', griff=S.leder('#2c241a'))

    # Ruhe: kerzengerade, Bogen senkrecht vor sich, freie Hand im Rücken
    ruhe = Haltung().rumpf(-3, dreh=6).kopf(-3, dreh=-4).bein('L', vor=5, seit=5, knie=3).bein('R', vor=-5, seit=4, knie=4, ein=-14)
    ruhe.greif('L', (.05, -.62, -.34), (0, -.04, 1), pol=(1, .3, -.6)).arm('R', vor=-20, seit=12, ein=52, beuge=62).faust('L').faust('R', .4, .3)

    # Anschlag: ganz aufrecht, Brust offen, Bogen leicht gekippt, voller Auszug bis hinter das Ohr
    f = fig.h / 1.8
    stand = Haltung().dreh('huefte', 'z', -52).rumpf(-6, dreh=-30).kopf(-2, neig=3, dreh=76).bein('L', vor=10, seit=14, knie=4, ein=2).bein('R', vor=-10, seit=12, knie=4, ein=-6)
    schuss = bogenschuss(fig, ruhe, stand, (-.05 * f, -.83 * f, 1.52 * f), (-.12 * f, .10 * f, 1.57 * f), (-.22, 0, 1), tief=(.03, -.02, .20), halb=.42, greifen=(-.26 * f, .16 * f, 1.10 * f), pol=(1, .3, .55))
    schreiten = Haltung(ruhe).rumpf(-2, dreh=0).kopf(-2).greif('L', (.18, -.40, -.62), (.10, -.35, .90)).arm('R', vor=0, seit=10, beuge=16)
    return Einheit(fig, 2.1, satz(ruhe, A.gehen(schreiten, 26, 26, arme=16, vorlage=-1, dreh=9, wiegen=1.5, seit=2, beuge=4, wind=.09), schuss, sterben(ruhe, 'hinten')), 'windup', .62)
