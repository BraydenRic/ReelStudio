"""Append Poly Haven scans once, pick a LOD, bake the object transform into the mesh and hand back plain mesh datablocks."""
import bpy, re
import numpy as np
from config import *
from mats import mineral, weather_prop

_cache = {}
def scan(key, pattern='', lod=''):
    """All meshes of a model whose name matches regex `pattern` at `lod`. Returns {name: mesh}; repeated calls share data."""
    ck = (key, pattern, lod)
    if ck in _cache: return _cache[ck]
    files = sorted((V2 / 'models' / key).glob('*.blend'))
    if not files: raise FileNotFoundError(f'scan {key} has no .blend under {V2 / "models" / key}')
    with bpy.data.libraries.load(str(files[0]), link=False) as (src, dst):
        dst.objects = [n for n in src.objects if re.search(pattern, n) and (not lod or n.endswith(lod))]
    res = {}
    for o in dst.objects:
        if o is None or o.type != 'MESH': continue
        me = o.data; me.transform(o.matrix_basis); res[re.sub(r'_LOD\d$', '', o.name)] = me; me['scan'] = key      # bake placement so callers can treat the mesh as origin-based
    for o in list(dst.objects):
        if o is not None: bpy.data.objects.remove(o)
    if not res: raise KeyError(f'no object in {key} matches /{pattern}/ {lod}')
    _cache[ck] = res; return res

def scan_maps(me):
    """Pull the photographed maps out of a scan's own material so it can be regraded through mats.mineral."""
    found = {}
    for n in me.materials[0].node_tree.nodes:
        if n.type != 'TEX_IMAGE' or n.image is None: continue
        f = n.image.name.lower(); k = 'diff' if 'diff' in f or '_col' in f else 'nor' if '_nor' in f else 'rough' if 'rough' in f else 'arm' if '_arm' in f else 'disp' if 'disp' in f else None
        if k: found[k] = bpy.path.abspath(n.image.filepath, library=n.image.library)
    if 'rough' not in found: found['rough'] = found.get('arm', found['diff'])
    return found

def center(me, base=True):
    """Recentre a mesh on its footprint (z=0 at the bottom). Returns size."""
    v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); lo, hi = v.min(0), v.max(0)
    if not me.get('centred'):
        v -= np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2] if base else (lo[2] + hi[2]) / 2], np.float32); me.vertices.foreach_set('co', v.ravel()); me.update(); me['centred'] = True
    return hi - lo

def put(name, me, col, loc, rot=(0, 0, 0), scale=1.0):
    o = bpy.data.objects.new(name, me); col.objects.link(o); o.location = loc; o.rotation_euler = rot; o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale; return o

def weathered(me, **kw):
    for m in me.materials:
        if m: weather_prop(m, **kw)
    return me
