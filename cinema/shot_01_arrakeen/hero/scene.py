import bpy, math, random
import numpy as np
from mathutils import Vector, Matrix
from kernel import *; from mats import *; import city

# ---------------- citadel ----------------
def citadel(col, M, loc=(240,3200,45), yaw=math.radians(34), H=1360.0):
    rng=random.Random(11); mb=MB()
    def face(style):
        def f(L,h,side):
            uc={0.0,L}; zc={0.0,h}; R=[]                         # R = (u0,u1,z0,z1,depth,mat), later wins
            def add(u0,u1,z0,z1,d,m=0):
                u0,u1,z0,z1=max(0,u0),min(L,u1),max(0,z0),min(h,z1)
                if u1-u0>.5 and z1-z0>.5: R.append((u0,u1,z0,z1,d,m)); uc.update((u0,u1)); zc.update((z0,z1))
            e=L*.042
            cols=[e];
            while cols[-1]<L-e-75: cols.append(cols[-1]+rng.choice((95,145,220,310))*rng.uniform(.85,1.18))
            cols[-1]=L-e
            z=16.0
            while z<h-22:                                         # bold monumental courses 95-290 m tall (no busy circuit lines)
                dz=rng.choice((95,145,215,290))*rng.uniform(.85,1.18)
                for a,b in zip(cols[:-1],cols[1:]):
                    add(a+1.8,b-1.8,z+2.0,min(z+dz-2.0,h-16),-rng.choice((0,0,2.2,5.5,10.5)))
                    if rng.random()<.24: q=rng.uniform(.32,.68); add(a+1.8,b-1.8,z+dz*q-1.3,z+dz*q+1.3,-3.6)
                    if rng.random()<.20: zz=z+dz*rng.uniform(.18,.58); add(a+(b-a)*rng.uniform(.12,.48),a+(b-a)*rng.uniform(.56,.88),zz,zz+dz*.20,-14,0)
                add(0+e,L-e,z+dz-2.0,z+dz+2.0,-6.2,0); z+=dz
            for a in cols[1:-1]: add(a-1.9,a+1.9,10,h-16,-7.0,0)       # bold vertical expansion seams
            for fz in style.get('ribs',()):                        # structural scale ribs: tight stacked bands
                for k in range(7): add(e*2,L-e*2,h*fz+k*9,h*fz+k*9+4.5,-7.5,1 if k%2 else 0)
            for fu,w,d in style.get('flutes',()): add(L*fu-w/2,L*fu+w/2,0 if style.get('through') else 26,h-10,-d,0); add(L*fu-w*.17,L*fu+w*.17,30,h-24,-d-14,1)
            for fu,fz,w,hh in style.get('gates',()):
                add(L*fu-w/2-10,L*fu+w/2+10,h*fz-8,h*fz+hh+16,-16,0); add(L*fu-w/2,L*fu+w/2,h*fz,h*fz+hh,-70,1)
                for k in range(5): add(L*fu-w/2+w*(k+.35)/5,L*fu-w/2+w*(k+.55)/5,h*fz+hh*.30,h*fz+hh*.36,-69,2)
            for _ in range(style.get('slits',0)):
                u,zz=rng.uniform(.08,.9)*L,rng.uniform(.06,.9)*h; add(u,u+rng.uniform(3,5),zz,zz+rng.uniform(14,34),-9,1)
            uc,zc=sorted(uc),sorted(zc); uc=[u for i,u in enumerate(uc) if i==0 or u-uc[i-1]>.3]; zc=[u for i,u in enumerate(zc) if i==0 or u-zc[i-1]>.3]
            U=np.array(uc); Z=np.array(zc); cu=(U[1:]+U[:-1])/2; cz=(Z[1:]+Z[:-1])/2; D=np.zeros((len(cu),len(cz))); MM=np.zeros_like(D)
            for u0,u1,z0,z1,d,m in R:
                k=np.ix_((cu>u0)&(cu<u1),(cz>z0)&(cz<z1)); D[k]=d; MM[k]=m
            return list(U),list(Z),D,MM
        return f
    # plan is in Citadel space; near corner points at camera after yaw. (centre),(w,d),z0,z1,batter
    # D1 read: leaning mass, twin lit slabs split by one deep flute, broad shaded flank, black waist, flared plinth, flat crown
    tier(mb,(0,0),1150,880,-60,238,(.30,.30,.30,.30),face(dict(flutes=[(.30,58,60),(.72,44,50)],gates=[(.50,.12,110,95)],ribs=(.70,),slits=10)),(10,14),0)
    tier(mb,(0,0),965,700,214,266,0.0,face(dict(ribs=(.12,))),(6,10),1)
    tier(mb,(40,30),960,690,258,1240,(.20,.27,.16,.16),face(dict(flutes=[(.40,56,92),(.80,38,62)],gates=[(.60,.02,84,125)],ribs=(.34,.655),slits=20)),(12,16),0)
    tier(mb,(-330,-190),330,360,240,1300,(.215,-.10,.165,-.05),face(dict(flutes=[(.72,26,45)],ribs=(.655,),slits=8)),(12,12),0)
    tier(mb,(-330,215),330,330,240,1270,(.215,-.10,-.05,.165),face(dict(ribs=(.655,),slits=8)),(12,12),0)
    tier(mb,(95,-120),400,460,252,1360,(.03,.20,.185,.02),face(dict(flutes=[(.66,30,50)],gates=[(.30,.02,52,86)],ribs=(.50,.80),slits=14)),(14,14),0)
    tier(mb,(120,150),300,300,1180,1335,(.05,.22,.0,.1),face(dict(slits=3)),(10,12),0)
    for k,(x,y,w,d,h) in enumerate([(-600,-430,150,120,150),(560,-440,170,130,190),(-120,-520,260,90,120),(300,-540,120,80,95),(-640,60,130,260,170)]): tier(mb,(x,y),w,d,-60,h,.16,face(dict(slits=5)),(5,7),3)
    o=mb.build('Citadel',M,col); o.location=loc; o.rotation_euler=(0,0,yaw); return o

# ---------------- stratified canyon butte ----------------
def butte(name, col, mat, R=(120,80), H=150, seed=0, nt=520, nz=210):
    rng=np.random.default_rng(seed); th=np.linspace(0,2*np.pi,nt,endpoint=False); zz=np.linspace(0,1,nz)
    edges=np.sort(rng.beta(1.1,1.0,38)); hard=rng.normal(0,.7,39)
    T,Z=np.meshgrid(th,zz,indexing='ij'); c=np.stack([np.cos(T).ravel(),np.sin(T).ravel(),Z.ravel()],1)
    lay=Z.ravel()+.018*fbm(c*np.array([2,2,1]),1.3,3,seed); k=np.searchsorted(edges,lay)
    lo=np.concatenate([[0],edges])[k]; hi=np.concatenate([edges,[1]])[k]; f=np.clip((lay-lo)/np.maximum(hi-lo,1e-3),0,1); lens=np.sin(np.pi*f)**.45
    ledge=hard[k]*1.5+lens*1.15                                           # rounded, differentially eroded beds
    # Irregular angular warp + modulated vertical clefts so left/right buttes read as fractured geology (never regular ribs!)
    wth = c + np.stack([.28*fbm(c*np.array([1.2,1.2,.4]),1.0,3,seed+11), .28*fbm(c*np.array([1.2,1.2,.4]),1.0,3,seed+12), np.zeros(len(c))], 1)
    base=1+.24*fbm(wth*np.array([1,1,0]),1.15,3,seed+1)
    cleft_mask = smooth(-0.15, 0.45, fbm(c*np.array([1.4,1.4,.35]),1.0,3,seed+15))
    fins=np.abs(fbm(np.stack([wth[:,0]*1.85,wth[:,1]*1.85,c[:,2]*.26],1),1.0,4,seed+2)); fins=(.5-np.minimum(fins*1.95,.5))*cleft_mask
    crv=np.abs(fbm(np.stack([wth[:,0]*5.4,wth[:,1]*5.4,c[:,2]*.75],1),1.0,3,seed+8)); r0=base-.26*smooth(.14,.48,fins)*(1-.40*Z.ravel())-.065*smooth(.10,0,crv); talus=.34*(1-smooth(0,.30,Z.ravel()))**1.6; round_top=.22*smooth(.80,1,Z.ravel())**2
    P=np.stack([np.cos(T).ravel()*R[0],np.sin(T).ravel()*R[1],Z.ravel()*H],1); s=(r0+talus-round_top-.10*Z.ravel())
    P[:,:2]*=s[:,None]; n=np.stack([np.cos(T).ravel(),np.sin(T).ravel()],1); wall=smooth(.12,.30,Z.ravel())
    P[:,:2]+=n*((ledge*wall+3.2*fbm(P,.05,4,seed+3)+2.0*fbm(P*np.array([1,1,1.7]),.13,5,seed+4))[:,None]); P[:,2]+=1.6*fbm(P,.04,3,seed+5)
    i=np.arange(nt)[:,None]*nz+np.arange(nz-1)[None,:]; j=((np.arange(nt)+1)%nt)[:,None]*nz+np.arange(nz-1)[None,:]
    F=np.stack([i,j,j+1,i+1],-1).reshape(-1,4); top=P.reshape(nt,nz,3)[:,-1]; cen=top.mean(0); V=[P]; rings=9; off=len(P); prev=np.arange(nt)*nz+nz-1; FF=[F]
    for q in range(1,rings+1):
        t=q/rings; ring=top*(1-t*.985)+cen*(t*.985); ring[:,2]+=3.0*math.sin(t*1.57)+1.3*fbm(ring,.06,3,seed+6); V.append(ring); cur=np.arange(nt)+off; off+=nt
        a=np.arange(nt); b=(a+1)%nt; FF.append(np.stack([prev[a],prev[b],cur[b],cur[a]],1)); prev=cur
    return mesh_obj(name,np.concatenate(V),np.concatenate(FF),[mat],col,None,True)

# ---------------- terrace ----------------
PAR=(math.radians(-14),(2.0,2.5))
def par_local(x,y):
    a,(cx,cy)=PAR; dx,dy=x-cx,y-cy; return dx*math.cos(a)+dy*math.sin(a), -dx*math.sin(a)+dy*math.cos(a)
def terrace(col, M_stone, M_sand, M_floor, z=160.0, sand_res=.045):
    rng=random.Random(5); a,(cx,cy)=PAR; W=lambda u,v:(cx+u*math.cos(a)-v*math.sin(a), cy+u*math.sin(a)+v*math.cos(a))
    u=-14.2; i=0; posts=(-5.6,3.9)
    while u<15:
        post=any(abs(u-p)<.9 for p in posts); L=1.5 if post else rng.uniform(2.7,3.9)
        nxt=min([p for p in posts if p>u+.9] or [99]); L=nxt-u if (not post and u+L>nxt-1.2) else L
        h=1.42 if post else 1.12+rng.uniform(-.03,.03); d=1.5 if post else 1.12; x,y=W(u+L/2,.0)
        worn_block(f'Parapet_{i:02d}',(L-rng.uniform(.012,.035),d,h+.3),[M_stone],col,(x,y,z+h/2-.15),a+rng.uniform(-.008,.008),.03,(.010,.032),.10,.009,seed=i); u+=L; i+=1
    k=0
    for r in range(8):
        u=-14+rng.uniform(-1,0)
        while u<14:
            L=rng.uniform(1.7,3.3); x,y=W(u+L/2,-1.75-r*2.15)
            if not (3.0<x<8.2 and -7.2<y<-2.6):
                o=worn_block(f'Slab_{k:03d}',(L-.02,2.13,.35),[M_floor],col,(x,y,z-.175+rng.uniform(0,.008)),a,.07,(.008,.022),.045,.004,seed=100+k); o.rotation_euler[0]=rng.uniform(-.004,.004)
            u+=L; k+=1
    for q in range(9):                                                                  # stair flight dropping away to camera-right, framing bottom-right like D1
        worn_block(f'Stair_{q}',(.46,3.4,.36),[M_stone],col,(2.35+q*.42,-4.4-q*.12,z-.08-q*.17),a,.04,(.02,.05),.10,seed=300+q)
    for q,(px,py,sx,sy,sz,rr) in enumerate([(2.95,-5.5,0.95,2.3,.72,-.24),(-5.2,-3.9,1.3,2.9,1.02,-.24),(-7.4,-5.6,3.6,1.05,.95,-.24),(.2,-6.6,4.0,1.0,.86,-.34),(-3.3,-5.7,3.2,1.0,.84,-.12)]): worn_block(f'InnerWall_{q}',(sx,sy,sz),[M_stone],col,(px,py,z+sz/2-.05),rr,.04,(.02,.07),.13,seed=400+q)
    # under-structure so the camera never sees a floating slab
    mb=MB(); tier(mb,(0,-9),40,22.5,0,z-.36,.05,plain,(.1,.5),0); mb.build('Rampart_Mass',[M_stone],col)
    # packed dust 1.0 cm down in the joints so slab seams read as dusty mortar grooves, never dark black slits
    jb=MB()
    for u0,u1,v0,v1 in((-15,2.1,-19,-.4),(2.1,13,-3.3,-.4)): jb.quad(*[(*W(u,v),z-.010) for u,v in((u0,v0),(u1,v0),(u1,v1),(u0,v1))],0)
    jb.build('Joint_Dust',[M_floor],col)
    # wind-packed sand: drift against the lee of the parapet, tongues on paving, real ripples where deep
    X,Y=np.meshgrid(np.arange(-13,13,sand_res),np.arange(-15,3.6,sand_res),indexing='ij'); P=np.stack([X.ravel(),Y.ravel(),0*X.ravel()],1)
    lu,lv=par_local(P[:,0],P[:,1]); dist=np.maximum(-lv-.55,0); n1=fbm(P,.28,4,21); n2=fbm(P*np.array([1,.55,1]),.75,4,22)
    # tongues follow the wind (long along it, thin across it); isotropic noise gave star-shaped puddles
    wa=P[:,0]*.94+P[:,1]*.34; wc=-P[:,0]*.34+P[:,1]*.94; n3=fbm(np.stack([wa*.20,wc*.95,0*wa],1),1.0,4,23)
    # main drift starts right of the figure: the 4.5 m shadow climbing a dune read as a tentacle
    h=(.13+.46*smooth(.9,2.9,lu)+.36*smooth(-3.2,-4.6,lu))*np.exp(-dist/1.15)*smooth(-.45,.30,n1+.25*np.sin(lu*.55+1.0))+.13*smooth(-.10,.42,n3+.25*n1)*np.exp(-dist/7)+.20*smooth(4,9,P[:,0]-.25*P[:,1])*smooth(-.5,.3,n2)-.022
    deep=smooth(.02,.12,h); wp=P[:,0]*.94+P[:,1]*.34+.22*fbm(P,.8,3,31)+.05*fbm(P,3.1,2,32); ph=wp/.155*2*np.pi; rip=(np.sin(ph)+.32*np.sin(2*ph+.9))*.0115*(.55+.45*fbm(P,.6,2,33)); h=h+rip*deep+.012*fbm(P,2.2,3,34)*deep
    P[:,2]=h; nx,ny=X.shape; idx=np.arange(nx*ny).reshape(nx,ny); Q=np.stack([idx[:-1,:-1],idx[1:,:-1],idx[1:,1:],idx[:-1,1:]],-1).reshape(-1,4); keep=(h[Q].max(1)>-.006); Q=Q[keep]
    used=np.unique(Q); re=np.full(nx*ny,-1); re[used]=np.arange(len(used)); o=mesh_obj('Sand_Drifts',P[used],re[Q],[M_sand],col,None,True); o.location.z=z
    at=o.data.attributes.new('sand_h','FLOAT','POINT'); at.data.foreach_set('value',h[used].astype(np.float32)); return o     # thickness drives the feathered edge

# ---------------- ships ----------------
def ship(name, col, M, kind, L):
    mb=MB(); 
    def box(x,y,z,l,w,h,b=.12,m=0):
        bx,by=min(b,.35*l/h),min(b,.35*w/h); p=min(h*.06,w*.08,l*.08); tier(mb,(x,y),l,w,z,z+h,(bx,bx,by,by),plain,(p,p),m)
    def loft(prof, n=20):
        R=[]; 
        for x,ry,rz,zc in prof: R.append([(x*L,ry*L*math.copysign(abs(math.cos(t))**.75,math.cos(t)),zc*L+rz*L*math.copysign(abs(math.sin(t))**.9,math.sin(t))) for t in np.linspace(0,2*np.pi,n,endpoint=False)])
        for a,b in zip(R[:-1],R[1:]):
            for i in range(n): j=(i+1)%n; mb.quad(a[i],b[i],b[j],a[j],0)
    if kind=='lighter':
        # Flatter brutalist imperial barge (Villeneuve slab-wedge hull + asymmetric bridge tower, never blimp-like!)
        loft([(-.52,.015,.006,.005),(-.46,.12,.024,.005),(-.30,.19,.042,.004),(.05,.21,.048,0),(.32,.17,.038,-.004),(.46,.10,.022,-.008),(.52,.03,.010,-.010)])
        box(-.04*L,0,-.068*L,.64*L,.20*L,.038*L,.18,0)
        for i in range(5): box((-.26+i*.12)*L,0,-.088*L,.065*L,.24*L,.018*L,.05,1)
        for s in(-1,1): box(-.28*L,s*.22*L,-.012*L,.24*L,.065*L,.032*L,.10,0); box(-.41*L,s*.22*L,-.010*L,.04*L,.045*L,.022*L,0,1)
        box(-.14*L,.045*L,.038*L,.18*L,.06*L,.042*L,.16,0)
        box(-.12*L,.045*L,.076*L,.11*L,.045*L,.018*L,.20,1)
        box(.28*L,-.03*L,.036*L,.10*L,.06*L,.016*L,.25,1)
    else:
        loft([(-.62,.006,.008,.03),(-.30,.022,.024,.02),(-.05,.075,.075,0),(.18,.095,.085,-.005),(.33,.07,.06,-.02),(.42,.012,.012,-.035)],14)
        for s in(-1,1): box(0,s*.10*L,.02*L,.14*L,.05*L,.05*L,.1); box(.05*L,s*.07*L,-.12*L,.012*L,.012*L,.09*L,0); box(-.58*L,s*.05*L,.03*L,.07*L,.09*L,.006*L,0)
        for s in(-1,1):
            for q,sw in enumerate((-.42,-.14,.12,.36)):
                r=Vector((.03*L-q*.022*L,s*.11*L,.06*L)); t=r+Vector((math.sin(sw)*.62*L,s*math.cos(sw)*.62*L,(.05+.03*q)*L)); w=Vector((math.cos(sw),-s*math.sin(sw),0))*.017*L
                mb.quad(tuple(r-w),tuple(t-w*.5),tuple(t+w*.5),tuple(r+w),1)
    return mb.build(name,M,col)

# ---------------- light, sky, air ----------------
def light_rig(s, el=22.0, az=-58.0, energy=4.6, angle=.53, sky=.10, aerosol=4.0, air=1.0, ozone=1.0, alt=300, tint=(1.0,.93,.82), fill_tint=(1.0,.86,.70), cam_sat=.42, cam_gain=1.7, horizon=(1.65,1.45,1.12), col=None):
    d=bpy.data.lights.new('DesertSun','SUN'); d.energy=energy; d.angle=math.radians(angle); d.color=(1.0,.80,.58); o=bpy.data.objects.new('DesertSun',d); (col or s.collection).objects.link(o)
    o.rotation_euler=(math.radians(90-el),0,math.radians(az)); bpy.context.view_layer.update(); L=(o.rotation_euler.to_matrix()@Vector((0,0,-1))).normalized()
    w=bpy.data.worlds.new('Arrakeen_Sky'); s.world=w; g=G(w.node_tree); w.node_tree.nodes.clear(); out=g.n('ShaderNodeOutputWorld'); sk=g.n('ShaderNodeTexSky'); sk.sky_type='MULTIPLE_SCATTERING'
    sk.sun_disc=False; sk.sun_elevation=math.radians(el); sk.sun_rotation=math.atan2(-L.x,-L.y)%(2*math.pi)   # derive from lamp, never type twice
    sk.altitude=alt; sk.air_density=air; sk.aerosol_density=aerosol; sk.ozone_density=ozone
    lp=g.n('ShaderNodeLightPath'); hs=g.n('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=cam_sat; hs.inputs['Value'].default_value=cam_gain; g.set(hs.inputs['Color'],sk.outputs[0]); sz=g.n('ShaderNodeSeparateXYZ'); g.set(sz.inputs[0],g.n('ShaderNodeTexCoord').outputs['Generated']); cam=g.mix(1.0,g.mix(1.0,hs.outputs[0],(*tint,1),'MULTIPLY'),g.mix(g.ramp(sz.outputs[2],0,.42),(*horizon,1),(1,1,1,1)),'MULTIPLY'); fil=g.mix(1.0,sk.outputs[0],(*fill_tint,1),'MULTIPLY'); c=g.mix(lp.outputs['Is Camera Ray'],fil,cam)
    b=g.n('ShaderNodeBackground'); g.set(b.inputs['Color'],c); b.inputs['Strength'].default_value=sky; w.node_tree.links.new(b.outputs[0],out.inputs['Surface']); return o,L

def gobo(col, L, h, keys, size=(2600,2600), cover=.5, soft=.16, scale=.0011, seed=0):
    """Plane at height h. keys={frame:(x,y,z)} = where the SHADOW centre must land; back-projected up the sun ray."""
    me=bpy.data.meshes.new('Cloud_Gobo'); a,b=size[0]/2,size[1]/2; me.from_pydata([(-a,-b,0),(a,-b,0),(a,b,0),(-a,b,0)],[],[(0,1,2,3)]); o=bpy.data.objects.new('Cloud_Gobo',me); col.objects.link(o)
    m=bpy.data.materials.new('M_Gobo'); g=G(m.node_tree); m.node_tree.nodes.clear(); out=g.n('ShaderNodeOutputMaterial'); tr=g.n('ShaderNodeBsdfTransparent'); tc=g.n('ShaderNodeTexCoord').outputs['Object']
    n=g.noise(g.vmul(tc,(1,1,1),(seed*13.1,seed*7.7,0)),scale,5,.52); ln=g.n('ShaderNodeVectorMath',operation='LENGTH'); g.set(ln.inputs[0],g.vmul(tc,(1/a,1/b,1))); edge=g.ramp(ln.outputs['Value'],.55,.98,1,0)
    k=g.math('MULTIPLY',g.ramp(n,cover-soft,cover+soft),edge); t=g.math('SUBTRACT',1.0,g.math('MULTIPLY',k,.86)); cc=g.n('ShaderNodeCombineColor'); [g.set(cc.inputs[i],t) for i in range(3)]
    g.set(tr.inputs['Color'],cc.outputs[0]); m.node_tree.links.new(tr.outputs[0],out.inputs['Surface']); me.materials.append(m)
    o.visible_camera=o.visible_diffuse=o.visible_glossy=o.visible_transmission=o.visible_volume_scatter=False; o['cinema_is_atmosphere']=True
    for f,p in keys.items(): o.location=Vector(p)-L*((h-p[2])/-L.z); o.keyframe_insert('location',frame=f)
    return o
def linear(o):
    for l in o.animation_data.action.layers:
        for st in l.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for k in fc.keyframe_points: k.interpolation='LINEAR'

def vdb(name, col, path, loc, width, mat, rotz=0, squash=1.0, drift=None):
    # loc is an anchor, NOT the visible centre: each CloudPack grid has its own origin. Check bound_box before moving one.
    v=bpy.data.volumes.new(name); v.filepath=path; v.materials.append(mat); o=bpy.data.objects.new(name,v); col.objects.link(o); k=width/500.0   # pack: ~300 x 470 x 165 voxels at 1 m
    ctr=Vector((205,340,95)); R=Matrix.Rotation(rotz,4,'Z')@Matrix.Diagonal((k,k,k*squash,1)); o.matrix_world=Matrix.Translation(Vector(loc))@R@Matrix.Translation(-ctr); o['cinema_is_atmosphere']=True
    if drift:
        o.keyframe_insert('location',frame=1); o.location=o.location+Vector(drift); o.keyframe_insert('location',frame=240); linear(o)
    return o
def haze_box(name, col, mat, c, size):
    mb=MB(); x,y,z=[q/2 for q in size]; p=[(sx*x,sy*y,sz*z) for sz in(-1,1) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]
    for q in((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)): mb.quad(*[p[i] for i in q])
    o=mb.build(name,[mat],col); o.location=c; o['cinema_is_atmosphere']=True; return o

def basin(col, mat):
    ys=np.concatenate([np.arange(-400,3400,14),np.geomspace(3400,26000,60)]); xs=np.concatenate([-np.geomspace(1500,14000,26)[::-1],np.arange(-1490,1500,14),np.geomspace(1500,14000,26)])
    X,Y=np.meshgrid(xs,ys,indexing='ij'); P=np.stack([X.ravel(),Y.ravel(),0*X.ravel()],1); P[:,2]=np.where(P[:,1]<3300,np.maximum(0,(P[:,1]-900)*.028),67)
    hw=np.interp(P[:,1],[60,300,520,760,1150,1700,2400,3000],[150,125,104,185,360,600,860,1080]); out=smooth(1.0,1.5,np.abs(P[:,0]-.02*P[:,1])/hw); far=smooth(3800,9000,P[:,1])
    P[:,2]+=out*(10*fbm(P,.004,4,51)+4*fbm(P,.02,3,52))+far*(34*np.maximum(0,fbm(P*np.array([1,.5,1]),.0011,4,53)))
    n0,n1=X.shape; i=np.arange(n0*n1).reshape(n0,n1); return mesh_obj('Basin_Floor',P,np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4),[mat],col,None,True)
