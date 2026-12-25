import bpy, math, random
import numpy as np
from kernel import *
from mats import G, S

def prototypes(col, M):
    rng=random.Random(7); P=[]
    def mk(name, tiers, extra=None):
        mb=MB()
        for t in tiers: tier(mb,*t)
        if extra: extra(mb)
        o=mb.build(name,M,col); o['h']=max(v[2] for v in mb.v); o['w']=max(v[0] for v in mb.v)-min(v[0] for v in mb.v); o['d']=max(v[1] for v in mb.v)-min(v[1] for v in mb.v); P.append(o); return o
    F=lambda **k: city_facade(rng,**k); blind=dict(skip=.8)
    def clutter(n,x,y,z,sx,sy):
        def f(mb):
            for _ in range(n):
                w,d,h=rng.uniform(1.2,4),rng.uniform(1.2,4),rng.uniform(.8,2.8); tier(mb,(x+rng.uniform(-sx,sx),y+rng.uniform(-sy,sy)),w,d,z-.2,z+h,.02,plain,(.25,.25))
        return f
    mk('P01_LowCourt',[((0,0),24,20,-6,9,.03,F()),((-7,4),8,10,8,13,.03,F())],clutter(5,3,-2,8,7,5))
    mk('P02_TwoStep',[((0,0),20,18,-6,11,.04,F()),((2,1),13,12,10,18,.04,F())],clutter(4,2,1,17,4,3))
    mk('P03_LongSlab',[((0,0),38,14,-6,13,.05,F(bay=3.0)),((-10,0),12,10,12,18,.05,F())],clutter(6,8,0,12,8,3))
    mk('P04_CourtRing',[((0,-11),32,9,-6,12,.03,F()),((0,11),32,9,-6,14,.03,F()),((-12,0),8,14,-6,11,.02,F()),((12,0),8,14,-6,12,.02,F()),((0,0),17,14,-6,1,0,plain)],clutter(4,0,11,13,12,2))
    mk('P05_Terraces',[((0,0),30,28,-6,8,.12,F()),((0,0),23,21,7,15,.12,F()),((0,0),16,14,14,22,.12,F()),((0,0),9,8,21,27,.10,F(**blind))])
    mk('P06_TwinPylon',[((-8,0),11,18,-6,44,.075,F(floor=5,slit=(.7,3),skip=.55)),((8,0),11,18,-6,47,.075,F(floor=5,slit=(.7,3),skip=.55)),((0,1),9,13,-6,38,.03,F(skip=.2)),((0,0),34,26,-6,7,.10,F(**blind))])
    mk('P07_GateBlock',[((-9.5,0),16,24,-6,40,(.15,0,.13,.13),F(bay=5,skip=.7)),((9.5,0),16,24,-6,40,(0,.15,.13,.13),F(bay=5,skip=.7)),((0,2),9,18,-6,37,.05,F(skip=.1,lit=.12)),((0,0),25,16,39,43,-.03,F(cornice=False,skip=1))])
    mk('P08_Colonnade',[((0,0),44,20,-6,5,.02,plain),((0,0),40,16,4,15,.0,F(floor=9,bay=2.6,slit=(.6,5.5),skip=0,lit=.03,colonnade=True)),((0,0),43,19,14.5,17,0,plain)],clutter(5,0,0,16.5,17,6))
    mk('P09_Granary',[((x*9,y*8.5),8.6,8,-6,h,.05,F(**blind)) for x,y,h in [(-1,-1,9),(0,-1,12),(1,-1,8),(-1,0,13),(0,0,17),(1,0,11),(-1,1,8),(0,1,11),(1,1,15)]])
    mk('P10_Mastaba',[((0,0),56,46,-6,15,.18,F(bay=5.5,skip=.75)),((0,0),44,35,14,27,.18,F(bay=4.4,skip=.5)),((0,0),35,27,26,29,-.05,plain),((0,0),26,19,28.5,35,.05,F()),((0,0),29,22,34.5,37,0,plain)],clutter(6,0,0,36,10,7))
    return P

def canyon_half(y): return np.interp(y,[60,300,520,760,1150,1700,2400,3000],[150,125,104,185,360,600,860,1080])
def canyon_mid(y): return 42*math.sin(y*.0021)+.02*y
def basin_z(y): return max(0.,(y-900)*.028)

LANDMARKS=((-.66,600,9,1.35),(.46,700,6,1.55),(-.62,900,9,1.7),(.12,990,5,1.7),(.66,1180,9,1.9),(-.25,1290,5,2.0),(.42,1520,6,2.3),(-.60,1640,9,2.3),(-.10,1900,5,2.3),(.62,2050,6,2.5))   # (x as fraction of canyon half width, y, prototype, scale)
def avenue(y): return canyon_mid(y)+.10*float(canyon_half(y))*math.sin(y*.0031+.6)      # one clear street leading the eye to the Citadel

def layout(P, seed=2026, ymax=3000):
    """Shelf-packed districts (touching buildings, 2.5-6 m alleys) instead of random scatter with holes."""
    rng=random.Random(seed); dims=[(o['w'],o['d'],o['h']) for o in P]; pts=[]; keepout=[]
    for fx,ly,i,s in LANDMARKS:                                          # hierarchy: a few big reads, thousands of small ones
        lx=canyon_mid(ly)+fx*float(canyon_half(ly)); pts.append((lx,ly,basin_z(ly),i,rng.uniform(-.12,.12),s,s*1.15,rng.uniform(0,.35),dims[i][2]*s*1.15)); keepout.append((lx,ly,dims[i][0]*s/2+2.5,dims[i][1]*s/2+2.5))
    base=[14,14,10,9,7,.0,.0,4,11,.6]; y=70.0
    while y<ymax:
        hw=float(canyon_half(y)); mid=canyon_mid(y); x=mid-hw; near=y<420; rowd=0
        ang=.10*math.sin(y*.004)
        while x<mid+hw:
            w=base[:]
            if y>380: w[5]=.9; w[6]=1.1; w[9]=2.2
            i=rng.choices(range(10),w)[0]; rot90=rng.random()<.35; dw,dd,h=dims[i]; fw,fd=(dd,dw) if rot90 else (dw,dd)
            s=rng.uniform(.56,.82); sz=s*rng.uniform(1.10,1.55)
            px,py=x+fw*s/2-240,y-3200; c,q=math.cos(math.radians(34)),math.sin(math.radians(34)); in_plinth=abs(px*c+py*q)<590 and abs(-px*q+py*c)<455
            bx=x+fw*s/2; blocked=abs(bx-avenue(y))<fw*s/2+6 or any(abs(bx-kx)<kw+fw*s/2 and abs(y-ky)<kd+fd*s/2 for kx,ky,kw,kd in keepout)
            if rng.random()>.035 and not in_plinth and not blocked: pts.append((x+fw*s/2, y+rng.uniform(-3,3)+ang*(x-mid), basin_z(y), i, (math.pi/2 if rot90 else 0)+rng.choice((0,math.pi))+ang+rng.uniform(-.03,.03), s, sz, rng.random(), h*sz))
            x+=fw*s+(rng.uniform(1.2,3.5) if rng.random()>.10 else rng.uniform(7,15)); rowd=max(rowd,min(fd*s,30))
        y+=rowd*.86+(2.0 if rng.random()>.16 else 11)
    return np.array(pts)

def instancer(pts, proto_col, col, f0_prop='city_build_override', dur=20, spread=32):
    me=bpy.data.meshes.new('City_Points'); me.from_pydata(pts[:,:3].tolist(),[],[]); n=len(pts)
    def at(nm,ty,vals): a=me.attributes.new(nm,ty,'POINT'); a.data.foreach_set('vector' if ty=='FLOAT_VECTOR' else 'value',np.asarray(vals).ravel())
    at('proto','INT',pts[:,3].astype(np.int32)); at('rot','FLOAT',pts[:,4]); at('scl','FLOAT_VECTOR',np.stack([pts[:,5],pts[:,5],pts[:,6]],1).astype(np.float32)); at('seed','FLOAT',pts[:,7]); at('hgt','FLOAT',pts[:,8])
    d=(pts[:,1]-pts[:,1].min())/np.ptp(pts[:,1]); at('delay','FLOAT',np.clip(d*.82+.18*pts[:,7],0,1))
    ob=bpy.data.objects.new('City_Instances',me); col.objects.link(ob)
    ng=bpy.data.node_groups.new('GN_City_Rise','GeometryNodeTree'); I=ng.interface
    I.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); sb=I.new_socket('Build Start',in_out='INPUT',socket_type='NodeSocketFloat'); sb.default_value=-1000; I.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    g=G(ng); gi=g.n('NodeGroupInput'); go=g.n('NodeGroupOutput'); L=ng.links.new
    def named(nm,ty): x=g.n('GeometryNodeInputNamedAttribute',data_type=ty); x.inputs['Name'].default_value=nm; return x.outputs['Attribute']
    ci=g.n('GeometryNodeCollectionInfo',transform_space='ORIGINAL'); ci.inputs['Collection'].default_value=proto_col; ci.inputs['Separate Children'].default_value=True; ci.inputs['Reset Children'].default_value=True
    iop=g.n('GeometryNodeInstanceOnPoints'); L(gi.outputs['Geometry'],iop.inputs['Points']); L(ci.outputs[0],iop.inputs['Instance']); iop.inputs['Pick Instance'].default_value=True; L(named('proto','INT'),iop.inputs['Instance Index'])
    cx=g.n('ShaderNodeCombineXYZ'); L(named('rot','FLOAT'),cx.inputs[2]); e2r=g.n('FunctionNodeEulerToRotation'); L(cx.outputs[0],e2r.inputs[0]); L(e2r.outputs[0],iop.inputs['Rotation']); L(named('scl','FLOAT_VECTOR'),iop.inputs['Scale'])
    fr=g.n('GeometryNodeInputSceneTime').outputs['Frame']
    t=g.math('DIVIDE',g.math('SUBTRACT',g.math('SUBTRACT',fr,gi.outputs['Build Start']),g.math('MULTIPLY',named('delay','FLOAT'),spread)),dur,True)
    ease=g.math('POWER',g.math('SUBTRACT',1.0,t),3.0); dz=g.math('MULTIPLY',ease,g.math('MULTIPLY',g.math('ADD',named('hgt','FLOAT'),12.0),-1.0))
    tz=g.n('ShaderNodeCombineXYZ'); g.set(tz.inputs[2],dz); tr=g.n('GeometryNodeTranslateInstances'); L(iop.outputs[0],tr.inputs['Instances']); L(tz.outputs[0],tr.inputs['Translation']); tr.inputs['Local Space'].default_value=False
    st=g.n('GeometryNodeStoreNamedAttribute',data_type='FLOAT',domain='INSTANCE'); L(tr.outputs[0],st.inputs['Geometry']); st.inputs['Name'].default_value='b_seed'; L(named('seed','FLOAT'),st.inputs['Value']); L(st.outputs[0],go.inputs[0])
    md=ob.modifiers.new('CityRise','NODES'); md.node_group=ng; getattr(md.properties.inputs,sb.identifier).value=-1000.0
    fc=ob.driver_add(f'modifiers["CityRise"].properties.inputs.{sb.identifier}.value'); dr=fc.driver; dr.type='AVERAGE'; v=dr.variables.new(); v.type='SINGLE_PROP'; tg=v.targets[0]; tg.id_type='SCENE'; tg.id=bpy.context.scene; tg.data_path=f'["{f0_prop}"]'; tg.use_fallback_value=True; tg.fallback_value=-1000.0
    return ob
