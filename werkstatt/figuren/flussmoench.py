"""Kampfmönch: kahler, sehniger Asket in schwerer Kutte mit abgerissenen Ärmeln, Skapulier und zurückgeschlagener Kapuze, schwere Holzperlenkette bis zum Gürtel; Unterarme und Fäuste in schmutzigen, blutigen Binden."""
from figuren.teile_i import *


def kapuze_im_nacken(fig, st):
    """Zurückgeschlagene Kapuze: Wulst um den Hals, hinten der hängende Sack."""
    f = fig.h / 1.8
    w = np.radians(np.linspace(-172, 172, 40))                                  # 0 = hinten
    r = .024 + .030 * np.cos(w / 2) ** 2
    P = np.stack([np.sin(w) * .128, .018 + np.cos(w) * (.110 + .03 * (np.cos(w) > 0) * np.cos(w)), 1.500 - .062 * (1 - np.cos(w)) / 2], 1)
    wulst = rohr(P, r, 12, 48, 1.25)
    sack = kugel((.150, .080, .165), 30, 20)
    q = sack.v
    tief = np.clip(-q[:, 2] / .165, -1, 1)
    q[:, 0] *= 1 - .45 * np.clip(tief, 0, 1) ** 1.6                              # läuft unten spitz zu
    q[:, 1] += .030 * np.cos(q[:, 0] * 22 + 1.2 * tief) * (.4 + .6 * np.clip(tief + .4, 0, 1)) * np.sign(q[:, 1])
    q[:, 1] -= .075 * np.exp(-(q[:, 0] / .075) ** 2) * glattstufe(.02, .15, q[:, 2])      # Mulde: hier säße der Kopf
    N = (wulst + sack.gedreht('x', -14).verschoben(0, .175, 1.375)).genarbt(.006, 11, 3).skaliert(f)
    fig.teil('kapuzensack', fig.mit_gewicht(N, 4, ['brust', 'schluessel.L', 'schluessel.R', 'hals']), st)


def binden(fig, st):
    """Leinenbinden vom Ellbogen bis über die Knöchel, an den Fäusten dunkel von altem Blut."""
    b = S.Bau('blutbinde')
    fein, fleck = b.rausch(90, 4), b.rausch(24, 5, .7)
    c = b.misch(b.stufe(b.rausch(6, 4), .35, .7), '#a89a80', '#6a5c48')
    c = b.misch(b.math('MULTIPLY', b.stufe(fleck, .42, .56), .9), c, '#46130d')
    blutig = b.fertig(c, .9, relief=fein, relief_staerke=.25, relief_weit=.003)
    f = fig.h / 1.8
    wadenwickel(fig, st, .26, 1.0, 7, .010, 'LR', 'uarm')
    for q in 'LR':
        fig.teil('handbinde.' + q, fig.huelle((fig.g('hand.' + q) > .5) | ((fig.g('uarm.' + q) > .4) & (fig.laengs('uarm.' + q) > .92)), .0085, .004, 2), blutig)
        a, c_ = fig.G['hand.' + q]
        M = ausrichten((0, 0, 1), c_ - a)
        v = (fig.koerper.v[fig.g('hand.' + q) > .6] - a) @ M
        L = np.linalg.norm(c_ - a)
        lagen = []
        for i, s in enumerate((.30, .52, .74, .95)):
            nah = v[np.abs(v[:, 2] - s * L) < .014 * f]
            mitte, halb = (nah.max(0) + nah.min(0)) / 2, np.ptp(nah, axis=0) / 2 + .007 * f
            w = np.linspace(0, TAU, 25)[:-1]
            k = (np.abs(np.cos(w)) ** 2.6 + np.abs(np.sin(w)) ** 2.6) ** (-1 / 2.6)
            schr = .010 * f * (1 if i % 2 else -1)
            reihe = lambda e, d: np.stack([mitte[0] + np.cos(w) * k * (halb[0] + d), mitte[1] + np.sin(w) * k * (halb[1] + d), s * L + e + schr * np.cos(w)], 1)
            lagen.append(gitter(np.stack([reihe(e * f, d * f) for e, d in ((-.013, -.004), (-.011, .003), (.011, .004), (.013, -.004))], 1), True))
        fig.starr('faustbinde.' + q, summe(lagen).matrix(M, a), 'hand.' + q, blutig)
        faust(fig, q, blutig)


FINGER = [x + '.' + q for x in ('fingA', 'fingB', 'fingC', 'daumA', 'daumB') for q in 'LR']


def faust(fig, q, st):
    """Fest geschlossene Faust, immer geballt: ersetzt die beweglichen Finger. Das erste Glied steckt in der Binde, der Daumen liegt quer davor."""
    g = 1 if q == 'L' else -1
    a = fig.G['hand.' + q][0]
    B = np.stack([fig.Q0['hand.' + q].T @ v3(*x) for x in ((-g, 0, 0), (0, -1, 0), (0, 0, -1))], 1)       # Handfläche, Daumenseite, zu den Knöcheln
    k = np.linalg.norm(fig.G['hand.' + q][1] - a) / .194
    binde, haut_ = [], []
    for i, (y, r, z) in enumerate(((-.054, .0185, -.012), (-.018, .0210, -.002), (.019, .0220, .003), (.056, .0215, -.003))):
        bahn = kurve([(-.016, y, .172 + z), (.014, y, .196 + z), (.060, y * .97, .198 + z), (.086, y * .95, .176 + z), (.084, y * .92, .138 + z), (.060, y * .90, .116), (.034, y * .90, .124)], 25)
        binde.append(rohr(bahn[:12], [r * .9, r * 1.22, r * 1.16, r * 1.08], 10))
        haut_.append(rohr(bahn[10:], [r, r * 1.06, r * .94, r * .98, r * .8], 10))
    daumen = rohr([(.022, .056, .046), (.058, .066, .080), (.092, .054, .112), (.107, .022, .134), (.106, -.010, .140)], [.027, .028, .0235, .0245, .017], 12, 16)
    for name, netz, stoff in (('knoechel.', summe(binde), st), ('faust.', summe(haut_) + daumen, fig.t_haut.stoff)):
        n = netz.skaliert(k)
        if np.linalg.det(B) > 0:                                               # Schläuche kommen mit der Innenseite nach außen; die gespiegelte Hand kehrt sie schon um
            n.f = [tuple(t[::-1]) for t in n.f]
        fig.starr(name + q, n.matrix(B, a), 'hand.' + q, stoff)
    fig.starr('ballen.' + q, kugel((.050, .070, .062), 20, 12, (.030, 0, .140)).skaliert(k).matrix(B, a), 'hand.' + q, st)


def bau():
    zuege = Gesicht().alt(.75).nase(.18, 0, .12).braue(.6, .2).wangen(.7, -.35).kinn(.15, .1)
    fig = Mensch('mann', hoehe=1.84, haut=S.haut('#a5785a', '#8d5038', '#4a2f22', .5, .7, falten=.65), formen=zuege, masse={
        'kopf': 1.12, 'hals': (.86, 1.20), 'schluessel': (1.16, 1.15), 'oarm': (1.03, 1.26), 'uarm': (1.03, 1.30), 'hand': 1.66,
        'brust': (1., 1.10, 1.08), 'bauch': (1., .96, .98), 'oschenkel': (.92, 1.06), 'uschenkel': (.92, 1.10), 'fuss': 1.24})
    f = fig.h / 1.8
    team, kutte, leinen = S.tuch(team='haupt', dreck=.45), S.tuch('#5a4a38', '#241b13', boden=.35, dreck=.6), S.tuch('#a2947a', '#5a4c3a', dreck=.6)
    fig.teil('augen', fig.augen, S.auge('#4a3a28', '#c8bca4'))
    grau = S.haar('#6a645a', '#a49c8c')
    brauen(fig, grau, .13, .06, .0048, 130)
    # Kurzer grauer Kinnbart, Schädel kahl mit Narben
    x, y, z = kopfraum(fig)
    kinn = (fig.g('kopf', 'kiefer') > .5) & (z < -.62 - .25 * (np.abs(x) < .30) * (y < -.7)) & (y < .05) & (z > -1.25)
    fell(fig, grau, fig.koerper, .052, .0044, 420, (0, -.45, -1), kinn, 5, .15, .5, 'kinnbart')
    # Kutte: grobes Wams, Ärmel an der Schulter abgerissen, Rock bis zu den Knöcheln, vorn offen
    kleid = hemd(fig, kutte, .022, .34, .47, -.004, 8).netz
    fig.teil('kutte', fig.rock(.60, .185, weite=.15, falten=13, tiefe=.028, ab=.030, nu=88, nv=22, zipfel=.04, schlitz=10), kutte, schwung=faellt(fig, .045))
    v = fig.koerper.v
    latz = (fig.g(*RUMPF) > .5) & (np.abs(v[:, 0]) < (.118 + .012 * np.sin(v[:, 2] * 21)) * f) & (v[:, 2] > fig.z(.575)) & (v[:, 2] < fig.G['hals'][0][2] - .005 * f)
    skapulier = fig.teil('skapulier', fig.huelle(latz, .036, .008, 12), team, fein=1).netz
    for a, b, tief in ((-27, 27, .26), (150, 210, .23)):
        bahn = zerfetzt(fig.rock(.60, tief, weite=.19, falten=3, tiefe=.016, ab=.046, bogen=(a, b), nu=18, nv=20, zipfel=.07, saat=a % 7), fig.z(.30), 3, .04)
        fig.teil(f'skapulier{a}', bahn, team, schwung=faellt(fig, .045, .042))
    kapuze_im_nacken(fig, team)
    seil = S.tuch('#8a7a5c', '#3f3322', dreck=.6)
    ort = strick(fig, 'strick', .598, seil, .0135, .062, 2)
    enden = [zopf([(0, 0, 0), (g * .02, -.02, -.10), (g * .035, -.02, -.24), (g * .03, -.015, -.36)], .0135, 9, 50, .8) + kugel(.021, 10, 8, (g * .034, -.02, -.25)) + kugel(.021, 10, 8, (g * .031, -.016, -.33)) for g in (1, -1.4)]
    trage(fig, 'huefte', [('strickende', summe(enden) + kugel((.030, .024, .026), 12, 9), seil, dict(schwung=haengend(8)))], ort + v3(.075, .004, 0) * f, f)
    # Gebetskette: zwei Schläge um den Hals, der lange bis zum Gürtel
    holz = S.holz('#4a2c1c', '#180c07')
    auflage = [kleid, skapulier, fig.koerper]
    perlenkette(fig, 'gebetskette', [(.03, .15, 1.44), (.10, .10, 1.50), (.155, .0, 1.49), (.145, -.10, 1.36), (.08, -.17, 1.20), (0, -.20, 1.12), (-.08, -.17, 1.20), (-.145, -.10, 1.36), (-.155, .0, 1.49), (-.10, .10, 1.50), (-.03, .15, 1.44)],
                .0265, holz, auflage, .004, 2.0)
    binden(fig, leinen)
    wadenwickel(fig, S.tuch('#7a6a52', '#33291d', boden=.5), .10, 1.0, 8, .012)
    stiefel(fig, S.leder('#33241a', boden=.25), .05, .010)
    haut_weg(fig, fuesse(fig) | (fig.g('oschenkel.L', 'oschenkel.R', 'uschenkel.L', 'uschenkel.R', 'huefte', 'bauch') > .7) | (fig.g(*FINGER) > .5))

    def faust_an(h, q, von_schulter, stiel, pol):
        """Geschlossene Faust an einen Ort (Meter von der eigenen Schulter aus, Figurenkoordinaten)."""
        fig.stell(h)
        return fass_an(fig, h, q, fig.P['oarm.' + q] + np.asarray(von_schulter, float) * f, stiel, pol)

    # Ruhe: aufrecht und still, die Fäuste voreinander vor der Brust
    ruhe = Haltung().rumpf(2).kopf(10).bein('L', vor=8, knie=10, seit=10, ein=-14).bein('R', vor=-6, knie=10, seit=10, ein=-16)
    faust_an(ruhe, 'R', (.135, -.33, -.20), (.55, -.15, .85), (1, .1, -.7))
    faust_an(ruhe, 'L', (-.135, -.31, -.13), (-.55, -.15, .85), (1, .1, -.7))
    gang = A.gehen(Haltung(ruhe).rumpf(6), 34, 42, arme=0, vorlage=6, dreh=4, wiegen=1.2, beuge=12, rahmen=.02, wind=.10)
    # Fauststoß: tiefer Stand, rechte Faust an der Hüfte geladen, dann der ganze Leib dahinter
    laden = Haltung(ruhe).dreh('huefte', 'z', -30).rumpf(4, dreh=-34).kopf(6, dreh=60)
    laden.bein('L', vor=36, knie=48, seit=14, ein=16).bein('R', vor=-10, knie=54, seit=20, ein=-26)
    faust_an(laden, 'R', (-.04, .16, -.34), (-.3, -.3, .9), (.5, 1, 0))
    faust_an(laden, 'L', (-.10, -.52, .02), (-.2, .1, 1), (1, .1, -.8))
    stoss = Haltung(ruhe).dreh('huefte', 'z', 22).rumpf(16, dreh=32).kopf(-8, dreh=-46)
    aufsetzen(fig, stoss.bein('L', vor=54, knie=60, seit=11), 'R', -44, 12, -20)
    faust_an(stoss, 'R', (.02, -.70, .02), (.95, 0, .3), (1, .1, -.5))
    faust_an(stoss, 'L', (.06, .12, -.34), (.3, -.3, .9), (.5, 1, 0))
    schlag = A.folge((0, ruhe), (1, laden)), A.folge((0, laden), (.28, stoss), (.55, stoss), (1, misch(stoss, ruhe, .75)))
    tod = liegt(fig, ruhe, 'knie', ((.55, -.70, -.10), (-.6, -.8, 0)), ((.80, -.20, -.10), (-.3, -.9, 0)), 60)
    return Einheit(fig, 2.5, satz(ruhe, gang, schlag, tod, (4, 8, 4, 6, 6)), schritt=.48)
