import bpy, sys, math, random, os
from mathutils import Vector, Matrix, noise
S=bpy.context
def lin(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(((x/12.92) if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
WALL='#2f9fca'; PAINT='#7d0410'
bpy.ops.wm.read_factory_settings(use_empty=True)
CAR=os.environ.get('CAR','vette')
PAINT=os.environ.get('PAINT','#8f000a' if CAR=='vette' else PAINT)
bpy.ops.import_scene.gltf(filepath={'concept':'../car/car.glb','vette':'../car/corvette.glb'}[CAR])
scn=bpy.context.scene
def fit_vette():
    """scale to 4.49 m, centre, sit on the ground, and use the names the rest of the script expects"""
    bpy.context.view_layer.update()
    ms=[o for o in scn.objects if o.type=='MESH']; mat=lambda o:o.data.materials[0].name if o.data.materials else ''
    for o in ms:
        if mat(o) in ('Shadow','Plate','Logo') or o.name in ('Object_134','Object_138'): o.name='License_'+o.name   # badges, plate, fake shadow
        elif mat(o) in ('material','TintedGlass'): o.name='Body_'+o.name
    P=[o.matrix_world@Vector(q) for o in ms if not o.name.startswith('License') for q in o.bound_box]
    lo=[min(p[i] for p in P) for i in range(3)]; hi=[max(p[i] for p in P) for i in range(3)]; k=4.49/(hi[1]-lo[1])
    e=bpy.data.objects.new('fit',None); scn.collection.objects.link(e)
    for o in list(scn.objects):
        if o.parent is None and o is not e: o.parent=e
    e.scale=(k,)*3; e.location=(-k*(lo[0]+hi[0])/2,-k*(lo[1]+hi[1])/2-.08,-k*lo[2]); bpy.context.view_layer.update()
    for a,b in {'material':'Paint 1','Glass.001':'ClearLens','Glass':'ClearLens2','Glass_Red':'RedLens','TintedGlass':'Glass'}.items():
        if a in bpy.data.materials: bpy.data.materials[a].name=b
    print('FIT',k,lo,hi)
if CAR=='vette': fit_vette()
ctl={}
class N:
    """tiny node helper"""
    def __init__(s,nt): s.nt=nt
    def __call__(s,t,inp=None,**kw):
        n=s.nt.nodes.new(t)
        for k,v in kw.items(): setattr(n,k,v)
        for k,v in (inp or {}).items(): s.set(n.inputs[k],v)
        return n
    def set(s,sock,v):
        if isinstance(v,bpy.types.NodeSocket): s.nt.links.new(v,sock)
        else: sock.default_value=v
    def m(s,op,a,b=0.0,c=0.0,clamp=False):
        n=s.nt.nodes.new('ShaderNodeMath'); n.operation=op; n.use_clamp=clamp
        s.set(n.inputs[0],a); s.set(n.inputs[1],b)
        if len(n.inputs)>2: s.set(n.inputs[2],c)
        return n.outputs[0]
    def smooth(s,v,lo,hi):
        n=s.nt.nodes.new('ShaderNodeMapRange'); n.interpolation_type='SMOOTHSTEP'
        s.set(n.inputs[0],v); s.set(n.inputs[1],lo); s.set(n.inputs[2],hi); return n.outputs[0]
    def noise(s,vec,scale,detail=4,rough=.55):
        n=s('ShaderNodeTexNoise',{'Vector':vec,'Scale':scale,'Detail':detail,'Roughness':rough}); return n.outputs[0]
    def scale(s,vec,xyz):
        n=s('ShaderNodeVectorMath',{0:vec,1:xyz},operation='MULTIPLY'); return n.outputs[0]
def value(n,name):
    v=n('ShaderNodeValue'); ctl.setdefault(name,[]).append(v.outputs[0]); return v.outputs[0]
def setv(name,x):
    for o in ctl.get(name,[]): o.default_value=x

# ---- grime group, one shared mask for every exterior material -----------------
g=bpy.data.node_groups.new('Grime','ShaderNodeTree')
for nm,io in (('Mask','OUTPUT'),('Wet','OUTPUT')): g.interface.new_socket(nm,in_out=io,socket_type='NodeSocketFloat')
n=N(g); out=n('NodeGroupOutput'); geo=n('ShaderNodeNewGeometry'); P=geo.outputs['Position']; sep=n('ShaderNodeSeparateXYZ',{0:P}); 
nz=n('ShaderNodeSeparateXYZ',{0:geo.outputs['Normal']}).outputs[2]
big=n.noise(P,1.7,5,.6); fine=n.noise(P,60,3,.7); streak=n.noise(n.scale(P,(9,9,.9)),1.6,4,.6)
splat=n.noise(P,14,6,.75)
low=n.smooth(sep.outputs[2],.75,.15)
up=n.smooth(nz,.15,.9)
base=n.m('ADD',n.m('MULTIPLY',low,.62),n.m('MULTIPLY',up,.5))
base=n.m('ADD',base,n.m('MULTIPLY',n.m('SUBTRACT',big,.5),1.5))
base=n.m('ADD',base,n.m('MULTIPLY',n.m('SUBTRACT',streak,.5),1.5))
base=n.m('ADD',base,n.m('MULTIPLY',n.m('SUBTRACT',splat,.5),1.1))
base=n.m('ADD',base,n.m('MULTIPLY',n.m('SUBTRACT',fine,.5),.7))
mask=n.m('MULTIPLY',n.m('ADD',base,.06,clamp=True),.86)
edge=n.m('ADD',sep.outputs[1],n.m('MULTIPLY',n.m('SUBTRACT',n.noise(P,2.5,4),.5),.7))
clean=value(n,'clean'); keep=n.smooth(n.m('SUBTRACT',edge,clean),-.08,.08)   # dirty where y > clean
n.set(out.inputs['Mask'],n.m('MULTIPLY',mask,keep))
dry=value(n,'dry'); wet=n.m('MULTIPLY',n.smooth(n.m('SUBTRACT',edge,dry),-.06,.06),n.m('SUBTRACT',1.0,keep))
n.set(out.inputs['Wet'],wet)

def dust_wrap(mat,k=1.0):
    nt=mat.node_tree; n=N(nt); o=[x for x in nt.nodes if x.type=='OUTPUT_MATERIAL'][0]
    if not o.inputs[0].links: return
    src=o.inputs[0].links[0].from_socket
    gr=n('ShaderNodeGroup'); gr.node_tree=g
    geo=n('ShaderNodeNewGeometry')
    col=n('ShaderNodeMix',data_type='RGBA'); 
    n.set(col.inputs[0],n.noise(geo.outputs['Position'],5)); n.set(col.inputs[6],lin('#7d6750')); n.set(col.inputs[7],lin('#b7a17f'))
    d=n('ShaderNodeBsdfDiffuse',{0:col.outputs[2],1:1.0})
    mx=n('ShaderNodeMixShader',{0:n.m('MULTIPLY',gr.outputs[0],k),1:src,2:d.outputs[0]})
    nt.links.new(mx.outputs[0],o.inputs[0])

def newmat(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); n=N(nt)
    b=n('ShaderNodeBsdfPrincipled'); o=n('ShaderNodeOutputMaterial'); nt.links.new(b.outputs[0],o.inputs[0]); return m,n,b
def beads(n,b):
    """rinse-water beading as coat bump"""
    geo=n('ShaderNodeNewGeometry'); P=geo.outputs['Position']
    gr=n('ShaderNodeGroup'); gr.node_tree=g; h=None
    for sc,r in ((38,.34),(85,.3)):
        v=n('ShaderNodeTexVoronoi',{'Vector':P,'Scale':sc}); x=n.smooth(v.outputs['Distance'],r,.05)
        h=x if h is None else n.m('MAXIMUM',h,n.m('MULTIPLY',x,.5))
    bp=n('ShaderNodeBump',{'Strength':n.m('MULTIPLY',gr.outputs[1],.55),'Distance':.006,'Height':h})
    n.set(b.inputs['Coat Normal'],bp.outputs[0]); n.set(b.inputs['Normal'],bp.outputs[0])
def paint(name,hexc,metal,rough):
    m,n,b=newmat(name)
    lw=n('ShaderNodeLayerWeight',{0:.35}); mix=n('ShaderNodeMix',data_type='RGBA')
    c=lin(hexc); n.set(mix.inputs[0],lw.outputs['Facing']); n.set(mix.inputs[6],tuple(min(1,x*1.9) for x in c[:3])+(1,)); n.set(mix.inputs[7],tuple(x*.35 for x in c[:3])+(1,))
    n.set(b.inputs['Base Color'],mix.outputs[2])
    for k,v in {'Metallic':metal,'Roughness':rough,'Coat Weight':1.0,'Coat Roughness':.015,'Coat IOR':1.6}.items(): n.set(b.inputs[k],v)
    beads(n,b); return m
def chrome(name,hexc):
    """tinted chrome: near-mirror metal, thin clear coat, darker at grazing angles"""
    m=paint(name,hexc,.88,.1); b=[x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'][0]
    b.inputs['Coat Weight'].default_value=.15; return m
P1=chrome('P1',PAINT) if CAR=='vette' else paint('P1',PAINT,.75,.32); P2=paint('P2','#15181c',.6,.35)
for mt in list(bpy.data.materials):
    nm=mt.name
    if nm.startswith('Paint 1'): mt.user_remap(P1)
    elif nm.startswith('Paint 2'): mt.user_remap(P2)
gl,n_,b=newmat('Glass2'); 
for k,v in {'Base Color':(.03,.045,.05,1),'Roughness':.01,'Transmission Weight':0.0,'Coat Weight':1.0,'Coat Roughness':.0,'Alpha':.82}.items(): b.inputs[k].default_value=v
beads(n_,b)
for mt in list(bpy.data.materials):
    if mt.name.startswith('Glass') and mt is not gl: print('glass',mt.name); mt.user_remap(gl)
car=[o for o in bpy.data.objects if o.type=='MESH']
for o in car:
    if 'License' in o.name or 'Emblem' in o.name or 'Wiper' in o.name: o.hide_render=True   # no logos
rub,_n,_b=newmat('Rubber'); _b.inputs['Base Color'].default_value=(.012,.012,.013,1); _b.inputs['Roughness'].default_value=.55
for mt in list(bpy.data.materials):
    if mt.name=='Tireside': mt.user_remap(rub)
if CAR=='vette':
    rim=bpy.data.materials['material_14'].node_tree.nodes; rb=[x for x in rim if x.type=='BSDF_PRINCIPLED'][0]
    for k,v in {'Base Color':(.13,.135,.145,1),'Metallic':.9,'Roughness':.3}.items(): rb.inputs[k].default_value=v
    import bmesh   # plain caps over the wheel-centre logos
    for wy in (-1.426,1.289):
        for sx in (-1,1):
            bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=48,radius1=.047,radius2=.041,depth=.022,matrix=Matrix.Translation((sx*.918,wy,.352))@Matrix.Rotation(sx*math.pi/2,4,'Y'))
            me=bpy.data.meshes.new('cap'); bm.to_mesh(me); bm.free(); me.materials.append(bpy.data.materials['material_14']); o=bpy.data.objects.new('WheelCap',me); scn.collection.objects.link(o); car.append(o)
used={s.material for o in car if not o.name.startswith('Interior') for s in o.material_slots if s.material}
print(sorted(m.name for m in used))
for m in used: dust_wrap(m,.55 if m is gl else 1.0)

# ---- foam: voxel shell of the bodywork ---------------------------------------
def make_foam():
    """snow foam: thousands of blobs sat on the bodywork, fused by a voxel remesh"""
    import numpy as np, bmesh
    rnd=random.Random(7); tris=[];ar=[]
    for o in car:
        if (o.name.startswith('Body') and not any(k in o.name for k in ('Under','Interior','Wiper','Gasket','Mirror','Topgrill'))):
            M=o.matrix_world; me=o.data; me.calc_loop_triangles(); vs=[M@v.co for v in me.vertices]
            for t in me.loop_triangles:
                p,q,r=(vs[i] for i in t.vertices); A=(q-p).cross(r-p).length/2
                if A>1e-9: tris.append((p,q,r)); ar.append(A)
    pick=rnd.choices(range(len(tris)),weights=ar,k=26000)
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1); bv=np.array([v.co[:] for v in bm.verts]); bf=np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
    C=[];R=[]
    for i in pick:
        p,q,r=tris[i]; u,v=rnd.random(),rnd.random()
        if u+v>1: u,v=1-u,1-v
        x=p+(q-p)*u+(r-p)*v
        if x.z<.22: continue
        C.append(x[:]); R.append(.017+.03*rnd.random()**2.2)
    C=np.array(C);R=np.array(R); V=(C[:,None,:]+bv[None]*R[:,None,None]).reshape(-1,3); F=(bf[None]+(np.arange(len(C))*len(bv))[:,None,None]).reshape(-1,3)
    me=bpy.data.meshes.new('Foam'); me.from_pydata(V.tolist(),[],F.tolist()); f=bpy.data.objects.new('Foam',me); scn.collection.objects.link(f)
    r=f.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=.011; r.use_smooth_shade=True
    s=f.modifiers.new('sm','SMOOTH'); s.iterations=3
    m,n,b=newmat('FoamMat')
    for k,v in {'Base Color':(.93,.95,.96,1),'Roughness':.55,'Subsurface Weight':.6,'Subsurface Scale':.03,'Coat Weight':.25,'Coat Roughness':.25}.items(): b.inputs[k].default_value=v
    geo=n('ShaderNodeNewGeometry'); P=geo.outputs['Position']; sx=n('ShaderNodeSeparateXYZ',{0:P})
    v=n('ShaderNodeTexVoronoi',{'Vector':P,'Scale':110}); bp=n('ShaderNodeBump',{'Strength':.35,'Distance':.004,'Height':v.outputs['Distance']}); n.set(b.inputs['Normal'],bp.outputs[0])
    drip=n.noise(n.scale(P,(7,7,.7)),1.5,3); e=n.m('ADD',sx.outputs[1],n.m('MULTIPLY',n.m('SUBTRACT',n.noise(P,2.5,4),.5),.9))
    on=n.smooth(n.m('SUBTRACT',value(n,'foam_on'),e),-.04,.1)       # foam where y < foam_on
    off=n.smooth(n.m('SUBTRACT',e,value(n,'foam_off')),-.04,.1)     # and y > foam_off
    patch=n.smooth(n.m('ADD',n.m('ADD',n.m('MULTIPLY',drip,.9),n.m('MULTIPLY',n.noise(P,5,5),.6)),n.m('MULTIPLY',sx.outputs[2],.28)),.66,.74)
    n.set(b.inputs['Alpha'],n.m('MULTIPLY',n.m('MULTIPLY',on,off),patch))
    f.data.materials.clear(); f.data.materials.append(m)
    for p in f.data.polygons: p.material_index=0
    return f

# ---- set: stucco wall, slab, palms ------------------------------------------
def box(name,lo,hi,mat):
    x0,y0,z0=lo;x1,y1,z1=hi
    me=bpy.data.meshes.new(name); me.from_pydata([(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],[],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    o=bpy.data.objects.new(name,me); me.materials.append(mat); scn.collection.objects.link(o); return o
def stucco(hexc):
    m,n,b=newmat('stucco'); geo=n('ShaderNodeNewGeometry'); P=geo.outputs['Position']
    mix=n('ShaderNodeMix',data_type='RGBA'); c=lin(hexc); n.set(mix.inputs[0],n.noise(P,.8,6,.65)); n.set(mix.inputs[6],tuple(x*.86 for x in c[:3])+(1,)); n.set(mix.inputs[7],tuple(min(1,x*1.12) for x in c[:3])+(1,))
    n.set(b.inputs['Base Color'],mix.outputs[2]); b.inputs['Roughness'].default_value=.92
    bp=n('ShaderNodeBump',{'Strength':.5,'Distance':.012,'Height':n.m('ADD',n.noise(P,45,5,.7),n.m('MULTIPLY',n.noise(P,6,3),.7))}); n.set(b.inputs['Normal'],bp.outputs[0]); return m
def concrete():
    m,n,b=newmat('conc'); geo=n('ShaderNodeNewGeometry'); P=geo.outputs['Position']
    mix=n('ShaderNodeMix',data_type='RGBA'); n.set(mix.inputs[0],n.noise(P,1.1,8,.7)); n.set(mix.inputs[6],lin('#a9a39a')); n.set(mix.inputs[7],lin('#d9d3c8'))
    n.set(b.inputs['Base Color'],mix.outputs[2])
    wetf=value(n,'puddle'); pud=n.m('MULTIPLY',wetf,n.smooth(n.noise(P,.75,4,.5),.42,.56))
    n.set(b.inputs['Roughness'],n.m('SUBTRACT',.8,n.m('MULTIPLY',pud,.74)))
    dk=n('ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); n.set(dk.inputs[0],n.m('MULTIPLY',pud,.55)); n.set(dk.inputs[6],mix.outputs[2]); n.set(dk.inputs[7],(.35,.36,.38,1)); n.set(b.inputs['Base Color'],dk.outputs[2])
    bp=n('ShaderNodeBump',{'Strength':n.m('SUBTRACT',.3,n.m('MULTIPLY',pud,.3)),'Distance':.004,'Height':n.noise(P,70,5,.7)}); n.set(b.inputs['Normal'],bp.outputs[0]); return m
WX=-3.3; WH=float(os.environ.get('WH','4.6'))
wallo=box('wall',(WX-.3,-40,0),(WX,40,WH),stucco(WALL)); white,_,bb=newmat('cap'); bb.inputs['Base Color'].default_value=lin('#f3efe6'); bb.inputs['Roughness'].default_value=.8
box('cap',(WX-.36,-40,WH),(WX+.07,40,WH+.16),white); box('kerb',(WX,-40,0),(WX+.09,40,.24),white)
cm=concrete()
for i in range(-8,9): box('slab%d'%i,(WX,i*4.5+1.3+.012,-.2),(30,(i+1)*4.5+1.3-.012,0),cm)
box('sub',(-60,-60,-.4),(60,60,-.06),cm)
leaf,n_,b=newmat('leaf'); b.inputs['Base Color'].default_value=lin('#3d5a26'); b.inputs['Roughness'].default_value=.5
trunk,n_,b=newmat('trunk'); b.inputs['Base Color'].default_value=lin('#8a7560'); b.inputs['Roughness'].default_value=.9
def palm(x,y,h,seed,size=2.1,count=46):
    rnd=random.Random(seed); V=[];F=[]
    for k in range(count):
        az=rnd.random()*6.283; el=rnd.uniform(-.75,1.25); L=size*rnd.uniform(.8,1.1); p=Vector((x,y,h)); d=Vector((math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el)))
        seg=22; side=Vector((-math.sin(az),math.cos(az),0))
        for i in range(seg):
            q=p+d*(L/seg); d=(d+Vector((0,0,-.075-.02*rnd.random()))).normalized(); t=i/seg
            w=.022*(1-t)+.004; a=len(V); V+=[p-side*w,p+side*w,q+side*w,q-side*w]; F.append((a,a+1,a+2,a+3))
            if t>.12:
                ll=size*.3*math.sin(math.pi*min(1,t*.85+.18))+.08
                for s in (-1,1):
                    for u in (0,.5):
                        o=p.lerp(q,u); tip=o+(side*s*.8+d*.75+Vector((0,0,-.3+rnd.uniform(-.15,.15)))).normalized()*ll; a=len(V); V+=[o-d*.016,o+d*.016,tip]; F.append((a,a+1,a+2))
            p=q
    me=bpy.data.meshes.new('palm'); me.from_pydata(V,[],F); me.materials.append(leaf); po=bpy.data.objects.new('palm',me); scn.collection.objects.link(po)
    V=[];F=[];R=10; rows=int(h/.12)
    for i in range(rows+1):
        r=.16+.05*(1-i/rows)+(.012 if i%2 else 0); z=h*i/rows
        for j in range(R): a=j/R*6.283; V.append((x+r*math.cos(a),y+r*math.sin(a),z))
    for i in range(rows):
        for j in range(R): F.append((i*R+j,i*R+(j+1)%R,(i+1)*R+(j+1)%R,(i+1)*R+j))
    me=bpy.data.meshes.new('tr'); me.from_pydata(V,[],F); me.materials.append(trunk); to=bpy.data.objects.new('tr',me); scn.collection.objects.link(to)
    return po,to
# street palms behind the wall
for i,(x,y,h) in enumerate([(-9,-7,9.5),(-11,-1.2,11.5),(-9.5,5.5,9),(-14,9.5,12.5),(-13,-12,12)]): palm(x,y,h,i)
# sun: comes over the camera's shoulder
sun=bpy.data.lights.new('sun','SUN'); sun.energy=5.2; sun.angle=.012; sun.color=(1,.87,.7); so=bpy.data.objects.new('sun',sun); scn.collection.objects.link(so)
SUNDIR=Vector((1.0,-.95,.95)).normalized(); so.rotation_euler=SUNDIR.to_track_quat('Z','Y').to_euler()
def shadow_palm(yw,zw,dist,seed,size):
    c=Vector((WX,yw,zw))+SUNDIR*dist; ps=palm(c.x,c.y,c.z,seed,size)
    for o in ps: o.visible_camera=False; o.visible_glossy=False; o.visible_diffuse=False
shadow_palm(3.1,3.1,14,21,2.3); shadow_palm(-4.6,3.7,15,33,2.2)
# sky
w=bpy.data.worlds.new('w'); scn.world=w; w.use_nodes=True; n=N(w.node_tree); w.node_tree.nodes.clear()
tc=n('ShaderNodeTexCoord'); z=n('ShaderNodeSeparateXYZ',{0:tc.outputs['Generated']}).outputs[2]
cr=n('ShaderNodeValToRGB',{0:n.smooth(z,-.02,.75)}); e=cr.color_ramp.elements; e[0].color=lin('#f6dcc0'); e[1].color=lin('#5aa6da'); x=e.new(.3); x.color=lin('#b9dcec')
wo=n('ShaderNodeOutputWorld'); bg=n('ShaderNodeBackground',{0:cr.outputs[0],1:.95}); w.node_tree.links.new(bg.outputs[0],wo.inputs[0])
def card(name,loc,size,strength,target=(0,0,.6),col=(1,.97,.92)):
    L=bpy.data.lights.new(name,'AREA'); L.shape='RECTANGLE'; L.size,L.size_y=size; L.energy=strength; L.color=col
    o=bpy.data.objects.new(name,L); scn.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(loc)-Vector(target)).to_track_quat('Z','Y').to_euler(); o.visible_camera=False; return o
strip=card('strip',(2.6,0,5.2),(1.0,8),260); card('front',(3,-7,2.8),(3.5,1.1),150)
# dark street opposite, so the paint has a horizon to reflect
blk,_,bb=newmat('street'); bb.inputs['Base Color'].default_value=lin('#5b4a42'); bb.inputs['Roughness'].default_value=1
rnd=random.Random(5); y=-34
while y<34:
    ww=rnd.uniform(4,8); o=box('b',(22,y,0),(26,y+ww,rnd.uniform(2.2,4.6)),blk); o.visible_shadow=False; o.visible_camera=False; y+=ww+rnd.uniform(.5,2)

cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); scn.collection.objects.link(co); scn.camera=co
def look(loc,tgt,lens,sx=0,sy=0,dof=None):
    co.location=loc; co.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); cam.lens=lens; cam.shift_x=sx; cam.shift_y=sy; cam.sensor_fit='HORIZONTAL'
    cam.dof.use_dof=bool(dof)
    if dof: cam.dof.focus_distance=dof[0]; cam.dof.aperture_fstop=dof[1]
def orbit(az,dist,h,tgt,lens,**k):
    a=math.radians(az); look((tgt[0]+math.cos(a)*dist,tgt[1]-math.sin(a)*dist,h),tgt,lens,**k)
scn.render.engine='CYCLES'; c=scn.cycles; c.device='CPU'; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.use_adaptive_sampling=True; c.adaptive_threshold=.03
c.max_bounces=7; c.transparent_max_bounces=12; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=6
scn.render.use_persistent_data=True
scn.view_settings.view_transform='AgX'; scn.view_settings.look='AgX - Medium High Contrast'
scn.render.image_settings.file_format='PNG'
def render(path,w,h,spp):
    import time; t=time.time(); scn.render.resolution_x=w; scn.render.resolution_y=h; c.samples=spp; scn.render.filepath=os.path.abspath(path); bpy.ops.render.render(write_still=True); print('DONE',path,round(time.time()-t,1),flush=True)
def state(clean=-9,dry=9,foam_on=-9,foam_off=-9,puddle=0):
    for k,v in dict(clean=clean,dry=dry,foam_on=foam_on,foam_off=foam_off,puddle=puddle).items(): setv(k,v)
DIRTY=dict(clean=-9,dry=9); CLEAN=dict(clean=9,dry=9)

def drops(cy,cx,rad,count,seed=3):
    """real water beads: flattened spheres sat on the hood"""
    dg=bpy.context.evaluated_depsgraph_get(); rnd=random.Random(seed)
    m,n,b=newmat('water'); 
    for k,v in {'Base Color':(1,1,1,1),'Roughness':0,'IOR':1.33,'Transmission Weight':1}.items(): b.inputs[k].default_value=v
    import bmesh; bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=20,v_segments=12,radius=1); base=[v.co.copy() for v in bm.verts]; fc=[[v.index for v in f.verts] for f in bm.faces]; bm.free()
    V=[];F=[];placed=[]
    for i in range(count*6):
        if len(placed)>=count: break
        a=rnd.random()*6.283; r=rad*math.sqrt(rnd.random()); x=cx+r*math.cos(a); y=cy+r*math.sin(a)
        R=.0018+.0085*rnd.random()**4
        if any((x-p[0])**2+(y-p[1])**2<(R+p[2])**2*1.15 for p in placed): continue
        hit,loc,nm,_i,o,_m=scn.ray_cast(dg,Vector((x,y,2)),Vector((0,0,-1)))
        if not hit or not o.name.startswith('Body'): continue
        placed.append((x,y,R)); q=nm.to_track_quat('Z','Y'); k=len(V); sx=rnd.uniform(.88,1.14); hh=rnd.uniform(.5,.62)
        for co_ in base:
            w=1+.09*math.sin(2*math.atan2(co_.y,co_.x)+i)
            p=Vector((co_.x*R*sx*w,co_.y*R*w/sx,co_.z*R*hh+R*hh*.55)); V.append(loc+q@p)
        F+=[[k+j for j in f] for f in fc]
    me=bpy.data.meshes.new('drops'); me.from_pydata(V,[],F); me.materials.append(m)
    for p in me.polygons: p.use_smooth=True
    o=bpy.data.objects.new('drops',me); scn.collection.objects.link(o); print('drops',len(placed)); return o
def seqstate(t):
    f=lambda a,b:max(0,min(1,(t-a)/(b-a)))
    A,B=-3.1,3.1; L=lambda k:A+(B-A)*k
    clean=L(f(.42,.68)); state(clean=clean,dry=L(f(.72,.93)),foam_on=L(f(.06,.36)),foam_off=clean-.1,puddle=f(.42,.62)*.9)
def seqcam(t):
    s=t*t*(3-2*t); orbit(42-66*s,9.0-.6*math.sin(math.pi*t),1.35+.5*math.sin(math.pi*t),(0,-.1,.98),SL)

def hero(): orbit(38,9.5,1.25,(0,-.1,1.15),HL,sx=-.125,sy=.0)
def herom(): orbit(38,9.5,1.25,(0,-.1,1.15),HM,sx=0,sy=.37)
HL,HM,SL=(55,70,55) if CAR=='vette' else (52,65,52)
DROP=(-1.5,.42,.55,2900) if CAR=='vette' else (-1.98,.5,.5,2600)
def dropcam():
    if CAR=='vette': look((1.5,-2.75,1.32),(.5,-1.5,.76),80,dof=(1.62,8))
    else: look((1.42,-3.05,1.16),(.5,-1.98,.72),85,dof=(1.46,7))
def topcam():
    strip.hide_render=True; co.location=(0,.0,12); co.rotation_euler=(0,0,math.radians(90)); cam.lens=50; cam.shift_x=cam.shift_y=0; cam.dof.use_dof=False
