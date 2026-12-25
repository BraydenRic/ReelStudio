import os, sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))   # Blender does not add the script folder, so a standalone bake could not find kernel.py
import bpy, math, struct, time
import numpy as np
from kernel import *
def _capsule(a,b,r0,r1,n=20,m=10):
    a,b=np.array(a,float),np.array(b,float); ax=b-a; L=np.linalg.norm(ax); w=ax/L; u=np.cross(w,[0,1,0] if abs(w[1])<.9 else [1,0,0]); u/=np.linalg.norm(u); v=np.cross(w,u); rows=[]
    for t in np.linspace(-math.pi/2,0,m): rows.append((a+w*math.sin(t)*r0, r0*math.cos(t)))
    for t in np.linspace(0,math.pi/2,m): rows.append((b+w*math.sin(t)*r1, r1*math.cos(t)))
    th=np.linspace(0,2*np.pi,n,endpoint=False); V=np.concatenate([c+np.outer(np.cos(th),u)*max(r,1e-4)+np.outer(np.sin(th),v)*max(r,1e-4) for c,r in rows]); k=len(rows)
    i=np.arange(k-1)[:,None]*n+np.arange(n)[None,:]; j=np.arange(k-1)[:,None]*n+(np.arange(n)+1)[None,:]%n; return V,np.stack([i,j,j+n,i+n],-1).reshape(-1,4)
def _body(col):
    # Subtle natural contrapposto weight shift (left leg planted, right leg eased forward, slight torso twist)
    parts=[((-.11,-.02,.10),(-.095,0,.88),.062,.085),((.12,.11,.10),(.10,.03,.88),.062,.085),((0,.01,.90),(-.015,-.01,1.33),.150,.165),((-.18,-.02,1.40),(.16,.01,1.39),.075,.075),((-.01,.005,1.45),(.0,.015,1.56),.060,.060),((0,.02,1.655),(0,.028,1.70),.098,.100),
           ((-.21,-.02,1.38),(-.265,.03,1.10),.058,.048),((.20,.01,1.37),(.255,.06,1.10),.058,.048),((-.265,.03,1.10),(-.215,.14,.90),.046,.038),((.255,.06,1.10),(.215,.16,.91),.046,.038)]
    V,F,o=[],[],0
    for p in parts: v,f=_capsule(*p); V.append(v); F.append(f+o); o+=len(v)
    b=mesh_obj('Fig_Body',np.concatenate(V),np.concatenate(F),[],col,None,True); md=b.modifiers.new('vox','REMESH'); md.mode='VOXEL'; md.voxel_size=.026; return b
def _sheet(name,prof,col,nt=112,pleat=0,npl=17,slit=None,seed=0):
    """prof: list of (z, rx, ry, yoff). Pleats add real circumference -> the solver turns it into folds."""
    P=np.array(prof,float); s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P[:,:3],axis=0),axis=1))]); ns=int(s[-1]/.021); q=np.linspace(0,s[-1],ns); Z,RX,RY,YO=[np.interp(q,s,P[:,i]) for i in range(4)]
    th=np.linspace(0,2*np.pi,nt,endpoint=False); T,I=np.meshgrid(th,np.arange(ns)); fl=smooth(0.05,.45,q/s[-1])[I]; rng=np.random.default_rng(seed); ph=rng.uniform(0,6.28,4)
    k=1+pleat*fl*(np.sin(npl*T+ph[0]+.8*np.sin(3*T+ph[1]))+.45*np.sin((npl*1.7//1)*T+ph[2])); V=np.stack([np.cos(T)*RX[I]*k,np.sin(T)*RY[I]*k+YO[I],Z[I]],-1).reshape(-1,3)
    i=np.arange(ns-1)[:,None]*nt+np.arange(nt)[None,:]; j=np.arange(ns-1)[:,None]*nt+(np.arange(nt)+1)[None,:]%nt; F=np.stack([i+nt,j+nt,j,i],-1).reshape(-1,4)
    return mesh_obj(name,V,F,[],col,None,True),Z[I].ravel()
def simulate(out_dir, preroll=70, frames=240, wind=9.0, seed=3):
    s=bpy.context.scene; s.render.fps=24; col=bpy.data.collections.new('FigSim'); s.collection.children.link(col); b=_body(col); b.modifiers.new('c','COLLISION'); b.collision.thickness_outer=.008; b.collision.cloth_friction=18
    robe,zr=_sheet('Fig_Robe',[(1.47,.085,.075,.0),(1.43,.17,.105,-.005),(1.37,.240,.135,-.005),(1.10,.265,.175,0),(.70,.295,.235,0),(.055,.37,.35,-.03)],col,pleat=.085,npl=15,seed=1)
    cowl,zc=_sheet('Fig_Cowl',[(1.822,.004,.004,.0),(1.812,.055,.065,.005),(1.765,.112,.125,.005),(1.68,.132,.145,.0),(1.58,.122,.130,-.012),(1.50,.128,.112,-.018),(1.455,.195,.138,-.015),(1.39,.280,.185,-.01),(1.15,.325,.240,-.02),(.58,.38,.35,-.08)],col,pleat=.075,npl=13,seed=2)
    for o,z,pin in((robe,zr,(1.36,1.41)),(cowl,zc,(1.50,1.60))):
        vg=o.vertex_groups.new(name='pin'); w=smooth(*pin,z)
        for i,x in enumerate(w):
            if x>.001: vg.add([i],float(x),'REPLACE')
        c=o.modifiers.new('cloth','CLOTH'); q=c.settings; q.quality=5; q.mass=.26; q.tension_stiffness=q.compression_stiffness=16; q.shear_stiffness=5; q.bending_stiffness=.18; q.tension_damping=q.compression_damping=5; q.air_damping=1.1; q.vertex_group_mass='pin'
        cs=c.collision_settings; cs.use_collision=True; cs.distance_min=.006; cs.collision_quality=2; cs.use_self_collision=False; cs.self_distance_min=.004; c.point_cache.frame_start=1; c.point_cache.frame_end=preroll+frames+2
    for nm,ty,st,lo in(('W','WIND',wind,(-3,-2,1.0)),('Tu','TURBULENCE',wind*.65,(0,0,1))):
        e=bpy.data.objects.new(nm,None); col.objects.link(e); e.location=lo; e.rotation_euler=(math.radians(90),0,math.radians(-62)); bpy.context.view_layer.objects.active=e; bpy.context.view_layer.update()
        with bpy.context.temp_override(object=e,active_object=e): bpy.ops.object.forcefield_toggle()
        e.field.type=ty; e.field.strength=st; e.field.noise=1.5;
        if ty=='TURBULENCE': e.field.size=.65; e.field.flow=.5
        else: e.field.strength=st; [ (setattr(e.field,'strength',v),e.field.keyframe_insert('strength',frame=f)) for f,v in((1,.1),(preroll-10,wind*.55),(preroll+45,wind*1.45),(preroll+105,wind*.45),(preroll+165,wind*1.65),(preroll+215,wind*.75),(preroll+240,wind*1.25)) ]
    s.frame_start,s.frame_end=1,preroll+frames+2; data={robe.name:[],cowl.name:[]}; t=time.time()
    for f in range(1,preroll+frames+3):
        s.frame_set(f); dg=bpy.context.evaluated_depsgraph_get()
        if f%20==0: print('T frame',f,'%.0fs'%(time.time()-t),flush=True)
        if f>=preroll:
            for o in(robe,cowl): me=o.evaluated_get(dg).data; a=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',a); data[o.name].append(a.reshape(-1,3).copy())
    import os; os.makedirs(out_dir,exist_ok=True)
    for o in(robe,cowl):
        D=np.stack(data[o.name]); np.savez_compressed(f'{out_dir}/{o.name}.npz',rest=D[0],faces=np.array([p.vertices[:] for p in o.data.polygons]))
        with open(f'{out_dir}/{o.name}.pc2','wb') as fh: fh.write(struct.pack('<12siiffi',b'POINTCACHE2\0',1,D.shape[1],0.0,1.0,D.shape[0])); fh.write(D.astype('<f4').tobytes())
        print('T cloth',o.name,D.shape,'max step mm %.1f'%(np.abs(np.diff(D,axis=0)).max()*1000),'z range',D[...,2].min().round(3),D[...,2].max().round(3))
    dg=bpy.context.evaluated_depsgraph_get(); bm=b.evaluated_get(dg).data; np.savez_compressed(f'{out_dir}/Fig_Body.npz',rest=np.array([v.co[:] for v in bm.vertices]),faces=np.array([list(p.vertices)+([p.vertices[-1]] if len(p.vertices)==3 else []) for p in bm.polygons]))
    print('T sim %.1fs'%(time.time()-t))
def place(out_dir, col, M_robe, M_cowl, M_dark, loc, rot):
    e=bpy.data.objects.new('Hero_Figure',None); col.objects.link(e); e.location=loc; e.rotation_euler=(0,0,rot)
    for n,m in(('Fig_Robe',M_robe),('Fig_Cowl',M_cowl),('Fig_Body',M_dark)):
        d=np.load(f'{out_dir}/{n}.npz'); o=mesh_obj(n,d['rest'],d['faces'],[m],col,None,True); o.parent=e
        if n=='Fig_Robe': vg=o.vertex_groups.new(name='show'); vg.add([i for i,v in enumerate(d['rest']) if v[2]<.62],1.0,'REPLACE')
        if n!='Fig_Body':
            c=o.modifiers.new('Cache','MESH_CACHE'); c.cache_format='PC2'; c.filepath=f'{out_dir}/{n}.pc2'; c.frame_start=1; c.frame_scale=1; c.interpolation='LINEAR'
            
            if n=='Fig_Robe': mk=o.modifiers.new('HideTop','MASK'); mk.vertex_group='show'
            k=o.modifiers.new('Thick','SOLIDIFY'); k.thickness=.006; k.offset=0; u=o.modifiers.new('Sub','SUBSURF'); u.levels=u.render_levels=1
    for sx,ry in((-.10,.0),(.11,.05)): b=worn_block(f'Boot_{sx}',(.105,.29,.11),[M_dark],col,(0,0,0),0,.012,(.03,.045),0,.002,seed=9); b.parent=e; b.location=(sx,ry+.05,.055)
    return e
if __name__=='__main__':
    import os, sys
    bpy.ops.wm.read_factory_settings(use_empty=True); simulate(sys.argv[-1], frames=int(os.environ.get('FR','240')))
