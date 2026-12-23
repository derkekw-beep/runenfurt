"""Bodentexturen für die Arenen holen: Poly Haven (polyhaven.com), alle CC0. python texturen.py → werkstatt/texturen/<name>_f.jpg (Farbe) und _h.jpg (Höhe), je 1K. Der Ordner ist nicht im Repo."""
import json, os, urllib.request
from concurrent.futures import ThreadPoolExecutor
ORT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'texturen')
NAMEN = '''brown_mud_leaves_01 forrest_ground_01 forest_ground_04 aerial_rocks_02 aerial_grass_rock rocky_terrain_02 leafy_grass sparse_grass grass_path_2 brown_mud_03 brown_mud_dry mud_cracked_dry_03
burned_ground_01 snow_02 snow_field_aerial cobblestone_floor_08 monastery_stone_floor medieval_blocks_05 rocks_ground_05 river_small_rocks gravel_floor_02 dry_riverbed_rock withered_grass mossy_cobblestone
rock_ground_02 moon_01 gray_rocks rocky_trail slab_tiles volcanic_rock_tiles lichen_rock roots forest_leaves_02 coast_sand_01 dark_rock mud_forest mossy_rock rock_boulder_cracked stone_pathway ganges_river_pebbles'''.split()
def hol(u, z=None):
    d = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'asset-fetch'}), timeout=60).read()
    if z: open(z, 'wb').write(d)
    return d
def eins(n):
    if os.path.exists(f'{ORT}/{n}_h.jpg'): return n
    try: f = json.loads(hol(f'https://api.polyhaven.com/files/{n}')); hol(f['Diffuse']['1k']['jpg']['url'], f'{ORT}/{n}_f.jpg'); hol(f['Displacement']['1k']['jpg']['url'], f'{ORT}/{n}_h.jpg'); return n
    except Exception as e: return f'{n}: {e}'
if __name__ == '__main__':
    os.makedirs(ORT, exist_ok=True)
    with ThreadPoolExecutor(6) as p: print(*p.map(eins, NAMEN), sep='\n')
