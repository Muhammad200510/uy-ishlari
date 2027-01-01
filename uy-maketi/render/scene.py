import bpy,json,math,random,sys,os
import numpy as np
from mathutils import Vector,Matrix
D=os.path.dirname(os.path.abspath(__file__))+'/r/'
args=sys.argv[sys.argv.index('--')+1:]
VIEW=args[0]; SPP=int(args[1]); W=int(args[2]); OUT=args[3]
random.seed(3); rnd=random.random
def rr(a,b): return a+rnd()*(b-a)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; col=sc.collection
J=json.load(open(D+'scene.json'))
CF=dict(garden=0,street=0,aerial=0,dusk=1,living=0,guest=1,bed=0)[VIEW]; NIGHT=CF
def V(x,y,z): return (x,-z,y)          # three -> blender
# ---------------- materials
def mk(name): 
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); return m,nt
def srgb(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]; return [ (x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c]+[1]
class N:
    def __init__(s,nt): s.nt=nt
    def __call__(s,t,**k):
        n=s.nt.nodes.new('ShaderNode'+t)
        for a,b in k.items():
            if a=='inp':
                for i,v in b.items(): 
                    if isinstance(v,tuple) and len(v)==2 and hasattr(v[0],'outputs'): s.nt.links.new(v[0].outputs[v[1]],n.inputs[i])
                    else: n.inputs[i].default_value=v
            else: setattr(n,a,b)
        return n
def pbr(name,color=None,img=None,m=1,rough=.6,metal=0,bump=.0,nscale=8,var=.12,bevel=0,coat=0,sheen=0,alpha=False,nb=0,sat=1,val=1):
    mt,nt=mk(name); n=N(nt); out=n('OutputMaterial'); b=n('BsdfPrincipled'); nt.links.new(b.outputs[0],out.inputs[0])
    b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if coat: b.inputs['Coat Weight'].default_value=coat
    if sheen: b.inputs['Sheen Weight'].default_value=sheen
    tc=n('TexCoord'); noise=n('TexNoise',inp={'Vector':(tc,'Object'),'Scale':.45,'Detail':6.0})
    ramp=n('MapRange',inp={'Value':(noise,0),'From Min':.3,'From Max':.7,'To Min':1-var,'To Max':1+var})
    h=None
    if img:
        uv=n('UVMap'); mp=n('Mapping',inp={'Vector':(uv,0),'Scale':(1/m,1/m,1)})
        im=n('TexImage',inp={'Vector':(mp,0)}); im.image=bpy.data.images.load(D+img+'.png',check_existing=True)
        hs=n('HueSaturation',inp={'Saturation':sat,'Value':val,'Color':(im,0)}); c=(hs,0); h=(im,0)
        if alpha: nt.links.new(im.outputs[1],b.inputs['Alpha'])
    else: 
        rgb=n('RGB'); rgb.outputs[0].default_value=srgb(color); c=(rgb,0)
    mul=n('VectorMath',operation='SCALE',inp={0:c,'Scale':(ramp,0)}); nt.links.new(mul.outputs[0],b.inputs['Base Color'])
    last=None
    if bevel: last=n('Bevel',samples=4,inp={'Radius':bevel})
    if img and bump:
        x=n('Bump',inp={'Height':h,'Strength':bump,'Distance':.02}); 
        if last: nt.links.new(last.outputs[0],x.inputs['Normal'])
        last=x
    if nb:
        fn=n('TexNoise',inp={'Vector':(tc,'Object'),'Scale':nscale,'Detail':8.0}); x=n('Bump',inp={'Height':(fn,0),'Strength':nb,'Distance':.01})
        if last: nt.links.new(last.outputs[0],x.inputs['Normal'])
        last=x
    if last: nt.links.new(last.outputs[0],b.inputs['Normal'])
    return mt
def glass(name,tint=(1,1,1,1),f=1.0):
    mt,nt=mk(name); n=N(nt); out=n('OutputMaterial'); t=n('BsdfTransparent'); t.inputs[0].default_value=tint; g=n('BsdfGlossy'); g.inputs['Roughness'].default_value=.0
    ge=n('NewGeometry'); io=n('MapRange',inp={'Value':(ge,'Backfacing'),'To Min':1.5,'To Max':1/1.5}); lw=n('Fresnel',inp={'IOR':(io,0)}); ml=n('Math',operation='MULTIPLY',inp={0:(lw,0),1:f}); lp=n('LightPath'); sb=n('Math',operation='SUBTRACT',inp={0:1.0,1:(lp,'Is Shadow Ray')}); m2=n('Math',operation='MULTIPLY',inp={0:(ml,0),1:(sb,0)})
    mx=n('MixShader',inp={0:(m2,0),1:(t,0),2:(g,0)}); nt.links.new(mx.outputs[0],out.inputs[0]); return mt
def emit(name,c,s):
    mt,nt=mk(name); n=N(nt); out=n('OutputMaterial'); e=n('Emission',inp={0:srgb(c),1:s}); nt.links.new(e.outputs[0],out.inputs[0]); return mt
def leafmat(name,c1,c2):
    mt,nt=mk(name); n=N(nt); out=n('OutputMaterial'); g=n('NewGeometry'); oi=n('ObjectInfo'); r=n('ValToRGB',inp={0:(g,'Random Per Island')}); r.color_ramp.elements[0].color=srgb(c1); r.color_ramp.elements[1].color=srgb(c2)
    hv=n('MapRange',inp={'Value':(oi,'Random'),'To Min':.8,'To Max':1.15}); hs=n('HueSaturation',inp={'Value':(hv,0),'Color':(r,0)})
    b=n('BsdfPrincipled',inp={'Base Color':(hs,0),'Roughness':.5}); t=n('BsdfTranslucent',inp={0:(hs,0)}); mx=n('MixShader',inp={0:.35,1:(b,0),2:(t,0)}); nt.links.new(mx.outputs[0],out.inputs[0]); return mt
mat=dict(
 brick=pbr('brick',img='brick',m=1.9,rough=.85,bump=.5,nb=.25,nscale=60,var=.12,sat=.85,val=.8),
 white=pbr('white','#e9e5dc',rough=.9,nb=.35,nscale=90,var=.035), wood=pbr('wood',img='wood',m=1.1,rough=.45,bump=.25,sat=.9,val=.8),
 deck=pbr('deck',img='deck',m=1.2,rough=.6,bump=.35,sat=.9,val=.72), pave=pbr('pave',img='pave',m=2,rough=.75,bump=.3,val=.68,nb=.2,nscale=50),
 tile=pbr('tile',img='tile',m=1.6,rough=.12,bump=.1,coat=.6), lattice=pbr('lattice',img='lattice',m=1.3,rough=.5,alpha=True,val=.7),
 frame=pbr('frame','#1d2022',rough=.35,metal=.4,var=.02), stone=pbr('stone','#b9b2a2',rough=.7,nb=.2,nscale=40), dark=pbr('dark','#3a3e40',rough=.75,nb=.3,nscale=120),
 oak=pbr('oak',img='deck',m=1.4,rough=.35,bump=.08,val=.82,coat=.2), inner=pbr('inner','#ece7dc',rough=.9,var=.02), floorT=pbr('floorT','#9fb3b2',rough=.25),
 soil=pbr('soil','#4a3423',rough=1,nb=1,nscale=14), asphalt=pbr('asphalt','#3d4042',rough=.9,nb=.8,nscale=160,var=.15), line=pbr('line','#eceae4',rough=.4,var=.03,bevel=.01),
 teal=pbr('teal','#0f6f78',rough=.85,sheen=.3,bevel=.01,nb=.2,nscale=250), cream=pbr('cream','#e2d8c6',rough=.9,sheen=.3,bevel=.01,nb=.25,nscale=250), sand=pbr('sand','#bda883',rough=.9,sheen=.3,bevel=.01,nb=.25,nscale=250),
 red=pbr('red','#8e2a25',rough=.95,sheen=.4,nb=.3,nscale=250), blue=pbr('blue','#2c4c6e',rough=.95,sheen=.4,nb=.3,nscale=250), clay=pbr('clay','#a86f44',rough=.95,nb=.6,nscale=20), leaf2=pbr('leaf2','#47752f'),
 steel=pbr('steel','#b9bfc1',rough=.3,metal=1,var=.03), solar=pbr('solar','#0c1830',rough=.12,coat=1), base=pbr('base','#3a2417'),
 glass=glass('glass',(.94,.97,.96,1),1.0), rail=glass('rail',(.95,.98,.97,1),.8), lamp=emit('lamp','#ffd9a0',14 if NIGHT else 1.0),
 grass=pbr('grass','#52702a',rough=1,nb=1,nscale=40,var=.3), bark=pbr('bark','#5a4433',rough=1,nb=1,nscale=30,var=.2))
mat['walnut']=pbr('walnut','#5b3a24',rough=.38,var=.3,bevel=.008,nb=.05,nscale=30)
# water
mt,nt=mk('water'); n=N(nt); out=n('OutputMaterial'); tc=n('TexCoord'); nz=n('TexNoise',inp={'Vector':(tc,'Object'),'Scale':1.6,'Detail':3.0}); bp=n('Bump',inp={'Height':(nz,0),'Strength':.35,'Distance':.06})
t=n('BsdfTransparent'); t.inputs[0].default_value=(.72,.95,.96,1); g=n('BsdfGlossy',inp={'Roughness':.02,'Normal':(bp,0)}); fr=n('Fresnel',inp={'IOR':1.33,'Normal':(bp,0)}); mx=n('MixShader',inp={0:(fr,0),1:(t,0),2:(g,0)}); nt.links.new(mx.outputs[0],out.inputs[0]); mat['water']=mt
# ---------------- meshes from the shared model
def mesh(name,vs,fs,m,uv=True,smooth=False,link=True):
    me=bpy.data.meshes.new(name); me.from_pydata(vs,[],fs); me.materials.append(m); me.update()
    if uv: boxuv(me)
    if smooth: me.shade_smooth()
    o=bpy.data.objects.new(name,me)
    if link: col.objects.link(o)
    return o
def boxuv(me):
    l=me.uv_layers.new(name='UVMap').data
    for p in me.polygons:
        a=[abs(x) for x in p.normal]
        for li in p.loop_indices:
            x,y,z=me.vertices[me.loops[li].vertex_index].co
            l[li].uv=(x,-y) if a[2]>=max(a[0],a[1]) else ((-y,z) if a[0]>a[1] else (x,z))
G={}
skip={'f1c','f2c'}
for part,m,soft,P in J['prim']:
    if part in('in1','in2') and m=='wood': m='walnut'
    if part in skip or m in('base','soil') and part=='yard' and min(P[1::3])<-.2: continue
    ys=P[1::3]; xs=P[0::3]; zs=P[2::3]
    if part=='yard' and m in('tile','water') and max(ys)<.06 : continue      # hovuz alohida
    if part=='yard' and m=='line' and max(ys)<.02: pass
    key=(part,m,soft); vs,fs=G.setdefault(key,([],[])); idx={}; off=[]
    for i in range(0,len(P),3):
        k=(P[i],P[i+1],P[i+2])
        if k not in idx: idx[k]=len(vs); vs.append(V(*k))
        off.append(idx[k])
    for i in range(0,len(off),3):
        t=off[i:i+3]
        if len(set(t))==3: fs.append(t)
for (part,m,soft),(vs,fs) in G.items():
    if VIEW in('living','guest') and part in('roof',): pass
    o=mesh(f'{part}_{m}_{soft}',vs,fs,mat[m])
    if soft:
        b=o.modifiers.new('b','BEVEL'); b.width=.055 if soft==1 else .045; b.segments=4; b.limit_method='ANGLE'; b.angle_limit=.6; o.data.shade_smooth()
# tekis sirt qo'shimcha: atrof, hovuz
def quad(x1,x2,z1,z2,y,m): return mesh('q',[V(x1,y,z1),V(x1,y,z2),V(x2,y,z2),V(x2,y,z1)],[(0,1,2,3)],mat[m])
quad(-15.6,15.6,-20.2,6.1,-.06,'soil'); E=700
quad(-E,-15.6,-20.2,E,.0,'grass'); quad(15.6,E,-20.2,E,.0,'grass'); quad(-15.6,15.6,20.6,E,.0,'grass')
quad(-E,-15.6,-29,-21.7,.0,'asphalt'); quad(15.6,E,-29,-21.7,.0,'asphalt'); quad(-15.6,15.6,-29,-25.6,.0,'asphalt'); quad(-E,-15.6,-21.7,-20.2,.06,'pave'); quad(15.6,E,-21.7,-20.2,.06,'pave'); quad(-E,E,-E,-29,.03,'grass')
def bx(x1,x2,y1,y2,z1,z2,m):
    v=[V(x,y,z) for x in(x1,x2) for y in(y1,y2) for z in(z1,z2)]
    return mesh('bx',v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],mat[m])
poolt=pbr('pt',img='tile',m=1.0,rough=.15,val=1.1); mat['poolt']=poolt
bx(-9.1,1.1,-1.6,-1.5,6.1,10.3,'poolt'); bx(-9.15,-9,-1.5,.07,6.1,10.3,'poolt'); bx(1,1.15,-1.5,.07,6.1,10.3,'poolt'); bx(-9,1,-1.5,.07,6.05,6.2,'poolt'); bx(-9,1,-1.5,.07,10.2,10.35,'poolt')
quad(-9,1,6.2,10.2,-.07,'water')
# ---------------- o'simliklar
def tube(vs,fs,a,b,r1,r2,k=7):
    d=(b-a).normalized(); u=d.orthogonal().normalized(); w=d.cross(u); s=len(vs)
    for p,r in((a,r1),(b,r2)):
        for i in range(k): t=i/k*2*math.pi; vs.append(tuple(p+(u*math.cos(t)+w*math.sin(t))*r))
    for i in range(k): j=(i+1)%k; fs.append((s+i,s+j,s+k+j,s+k+i))
def leafq(vs,fs,p,size,up=.3):
    d=Vector((rr(-1,1),rr(-1,1),rr(-.9,.5))).normalized(); s=d.cross(Vector((rr(-.5,.5),rr(-.5,.5),1))).normalized()*size*.27; e=d*size; i=len(vs); c=s.cross(d).normalized()*size*.08
    vs+= [tuple(p),tuple(p+e*.35+s+c),tuple(p+e),tuple(p+e*.35-s+c)]; fs+=[(i,i+1,i+2),(i,i+2,i+3)]
def treemesh(name,leaves,lsize,lm,openness=.25):
    # birlik daraxt: balandlik 1 m tojgacha emas; toj radiusi 1, markazi z=0
    bv,bf,lv,lf=[],[],[],[]; tips=[]
    def grow(p,d,l,r,depth):
        q=p+d*l; tube(bv,bf,p,q,r,r*.68)
        if depth==0: tips.append(q); return
        for i in range(rr(2.3,3.99).__int__()):
            nd=(d+Vector((rr(-1,1),rr(-1,1),rr(-.25,.7)))*.85).normalized(); grow(q,nd,l*rr(.66,.86),r*.62,depth-1)
        if depth<3: tips.append(q)
    base=Vector((0,0,-.95)); 
    for i in range(5):
        a=i*2*math.pi/5+rr(-.3,.3); grow(base,Vector((math.cos(a)*.75,math.sin(a)*.75,rr(.7,1.3))).normalized(),.5,.055,3)
    for i in range(leaves):
        t=random.choice(tips); 
        if rnd()<openness: u=Vector((rr(-1,1),rr(-1,1),rr(-1,1))); u=u.normalized()*rr(.75,1); t=Vector((u.x,u.y,u.z*.8))
        p=t+Vector((random.gauss(0,.13),random.gauss(0,.13),random.gauss(0,.11))); leafq(lv,lf,p,lsize*rr(.7,1.3))
    a=mesh(name+'b',bv,bf,mat['bark'],False,True,False).data; b=mesh(name+'l',lv,lf,lm,False,False,False).data; return a,b
def inst(me,loc,s=(1,1,1),rz=0):
    o=bpy.data.objects.new('i',me); o.location=loc; o.scale=s; o.rotation_euler=(0,0,rz); col.objects.link(o); return o
L1=leafmat('l1','#45681f','#85a840'); L2=leafmat('l2','#4f7628','#9aba50'); L3=leafmat('l3','#1f3a1c','#3c5d2c'); L4=leafmat('l4','#4a7326','#9db94f')
big=[treemesh(f'b{i}',34000,.065,[L1,L2,L1][i]) for i in range(3)]; fru=[treemesh(f'f{i}',15000,.085,[L2,L1,L2][i],.3) for i in range(3)]
fm={c:pbr('fr'+c,c,rough=.35,var=.15) for c in('#f59a23','#c3182b','#d6453d')}
sph=bpy.data.meshes.new('s'); 
import bmesh
bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1); bm.to_mesh(sph); bm.free(); sph.shade_smooth()
def ball(m): x=sph.copy(); x.materials.clear(); x.materials.append(m); return x
trunks=([],[])
def puttree(x,z,h,r,kind,fr=None):
    a,b=random.choice(kind); c=h*.74; rz=rr(0,6.28); s=(r*1.12,r*1.12,r*1.0); inst(a,V(x,c,z),s,rz); inst(b,V(x,c,z),s,rz)
    p=Vector(V(x,-.05,z)); q=Vector(V(x+rr(-.06,.06),(c-r*.5),z+rr(-.06,.06))); q2=Vector(V(x,c-r*.9,z)); tube(*trunks,p,q,.05+r*.075,.04+r*.05,10)
    if fr:
        me=FB[fr]
        for i in range(70): u=Vector((rr(-1,1),rr(-1,1),rr(-.9,.7))).normalized()*rr(.72,1.04); inst(me,Vector(V(x,c,z))+Vector((u.x*r*1.1,u.y*r*1.1,u.z*r*.85)),(.038,)*3)
FB={c:ball(m) for c,m in fm.items()}
for x,z,h,r,hue,fr in J['tree']: puttree(x,z,h*1.08,r*1.05,fru if fr else big,fr)
# atrofdagi daraxtlar — ufqni yopadi
HS=[(-31,-6),(31,-7),(-62,-4),(62,-8),(-30,-43),(0,-46),(30,-42),(-60,-45),(60,-43),(-29,46),(4,50),(36,47)]
mat['roofc']=pbr('roofc','#7d4a38',rough=.8,nb=.6,nscale=12,var=.2)
for a,b in HS:
    w_,d_,h_=rr(6,7.5),rr(5,6),rr(3.4,6.4); bx(a-w_,a+w_,0,h_,b-d_,b+d_,random.choice(['white','brick','cream'])); e_=.7
    mesh('rf',[V(a-w_-e_,h_,b-d_-e_),V(a+w_+e_,h_,b-d_-e_),V(a+w_+e_,h_,b+d_+e_),V(a-w_-e_,h_,b+d_+e_),V(a-w_+d_,h_+2.3,b),V(a+w_-d_,h_+2.3,b)],[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4),(3,2,1,0)],mat['roofc'])
    for q in range(4):
        for yy in ([1,4] if h_>5.2 else [1]):
            for s_ in(-1,1): bx(a-w_+1.3+q*3,a-w_+2.8+q*3,yy,yy+1.4,b+s_*d_-.04,b+s_*d_+.04,'frame')
for a in(-46,-15.9,16.0,46): pass
for s_ in(-1,1): bx(min(s_*16,s_*75),max(s_*16,s_*75),0,1.9,-20.2,-19.95,'white')
bx(-75,75,0,1.9,-30.6,-30.35,'white')
for i in range(320):
    a=rnd()*6.283; R=rr(34,95); x=math.cos(a)*R; z=math.sin(a)*R
    if abs(x)<19 and -32<z<26 or -31<z<-19: continue
    if any(abs(x-a)<11 and abs(z-b)<10 for a,b in HS): continue
    if VIEW=='aerial' and z>14 and abs(x-10)<30 and R<60: continue
    puttree(x,z,rr(6,11),rr(2.4,4),big)
# sarv
def cyp():
    lv,lf=[],[]
    for i in range(26000):
        t=rnd()**.85; r=.5*math.sin(math.pi*(.13+.87*t))**.8*(1-.25*t); a=rnd()*6.283; q=r*rr(.72,1.03)*(1+.12*math.sin(a*5+t*30)); leafq(lv,lf,Vector((math.cos(a)*q,math.sin(a)*q,.1+t*.9*4)),.1)
    return mesh('cy',lv,lf,L3,False,False,False).data
cy=cyp()
for x,z,h in J['archa']: inst(cy,V(x,0,z),(1.15,1.15,h/3.9),rr(0,6))
def bushm(n,ls,m,rough=.18):
    lv,lf=[],[]
    for i in range(n):
        u=Vector((rr(-1,1),rr(-1,1),rr(-.5,1))); u=u.normalized()*rr(.6,1+rough); leafq(lv,lf,Vector((u.x*.6,u.y*.6,.42+u.z*.5)),ls)
    return mesh('bu',lv,lf,m,False,False,False).data
bus=[bushm(3200,.1,L3),bushm(3200,.1,L1)]
for x,z,s in J['bush']: inst(random.choice(bus),V(x,0,z),(s*1.25,)*3,rr(0,6))
# gullar
def flowerm(c):
    vs,fs,mi=[],[],[]; 
    for s in range(7):
        b=Vector((rr(-.13,.13),rr(-.13,.13),0)); h=rr(.25,.45); top=b+Vector((rr(-.05,.05),rr(-.05,.05),h)); k=len(fs); tube(vs,fs,b,top,.004,.003,3)
        for i in range(14): leafq(vs,fs,b.lerp(top,rr(0,.8)),.11)
        mi+=[0]*(len(fs)-k); k=len(fs)
        for ring,(rad,lift) in enumerate(((.055,.01),(.036,.03))):
            for i in range(7):
                a=i/7*6.283+ring*.4; d=Vector((math.cos(a),math.sin(a),0)); q=Vector((-d.y,d.x,0))*rad*.5; j=len(vs); z=Vector((0,0,lift)); vs+=[tuple(top),tuple(top+d*rad*.6+q+z),tuple(top+d*rad+z*1.6),tuple(top+d*rad*.6-q+z)]; fs.append((j,j+1,j+2,j+3))
        mi+=[1]*(len(fs)-k)
    me=bpy.data.meshes.new('fl'); me.from_pydata(vs,[],fs); me.materials.append(L1); me.materials.append(pbr('p'+c,c,rough=.6,var=.1)); me.polygons.foreach_set('material_index',mi); me.update(); return me
FL={}
for x1,x2,z1,z2,cnt,cs in J['flowers']:
    for i in range(int(cnt*2.1)):
        c=random.choice(cs); FL.setdefault(c,[flowerm(c) for _ in range(2)]) if c not in FL else None; s=rr(.8,1.25); inst(random.choice(FL[c]),V(rr(x1,x2),0,rr(z1,z2)),(s,s,s),rr(0,6))
# sabzavot va issiqxona
veg=[bushm(500,.16,L4),bushm(500,.14,L1)]
for i,b in enumerate(J['blobs']):
    if abs(b[1]-.48)<.01 and b[2]>12: inst(veg[i//28%2],V(b[0],.36,b[2]),(.3,.3,.34),rr(0,6))
    elif abs(b[1]-.7)<.01 and b[2]>13: inst(veg[1],V(b[0],.25,b[2]),(.55,.55,1.1),rr(0,6))
# tok barglari
lv,lf=[],[]
for i in range(9000): leafq(lv,lf,Vector(V(rr(-.1,6.1),3.3+random.gauss(0,.07),rr(.25,5.15))),.17)
for i in range(1500): e=rr(0,6); leafq(lv,lf,Vector(V(e,3.2-abs(random.gauss(0,.28)),5.1+rr(-.1,.1))),.15)
mesh('vine',lv,lf,L4,False)
gp=[ball(pbr('g1','#43204f',rough=.25)),ball(pbr('g2','#93a944',rough=.25))]
for i,g in enumerate(J['gr']): inst(gp[0 if g[4]=='#5b2a6e' else 1],V(g[0],g[1],g[2]),(.02,.02,.023)) ; inst(gp[0 if g[4]=='#5b2a6e' else 1],V(g[0]+rr(-.03,.03),g[1]-.02,g[2]+rr(-.03,.03)),(.02,.02,.023))
for x,z in((2.8,-.5),(5.5,-.5),(5.5,-11.5),(11.4,-8.6),(6.8,-8.6)): inst(bus[1],V(x,4.5,z),(.75,.75,1.1))
mesh('trunks',*trunks,mat['bark'],False,True)
# maysa: 1x1 m bo'lak, faqat ochiq yerga
def patch(n):
    vs,fs=[],[]
    for i in range(n):
        x,y=rnd(),rnd(); a=rnd()*6.283; h=rr(.035,.075); w=.0035; d=(math.cos(a)*w,math.sin(a)*w); l=(rr(-.03,.03),rr(-.03,.03)); j=len(vs); vs+=[(x-d[0],y-d[1],0),(x+d[0],y+d[1],0),(x+l[0],y+l[1],h)]; fs.append((j,j+1,j+2))
    return mesh('gp',vs,fs,GR,False,False,False).data
GR=leafmat('gr','#557a2b','#a0bd58'); ps=[patch(9000) for _ in range(3)]
hard=[(-10.3,6.3,-12.3,5.5),(6.2,12.2,-15.2,-7.8),(-10,2,5.4,11),(6,12,-20.2,-15),(-2.5,-.5,-20.2,-14),(-3.4,.4,-14.4,-12),(6.2,10,-8,5),(2,3.5,5,19.5),(3.5,14.5,8.7,9.5),(10,14.5,-6,-1),(10,14.5,1,6),(10.4,14,12.9,18.9)]+[(4.3+i*2.7,6.5+i*2.7,12.9+j*2.2,14.3+j*2.2) for i in range(2) for j in range(3)]
c=.5
if VIEW!='guest':
  for i in range(60):
    for j in range(80):
        x,z=-15+i*c,-20+j*c
        if any(x+c>a+.02 and x<b-.02 and z+c>d+.02 and z<e-.02 for a,b,d,e in hard): continue
        o=inst(random.choice(ps),V(x,.0,z+c),(c,c,1)); 
# ---------------- yorug'lik
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear(); n=N(nt); out=n('OutputWorld'); sky=n('TexSky')
types=[e.identifier for e in sky.bl_rna.properties['sky_type'].enum_items]; sky.sky_type='MULTIPLE_SCATTERING' if 'MULTIPLE_SCATTERING' in types else types[-1]
el,az={'garden':(30,-58),'street':(38,0),'aerial':(40,-50),'dusk':(-1.5,-80),'living':(30,-35),'bed':(30,-35),'guest':(-1.5,-80)}[VIEW]
sky.sun_disc=False; sky.sun_elevation=math.radians(max(el,1.5) if NIGHT else el); 
# az: janubdan (blender -Y) g'arbga burchak
sd=Vector((math.sin(math.radians(az)),-math.cos(math.radians(az)),0)); sky.sun_rotation=math.atan2(sd.x,sd.y)
bg=n('Background',inp={0:(sky,0),1:.05 if NIGHT else .15}); 
if NIGHT:
    mxn=n('Mix',data_type='RGBA'); mxn.inputs[0].default_value=.55; nt.links.new(sky.outputs[0],mxn.inputs[6]); mxn.inputs[7].default_value=(.9,1.5,3.2,1); nt.links.new(mxn.outputs[2],bg.inputs[0])
nt.links.new(bg.outputs[0],out.inputs[0])
if not NIGHT:
    S=bpy.data.lights.new('sun','SUN'); S.energy=4.2; S.angle=.009; S.color=(1,.86,.68) if VIEW in('garden','living','bed') else (1,.94,.85); o=bpy.data.objects.new('sun',S); d=Vector((sd.x*math.cos(math.radians(el)),sd.y*math.cos(math.radians(el)),math.sin(math.radians(el))))
    if VIEW=='street': d=Vector((-.75,.55,.75)).normalized()   # yoz tongi: quyosh shimoli-sharqdan
    o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); col.objects.link(o)
def area(x,y,z,e,sx,sy,c=(1,.72,.42)):
    l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=e; l.color=c; o=bpy.data.objects.new('a',l); o.location=V(x,y,z); o.visible_camera=False; col.objects.link(o)
if NIGHT:
    for x,y,z,e in((-6,3.55,-2.2,90),(2,3.55,-2.2,90),(-7,3.55,-8.3,120),(-1.5,3.55,-8,50),(3.5,3.55,-6.2,40),(-7,6.85,-1.7,70),(-1,6.85,-1,55),(-7,6.85,-9.2,45),(-2.6,6.85,-7,45),(.5,6.85,-8,45),(12.3,2.6,3.5,25),(12,2.5,-3.5,25),(-5,3.5,1.9,25),(3,3.0,2.7,35),(-1.5,3.4,-13,15)): area(x,y,z,e,1.6,1.6)
    for x in(-7.5,-4,-.5): area(x,-.2,6.35,18,.5,.1,(.5,.95,1)); area(x,-.5,8.2,10,2,2,(.45,.9,1))
if not NIGHT and VIEW!='living':
    for x,y,z,e in((-6,3.55,-2.2,90),(2,3.55,-2.2,90),(-7,6.85,-1.7,70),(-1,6.85,-1,55),(-7,3.55,-8.3,80),(-7,6.85,-9.2,60)): area(x,y,z,e,1.6,1.6)
elif VIEW in('living','bed'): area(-6,3.55,-2.3,30,2,1.5); area(2,3.55,-2.5,30,2,1.5)
# uy ichi uchun qo'shimcha
def pend(x,z):
    bx(x-.006,x+.006,2.5,3.65,z-.006,z+.006,'frame'); o=inst(ball(mat['lamp']),V(x,2.42,z),(.15,.15,.12))
for x in(-1,-.2,.6): pend(x,-1.95)
for z in(-9.3,-7.6): pend(-7,z)
cm=pbr('cur','#efe9dd',rough=1,sheen=.2); 
def curtain(x,z,l,along='x',y0=.47,y1=3.6):
    vs,fs=[],[]; k=int(l/.03)
    for i in range(k+1):
        t=i*.03; w=.045*math.sin(t*26); p=(x+t,z+w) if along=='x' else (x+w,z+t); vs+=[V(p[0],y0,p[1]),V(p[0],y1,p[1])]
    for i in range(k): fs.append((2*i,2*i+2,2*i+3,2*i+1))
    mesh('cu',vs,fs,cm,False,True)
for x in(-9.5,-3.1,-1.3,4.9): curtain(x,-.32,.65)
for x in(-9.6,-4.95): curtain(x,.68,.55,'x',3.96,6.9)
for x in(-3.7,1.2): curtain(x,.68,.55,'x',3.96,6.9)
for z in(-10.9,-8.35,-7.9,-5.5): curtain(-9.72,z-.0,.45,'z')
for z in((-11.7,)): curtain(-9.3,z,.5); curtain(-5.2,z,.5)
# devordagi suratlar
mat['art']=pbr('art',img='tile',m=.9,rough=.4)
bx(-7.9,-5.6,1.6,2.9,-4.42,-4.39,'frame'); bx(-7.85,-5.65,1.65,2.85,-4.4,-4.375,'art')
bx(-4.11,-4.08,1.5,2.9,-7.0+.2,-5.0,'wood'); bx(-4.125,-4.1,1.55,2.85,-6.75,-5.05,'art')
for x in(-8.28,-5.67): inst(ball(mat['lamp']),V(x,4.62,-4.1),(.11,.11,.13))
curtain(-9.72,-3.7,.4,'z',3.96,6.9); curtain(-9.72,-.75,.4,'z',3.96,6.9); curtain(-4.95+.0,.68,.0,'x')
bx(-10,2,6.9,6.94,-11,1,'inner')
# ---------------- kamera
cams={'bed':((-4.45,5.6,.5),(-8.6,4.75,-3.6),17),'garden':((7.4,1.9,13.6),(-3.2,2.9,-1),24),'street':((5.5,4.4,-35),(-.4,3.3,-12),27),'aerial':((21,21,31),(-.6,.4,-.4),33),'dusk':((-11.5,1.75,11.7),(-1.6,2.9,-.5),20),'living':((-2.2,2.05,-4.2),(-8.4,1.25,-.7),17),'guest':((-4.35,2.0,-4.95),(-8.0,1.15,-10.6),18)}
p,t,f=cams[VIEW]; cd=bpy.data.cameras.new('c'); cd.lens=f; cd.clip_start=.05; cd.clip_end=1000; co=bpy.data.objects.new('c',cd); co.location=V(*p); d=Vector(V(*t))-Vector(V(*p)); co.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); col.objects.link(co); sc.camera=co
if VIEW in('garden','street','dusk'): # vertikal chiziqlar tik qolsin
    e=d.copy(); tilt=math.atan2(e.z,math.hypot(e.x,e.y)); e.z=0; co.rotation_euler=e.to_track_quat('-Z','Y').to_euler(); cd.shift_y=math.tan(tilt)*f/36
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=SPP; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.02; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.max_bounces=8; cy.transparent_max_bounces=24; cy.diffuse_bounces=4; cy.sample_clamp_indirect=6; cy.caustics_reflective=False; cy.caustics_refractive=False
sc.render.resolution_x=W; sc.render.resolution_y=W*9//16; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure={'garden':.55,'street':.25,'aerial':.6,'dusk':1.3,'living':1.7,'guest':.3,'bed':1.7}[VIEW]
sc.render.image_settings.file_format='PNG'; sc.render.filepath=OUT; bpy.ops.render.render(write_still=True)
