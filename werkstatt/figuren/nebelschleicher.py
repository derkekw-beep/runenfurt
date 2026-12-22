"""Schnitter: beinloses Gespenst im Kapuzenmantel. Knochenarme aus weiten Ärmeln, lange rostige Sense, unten läuft der Mantel in Fetzen und Rauch aus. Er schwebt."""
from kit import *
from figuren.teile_d import *


def sense(laenge=2.05, griff=.92):
    """Mannshohe Sense: krummer Wurfbaum, zwei Griffe, langes schartiges Blatt nach +x."""
    z = np.linspace(-griff, laenge - griff, 30)
    t = (z + griff) / laenge
    P = np.stack([.05 * np.sin(t * 5.2 + .4) - .05 * np.sin(griff / laenge * 5.2 + .4), .018 * np.sin(t * 7), z], 1)
    P[:, 1] -= P[np.argmin(np.abs(z)), 1]
    kopf = P[-1]
    u = np.linspace(0, 1, 26)
    ruecken = np.stack([-.03 + 1.02 * u, .10 + .16 * np.sin(np.pi * (u * .62 + .12)) - .62 * u ** 2.3], 1)
    rg = np.random.default_rng(6)
    schneide = ruecken - np.stack([.02 + .04 * u, (.13 * (1 - u ** 3) ** .8 * (1 - .55 * u)) + rg.uniform(0, .010, 26)], 1)
    blatt = umriss(np.vstack([schneide, ruecken[::-1]]), .016, .010).verschoben(kopf[0], kopf[1], kopf[2] - .12)
    wulst = rohr(np.stack([ruecken[:, 0], 0 * u, ruecken[:, 1]], 1), np.linspace(.015, .004, 26), 7).verschoben(kopf[0], kopf[1], kopf[2] - .12)
    eis = S.eisen('#8a8b8c', '#3a3532', rost=1.1, rauh=.42)
    holz = rohr(P, .021, 10).genarbt(.007, 14, 2)
    ringe = sum((ring(.026, .009, 16, 6).verschoben(*kopf).verschoben(0, 0, d) for d in (-.03, -.09, -.15)), LEER())
    griffe = sum((rohr([p + (0, 0, 0), p + (-.05, -.03, .01), p + (-.12, -.05, .03)], [.014, .015, .017], 8, 8) for p in (P[13] + (0, 0, .10),)), LEER())
    return [('blatt', blatt + wulst + ringe, eis), ('baum', holz + griffe, S.holz('#4a3626', '#1c120b'))]


def fetzensaum(v, oben, unten, tief, zungen, saat):
    """Zerrissener Saum: unregelmäßige, spitz zulaufende Stoffzungen. Verschiebung in z für Punkte v."""
    rg = np.random.default_rng(saat)
    a = np.arctan2(v[:, 0], -v[:, 1]) / TAU * zungen + 3 * np.sin(np.arctan2(v[:, 0], -v[:, 1]) * 2 + saat) * .25
    lang = rg.uniform(.35, 1., zungen + 4)
    zacke = np.abs((a % 1) - .5) * 2
    t = np.clip((oben - v[:, 2]) / (oben - unten), 0, 1)
    return tief * t ** 4 * zacke ** .8 * lang[np.floor(a).astype(int) % len(lang)]


def treiben(fig, staerke, hoehe=.9):
    """Unten weht der Mantel in Wellen und zieht dem Schweben nach (h.extra['zug'], Meter); h.extra['fall'] lässt ihn leer zusammensinken."""
    zo = hoehe * fig.h

    def fn(ruhe, v, h, phase):
        t = np.clip((zo - ruhe[:, 2]) / zo, 0, 1)
        w = TAU * phase
        a = np.arctan2(ruhe[:, 0], -ruhe[:, 1])
        d = np.stack([staerke * .7 * t ** 1.6 * np.sin(w - t * 5 + a * 2), staerke * t ** 1.6 * np.sin(w - t * 4.5 + a) + h.extra.get('zug', 0.) * t ** 2, .012 * np.sin(w + a * 3) * t], 1)
        f = h.extra.get('fall', 0.)
        if f > 0:
            z = v[:, 2] + d[:, 2]
            d[:, 2] += (.03 + .09 * np.abs(np.sin(a * 2.5 + ruhe[:, 2] * 7)) * (.4 + ruhe[:, 2] / fig.h) + .22 * np.abs(z) - z) * f ** 1.5
            d[:, :2] += (ruhe[:, :2] * .55 + np.stack([.05 * np.sin(ruhe[:, 2] * 9), .06 * np.cos(ruhe[:, 2] * 8)], 1)) * f
        return d
    return fn


def sinken():
    """Leerer Stoff fällt beim Tod flach auf den Boden (h.extra['fall'])."""
    def fn(ruhe, v, h, phase):
        d = 0 * v
        d[:, 2] = (.03 + .55 * np.abs(v[:, 2]) - v[:, 2]) * h.extra.get('fall', 0.) ** 1.5
        return d
    return fn


def bau():
    fig = gerippe(1.95, S.knochen('#bcae92', '#5c503e', '#15110d'), ('huefte', 'bauch', 'schluessel.L', 'schluessel.R', 'oarm.L', 'oarm.R', 'oschenkel.L', 'oschenkel.R', 'uschenkel.L', 'uschenkel.R', 'fuss.L', 'fuss.R', 'zeh.L', 'zeh.R'), kopf=1.28, kiefer=1.28, hand=1.8, uarm=(1.12, 1.9), oarm=(1.02, 1.6), schluessel=(1.1, 1.35))
    f = fig.h / 1.5
    team, schwarz = S.tuch(team='haupt'), S.tuch('#29272a', '#100f12', dreck=.4)
    augen(fig, S.glut('#5fae98', '#a8e0cc', 2.2), .0095, tief=.62)

    # Leib: schwarzer Mantel bis zum Boden, darüber der zerfetzte Überwurf in Teamfarbe
    def leib(oben, unten, ab, weite, falten, fetzen_, bogen=(0, 360), nu=110, nv=30, saat=1, enger=.0, zungen=17, bund=0.):
        n = fig.rock(oben, unten, weite=weite, falten=falten, tiefe=.040, ab=ab, bogen=bogen, nu=nu, nv=nv, saat=saat)
        t = np.clip((fig.z(oben) - n.v[:, 2]) / (fig.z(oben) - fig.z(unten)), 0, 1)
        n.v[:, :2] *= (1 - enger * glattstufe(.45, 1., t) - bund * (1 - glattstufe(0, .20, t)))[:, None]
        n.v[:, 1] += .16 * f * glattstufe(.4, 1., t)
        n.v[:, 2] += fetzensaum(n.v, fig.z(oben), fig.z(unten), fetzen_ * fig.h, zungen, saat)
        n.w = rumpfgewicht(fig, n.v)
        return n
    fig.teil('mantel', leib(.80, .01, .030, .10, 9, .34, enger=.50), schwarz, schwung=schleppe(treiben(fig, .09)))
    fig.teil('ueberwurf', leib(.765, .24, .040, .22, 8, .30, (38, 322), 100, 24, 4, .10, 15, .20), team, schwung=schleppe(treiben(fig, .08)))
    # Rauchfetzen unter dem Saum
    geist = S.geist('#8fb0a8', .30, .16)
    fig.teil('rauch', leib(.36, -.03, -.02, .04, 5, .22, nu=72, nv=18, saat=9, enger=.62, zungen=7), geist, schwung=schleppe(treiben(fig, .14)))
    gugel(fig, schwarz, 1.22, offen=(.74, .96, -.24), ueber=.42, schulter=2.35, bis=-2.2, spitze=.5, zipfel=.4, saat=5)

    # Weite Ärmel, unten zerschlissen
    for q in 'LR':
        for (k, a0, a1, r0, r1, zf) in (('oarm.' + q, .16, 1.08, .068, .100, 0.), ('uarm.' + q, -.08, .84, .092, .190, .10)):
            a, b = fig.G[k]
            L = np.linalg.norm(b - a)
            kuppe = [(r0 * np.sin(w), a0 - .14 * np.cos(w)) for w in np.linspace(.05, 1.4, 5)]
            n = drehteil(kuppe + [(r0 + (r1 - r0) * t ** 1.4, a0 + (a1 - a0) * t) for t in np.linspace(0, 1, 12)], 34, deckel=False)
            w = np.arctan2(n.v[:, 1], n.v[:, 0])
            t = np.clip((n.v[:, 2] - a0) / (a1 - a0), 0, 1)
            n.v[:, :2] *= (f * (1 + .10 * t * np.sin(w * 6 + ord(q))))[:, None]
            n.v[:, 2] = (n.v[:, 2] + zf * t ** 5 * (np.sin(w * 9) * .7 + np.sin(w * 17) * .5) + (.16 * t ** 3 * np.sin(w) if zf else 0)) * L
            n.f = [x[::-1] for x in n.f] if (n.normalen()[:, :2] * n.v[:, :2]).sum() < 0 else n.f
            fig.starr('aermel', n.verdickt(.008 * f).matrix(ausrichten((0, 0, 1), b - a), a), k, schwarz, schwung=sinken())

    z = norm(v3(-.62, -.78, 0))
    quer = np.cross(v3(0, 0, 1), z)
    liegt = np.stack([v3(0, 0, -1), quer, z], 1)
    gib(fig, 'R', [(*t, dict(schwung=hinlegen(fig, 'R', (.50, -.05, .06), liegt))) for t in sense()], 1.18, dreh=90)
    ruhe = Haltung().rumpf(22, dreh=10).kopf(-20, dreh=-6)
    ruhe.boden = False
    ruhe.greif('R', (.04, -.58, -.20), (-.18, -.02, 1)).mitgreifen('L', -.42, pol=(1, .2, -.6))
    fest(ruhe, 'L', 'R')
    ruhe.wurzel(0, 0, .03)

    # Weiter Mähschwung: weit nach rechts hinten ausholen, waagrecht durchziehen
    aus = Haltung(ruhe).greif('R', (.62, .10, .30), (.75, .55, .42), pol=(1, .4, -.2)).mitgreifen('L', -.42, pol=(.6, .2, -1)).rumpf(4, neig=-6, dreh=-62).kopf(-4, dreh=58).wurzel(.05, .12, .10)
    mitte = Haltung(aus).greif('R', (.02, -.80, -.42), (.42, -.88, .02), pol=(1, .3, -.4)).rumpf(18, dreh=2).kopf(-14, dreh=0).wurzel(0, -.10, .02)
    zu = Haltung(aus).greif('R', (-.55, -.58, -.42), (-.72, -.62, .02), pol=(1, .3, -.4)).rumpf(20, neig=6, dreh=58).kopf(-14, dreh=-50).wurzel(-.05, -.14, .0)
    for h, z in ((ruhe, .0), (aus, -.10), (mitte, .22), (zu, .26)):
        h.extra['zug'] = z
    schlag = A.folge((0, ruhe), (1, aus)), A.folge((0, aus), (.30, mitte), (.55, zu), (.7, zu), (1, misch(zu, ruhe, .6)))
    return Einheit(fig, 2.4, {'idle': (4, schweben(ruhe, .035, 3)), 'walk': (8, schweben(ruhe, .045, 5, 16, .46)), 'windup': (4, schlag[0]), 'strike': (6, schlag[1]), 'die': (6, vergehen(ruhe))}, schritt=.8)


def schweben(h, hub, wiegen, vorlage=0, zug=.05):
    """Auf und ab wiegen; beim Vorrücken liegt der Leib nach vorn und der Mantel zieht nach."""
    def fn(t):
        k = Haltung(h)
        s, c = np.sin(TAU * t), np.cos(TAU * t)
        k.ort = k.ort + v3(.02 * c if vorlage else 0, 0, hub * s)
        k.dreh('huefte', 'x', vorlage + 1.5 * c).dreh('huefte', 'y', wiegen * .5 * c)
        k.dreh('kopf', 'x', -vorlage * .8 - 2 * c).dreh('brust', 'z', wiegen * s)
        k.extra['zug'] = zug * (1 + .15 * s)
        return k
    return fn


def vergehen(h):
    """Tod: das Gespenst bäumt sich auf, dann fällt der leere Mantel in sich zusammen, die Sense kippt um."""
    def fn(t):
        a, b = A.weg(min(1, t / .3)), A.weg(np.clip((t - .25) / .75, 0, 1))
        k = Haltung(h)
        k.ik = {}
        k.arm('R', vor=60 * a - 45 * b, seit=30 + 40 * b, beuge=40 - 20 * b).arm('L', vor=70 * a - 60 * b, seit=30 + 45 * b, beuge=50 - 30 * b).faust('L', .2, .2)
        k.rumpf(22 - 46 * a + 60 * b, dreh=10).kopf(-20 - 20 * a + 66 * b)
        k.setz('huefte').dreh('huefte', 'x', 34 * b)
        k.wurzel(0, .05 * a - .15 * b, .10 * a - .92 * b)
        k.extra['fall'], k.extra['zug'] = A.weg(np.clip((t - .5) / .5, 0, 1)), .05
        return k
    return fn
