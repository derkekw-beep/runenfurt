"""Barbarenfass: das rollende Fass ist zerborsten, der Barbar steigt brüllend aus den Dauben, das Schwert schon über dem Kopf."""
from karten import *
from figuren.teile_zauber2 import *

R0, B0, ORT = .66, 1.75, np.array([.05, .35, .64])      # Halbmesser, Breite und Mitte des liegenden Fasses


def daube(i, b=.165, ab=None):
    """Gewölbte Daube längs der x-Achse beim Winkel i (0 = vorn, 90 = oben). ab: Länge des Stumpfs von links bzw. rechts (abgebrochen)."""
    x, u = np.linspace(-.5, .5, 13), np.linspace(-1, 1, 5)
    if ab is not None:
        x = np.linspace(-.5, -.5 + ab, 7) if ab > 0 else np.linspace(.5 + ab, .5, 7)
    rg = np.random.default_rng(int(i) + 7)
    zack = rg.uniform(-.06, .06, 5) if ab is not None else np.zeros(5)
    P = np.array([[(xx * B0 + (zack[j] if ab and k == (6 if ab > 0 else 0) else 0), -(R0 * (1 - .75 * xx * xx) - .012 * uu * uu), uu * b / 2 * (1 - .7 * xx * xx)) for j, uu in enumerate(u)] for k, xx in enumerate(x)])
    n = gitter(P)
    return Netz(n.v, [t[::-1] for t in n.f]).verdickt(.05).gedreht('x', -i)


def fassrest():
    """Hinten und unten heil, vorn oben aufgerissen: Stümpfe links und rechts, Reifen verbogen, Dauben nach außen geklappt."""
    rg = np.random.default_rng(2)
    holz_, frei = [], []
    for i in np.arange(0, 360, 15):
        offen = i < 140 or i > 340
        if not offen:
            holz_.append(daube(i))
            continue
        holz_ += [daube(i, ab=rg.uniform(.20, .32)), daube(i, ab=-rg.uniform(.20, .32))]
    for x, w, vor, k in ((-.62, -64, .5, .50), (-.44, -40, .2, .42), (-.50, -52, -.5, .55), (.48, 46, .1, .46), (.64, 66, .6, .52), (.52, 58, -.5, .5), (.10, 12, 1.6, .36), (-.22, -18, 1.8, .34)):
        d = daube(0, .15, ab=k).verschoben((.5 - k / 2) * B0, R0, 0).gedreht('y', -90).gedreht('z', rg.uniform(-40, 40))
        w = np.radians(w)
        frei.append(d.matrix(ausrichten((0, 0, 1), norm(np.array([np.sin(w), -vor, np.cos(w)])))).verschoben(x * 1.25, -.30 * vor, R0 * .95 + .12 * np.cos(w)))
    eisen_ = [ring(R0 * (1 - .75 * x * x) + .03, .030, 60, 6, 2.2).gedreht('y', 90).verschoben(x * B0, 0, 0) for x in (-.46, .46)]
    a = np.radians(np.linspace(150, 372, 50))
    for x, auf in ((-.26, .35), (.27, .5)):
        r = R0 * (1 - .75 * x * x) + .03 + auf * np.linspace(0, 1, 50) ** 6
        eisen_.append(rohr(np.stack([x * B0 + .25 * np.linspace(0, 1, 50) ** 5 * np.sign(x), -np.cos(a) * r, np.sin(a) * r], 1), .026, 6, quer=2.2, auf=(1, 0, 0)))
    deckel = [umriss([(np.cos(t) * R0 * .80, np.sin(t) * R0 * .80) for t in np.linspace(0, TAU, 40)[:-1]], .05, .01).gedreht('z', 90).verschoben(x, 0, 0) for x in (-.45 * B0, .45 * B0)]
    hin = lambda l: summe(l).gedreht('z', 9).verschoben(*ORT)
    return [(hin(holz_ + deckel), S.holz('#6a4a2e', '#28190e', 1., 0)), (hin(frei), S.holz('#7a583a', '#2e1c10')), (hin(eisen_), S.eisen(rost=1.))]


def spaene():
    rg = np.random.default_rng(6)
    l = []
    for i in range(80):
        d = norm(rg.normal(size=3) + (0, -.5, .7))
        p, k = d * rg.uniform(.7, 1.6), rg.uniform(.03, .15)
        l.append(rohr([p - d * k, p + d * k * .2, p + d * k], [.002, rg.uniform(.006, .017), .001], 4).verschoben(*ORT))
    return summe(l)


def szene():
    e, k = fig('raeuber'), fig('kiesel')
    h = Haltung(e.anims['idle'][1](0)).rumpf(28, dreh=-18, neig=-6).kopf(-30, dreh=14, neig=6).dreh('kiefer', 'x', 26)
    h.greif('R', (.42, -.12, .80), (-.80, .30, .45)).greif('L', (.62, -.52, .02), (.2, -.5, .8))
    h.bein('L', vor=70, knie=50, seit=16).bein('R', vor=-6, knie=16, seit=12)
    h.boden = False
    staub = dunst(saum((ORT[0], ORT[1] + .5), 1.25, .42, 9, 0, 180, saat=3) + [(1.1, .5, .15, .35), (-1.1, .5, .15, .35)], '#c8a878', 3., 1.7, .55, .6, 3)
    gruppe = [(e.fig, h, (.05, .34, .10), -8, 1.16), (k.fig, geschleudert(k, -78, 24, (140, 165), (75, 40)), (-.64, -.80, .26), 48, .85)]
    return dict(gruppe=gruppe, stimmung='sonne', el=4, hoehe=2.85, mitte=1.30, extra=[himmel('sonne', (.6, .55), .5, 7)] + fassrest() + [(spaene(), S.holz('#9a7850')), staub], fuell=1.3, dunst=.25, blass=1.)
