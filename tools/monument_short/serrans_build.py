import bpy, bmesh, json, math, random, sys
from mathutils import Vector
random.seed(3)
P=json.load(open('/home/user/city3d/cities/valencia/models/serrans.json'))['prims']
FPS,N=24,360
pts=[q for p in P for q in p['a'][0]['p']]
cx=(min(a for a,b in pts)+max(a for a,b in pts))/2; cy=(min(b for a,b in pts)+max(b for a,b in pts))/2
R=max(math.hypot(a-cx,b-cy) for a,b in pts); H=max(p['a'][2] for p in P)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def lin(h): return tuple(((int(h[i:i+2],16)/255)**2.2) for i in (1,3,5))+(1,)
mats={}
def mat(h,emit=0,kind=None):
    k=(h,emit,kind)
    if k in mats: return mats[k]
    m=bpy.data.materials.new(h); m.use_nodes=True; nt=m.node_tree; bs=nt.nodes['Principled BSDF']; L=nt.links.new
    def nd(t,**kw):
        n=nt.nodes.new(t)
        for a,v in kw.items(): setattr(n,a,v)
        return n
    def mth(op,x,y=None):
        n=nd('ShaderNodeMath',operation=op)
        for i,v in enumerate([x,y]):
            if v is None: continue
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: L(v,n.inputs[i])
        return n.outputs[0]
    bs.inputs['Base Color'].default_value=lin(h); bs.inputs['Roughness'].default_value=.88
    if emit:
        bs.inputs['Emission Color'].default_value=(1,.55,.22,1); e=bs.inputs['Emission Strength']
        for f,v in ((1,0),(225,0),(285,emit),(N,emit)): e.default_value=v; e.keyframe_insert('default_value',frame=f)
    else:
        geo=nd('ShaderNodeNewGeometry'); P_=nd('ShaderNodeSeparateXYZ'); Nn=nd('ShaderNodeSeparateXYZ')
        L(geo.outputs['Position'],P_.inputs[0]); L(geo.outputs['Normal'],Nn.inputs[0])
        u=mth('SUBTRACT',mth('MULTIPLY',P_.outputs['Y'],Nn.outputs['X']),mth('MULTIPLY',P_.outputs['X'],Nn.outputs['Y']))
        cb=nd('ShaderNodeCombineXYZ'); L(u,cb.inputs['X']); L(P_.outputs['Z'],cb.inputs['Y'])
        big=nd('ShaderNodeTexNoise'); big.inputs['Scale'].default_value=.18; big.inputs['Detail'].default_value=9; L(geo.outputs['Position'],big.inputs['Vector'])
        fine=nd('ShaderNodeTexNoise'); fine.inputs['Scale'].default_value=3.5; fine.inputs['Detail'].default_value=6; L(geo.outputs['Position'],fine.inputs['Vector'])
        var=nd('ShaderNodeMapRange'); L(big.outputs['Fac'],var.inputs['Value']); var.inputs['From Min'].default_value=.3; var.inputs['From Max'].default_value=.7; var.inputs['To Min'].default_value=.72; var.inputs['To Max'].default_value=1.12
        hv=nd('ShaderNodeHueSaturation'); L(var.outputs[0],hv.inputs['Value']); hv.inputs['Color'].default_value=lin(h)
        height=fine.outputs['Fac']
        if kind in ('stone','tile','pave'):
            br=nd('ShaderNodeTexBrick'); L(cb.outputs[0] if kind=='stone' else geo.outputs['Position'],br.inputs['Vector'])
            c=lin(h); br.inputs['Color1'].default_value=tuple(v*1.12 for v in c[:3])+(1,); br.inputs['Color2'].default_value=tuple(v*.72 for v in c[:3])+(1,)
            br.inputs['Mortar'].default_value=tuple(v*.45 for v in c[:3])+(1,); br.inputs['Scale'].default_value=1
            w,hh,mo={'stone':(1.3,.5,.025),'tile':(.45,.6,.05),'pave':(.9,.6,.03)}[kind]
            br.inputs['Brick Width'].default_value=w; br.inputs['Row Height'].default_value=hh; br.inputs['Mortar Size'].default_value=mo
            L(br.outputs['Color'],hv.inputs['Color'])
            height=mth('ADD',mth('MULTIPLY',br.outputs['Fac'],-1.6),mth('MULTIPLY',fine.outputs['Fac'],.7))
        L(hv.outputs['Color'],bs.inputs['Base Color'])
        bv=nd('ShaderNodeBevel'); bv.samples=4; bv.inputs['Radius'].default_value=.1
        bu=nd('ShaderNodeBump'); bu.inputs['Strength'].default_value=.8; bu.inputs['Distance'].default_value=.08
        L(height,bu.inputs['Height']); L(bv.outputs['Normal'],bu.inputs['Normal']); L(bu.outputs['Normal'],bs.inputs['Normal'])
    mats[k]=m; return m
def prism(ring,z0,z1,m,name='p'):
    bm=bmesh.new(); vs=[bm.verts.new((a-cx,b-cy,z0)) for a,b in ring]; f=bm.faces.new(vs)
    r=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,verts=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)],vec=(0,0,z1-z0))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); return o
def key(o,path,f,v):
    setattr(o,path,v); o.keyframe_insert(path,frame=f)
# corsi di pietra in conci che cadono uno a uno; le aperture a gradini diventano archi a sesto acuto
from shapely.geometry import Polygon as SP, box as SB
dk=[]; solid=[]
for p in P: (dk if int(p['a'][3][1:3],16)<80 else solid).append(p)
def info(p):
    r=p['a'][0]['p']; return (sum(x for x,y in r)/len(r), sum(y for x,y in r)/len(r), p['a'][1], p['a'][2], r)
groups=[]
for q in sorted(map(info,dk),key=lambda q:q[2]):
    for g in groups:
        l=g[-1]
        if math.hypot(q[0]-l[0],q[1]-l[1])<1.2 and abs(q[2]-l[3])<.4: g.append(q); break
    else: groups.append([q])
def appear(o,z):
    f=int(30+215*(z/H)); o.hide_render=True; o.keyframe_insert('hide_render',frame=1); key(o,'hide_render',f,False)
arches=0
for g in groups:
    r=g[0][4]; z0,z1=g[0][2],g[-1][3]
    if len(g)<3:
        for q in g: appear(prism(q[4],q[2],q[3],mat('#1b1714')),q[3])
        continue
    mx,my=g[0][0],g[0][1]
    sxx=sum((x-mx)**2 for x,y in r); syy=sum((y-my)**2 for x,y in r); sxy=sum((x-mx)*(y-my) for x,y in r)
    t=.5*math.atan2(2*sxy,sxx-syy); u=(math.cos(t),math.sin(t)); v=(-u[1],u[0])
    hw=max(abs((x-mx)*u[0]+(y-my)*u[1]) for x,y in r); dp=max(abs((x-mx)*v[0]+(y-my)*v[1]) for x,y in r)+.03
    zs=z0+(z1-z0)*.55
    prof=[(-hw,z0),(hw,z0),(hw,zs)]+[(hw*(1-(k/10)**1.7),zs+(z1-zs)*math.sin(k/10*math.pi/2)) for k in range(1,11)]+[(-hw*(1-(k/10)**1.7),zs+(z1-zs)*math.sin(k/10*math.pi/2)) for k in range(9,-1,-1)]
    n=len(prof); vs=[(mx-cx+u[0]*a_+v[0]*d*dp, my-cy+u[1]*a_+v[1]*d*dp, z) for d in (-1,1) for a_,z in prof]
    fs=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
    me=bpy.data.meshes.new('arch'); me.from_pydata(vs,[],fs); me.materials.append(mat('#1b1714'))
    o=bpy.data.objects.new('arch',me); sc.collection.objects.link(o); appear(o,z1); arches+=1
def cells(ring):
    g=SP(ring)
    if g.area<14: return [ring]
    a0_,b0,a1,b1=g.bounds; out=[]; off=random.uniform(0,3.2); x=a0_-off
    while x<a1:
        y=b0
        while y<b1:
            c=g.intersection(SB(x,y,x+3.2,y+3.2))
            for h_ in getattr(c,'geoms',[c]):
                if h_.geom_type=='Polygon' and h_.area>.05: out.append(list(h_.exterior.coords)[:-1])
            y+=3.2
        x+=3.2
    return out
pieces=[]
for p in solid:
    ring,z0,z1,col=p['a'][0]['p'],p['a'][1],p['a'][2],p['a'][3]
    n=max(1,math.ceil((z1-z0)/1.5))
    for i in range(n):
        za=z0+(z1-z0)*i/n; zb=z0+(z1-z0)*(i+1)/n
        for c in cells(ring): pieces.append((c,za,zb,col))
for c,za,zb,col in pieces:
    o=prism(c,za,zb,mat(col,0,'stone'))
    land=int(20+215*(za/H)+random.random()*16)
    o.hide_render=True; o.keyframe_insert('hide_render',frame=1); key(o,'hide_render',land-12,False)
    key(o,'location',land-12,(random.uniform(-1.5,1.5),random.uniform(-1.5,1.5),random.uniform(3,6))); key(o,'location',land,(0,0,0))
# piazza
def disc(r,z0,z1,col): return prism([(cx+r*math.cos(t/64*6.2832),cy+r*math.sin(t/64*6.2832)) for t in range(64)],z0,z1,mat(col))
def dm(col,kind=None,emit=0): return mat(col,emit,kind)
prism([(cx+450*math.cos(t/64*6.2832),cy+450*math.sin(t/64*6.2832)) for t in range(64)],-2,-.1,dm('#5f5a52','pave'))
prism([(cx+(R+13)*math.cos(t/64*6.2832),cy+(R+13)*math.sin(t/64*6.2832)) for t in range(64)],-.1,.03,dm('#8f8575','pave'))
def mesh(name,verts,faces,m):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.materials.append(m)
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); return o
def box(c,u,v,w,z0,z1,m):  # centro, semiassi u,v
    x,y=c; q=[(x-u*math.cos(w)+v*math.sin(w),y-u*math.sin(w)-v*math.cos(w)),(x+u*math.cos(w)+v*math.sin(w),y+u*math.sin(w)-v*math.cos(w)),(x+u*math.cos(w)-v*math.sin(w),y+u*math.sin(w)+v*math.cos(w)),(x-u*math.cos(w)-v*math.sin(w),y-u*math.sin(w)+v*math.cos(w))]
    return prism([(cx+a,cy+b) for a,b in q],z0,z1,m)
def house(x,y,w):
    u,v,h=random.uniform(4,8),random.uniform(3.2,5),random.uniform(5,9.5)
    wall=random.choice(['#c2b49c','#b3a089','#cabfac','#a98f78','#bdb7aa'])
    box((x,y),u,v,w,0,h,dm(wall))
    cw,sw=math.cos(w),math.sin(w)
    def g(a,b,z): return (x+a*cw-b*sw, y+a*sw+b*cw, z)
    rh=v*.55; e=.45
    mesh('r',[g(-u-e,-v-e,h),g(u+e,-v-e,h),g(u+e,v+e,h),g(-u-e,v+e,h),g(-u,0,h+rh),g(u,0,h+rh)],[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4),(0,3,2,1)],dm(random.choice(['#99654c','#8a5b47','#a5745a']),'tile'))
    box(g(u*.5,v*.3,0)[:2],.4,.4,w,h,h+rh+.8,dm(wall))
    for side in (-1,1):
        for z in [1.4+3*i for i in range(int((h-1)//3))]:
            a=-u+1.3
            while a<u-.8:
                lit=random.random()<.3
                for dz,sz,col,em in ((0,1.6,'#2a2622',3.5 if lit else 0),(-.15,.14,'#d5ccba',0)):
                    box(g(a,side*(v+.04),0)[:2],.45 if not dz else .6,.07 if not dz else .14,w,z+dz,z+dz+sz,dm(col,None,em))
                box(g(a-.68,side*(v+.08),0)[:2],.2,.05,w,z,z+1.6,dm(random.choice(['#4d5a4a','#5b4636','#6a6458'])))
                a+=2.4
protos=[]
for k in range(10):
    before=set(sc.collection.objects); house(0,0,0); col=bpy.data.collections.new('h%d'%k)
    for o in set(sc.collection.objects)-before: sc.collection.objects.unlink(o); col.objects.link(o); o.location=(-cx,-cy,0) if False else o.location
    protos.append(col)
def inst(x,y,rot,sz=1.0):
    e=bpy.data.objects.new('i',None); e.instance_type='COLLECTION'; e.instance_collection=random.choice(protos)
    e.location=(x,y,0); e.rotation_euler=(0,0,rot); e.scale=(sz,sz,sz*random.uniform(.85,1.1)); sc.collection.objects.link(e)
r=R+31
while r<430:
    n=int(6.2832*r/17); off=random.random()
    for i in range(n):
        if random.random()<.1: continue
        a=(i+off)/n*6.2832; d=r+random.uniform(-2,2); inst(d*math.cos(a),d*math.sin(a),a+math.pi/2+random.uniform(-.12,.12),.9 if r<R+60 else 1.0)
    r+=14 if r<200 else 17
# campanili e colline sull'orizzonte
def cyl(x,y,rad,z0,z1,m,n_=8): prism([(cx+x+rad*math.cos(t/n_*6.2832),cy+y+rad*math.sin(t/n_*6.2832)) for t in range(n_)],z0,z1,m)
for i in range(14):
    a=i/14*6.2832+random.uniform(-.2,.2); d=random.uniform(170,330); x,y=d*math.cos(a),d*math.sin(a); h=random.uniform(18,32)
    cyl(x,y,3.6,0,h,dm('#b5a284','stone')); cyl(x,y,4.1,h,h+1,dm('#8a5b47')); cyl(x,y,2.2,h+1,h+6,dm('#8a5b47'),6)
for i in range(70):
    a=i/70*6.2832; d=470+random.uniform(-20,25); x,y=d*math.cos(a),d*math.sin(a); rr=random.uniform(70,120); hh=random.uniform(6,15)
    n_=10; vs=[(x+rr*math.cos(t/n_*6.2832),y+rr*math.sin(t/n_*6.2832),-1) for t in range(n_)]+[(x,y,hh)]
    mesh('hill',vs,[(t,(t+1)%n_,n_) for t in range(n_)],dm('#6d6a63'))
# alberi (chiome di foglie istanziate)
bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=.45); lm=bpy.data.meshes.new('leaf'); bm.to_mesh(lm); bm.free(); lm.materials.append(dm('#4f5d38'))
def tree(x,y):
    box((x,y),.22,.22,0,0,2.6,dm('#4a3a2c'))
    for k in range(110):
        o=bpy.data.objects.new('lf',lm); sc.collection.objects.link(o)
        while True:
            p=Vector((random.uniform(-1,1),random.uniform(-1,1),random.uniform(-1,1)))
            if p.length<=1: break
        o.location=(x+p.x*2.2,y+p.y*2.2,4+p.z*2); o.scale=(random.uniform(.6,1.2),)*2+(random.uniform(.3,.8),); o.rotation_euler=(random.random(),random.random(),random.random()*6)
for i in range(26):
    a=i/26*6.2832+random.uniform(-.08,.08); d=R+16+random.uniform(0,3); tree(d*math.cos(a),d*math.sin(a))
# persone: gambe, busto, testa; camminano
bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=.17); hm=bpy.data.meshes.new('head'); bm.to_mesh(hm); bm.free(); hm.materials.append(dm('#a98168'))
for i in range(340):
    a=random.random()*6.2832; d=R+2+random.random()*24; x,y=d*math.cos(a),d*math.sin(a); tc=random.choice(['#5a3f36','#3c4654','#6b6550','#7a7266','#2f2b2a','#7b4a3a'])
    mv=(random.uniform(-9,9),random.uniform(-9,9),0)
    parts=[box((x-.13,y),.09,.12,0,0,.8,dm('#2f2b2a')),box((x+.13,y),.09,.12,0,0,.8,dm('#2f2b2a')),box((x,y),.28,.17,0,.8,1.55,dm(tc))]
    h_=bpy.data.objects.new('h',hm); sc.collection.objects.link(h_); h_.location=(x,y,1.74)
    for o in parts: key(o,'location',1,(0,0,0)); key(o,'location',N,mv)
    key(h_,'location',1,(x,y,1.74)); key(h_,'location',N,(x+mv[0],y+mv[1],1.74))
# impalcature di legno attorno alle torri: salgono col cantiere, poi si smontano
wood=dm('#7c5f42')
def timed(o,on,off):
    o.hide_render=True; o.keyframe_insert('hide_render',frame=1); key(o,'hide_render',on,False); key(o,'hide_render',off,True)
base=[p['a'] for p in P if p['a'][-1]=='towers' and p['a'][1]==3.0 and p['a'][2]>20]
for a_ in base:
    ring=a_[0]['p']; gx=sum(p for p,q in ring)/len(ring); gy=sum(q for p,q in ring)/len(ring)
    out=[((p-gx)*1.0+gx-cx,(q-gy)*1.0+gy-cy,p-gx,q-gy) for p,q in ring]
    out=[(x+dx/math.hypot(dx,dy)*1.7,y+dy/math.hypot(dx,dy)*1.7) for x,y,dx,dy in out]
    lv=[2.6*i for i in range(1,12)]
    for i,z in enumerate(lv):
        on=max(2,int(20+215*(z/H))-30); off=int(248+(len(lv)-i)*3)
        for j,(x0,y0) in enumerate(out):
            x1,y1=out[(j+1)%len(out)]; ang=math.atan2(y1-y0,x1-x0); ln=math.hypot(x1-x0,y1-y0); n=max(1,int(ln/3))
            timed(box(((x0+x1)/2,(y0+y1)/2),ln/2,.55,ang,z,z+.12,wood),on,off)
            timed(box(((x0+x1)/2,(y0+y1)/2),ln/2,.05,ang,z+1.1,z+1.18,wood),on,off)
            for k in range(n):
                t=k/n; timed(box((x0+(x1-x0)*t,y0+(y1-y0)*t),.09,.09,ang,z-2.6,z+1.2,wood),on,off)
# lampade calde alla base, si accendono al tramonto
for i in range(14):
    a=i/14*6.2832; l=bpy.data.lights.new('l','POINT'); l.color=(1,.62,.3); l.shadow_soft_size=.5
    o=bpy.data.objects.new('l',l); o.location=((R+3)*math.cos(a),(R+3)*math.sin(a),2.5); sc.collection.objects.link(o)
    for f,e in ((1,0),(220,0),(290,900),(N,1100)): l.energy=e; l.keyframe_insert('energy',frame=f)
sun=bpy.data.lights.new('s','SUN'); sun.angle=.03; so=bpy.data.objects.new('s',sun); sc.collection.objects.link(so)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']
for f,el,e,col,sky,k in ((1,24,4.8,(1,.84,.62),(.35,.5,.75),.8),(190,17,4.6,(1,.75,.5),(.4,.5,.68),.7),(265,6,3.0,(1,.55,.32),(.32,.24,.32),.55),(N,35,.35,(.5,.62,1),(.012,.02,.055),1)):
    so.rotation_euler=(math.radians(90-el),0,math.radians(35+f*.2)); so.keyframe_insert('rotation_euler',frame=f)
    sun.energy=e; sun.color=col; sun.keyframe_insert('energy',frame=f); sun.keyframe_insert('color',frame=f)
    bg.inputs[1].default_value=k; bg.inputs[1].keyframe_insert('default_value',frame=f)
nt=w.node_tree; L=nt.links.new
def nd(t,**kw):
    n=nt.nodes.new(t)
    for k_,v in kw.items(): setattr(n,k_,v)
    return n
tc=nd('ShaderNodeTexCoord'); sx=nd('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'],sx.inputs[0])
mr=nd('ShaderNodeMapRange',clamp=True); L(sx.outputs['Z'],mr.inputs['Value']); mr.inputs['From Max'].default_value=.45
def mix(f,a_,b_):
    n=nd('ShaderNodeMix',data_type='RGBA')
    for i,v in ((0,f),(6,a_),(7,b_)):
        if hasattr(v,'node'): L(v,n.inputs[i])
        else: n.inputs[i].default_value=v
    return n
horiz=mix(0,(1,1,1,1),(1,1,1,1)); zen=mix(0,(1,1,1,1),(1,1,1,1))
for f,h_,z_ in ((1,(.92,.72,.5),(.16,.34,.66)),(190,(.95,.62,.36),(.15,.27,.55)),(265,(.85,.34,.14),(.09,.1,.28)),(N,(.045,.06,.13),(.004,.008,.028))):
    for n_,v in ((horiz,h_),(zen,z_)):
        n_.inputs[7].default_value=(*v,1); n_.inputs[6].default_value=(*v,1); n_.inputs[6].keyframe_insert('default_value',frame=f); n_.inputs[7].keyframe_insert('default_value',frame=f)
sky=mix(mr.outputs[0],horiz.outputs[2],zen.outputs[2])
mp=nd('ShaderNodeVectorMath',operation='MULTIPLY'); L(tc.outputs['Generated'],mp.inputs[0]); mp.inputs[1].default_value=(1,1,3.5)
no=nd('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.2; no.inputs['Detail'].default_value=10; no.inputs['Roughness'].default_value=.65; L(mp.outputs[0],no.inputs['Vector'])
cr=nd('ShaderNodeMapRange',clamp=True); L(no.outputs['Fac'],cr.inputs['Value']); cr.inputs['From Min'].default_value=.5; cr.inputs['From Max'].default_value=.75; cr.inputs['To Max'].default_value=.7
cl=nd('ShaderNodeVectorMath',operation='SCALE'); L(horiz.outputs[2],cl.inputs[0]); cl.inputs['Scale'].default_value=1.35
final=mix(cr.outputs[0],sky.outputs[2],cl.outputs[0])
st=nd('ShaderNodeTexVoronoi'); st.inputs['Scale'].default_value=170; L(tc.outputs['Generated'],st.inputs['Vector'])
sm=nd('ShaderNodeMath',operation='LESS_THAN'); L(st.outputs['Distance'],sm.inputs[0]); sm.inputs[1].default_value=.07
amt=nd('ShaderNodeMath',operation='MULTIPLY'); L(sm.outputs[0],amt.inputs[0])
for f,v in ((1,0),(270,0),(N,.8)): amt.inputs[1].default_value=v; amt.inputs[1].keyframe_insert('default_value',frame=f)
stars=mix(amt.outputs[0],final.outputs[2],(1,1,1,1))
L(stars.outputs[2],bg.inputs[0])
cam=bpy.data.cameras.new('c'); cam.lens=36; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
tg=bpy.data.objects.new('t',None); sc.collection.objects.link(tg)
c=co.constraints.new('TRACK_TO'); c.target=tg; c.track_axis='TRACK_NEGATIVE_Z'; c.up_axis='UP_Y'
mx=sum(a_-cx for a_,b_ in pts)/len(pts); my=sum(b_-cy for a_,b_ in pts)/len(pts)
sxx=sum((a_-cx-mx)**2 for a_,b_ in pts); syy=sum((b_-cy-my)**2 for a_,b_ in pts); sxy=sum((a_-cx-mx)*(b_-cy-my) for a_,b_ in pts)
axis=.5*math.atan2(2*sxy,sxx-syy); face=axis+math.pi/2
cam.lens=36
def projw(a):
    q=[-(p-cx)*math.sin(a)+(q_-cy)*math.cos(a) for p,q_ in pts]; return max(q)-min(q)
NO,CO=192,18
def lerp(a_,b_,t): return a_+(b_-a_)*t
def story(o):
    if o<=CO: return 360.0
    t=(o-CO-1)/(NO-CO-1)
    k=[(0,1),(.62,252),(.80,290),(1,360)]
    for (t0,f0),(t1,f1) in zip(k,k[1:]):
        if t<=t1: return lerp(f0,f1,(t-t0)/(t1-t0))
    return 360.0
def place(o):
    if o<=CO:
        t=(o-1)/(CO-1); a=face+.10*t; d=max(108,projw(face)/.47)*(1-.12*t); z=22-2*t; tz=18
    else:
        t=(o-CO-1)/(NO-CO-1); s_=1-(1-t)**1.7
        a=face-math.radians(330)*(1-s_); d=max(108,projw(a)/.47)*(1+.06*math.sin(t*math.pi))
        z=44-22*s_**3+6*math.sin(t*math.pi); tz=lerp(9,18,min(1,t*1.4))
    co.location=(d*math.cos(a),d*math.sin(a),z); tg.location=(0,0,tz)
sc.render.engine='CYCLES'; sc.cycles.samples=12; sc.cycles.use_denoising=True; sc.cycles.max_bounces=4; sc.render.use_persistent_data=True
sc.render.resolution_x,sc.render.resolution_y=720,1280; sc.frame_start,sc.frame_end=1,N; sc.render.fps=FPS
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.45
import os
todo=[int(x) for x in sys.argv[-1].split(',')] if '--test' in sys.argv else range(1,NO+1)
for o in todo:
    out=os.path.abspath(f'test_{o}.png' if '--test' in sys.argv else f'frames4/f_{o:04d}.png')
    if os.path.exists(out) and '--test' not in sys.argv: continue
    f=story(o); sc.frame_set(int(f),subframe=f-int(f)); place(o); sc.render.filepath=out; bpy.ops.render.render(write_still=True)
