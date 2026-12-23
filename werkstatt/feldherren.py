"""Porträts der Feldherren: python feldherren.py <id> [ziel]   (Vorgabe: ui/feldherren/<id>.webp, 640×832).
Umgebung: PX=300x390  PROBEN=12  FAEDEN=2  ROH=1 (ohne Stich, zum Beurteilen der Form)  NAH=1 (nur das Gesicht).
Je Feldherr eine Datei feldherren/<id>.py mit szene() → dict für portraet(); gemeinsame Teile: figuren/teile_feldherren.py."""

import importlib.util
import math
import os
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)

import bpy
import numpy as np
from mathutils import Vector
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom

from kit import ausgabe as O, bild as B, stoff as S
from kit.malerei import stich
from figuren.teile_feldherren import Ding

BREIT, HOCH = 640, 832


def farbe(h):
    """'#rrggbb' → sRGB 0..1"""
    return np.array([int(h[i : i + 2], 16) / 255 for i in (1, 3, 5)])


def lampe(sc, ort, ziel, groesse, watt, farbton):
    """Flächenlicht an ort, auf ziel gerichtet."""
    l = bpy.data.lights.new('lampe', 'AREA')
    l.energy, l.size, l.color = watt, groesse, S.hexf(farbton)[:3]
    o = bpy.data.objects.new('lampe', l)
    sc.collection.objects.link(o)
    o.location = ort
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = (Vector(ort) - Vector(ziel)).to_track_quat('Z', 'Y')


def anlegen(sc, d):
    """Ein Ding (figuren/teile_feldherren.py) in die Szene setzen: Netz oder Haarkurven."""
    v = np.asarray(d.v, np.float32)
    if d.je:
        me = bpy.data.hair_curves.new(d.name)
        me.add_curves([d.je] * (len(v) // d.je))
        me.position_data.foreach_set('vector', v.ravel())
        r = me.attributes.get('radius') or me.attributes.new('radius', 'FLOAT', 'POINT')
        r.data.foreach_set('value', d.radius.astype(np.float32))
        me.materials.append(d.stoff)
    else:
        me = bpy.data.meshes.new(d.name)
        me.from_pydata(v.tolist(), [], np.asarray(d.f).tolist() if isinstance(d.f, np.ndarray) else d.f)
        me.attributes.new('ruhe', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.asarray(d.ruhe, np.float32).ravel())
        if d.farbe is not None:
            f = np.clip(d.farbe, 0, 1)
            f = np.where(f <= 0.04045, f / 12.92, ((f + 0.055) / 1.055) ** 2.4)
            me.attributes.new('farbe', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.c_[f, np.ones(len(f))].astype(np.float32).ravel())
        me.materials.append(d.stoff)
        if d.glatt:
            me.shade_smooth()
            if d.kante and not d.fein:
                me.set_sharp_from_angle(angle=math.radians(d.kante))
    o = bpy.data.objects.new(d.name, me)
    sc.collection.objects.link(o)
    if d.fein and not d.je:
        m = o.modifiers.new('fein', 'SUBSURF')
        m.levels = m.render_levels = d.fein


def rechnen(sc, name, hoehe, mitte, seite, brenn, el, px, proben):
    """Kamera setzen, rendern → (Bild linear, Maske, Ferne 0..1)."""
    import OpenEXR

    c = bpy.data.cameras.new('k')
    c.lens, c.sensor_fit, c.sensor_height = brenn, 'VERTICAL', 36
    o = bpy.data.objects.new('k', c)
    sc.collection.objects.link(o)
    sc.camera = o
    ab, e = hoehe * brenn / 36, math.radians(el)
    d = Vector((0, -math.cos(e), math.sin(e)))
    o.location = Vector((seite, 0, mitte)) + d * ab
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    sc.render.resolution_x, sc.render.resolution_y = px
    sc.cycles.samples = proben
    sc.view_layers[0].use_pass_mist = True
    ms = sc.world.mist_settings
    ms.start, ms.depth, ms.falloff = ab + 0.5, 9, 'LINEAR'
    p = os.path.join(B.TMP, f'feldherr_{name}_{os.getpid()}.exr')
    sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    rgba, m = B.lies(p)
    f = OpenEXR.File(p, separate_channels=True)
    ferne = next(np.asarray(v.pixels, np.float32) for q in f.parts for k, v in q.channels.items() if 'Mist' in k)
    os.remove(p)
    return rgba, np.clip(m, 0, 1), ferne


def portraet(
    name,
    gruppe,
    ziel,
    px=None,
    proben=64,
    stimmung='burg',
    hoehe=0.95,
    mitte=1.4,
    seite=0.0,
    brenn=85.0,
    el=0.0,
    licht=(),
    umgebung=0.16,
    team=(0.12, 0.17, 0.26),
    extra=(),
    kulisse=True,
    schein=(0.62, 0.36, 0.5),
    dunst=1.0,
    belichtung=1.18,
    blass=0.8,
    malen=1.0,
    saat=0,
):
    """Brustbild vor dunklem Grund. gruppe: [Bueste, …]. extra: [(Netz, Stoff)]. licht: [(ort, ziel, größe, watt, farbe)] – Orte in Metern, Betrachter bei −y.
    schein: Ort (0..1) und Stärke der Aufhellung im Hintergrund – sie gehört auf die Schattenseite des Gesichts. Übriges wie kit/ausgabe.karte."""
    t0 = time.time()
    sc = bpy.context.scene
    himmel, dunstfarbe, boden, _, _ = O.STIMMUNG[stimmung]
    B.himmel(sc, dunstfarbe, boden, umgebung)
    for l in licht:
        lampe(sc, *l)
    for n, st in list(extra) + (O.hintergrund(stimmung, saat) if kulisse else []):
        anlegen(sc, Ding('kulisse', n.v, n.f, st))
    for g in gruppe:
        for d in g.dinge:
            anlegen(sc, d)
    b, h = px or (BREIT, HOCH)
    rgba, m, ferne = rechnen(sc, name, hoehe, mitte, seite, brenn, el, (b, h), proben)
    s, a = B.entwickeln(rgba, belichtung, 1.22, 1.02, 0.55)
    lum, t = s / 0.693, np.array(team)
    s = s * (1 - m[..., :1]) + lum * t * m[..., :1]
    s = s * (1 - m[..., 1:2]) + lum * t * 0.5 * m[..., 1:2]
    # Hintergrund: wolkiger Grund mit einem Schein, Fernes versinkt darin
    y, x = np.mgrid[0:h, 0:b] / np.array([h, b])[:, None, None]
    rg = np.random.default_rng(saat + 7)
    wolke = sum(k * zoom(rg.uniform(0, 1, (n + 1, n)), (h / (n + 1), b / n), order=3)[:h, :b] for n, k in ((6, 0.55), (13, 0.30), (27, 0.15)))
    sx, sy, sk = schein
    hell = (0.42 + 0.55 * wolke + sk * np.exp(-(((x - sx) / 0.34) ** 2) - ((y - sy) / 0.30) ** 2))[..., None]
    v = np.clip(y * 1.3, 0, 1)[..., None]
    grund = (farbe(himmel) * (1 - v) + farbe(dunstfarbe) * v) * hell
    nebel = np.clip(ferne**0.8 * 1.05 * dunst, 0, 0.94)[..., None]
    s = s * (1 - nebel) + farbe(dunstfarbe) * (0.25 + 0.75 * hell) * nebel
    r = s * a[..., None] + grund * (1 - a[..., None])
    # Glühendes strahlt, Ränder dunkeln ab, Farben gedämpft
    gl = b / 420
    r = r + gaussian_filter(np.clip(r - 0.85, 0, 1) * 0.6 + m[..., 2:3] * r * 0.7, (9 * gl, 9 * gl, 0)) * 0.8
    r = r * (1 - 0.62 * np.clip(np.hypot((x - 0.5) * 1.15, (y - 0.42) * 1.0) - 0.34, 0, 1) * 1.5)[..., None]
    g = (r @ np.array([0.3, 0.59, 0.11]))[..., None]
    leucht = np.clip(gaussian_filter(m[..., 2], 3) * 3, 0, 1)[..., None]
    r = np.clip(g + (r - g) * (blass + (1.1 - blass) * leucht), 0, 1) * np.array([1.03, 1.0, 0.95]) + np.array([0, 0.003, 0.008]) * (1 - g)
    if malen:
        r = stich(r, saat, malen, a * (1 - nebel[..., 0]))
    os.makedirs(os.path.dirname(os.path.abspath(ziel)), exist_ok=True)
    Image.fromarray((np.clip(r, 0, 1) * 255).astype(np.uint8)).save(ziel, quality=90, method=6)
    print(f'{ziel}: {time.time() - t0:.0f} s', flush=True)


def laden(n):
    """feldherren/<n>.py laden (der Ordner heißt wie diese Datei, darum über den Pfad)."""
    spec = importlib.util.spec_from_file_location('feldherr_' + n, os.path.join(HIER, 'feldherren', n + '.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def main():
    n = sys.argv[1]
    ziel = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HIER, '..', f'ui/feldherren/{n}.webp')
    px = os.environ.get('PX')
    B.neu(8, int(os.environ.get('FAEDEN', 0)))
    d = laden(n).szene()
    if os.environ.get('ROH'):
        d['malen'] = 0
    if os.environ.get('NAH'):
        d['hoehe'], d['mitte'] = 0.34, d['gruppe'][0].kopf.ort(0, 0, -0.15)[2]
    portraet(n, d.pop('gruppe'), ziel, px=tuple(map(int, px.split('x'))) if px else None, proben=int(os.environ.get('PROBEN', 64)), **d)


if __name__ == '__main__':
    main()
