import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import bpy, json, math, time, random, argparse
from kernel import *; from mats import *; import city; from scene import *
A=argparse.ArgumentParser(); A.add_argument('--out',default=str(SHOT/'shot_01_arrakeen_hero.blend')); A.add_argument('--fig-cache',default=str(RAW/'fig_cache')); A.add_argument('--camera',default='cam_a3_hold_figure'); A.add_argument('--no-vol',action='store_true'); A.add_argument('--sandres',type=float,default=.025); a=A.parse_args(sys.argv[sys.argv.index('--')+1:])
import figure
T0=time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'
man=json.loads((SHOT/'shot_manifest.json').read_text())
names=['00_Cameras_Lights','01_Rampart_Figure','02_Canyon_Cliffs','03_City_Prototypes','03_City_Instances','04_Citadel_Ships','05_Materials_4K_PBR','06_Atmosphere_Volumes_Clouds','07_Film_Compositor']; C={}
for n in names: C[n]=bpy.data.collections.new(n); s.collection.children.link(C[n])
s['city_build_override']=-1000.0
WARM=(1.06,.98,.86)
m_ramp=stone('Stone_Rampart','Concrete012',2.6,.36,WARM,.30,(.35,.30),.22,0,normal=1.0,bump_dist=.008,seed=False,rough=(.72,.95))
m_floor=stone('Stone_Paving','concrete_wall_007',3.2,.46,WARM,.35,(.5,.28),0,.12,normal=.9,bump_dist=.006,seed=False,sand_col=(.50,.34,.19,1))
m_sand=stone('Sand_Drift','Ground097',2.4,.36,(1.02,.96,.66),.45,(.4,.18),0,0,normal=.55,bump_dist=.004,seed=False,rough=(.9,1),feather=.016)
m_city=stone('Stone_City','concrete_wall_007',11,.30,WARM,.45,(.011,.30),.32,.35,normal=.9,bump_dist=.06)
m_cit=stone('Stone_Citadel','Concrete012',210,.175,WARM,.40,(.0035,.30),.34,.12,normal=.7,bump_dist=1.6,seed=False,tile2=47)
m_cliff=stone('Rock_RedSandstone','Rock029',26,.19,(1.10,.95,.84),.40,(.02,.35),.34,.50,normal=1.2,bump_dist=.5,seed=False,tile2=7,strata=.34)
m_basin=stone('Basin_Ground','Ground096B',28,.36,(1.10,.95,.74),.55,(.004,.30),0,0,normal=.7,bump_dist=.15,seed=False,tile2=190)
m_dark=flat('Reveal_Dark',(.045,.034,.025)); m_warm=flat('Interior_Warm',(.10,.06,.03),emit=(1.0,.50,.20),strength=4.0); m_roof=stone('Roof_Sand','sand_01',7,.36,(1.10,.95,.74),.5,(.05,.30),0,0,normal=.6,bump_dist=.03)
m_ship=flat('Ship_Hull',(.085,.075,.062),.55,metallic=.35); m_ship2=flat('Ship_Dark',(.03,.027,.024),.5)
m_robe=stone('Cloth_Robe','Fabric061',.42,.13,(1.05,.86,.62),.45,(1.1,.25),0,0,normal=.8,bump_dist=.0015,seed=False,rough=(.85,1)); m_cowl=stone('Cloth_Cowl','Fabric061',.36,.16,(1.08,.88,.64),.40,(1.3,.28),0,0,normal=.8,bump_dist=.0015,seed=False,rough=(.85,1)); m_boot=flat('Leather',(.045,.033,.024),.6)
figure.place(a.fig_cache,C[names[1]],m_robe,m_cowl,m_boot,(-1.75,1.05,160.0),math.radians(-9))
t=time.time(); terrace(C[names[1]],m_ramp,m_sand,m_floor,160.0,a.sandres); print('T terrace %.1f'%(time.time()-t)); t=time.time()
P=city.prototypes(C[names[3]],[m_city,m_dark,m_warm,m_roof]); pts=city.layout(P); city.instancer(pts,C[names[3]],C[names[4]]); s['city_count']=len(pts); print('T protos',[(round(o['w']),round(o['d']),round(o['h'])) for o in P]); print('T city',len(pts),'%.1f'%(time.time()-t)); t=time.time()
for lc in s.view_layers[0].layer_collection.children:
    if lc.name=='03_City_Prototypes': lc.exclude=False
for i,p in enumerate(P): p.location=(i*80,-4000,-900)
basin(C[names[2]],m_basin); BU=[butte(f'Butte_{i}',C[names[2]],m_cliff,R,H,i*10+1) for i,(R,H) in enumerate([((85,120),150),((120,95),138),((150,110),122),((110,160),146)])]
rng=random.Random(3); slots=[]
for sd,ys in((-1,(600,900,1240,1650,2080,2520,2900)),(1,(470,640,250,980,1330,1720,2150,2560))):
    for y in ys: slots.append((sd,y))
for q,(sd,y) in enumerate(slots):
    b=BU[q%4]; o=b if q<4 else bpy.data.objects.new(f'Butte_i{q}',b.data); 
    if q>=4: C[names[2]].objects.link(o)
    sc=1+.55*(y/2400); x=city.canyon_mid(y)+sd*(float(city.canyon_half(y))+(78 if sd<0 else 118)*sc+rng.uniform(-14,22)); o.location=(x,y,city.basin_z(y)-6); o.rotation_euler=(0,0,rng.uniform(0,6.28)); o.scale=(sc,sc,min(1.0,.86+.10*rng.random()))
for i in range(11): 
    o=bpy.data.objects.new(f'HorizonMesa_{i}',BU[i%4].data); C[names[2]].objects.link(o); o.location=(-5200+i*1020+rng.uniform(-250,250),rng.uniform(6500,10500),40); o.rotation_euler=(0,0,rng.uniform(0,6)); o.scale=(rng.uniform(5,9),rng.uniform(3,5),rng.uniform(1.6,3.0))
print('T cliffs %.1f'%(time.time()-t)); t=time.time()
cit=citadel(C[names[5]],[m_cit,m_dark,m_warm,m_roof]); print('T citadel polys',len(cit.data.polygons),'%.1f'%(time.time()-t))
for i,(p0,p1,k,L) in enumerate([((-520,1650,560),(-160,1740,590),'lighter',64),((480,1450,460),(180,1540,480),'thopter',34),((-260,2150,740),(90,2220,760),'lighter',88),((-320,1200,390),(-80,1280,410),'thopter',26),((280,1980,920),(520,2060,945),'lighter',72),((-650,2350,680),(-340,2400,700),'thopter',40)]):
    o=ship(f'Ship_{i}',C[names[5]],[m_ship,m_ship2,m_ship2,m_ship2],k,L); o.location=p0; o.rotation_euler=(0,math.radians(-2),math.atan2(p1[1]-p0[1],p1[0]-p0[0])); o.keyframe_insert('location',frame=1); o.location=p1; o.keyframe_insert('location',frame=240); linear(o)
lt=man['lighting_event']; sun,L=light_rig(s,lt['sun_elevation_deg'],lt['sun_azimuth_deg'],energy=13.0,sky=.095,aerosol=5.0,air=.8,ozone=.6,tint=(1.30,1.05,.71),cam_sat=.76,cam_gain=4.55,fill_tint=(1.06,.88,.68),horizon=(2.73,2.40,1.73),col=C[names[0]])
AT=C[names[7]]; VD=str(RAW/'vdbs/CloudPack/CloudPackVDB/cloud_%02d_variant_0000.vdb')
g=gobo(AT,L,1750,{1:(420,3150,700),60:(450,3150,700),205:(1190,3150,700),240:(1260,3150,700)},size=(2300,2100),cover=.36,soft=.10)
if not a.no_vol:
    haze_box('Haze_Basin',AT,volume_mat('V_HazeBasin',1.25e-4,(1,.93,.80),.6),(0,5000,560),(16000,13000,1300))
    haze_box('Haze_Low',AT,volume_mat('V_HazeLow',1.6e-4,(1,.86,.66),.5),(0,2300,65),(5200,4400,150))
    vc=volume_mat('V_Cloud',.18,(1,.992,.975),.34,True,glow=(.40,(1,.91,.76)))
    vh=volume_mat('V_CloudHero',.32,(1,.992,.975),.36,True,glow=(.32,(1,.91,.76)))   # crisp sculptural sunlit cloud tops over deeper bellies!
    vd=volume_mat('V_Dust',.013,(1,.87,.68),.45,True,glow=(.40,(1,.82,.60)))
    for i,(n,loc,w,rz,sq,dr) in enumerate([(4,(-60,1500,70),620,1.5,.32,(26,6,3)),(6,(420,2350,130),900,1.3,.42,(26,6,5)),(8,(-420,2500,120),800,1.8,.34,(26,6,3)),(10,(90,820,40),340,1.4,.30,(20,5,2))]): vdb(f'DustPlume_{i}',AT,VD%n,loc,w,vd,rz,sq,dr)
    for i,(n,loc,w,rz,sq,dr) in enumerate([(1,(-630,2850,790),1500,1.45,.36,(40,8,0)),(3,(-1560,2640,690),1250,1.7,.21,(40,8,0)),(5,(1080,2900,820),900,1.2,.5,(36,8,0)),(7,(900,3500,1120),900,.7,.6,(36,8,4)),(2,(-2300,5200,1250),2600,1.5,.5,(40,0,0)),(9,(-700,7200,1500),3000,1.6,.45,(40,0,0))]): vdb(f'CloudDeck_{i}',AT,VD%n,loc,w,vh if n==1 else vc,rz,sq,dr)
for vlc,gname in((C[names[3]],'LG_Interiors'),(C[names[5]],'LG_Interiors')):
    for o in vlc.objects: o.lightgroup=gname
sun.lightgroup='LG_Sun'; s.world.lightgroup='LG_Sky'
for o in AT.objects: o.lightgroup='LG_Air'
for n in('LG_Sun','LG_Sky','LG_Interiors','LG_Air'): s.view_layers[0].lightgroups.add(name=n)
sp=next(c for c in man['cameras'] if c['id']=='cam_a_crane_rise')
def cam(cid,lens,keys):
    d=bpy.data.cameras.new(cid); d.lens=lens; d.clip_start=.3; d.clip_end=40000; o=bpy.data.objects.new(cid,d); tg=bpy.data.objects.new(cid+'_Target',None); C[names[0]].objects.link(o); C[names[0]].objects.link(tg); c=o.constraints.new('TRACK_TO'); c.target=tg; c.track_axis='TRACK_NEGATIVE_Z'; c.up_axis='UP_Y'
    for f,(p,q) in keys.items(): o.location=p; tg.location=q; o.keyframe_insert('location',frame=f); tg.keyframe_insert('location',frame=f)
    return o
cam('cam_a3_hold_figure',34.0,{1:((-.6,-12.6,163.4),(20,1500,111)),240:((-.15,-15.4,167.2),(5,1500,48))})
cam('cam_a_crane_rise',34.0,{1:(sp['loc_start'],sp['target_start']),240:(sp['loc_end'],sp['target_end'])})
dc=bpy.data.cameras.new('dbg_fig'); dc.lens=85; do=bpy.data.objects.new('dbg_fig',dc); C[names[0]].objects.link(do); do.location=(-3.6,-3.6,161.9); do.rotation_euler=(math.radians(83),0,math.radians(-21))
s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=-.75
s.camera=bpy.data.objects[a.camera]; s.frame_start,s.frame_end=1,240; s.render.fps=24; bpy.ops.wm.save_as_mainfile(filepath=a.out); print('T total %.1f'%(time.time()-T0))
