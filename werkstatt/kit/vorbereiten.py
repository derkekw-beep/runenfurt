"""Einmalig: holt Körper und Skelett aus dem Paket „Human Base Meshes“ (Blender, CC0) und legt sie als numpy-Dateien ab.
Aufruf: python kit/vorbereiten.py <human_base_meshes_bundle.blend>
Quelle: https://download.blender.org/demo/asset-bundles/human-base-meshes/ (v1.4.1, CC0)"""
import sys, os, numpy as np, bpy
from mathutils import Vector
HIER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HIER)
from kit.vorbereiten_ketten import KETTE, NAMEN, MANN, FRAU, KNOCHEN

def hole(o, stufe=None):
    dg = bpy.context.evaluated_depsgraph_get(); 
    if stufe is not None:
        for m in o.modifiers:
            if m.type in ('MULTIRES', 'SUBSURF'): m.levels = stufe
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    e = o.evaluated_get(dg); me = e.to_mesh(); M = np.array(o.matrix_world)
    v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; f = [tuple(p.vertices) for p in me.polygons]; e.to_mesh_clear()
    if np.linalg.det(M[:3, :3]) < 0: f = [t[::-1] for t in f]
    return v, f

def waerme(v, f, G):
    """Automatische Gewichte (Blender, bone heat)."""
    for o in list(bpy.context.selected_objects): o.select_set(False)
    a = bpy.data.armatures.new('r'); ro = bpy.data.objects.new('r', a); bpy.context.scene.collection.objects.link(ro); bpy.context.view_layer.objects.active = ro; ro.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n, p in KETTE:
        b = a.edit_bones.new(n); b.head, b.tail = G[n]
        if p: b.parent = a.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    me = bpy.data.meshes.new('k'); me.from_pydata(v.tolist(), [], f); mo = bpy.data.objects.new('k', me); bpy.context.scene.collection.objects.link(mo); mo.select_set(True); bpy.context.view_layer.objects.active = ro
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    W = np.zeros((len(v), len(NAMEN)), np.float32); ix = {g.index: NAMEN.index(g.name) for g in mo.vertex_groups}
    for q in mo.data.vertices:
        for g in q.groups: W[q.index, ix[g.group]] = g.weight
    s = W.sum(1); print('ohne Gewicht:', int((s < 1e-4).sum())); bpy.data.objects.remove(mo); bpy.data.objects.remove(ro)
    return W / np.maximum(s, 1e-6)[:, None]

def main(pfad):
    bpy.ops.wm.open_mainfile(filepath=pfad, load_ui=False, use_scripts=False); bpy.context.view_layer.update()
    for name, G, ziel in (('GEO-body_male_realistic', MANN, 'mann'), ('GEO-body_female_realistic', FRAU, 'frau')):
        o = bpy.data.objects[name]; me = o.data; v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); f = [tuple(p.vertices) for p in me.polygons]
        fs = np.empty(len(f), int); me.attributes['.sculpt_face_set'].data.foreach_get('value', fs)
        W = waerme(v, f, G)
        # Finger, Zehen und Kopf hart nach Flächengruppe nachziehen
        S = np.zeros((len(v), 110), bool)
        for t, s in zip(f, fs): S[list(t), s] = True
        def nur(sets, knochen, k=1.):
            m = S[:, sets].any(1); W[m] *= (1 - k); W[m, NAMEN.index(knochen)] += k
        for q, (A, B, C, DA, DB) in {'.L': ([64, 68, 72, 76], [65, 69, 73, 77], [66, 70, 74, 78, 67, 71, 75, 79], [80, 81], [82, 83]), '.R': ([88, 92, 96, 100], [89, 93, 97, 101], [90, 94, 98, 102, 91, 95, 99, 103], [84, 85], [86, 87])}.items():
            nur(A, 'fingA' + q, .85); nur(B, 'fingB' + q, .9); nur(C, 'fingC' + q); nur(DA, 'daumA' + q, .9); nur(DB, 'daumB' + q, .9)
        kopf = S[:, [2, 3, 4, 5, 7, 17]].any(1) & (v[:, 2] > G['kopf'][0][2] + .0); W[kopf] = 0; W[kopf, NAMEN.index('kopf')] = 1
        k = NAMEN.index('kiefer'); W[~S[:, [7, 8, 22]].any(1), k] = 0; W /= np.maximum(W.sum(1), 1e-6)[:, None]
        ev = []; ef = []
        for s in ('L', 'R'):
            a, b = hole(bpy.data.objects[f'{name}.eye.{s}']); a = a - np.array(o.matrix_world.translation); ef += [tuple(i + sum(map(len, ev)) for i in t) for t in b]; ev.append(a)
        fl = np.array([t if len(t) == 4 else (*t, -1) for t in f], np.int32)
        np.savez_compressed(f'{HIER}/basis/{ziel}.npz', v=v.astype(np.float32), f=fl, w=np.round(W, 3).astype(np.float16), sets=fs.astype(np.int16), auge_v=np.vstack(ev).astype(np.float32), auge_f=np.array([t if len(t) == 4 else (*t, -1) for t in ef], np.int32))
        print(ziel, len(v), len(f))
    # Skelett: jeder Knochen hängt starr an einem Gelenk der Kette
    zu = {'skull': 'kopf', 'ripcage': 'brust', 'hip': 'huefte', 'sacral': 'huefte', 'coccygeal': 'huefte', 'clavicle': 'schluessel', 'shoulder_scapula': 'schluessel', 'arm_humerus': 'oarm', 'arm_radius': 'uarm', 'arm_ulna': 'uarm', 'hand_center': 'hand', 'leg_femur': 'oschenkel', 'leg_patella': 'oschenkel', 'leg_tibula': 'uschenkel', 'leg_fibula': 'uschenkel', 'foot': 'fuss', 'metatarsal': 'fuss', 'spine_cervical': 'hals', 'spine_lumbar': 'bauch', 'spine_thoracic': 'brust', 'metacarpal.thumb': 'daumA', 'proximal.thumb': 'daumB', 'distal.thumb': 'daumB', 'metacarpal': 'hand'}
    V, F, W, T, n0 = [], [], [], [], 0
    for o in sorted(bpy.data.objects, key=lambda o: o.name):
        if o.type != 'MESH' or not o.name.startswith('GEO-skeletion.'): continue
        n = o.name[len('GEO-skeletion.'):]; q = n[-2:] if n[-2:] in ('.L', '.R') else ''; k = n[:-2] if q else n
        if k.split('.')[0] in ('proximal', 'middle', 'distal') and k.split('.')[1].isdigit(): ziel = 'zeh'
        elif k in ('proximal.index', 'proximal.middle', 'proximal.ring', 'proximal.little'): ziel = 'fingA'
        elif k in ('middle.index', 'middle.middle', 'middle.ring', 'middle.little'): ziel = 'fingB'
        elif k in ('distal.index', 'distal.middle', 'distal.ring', 'distal.little'): ziel = 'fingC'
        else: ziel = next(z for a, z in sorted(zu.items(), key=lambda t: -len(t[0])) if k.startswith(a))
        fein = 1 if 150 < len(o.data.vertices) < 420 and not k.startswith('spine') else 0
        v, f = hole(o, fein); v = v - np.array([-7.4105, 0, 0]); w = np.zeros((len(v), len(NAMEN)), np.float16); w[:, NAMEN.index(ziel + q)] = 1
        if k == 'skull': pass
        V.append(v); F += [tuple(i + n0 for i in t) for t in f]; W.append(w); T += [ziel] * len(f); n0 += len(v); print(k, q, len(v), end=' · ')
    V = np.vstack(V)
    np.savez_compressed(f'{HIER}/basis/skelett.npz', v=V.astype(np.float32), f=np.array([t if len(t) == 4 else (*t[:3], -1) for t in F], np.int32), w=np.vstack(W), auge_v=np.zeros((0, 3)), auge_f=np.zeros((0, 4), int), sets=np.zeros(len(F), np.int16))
    o = bpy.data.objects['Skull - Realistic']; v, f = hole(o, 0); v -= v.mean(0); np.savez_compressed(f'{HIER}/basis/schaedel.npz', v=v.astype(np.float32), f=np.array([t if len(t) == 4 else (*t[:3], -1) for t in f], np.int32))
    print('\nskelett', len(V), len(F))
if __name__ == '__main__': main(sys.argv[1])
