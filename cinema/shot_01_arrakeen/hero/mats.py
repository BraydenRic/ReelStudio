import bpy, math, json, os
from pathlib import Path
SHOT=Path(os.environ.get('ARK_SHOT_DIR','/home/lm1/BibleVerseDaily/cinema/shot_01_arrakeen'))
RAW=SHOT/'assets_raw'; _MAN=json.loads((RAW/'asset_manifest.json').read_text())
def asset(p): return str(RAW/str(p).split('/assets_raw/')[-1])      # manifest stores laptop-absolute paths; re-root them for Colab
def S(socks, name, typ=None):
    for s in socks:
        if s.name==name and s.enabled and (typ is None or s.type==typ): return s
    raise KeyError(f'{name}/{typ} not in {[(s.name,s.type,s.enabled) for s in socks]}')
class G:
    def __init__(s, nt): s.nt=nt
    def n(s, t, **kw):
        x=s.nt.nodes.new(t)
        for k,v in kw.items(): setattr(x,k,v)
        return x
    def set(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.nt.links.new(v, sock)
        elif v is not None: sock.default_value=v
    def math(s, op, a, b=None, clamp=False):
        x=s.n('ShaderNodeMath',operation=op,use_clamp=clamp); s.set(x.inputs[0],a); s.set(x.inputs[1],b); return x.outputs[0]
    def mix(s, f, a, b, blend='MIX'):
        x=s.n('ShaderNodeMix',data_type='RGBA',blend_type=blend,clamp_factor=True)
        s.set(S(x.inputs,'Factor','VALUE'),f); s.set(S(x.inputs,'A','RGBA'),a); s.set(S(x.inputs,'B','RGBA'),b); return S(x.outputs,'Result','RGBA')
    def mixf(s, f, a, b):
        x=s.n('ShaderNodeMix',data_type='FLOAT',clamp_factor=True)
        s.set(S(x.inputs,'Factor','VALUE'),f); s.set(S(x.inputs,'A','VALUE'),a); s.set(S(x.inputs,'B','VALUE'),b); return S(x.outputs,'Result','VALUE')
    def ramp(s, v, lo, hi, a=0.0, b=1.0):
        x=s.n('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP'); s.set(x.inputs['Value'],v)
        for k,q in (('From Min',lo),('From Max',hi),('To Min',a),('To Max',b)): x.inputs[k].default_value=q
        return x.outputs['Result']
    def noise(s, vec, scale, detail=4.0, rough=0.55):
        x=s.n('ShaderNodeTexNoise'); s.set(x.inputs['Vector'],vec); x.inputs['Scale'].default_value=scale; x.inputs['Detail'].default_value=detail; x.inputs['Roughness'].default_value=rough
        return x.outputs[0]
    def vmul(s, v, xyz, add=None):
        x=s.n('ShaderNodeMapping'); s.set(x.inputs['Vector'],v); x.inputs['Scale'].default_value=xyz
        if add is not None: s.set(x.inputs['Location'],add)
        return x.outputs[0]
    def tex(s, pack, m, vec, data=True):
        x=s.n('ShaderNodeTexImage'); x.image=bpy.data.images.load(asset(_MAN['textures'][pack]['maps'][m]),check_existing=True)
        if data: x.image.colorspace_settings.name='Non-Color'
        s.set(x.inputs['Vector'],vec); return x.outputs['Color']

ALBEDO={'large_sandstone_blocks':.095,'sandstone_blocks_08':.300,'old_sandstone_02':.158,'red_sandstone_wall':.219,'ribbed_concrete_wall':.080,'concrete_wall_007':.227,'cliff_side':.114,'sand_01':.313,'Rock029':.111,'Ground097':.383,'Ground096B':.630,'Concrete012':.219,'Fabric061':.269}

def stone(name, pack, tile, target, tint=(1,1,1), tint_mix=0.5, macro=(0.012,0.35), streak=0.35, sand=0.0, sand_col=(.46,.31,.18,1), normal=0.8, bump_dist=0.03, seed=True, tile2=None, rough=(0.78,0.95), strata=0.0, feather=0.0):
    """One parametric mineral shader: levelled PBR + world macro break-up + streaks + sand on ledges."""
    m=bpy.data.materials.new(name); g=G(m.node_tree); m.node_tree.nodes.clear()
    out=g.n('ShaderNodeOutputMaterial'); b=g.n('ShaderNodeBsdfPrincipled'); m.node_tree.links.new(b.outputs[0],out.inputs['Surface'])
    geo=g.n('ShaderNodeNewGeometry'); uv=g.n('ShaderNodeUVMap',uv_map='UVm').outputs[0]; pos=geo.outputs['Position']
    off=None
    if seed:
        at=g.n('ShaderNodeAttribute',attribute_type='INSTANCER',attribute_name='b_seed'); sd=at.outputs['Fac']
        cx=g.n('ShaderNodeCombineXYZ'); g.set(cx.inputs[0],g.math('MULTIPLY',sd,37.3)); g.set(cx.inputs[1],g.math('MULTIPLY',sd,91.7)); off=cx.outputs[0]
    v=g.vmul(uv,(1/tile,)*3,off); c=g.tex(pack,'Diffuse',v,False)
    k=target/ALBEDO[pack]; c=g.mix(1.0,c,(k*tint[0],k*tint[1],k*tint[2],1),'MULTIPLY')
    if tile2: c=g.mix(0.45,c,g.mix(1.0,g.tex(pack,'Diffuse',g.vmul(uv,(1/tile2,)*3),False),(k*tint[0],k*tint[1],k*tint[2],1),'MULTIPLY'))
    c=g.mix(tint_mix,c,(target*tint[0],target*tint[1],target*tint[2],1))
    mac=g.noise(pos,macro[0],5.0,0.6); c=g.mix(1.0,c,g.mix(g.ramp(mac,.35,.65),(1-macro[1],)*3+(1,),(1+macro[1]*.5,)*3+(1,)),'MULTIPLY')
    if strata:
        sx=g.n('ShaderNodeSeparateXYZ'); g.set(sx.inputs[0],pos); zz=g.math('ADD',sx.outputs[2],g.math('MULTIPLY',g.noise(pos,.012,3),26))
        cz=g.n('ShaderNodeCombineXYZ'); g.set(cz.inputs[2],zz); st=g.noise(cz.outputs[0],.16,6,.75)
        c=g.mix(g.ramp(st,.38,.62),c,g.mix(1.0,c,(1-strata,1-strata*1.15,1-strata*1.25,1),'MULTIPLY'))
    if streak:
        stv=g.noise(g.vmul(pos,(1,1,.045)),macro[0]*28,4,.65); wall=g.n('ShaderNodeSeparateXYZ'); g.set(wall.inputs[0],geo.outputs['Normal'])
        vert=g.math('SUBTRACT',1.0,g.math('ABSOLUTE',wall.outputs[2])); c=g.mix(g.math('MULTIPLY',g.ramp(stv,.5,.72),vert),c,g.mix(1.0,c,(1-streak,1-streak*1.05,1-streak*1.1,1),'MULTIPLY'))
    if seed:
        val=g.ramp(sd,0,1,.72,1.22); hs=g.n('ShaderNodeHueSaturation'); g.set(hs.inputs['Value'],val); g.set(hs.inputs['Hue'],g.ramp(g.math('FRACT',g.math('MULTIPLY',sd,7.13)),0,1,.488,.512)); g.set(hs.inputs['Saturation'],g.ramp(g.math('FRACT',g.math('MULTIPLY',sd,3.7)),0,1,.75,1.15)); g.set(hs.inputs['Color'],c); c=hs.outputs[0]
    r=g.mixf(g.tex(pack,'Rough',v),rough[0],rough[1])
    if sand:
        nz=g.n('ShaderNodeSeparateXYZ'); g.set(nz.inputs[0],geo.outputs['Normal'])
        sm=g.math('MULTIPLY',g.ramp(nz.outputs[2],.55,.9),g.ramp(g.noise(pos,.16,5,.6),.5-sand*.35,.62-sand*.1)); c=g.mix(sm,c,sand_col); r=g.mixf(sm,r,.95)
    nm=g.n('ShaderNodeNormalMap',uv_map='UVm'); nm.inputs['Strength'].default_value=normal; g.set(nm.inputs['Color'],g.tex(pack,'nor_gl',v))
    bp=g.n('ShaderNodeBump'); bp.inputs['Strength'].default_value=.6; bp.inputs['Distance'].default_value=bump_dist; g.set(bp.inputs['Height'],g.noise(pos,1.3/tile*4,6,.62)); g.set(bp.inputs['Normal'],nm.outputs[0])
    g.set(b.inputs['Base Color'],c); g.set(b.inputs['Roughness'],r); g.set(b.inputs['Normal'],bp.outputs[0]); b.inputs['Specular IOR Level'].default_value=.25; b.inputs['Diffuse Roughness'].default_value=.6
    if feather:                                                          # sand thins out grain by grain instead of ending on a polygon edge
        th=g.n('ShaderNodeAttribute',attribute_name='sand_h').outputs['Fac']; gr=g.math('MULTIPLY',g.math('SUBTRACT',g.noise(pos,55,3,.7),.5),feather*2.2)
        cov=g.ramp(g.math('ADD',th,gr),0,feather); tr=g.n('ShaderNodeBsdfTransparent'); mx=g.n('ShaderNodeMixShader'); g.set(mx.inputs[0],cov); L=m.node_tree.links.new; L(tr.outputs[0],mx.inputs[1]); L(b.outputs[0],mx.inputs[2]); L(mx.outputs[0],out.inputs['Surface'])
    return m

def flat(name, col, rough=.9, emit=None, strength=0.0, metallic=0.0):
    m=bpy.data.materials.new(name); b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metallic
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=strength
    return m

def volume_mat(name, density, color, aniso, grid=False, glow=None):
    m=bpy.data.materials.new(name); g=G(m.node_tree); m.node_tree.nodes.clear(); out=g.n('ShaderNodeOutputMaterial'); p=g.n('ShaderNodeVolumePrincipled')
    p.inputs['Color'].default_value=(*color,1); p.inputs['Anisotropy'].default_value=aniso; p.inputs['Density'].default_value=density
    p.inputs['Density Attribute'].default_value='density' if grid else ''
    if glow:                                                             # density-coupled lift: stands in for the high-order scattering we do not pay for
        vi=g.n('ShaderNodeVolumeInfo'); g.set(p.inputs['Emission Strength'],g.math('MULTIPLY',vi.outputs['Density'],density*glow[0])); p.inputs['Emission Color'].default_value=(*glow[1],1)
    m.node_tree.links.new(p.outputs[0],out.inputs['Volume']); return m
