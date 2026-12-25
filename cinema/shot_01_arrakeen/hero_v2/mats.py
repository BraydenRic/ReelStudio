"""Node helpers + one layered mineral shader used for everything stone, sand or plaster."""
import bpy, json, math
from pathlib import Path
import numpy as np
from config import *

# ---------------------------------------------------------------- node helpers
def S(socks, name, typ=None):
    for s in socks:
        if s.name == name and s.enabled and (typ is None or s.type == typ): return s
    raise KeyError(f'{name}/{typ} not in {[(s.name, s.type, s.enabled) for s in socks]}')

class G:
    """Thin wrapper that keeps node graphs readable as expressions."""
    def __init__(s, nt): s.nt = nt
    def n(s, t, **kw):
        x = s.nt.nodes.new(t)
        for k, v in kw.items(): setattr(x, k, v)
        return x
    def set(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.nt.links.new(v, sock)
        elif v is not None: sock.default_value = v
    def math(s, op, a, b=None, clamp=False):
        x = s.n('ShaderNodeMath', operation=op, use_clamp=clamp); s.set(x.inputs[0], a); s.set(x.inputs[1], b); return x.outputs[0]
    def add(s, a, b): return s.math('ADD', a, b)
    def mul(s, a, b): return s.math('MULTIPLY', a, b)
    def sub(s, a, b): return s.math('SUBTRACT', a, b)
    def mix(s, f, a, b, blend='MIX'):
        x = s.n('ShaderNodeMix', data_type='RGBA', blend_type=blend, clamp_factor=True)
        s.set(S(x.inputs, 'Factor', 'VALUE'), f); s.set(S(x.inputs, 'A', 'RGBA'), a); s.set(S(x.inputs, 'B', 'RGBA'), b); return S(x.outputs, 'Result', 'RGBA')
    def mixf(s, f, a, b):
        x = s.n('ShaderNodeMix', data_type='FLOAT', clamp_factor=True)
        s.set(S(x.inputs, 'Factor', 'VALUE'), f); s.set(S(x.inputs, 'A', 'VALUE'), a); s.set(S(x.inputs, 'B', 'VALUE'), b); return S(x.outputs, 'Result', 'VALUE')
    def ramp(s, v, lo, hi, a=0.0, b=1.0, smooth=True):
        x = s.n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP' if smooth else 'LINEAR'); s.set(x.inputs['Value'], v)
        for k, q in (('From Min', lo), ('From Max', hi), ('To Min', a), ('To Max', b)): x.inputs[k].default_value = q
        return x.outputs['Result']
    def noise(s, vec, scale, detail=4.0, rough=0.55, distortion=0.0):
        x = s.n('ShaderNodeTexNoise'); s.set(x.inputs['Vector'], vec)
        for k, q in (('Scale', scale), ('Detail', detail), ('Roughness', rough), ('Distortion', distortion)): x.inputs[k].default_value = q
        return x.outputs[0]
    def voronoi_edge(s, vec, scale):
        x = s.n('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE'); s.set(x.inputs['Vector'], vec); x.inputs['Scale'].default_value = scale; return x.outputs[0]
    def vmap(s, v, xyz=(1, 1, 1), add=None, rot=None):
        x = s.n('ShaderNodeMapping'); s.set(x.inputs['Vector'], v); x.inputs['Scale'].default_value = xyz
        if rot is not None: x.inputs['Rotation'].default_value = rot
        if add is not None: s.set(x.inputs['Location'], add)
        return x.outputs[0]
    def xyz(s, v): x = s.n('ShaderNodeSeparateXYZ'); s.set(x.inputs[0], v); return x.outputs
    def vec(s, a=0.0, b=0.0, c=0.0):
        x = s.n('ShaderNodeCombineXYZ'); [s.set(x.inputs[i], q) for i, q in enumerate((a, b, c))]; return x.outputs[0]
    def attr(s, name, typ='GEOMETRY'): return s.n('ShaderNodeAttribute', attribute_name=name, attribute_type=typ).outputs['Fac']
    def geo(s): return s.n('ShaderNodeNewGeometry').outputs
    def ao(s, dist, samples=4, local=False):
        x = s.n('ShaderNodeAmbientOcclusion', samples=samples, only_local=local); x.inputs['Distance'].default_value = dist; return x.outputs['AO']
    def img(s, path, vec, data=True, box=None):
        x = s.n('ShaderNodeTexImage'); x.image = image(path, data)
        if box is not None: x.projection = 'BOX'; x.projection_blend = box
        s.set(x.inputs['Vector'], vec); return x.outputs['Color']

def image(path, data=True):
    im = bpy.data.images.load(str(path), check_existing=True)
    if data: im.colorspace_settings.name = 'Non-Color'
    return im

# ---------------------------------------------------------------- texture sources
V1_PACKS = {'Concrete012': 'ambientcg/Concrete012/Concrete012_4K-JPG', 'Ground097': 'ambientcg/Ground097/Ground097_4K-JPG', 'Rock029': 'ambientcg/Rock029/Rock029_4K-JPG', 'Ground096B': 'ambientcg/Ground096B/Ground096B_4K-JPG'}
def pack(name):
    """Resolve a pack to {diff, nor, rough, disp}. V2 packs carry 32-bit EXR height and normals."""
    if name in V1_PACKS:
        p = str(RAW / V1_PACKS[name]); return dict(diff=p + '_Color.jpg', nor=p + '_NormalGL.jpg', rough=p + '_Roughness.jpg', disp=p + '_Displacement.jpg')
    d = V2 / 'textures' / name / 'textures'
    if not d.is_dir(): raise FileNotFoundError(f'texture pack {name} missing under {d}')
    pick = lambda *c: next(str(d / f'{name}_{x}') for x in c if (d / f'{name}_{x}').is_file())
    return dict(diff=pick('diff_4k.jpg'), nor=pick('nor_gl_4k.exr'), rough=pick('rough_4k.exr', 'rough_4k.jpg'), disp=pick('disp_4k.exr', 'disp_4k.png'))

_MEANS = Path(__file__).with_name('_tex_means.json')
def tex_mean(path):
    """Linear mean RGB, cached on disk: lets every material be authored as a target albedo instead of a mystery multiplier."""
    key = '/'.join(Path(path).parts[-3:]); db = json.loads(_MEANS.read_text()) if _MEANS.is_file() else {}
    if key not in db:
        import OpenImageIO as oiio
        b = oiio.ImageBuf(str(path)); small = oiio.ImageBufAlgo.resize(b, roi=oiio.ROI(0, 256, 0, 256, 0, 1, 0, min(3, b.nchannels)))
        a = small.get_pixels(oiio.FLOAT).reshape(-1, min(3, b.nchannels)); a = a[a.sum(1) > .02] if (a.sum(1) > .02).any() else a   # ignore black atlas gutters
        m = a.mean(0) if str(path).endswith('.exr') else np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4).mean(0)
        db[key] = [float(x) for x in np.resize(m, 3)]; _MEANS.write_text(json.dumps(db, indent=1, sort_keys=True))
    return db[key]

# ---------------------------------------------------------------- the layered mineral shader
def mineral(name, src, target, tile=1.0, coords='uvm', hue=.35, contrast=1.0, seed=False, detail=None, macro=(.02, .3), streak=0.0, streak_freq=.35,
            ao=None, dust=None, dust_col=DUST, nor=.8, bump=0.0, disp=None, rough=(.75, .97), strata=None, stain=None, cavity_tint=(.42, .34, .28), spec=.22, tweak=None):
    """
    src    pack name or {diff,nor,rough,disp} dict (scan maps).     target  linear albedo the surface must average to.
    coords 'uvm' metric UVs | 'world' box-projected world space (one continuous rock across kitbashed pieces) | 'object' | 'model' scan UVs.
    hue    how much of the photo's own colour variation survives the regrade.    detail (src, tile, mix) second photographic scale.
    ao     (distance_m, strength) crevice grime.   dust (amount, nz_lo, nz_hi) wind-laid sand on up-facing ledges.
    disp   (metres, midlevel) TRUE displacement from the height map, method BOTH.   strata (amount, metres_per_band).
    tweak  fn(g, colour, rough, ctx) -> (colour, rough) for one-off layers.
    """
    m = bpy.data.materials.new(name); nt = m.node_tree; nt.nodes.clear(); g = G(nt); L = nt.links.new
    out = g.n('ShaderNodeOutputMaterial'); b = g.n('ShaderNodeBsdfPrincipled'); L(b.outputs[0], out.inputs['Surface'])
    geo = g.geo(); pos = geo['Position']; nrm = geo['Normal']; objc = g.n('ShaderNodeTexCoord').outputs['Object']; sd = None; off = None
    if seed:
        sd = g.attr('b_seed', 'INSTANCER'); off = g.vec(g.mul(sd, 37.3), g.mul(sd, 91.7), 0)
        pos = g.n('ShaderNodeVectorMath', operation='ADD'); L(objc, pos.inputs[0]); L(g.vec(g.mul(sd, 911.0), g.mul(sd, 377.0), 0), pos.inputs[1]); pos = pos.outputs[0]   # instances translate during the build: object space cannot swim
    maps = pack(src) if isinstance(src, str) else src
    def sample(mp, t, which, data=True):
        if coords == 'uvm':   return g.img(mp[which], g.vmap(g.n('ShaderNodeUVMap', uv_map='UVm').outputs[0], (1 / t,) * 3, off), data)
        if coords == 'model' and mp is maps: return g.img(mp[which], g.n('ShaderNodeUVMap', uv_map='UVMap').outputs[0], data)
        return g.img(mp[which], g.vmap(objc if coords == 'object' else pos, (1 / t,) * 3), data, box=.25)
    def ratio(mp, t):
        c = sample(mp, t, 'diff', False); mean = tex_mean(mp['diff']); d = g.n('ShaderNodeVectorMath', operation='DIVIDE'); L(c, d.inputs[0]); d.inputs[1].default_value = [max(x, .01) for x in mean]
        bw = g.n('ShaderNodeRGBToBW'); L(d.outputs[0], bw.inputs[0]); return g.mix(hue, bw.outputs[0], d.outputs[0])
    r = ratio(maps, tile)
    if detail: dmaps = pack(detail[0]) if isinstance(detail[0], str) else detail[0]; r = g.mix(detail[2], r, ratio(dmaps, detail[1]))
    if contrast != 1.0: gm = g.n('ShaderNodeGamma'); L(r, gm.inputs[0]); gm.inputs[1].default_value = contrast; r = gm.outputs[0]
    c = g.mix(1.0, r, (*target, 1), 'MULTIPLY')
    mac = g.noise(pos, macro[0], 6.0, .62); k = macro[1]; c = g.mix(1.0, c, g.mix(g.ramp(mac, .30, .70), (1 - k, 1 - k * 1.05, 1 - k * 1.12, 1), (1 + k * .55, 1 + k * .5, 1 + k * .42, 1)), 'MULTIPLY')
    nz = g.xyz(nrm)[2]
    if strata:                                                              # sedimentary beds follow world Z, so they line up across separate scans
        z = g.add(g.xyz(pos)[2], g.mul(g.sub(g.noise(pos, .010, 3), .5), 46)); bed = g.noise(g.vec(0, 0, z), 1 / strata[1], 7, .78)
        c = g.mix(g.mul(g.ramp(bed, .36, .62), strata[0]), c, g.mix(1.0, c, (.50, .40, .33, 1), 'MULTIPLY')); c = g.mix(g.mul(g.ramp(bed, .60, .74), strata[0]), c, g.mix(1.0, c, (1.50, 1.36, 1.20, 1), 'MULTIPLY'))
    if streak:                                                              # rain and sandblast streaks only where the wall is vertical
        sv = g.noise(g.vmap(pos, (1, 1, .05)), streak_freq, 5, .68); vert = g.sub(1.0, g.math('ABSOLUTE', nz)); c = g.mix(g.mul(g.mul(g.ramp(sv, .47, .72), vert), streak), c, g.mix(1.0, c, (.40, .33, .27, 1), 'MULTIPLY'))
    if stain: c = g.mix(g.mul(g.ramp(g.noise(pos, stain[1], 6, .7, .6), .52, .66), stain[0]), c, g.mix(1.0, c, (*stain[2], 1), 'MULTIPLY'))
    if seed:
        hs = g.n('ShaderNodeHueSaturation'); g.set(hs.inputs['Value'], g.ramp(sd, 0, 1, .66, 1.22, False)); g.set(hs.inputs['Hue'], g.ramp(g.math('FRACT', g.mul(sd, 7.13)), 0, 1, .486, .512, False)); g.set(hs.inputs['Saturation'], g.ramp(g.math('FRACT', g.mul(sd, 3.7)), 0, 1, .70, 1.18, False)); g.set(hs.inputs['Color'], c); c = hs.outputs[0]
    rg = g.ramp(sample(maps, tile, 'rough'), 0, 1, *rough, smooth=False)
    if ao: occ = g.ramp(g.ao(ao[0]), .25, .92); c = g.mix(g.mul(g.sub(1.0, occ), ao[1]), c, g.mix(1.0, c, (*cavity_tint, 1), 'MULTIPLY'))
    if dust:
        dm = g.mul(g.ramp(nz, dust[1], dust[2]), g.ramp(g.noise(pos, .9 / max(tile, .05) if len(dust) < 4 else dust[3], 6, .66), .62 - dust[0] * .42, .78 - dust[0] * .40)); c = g.mix(dm, c, (*dust_col, 1)); rg = g.mixf(dm, rg, .97)
    if tweak: c, rg = tweak(g, c, rg, dict(pos=pos, nrm=nrm, nz=nz, obj=objc, seed=sd, sample=sample, maps=maps, bsdf=b, mat=m))
    last = None
    if nor and coords in ('uvm', 'model') and not disp:
        nm = g.n('ShaderNodeNormalMap', uv_map='UVm' if coords == 'uvm' else 'UVMap'); nm.inputs['Strength'].default_value = nor; L(sample(maps, tile, 'nor'), nm.inputs['Color']); last = nm.outputs[0]
    if bump:                                                                # photographic height for box-projected rock; fine grain where the scan runs out of resolution
        h = sample(maps, tile, 'disp') if coords in ('world', 'object') else None
        if detail: hd = sample(dmaps, detail[1], 'disp'); h = g.add(h, g.mul(hd, .6)) if h is not None else hd
        fine = g.mul(g.noise(pos, 7.0 / (detail[1] if detail else tile), 7, .66), .35); h = g.add(h, fine) if h is not None else fine
        bp = g.n('ShaderNodeBump'); bp.inputs['Strength'].default_value = 1.0; bp.inputs['Distance'].default_value = bump; L(h, bp.inputs['Height'])
        if last is not None: L(last, bp.inputs['Normal'])
        last = bp.outputs[0]
    if last is not None: L(last, b.inputs['Normal'])
    if disp:
        d = g.n('ShaderNodeDisplacement'); d.inputs['Scale'].default_value = disp[0]; d.inputs['Midlevel'].default_value = disp[1]
        L(g.add(sample(maps, tile, 'disp'), g.mul(g.sub(g.noise(pos, 38.0, 5, .7), .5), .10)), d.inputs['Height']); L(d.outputs[0], out.inputs['Displacement']); m.displacement_method = 'BOTH'
    g.set(b.inputs['Base Color'], c); g.set(b.inputs['Roughness'], rg); b.inputs['Specular IOR Level'].default_value = spec; b.inputs['Diffuse Roughness'].default_value = .7
    return m

def flat(name, col, rough=.9, emit=None, strength=0.0, metallic=0.0):
    m = bpy.data.materials.new(name); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metallic
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = strength
    return m

def weather_prop(m, sat=.35, tint=(.92, .78, .60), dark=.75, dust=.55, dust_col=DUST):
    """Regrade a scanned prop's own material in place: sun-bleach the paint, then cake it in the same dust as the terrace."""
    if m.get('v2_weathered'): return m
    g = G(m.node_tree); b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if b is None: return m
    s = b.inputs['Base Color']; src = s.links[0].from_socket if s.is_linked else tuple(s.default_value)
    hs = g.n('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = sat; hs.inputs['Value'].default_value = dark; g.set(hs.inputs['Color'], src)
    c = g.mix(1.0, hs.outputs[0], (*tint, 1), 'MULTIPLY'); geo = g.geo(); obj = g.n('ShaderNodeTexCoord').outputs['Object']
    grime = g.ramp(g.ao(.12, 4), .3, .95); c = g.mix(g.mul(g.sub(1.0, grime), .8), c, g.mix(1.0, c, (.30, .22, .16, 1), 'MULTIPLY'))
    cover = g.math('MAXIMUM', g.ramp(g.xyz(geo['Normal'])[2], .25, .85), g.ramp(g.noise(obj, 5.0, 6, .68), .72 - dust * .35, .86 - dust * .25))
    c = g.mix(g.mul(cover, dust), c, (*dust_col, 1)); g.set(s, c); r = b.inputs['Roughness']; rs = r.links[0].from_socket if r.is_linked else r.default_value; g.set(r, g.mixf(g.mul(cover, dust), rs, .95)); m['v2_weathered'] = True
    return m
