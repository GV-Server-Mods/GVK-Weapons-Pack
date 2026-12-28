"""Weld beads of the Thor's chin and bustle, laid as one network with mitred joints (scene GVK_ThorTurret_Az).

Each bead follows the edge between two plates. At a node its two halves stop on the line they share with the next
bead (or bare crease) on that plate, and both beads take the same surface points there, so joints close exactly.
Dark plates only (owner, 2026-12-28: "no welds between dark metal and painted metal"): a bead ends rounded, FREE short
of painted metal. Run it again after a change to those plates; it replaces the beads:
    blender -b ThorTurret.blend --python tools/welds.py
"""
from __future__ import annotations

import math

import bmesh
import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
D=bpy.data
NAME="GH_Dec_PanelingDarker_Az"; COL="Main (GVK_ThorTurret_Az)"
U0,U1,V0,V1,REP=.0303,.9429,.1392,.1753,1.26   # Paneling piece 55 between its caps; metres per repeat
WID,ROWS,LIFT,BODY,STEP,ENDROWS=.05,8,.003,.004,.63,3
s2=.70710678
BUS={"SL":((0,-.7498,-.6616),5.064),"TOP":((0,0,1),1.05),"REAR":((0,-1,0),6.18),"SUp":((.9386,0,.3451),3.4274),"SUm":((-.9386,0,.3451),3.4274),
     "BOT":((0,0,-1),2.35),"CH":((0,-s2,s2),4.971),"SWp":((1,0,0),4.25),"SWm":((-1,0,0),4.25)}
CHIN={"E":((0,.866,.5),1.5753),"FR":((0,.8234,.5675),2.1466),"FL":((0,.7311,-.6823),4.3376),"N":((0,0,1),-1.2),"TOP":((0,0,1),-.95),"BOT":((0,0,-1),2.5),
     "Sp":((1,0,0),3.2),"Sm":((-1,0,0),3.2),"ap":((s2,0,s2),-.0354),"am":((-s2,0,s2),-.0354),"bp":((-s2,0,s2),-2.6163),"bm":((s2,0,s2),-2.6163)}

Planes = dict[str, tuple[tuple[float, float, float], float]]   # plate name -> (normal, distance from the origin)


def meet(P: Planes, a: str, b: str, c: str) -> V:
    """Point where three plates meet."""
    (n1,d1),(n2,d2),(n3,d3)=[(V(n).normalized(),d) for n,d in (P[a],P[b],P[c])]
    return (n2.cross(n3)*d1+n3.cross(n1)*d2+n1.cross(n2)*d3)/n1.dot(n2.cross(n3))


def on(P: Planes, a: str, b: str, axis: int, val: float) -> V:
    """Point on edge a|b where a coordinate has this value."""
    e=[0,0,0]; e[axis]=1; return meet({**P,"_":(e,val)},a,b,"_")


class Net:
    """Nodes and edges of one bead network over the plates in `planes`."""

    def __init__(s, planes: Planes, tree: BVHTree): s.P={k:(V(n).normalized(),d) for k,(n,d) in planes.items()}; s.T=tree; s.N=[]; s.E=[]
    
    def node(s, p: V) -> int:
        for i,q in enumerate(s.N):
            if (q-p).length<.012: return i
        s.N.append(V(p)); return len(s.N)-1
    
    def edge(s, a: str, b: str, p: V, q: V, weld: bool = True) -> None: s.E.append((s.node(p),s.node(q),a,b,weld))
    
    def lateral(s, e: tuple, k: int, i: int) -> tuple[V, V, V]:
        """Direction of the edge away from node i, and into plate a (k=0) or b (k=1)."""
        A,B,a,b,_=e; d=(s.N[B]-s.N[A]).normalized(); d=d if i==A else -d
        o=s.P[(a,b)[1-k]][0]; n=s.P[(a,b)[k]][0]
        if a==b: l=d.cross(n)*(1 if (k==0)==(i==A) else -1); return d,l.normalized(),n
        l=d.cross(n).normalized()
        return d,(l if l.dot(o)*s.convex(e)<0 else -l),n
    
    def convex(s, e: tuple) -> int:
        return CONCAVE.get(frozenset((e[2],e[3])),1)
    
    def cut(s, ei: int, i: int, k: int) -> float | None:
        """cot of the angle at which side k of bead ei stops at node i; None = free end."""
        e=s.E[ei]; d,l,n=s.lateral(e,k,i); f=(e[2],e[3])[k]; best=None
        for j,g in enumerate(s.E):
            if j==ei or i not in g[:2] or f not in g[2:4]: continue
            h=(s.N[g[1]]-s.N[g[0]]).normalized(); h=h if g[0]==i else -h
            th=math.atan2(h.dot(l),h.dot(d))%(2*math.pi)
            if best is None or th<best[0]: best=(th,g[4])
        if not best: return None
        phi=best[0]/2 if best[1] else best[0]
        return math.cos(phi)/math.sin(phi)


def lay(net: Net, bm: bmesh.types.BMesh, uv, rep: list) -> None:
    """Add the net's beads to bm."""
    H=WID/2; ws=[(j/ROWS-.5)*WID for j in range(ROWS+1)]
    for ei,e in enumerate(net.E):
        A,B,a,b,weld=e
        if not weld: continue
        pa,pb=net.N[A],net.N[B]; L=(pb-pa).length; d,la,na=net.lateral(e,0,A); _,lb,nb=net.lateral(e,1,A); cx=net.convex(e)
        def ends(i):
            ca,cb=net.cut(ei,i,0),net.cut(ei,i,1)
            deg=sum(i in g[:2] and g[4] for g in net.E)
            if deg==1: return [H-math.sqrt(max(0,H*H-w*w)) for w in ws],True
            assert ca is not None and cb is not None,(ei,e,i)
            return [abs(w)*(ca if w<0 else cb if w>0 else 0) for w in ws],False
        (s0,f0),(s1,f1)=ends(A),ends(B); m0,m1=max(s0)+.03,L-max(s1)-.03
        assert m0<m1,("too short",e,L,m0,m1)
        # keep the texture's joints out of both ends
        lo,hi=min(s0),L-min(s1); off=0.
        for k in range(60):
            off=k*REP/60; js=[x for x in (off+q*REP for q in range(-1,40)) if lo-.01<x<hi+.01]
            if all(m0+.05<=x<=m1-.05 for x in js): break
        else: raise SystemExit("no room for the texture joint")
        k=max(1,round((m1-m0)/STEP)); js=[round(x,5) for x in js]
        st=[round(m0+(m1-m0)*i/k,5) for i in range(k+1)]
        st=sorted([x for i,x in enumerate(st) if i in (0,k) or all(abs(x-y)>.12 for y in js)]+js)
        rows=[[s0[j]+(st[0]-s0[j])*t/ENDROWS for j in range(ROWS+1)] for t in range(ENDROWS)]+[[x]*(ROWS+1) for x in st]+\
             [[st[-1]+(L-s1[j]-st[-1])*t/ENDROWS for j in range(ROWS+1)] for t in range(1,ENDROWS+1)]
        grid=[]
        for r in rows:
            line=[]
            for j,w in enumerate(ws):
                q=pa+d*r[j]+(la*-w if w<0 else lb*w); z=net.T.find_nearest(q)[0]
                if cx<0:  # inside corner: fill it a little, down to nothing at the joints
                    x=min(1,max(0,min(r[j]-s0[j],L-s1[j]-r[j])/.05)); z=z+(na+nb).normalized()*BODY*x*(1-abs(w)/H)
                line.append((z,q))
            grid.append(line)
        vv=[]
        for line in grid:
            vr=[]
            for z,q in line:
                h=net.T.find_nearest(z); nrm=normal(net,h[0],q)
                vr.append(bm.verts.new(z+nrm*LIFT))
            vv.append(vr)
        sg=1 if next(x for x in d if abs(x)>1e-3)>0 else -1
        for r in range(len(rows)-1):
            mid=sum(rows[r]+rows[r+1])/(2*(ROWS+1)); q=math.floor((mid-off)/REP)
            for j in range(ROWS):
                loops=((r,j),(r+1,j),(r+1,j+1),(r,j+1)); f=bm.faces.new([vv[x][y] for x,y in loops]); f.smooth=True
                for l,(x,y) in zip(f.loops,loops):
                    u=(rows[x][y]-off)/REP-q; u=u if sg>0 else 1-u
                    vy=y if sg>0 else ROWS-y
                    l[uv].uv=(U0+(U1-U0)*u,V0+(V1-V0)*vy/ROWS)
                f.normal_update(); c=f.calc_center_median(); up=(na+nb) if a!=b else na
                if f.normal.dot(up)<0: f.normal_flip()
        rep.append((a,b,round(L,2),"free" if f0 else "",("free" if f1 else "")))


def normal(net: Net, c: V, q: V) -> V:
    """Lift direction from the ideal point: shared by both beads of a joint."""
    acc=V()
    for n,dd in net.P.values():
        g=n.dot(q)-dd
        if abs(g)<.0008: 
            acc+=n
    k=(q-c)
    if k.length>1e-4 and acc.length and k.dot(acc)>0: return k.normalized()   # over a bevel: straight out of it
    return acc.normalized()


CONCAVE={frozenset(x):-1 for x in (("N","ap"),("N","am"),("N","bp"),("N","bm"),("N","E"),("TOP","E"),("ap","E"),("am","E"),("bp","E"),("bm","E"))}


def bvh(*names: str) -> BVHTree:
    vs=[];ps=[]
    for n in names:
        o=D.objects[n]; k=len(vs); vs+=[o.matrix_world@v.co for v in o.data.vertices]; ps+=[[k+i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(vs,ps)
FREE=.02      # gap a bead keeps from painted metal


def bustle() -> Net:
    n=Net(BUS,bvh("Bustle")); P=BUS; m=lambda *a: meet(P,*a); wall=-4.198-FREE
    for s in "pm":
        U,S="SU"+s,"SW"+s
        n.edge(U,"TOP",m(U,"TOP","CH"),on(P,U,"TOP",1,wall)); n.edge(U,"CH",m(U,"TOP","CH"),m(U,"CH","REAR")); n.edge(U,"REAR",m(U,"CH","REAR"),m(U,"REAR","SL"))
        n.edge(U,"SL",m(U,"REAR","SL"),m(U,"SL",S)); n.edge(S,"SL",m(U,"SL",S),m(S,"SL","BOT"))
        n.edge(U,S,m(U,"SL",S),on(P,U,S,1,wall)); n.edge(S,"BOT",m(S,"SL","BOT"),on(P,S,"BOT",1,wall))
        n.edge("REAR","SL",m(U,"REAR","SL"),on(P,"REAR","SL",0,(1 if s=="p" else -1)*(2.1+FREE)))
    n.edge("TOP","CH",m("SUm","TOP","CH"),m("SUp","TOP","CH")); n.edge("CH","REAR",m("SUm","REAR","CH"),m("SUp","REAR","CH"))
    g=[(D.objects["RearGrille"].matrix_world@v.co).x for v in D.objects["RearGrille"].data.vertices]   # its box covers the middle
    n.edge("BOT","SL",m("SWm","BOT","SL"),on(P,"BOT","SL",0,min(g)-FREE)); n.edge("BOT","SL",m("SWp","BOT","SL"),on(P,"BOT","SL",0,max(g)+FREE)); return n


def chin() -> Net:
    n=Net(CHIN,bvh("Chin","Gunhouse")); P=CHIN; m=lambda *a: meet(P,*a)
    seam=lambda x:(on(P,"FR","N",0,x),meet({**P,"x":((1,0,0),x),"y":((0,1,0),3.871)},"FR","x","y"))   # down to the painted strip
    row=[m("FR","N","Sm")]+[on(P,"FR","N",0,x) for x in (-2.5,-1.3,-1.15,1.15,1.3,2.5)]+[m("FR","N","Sp")]
    row[1]=m("FR","N","bm"); row[3]=m("FR","N","am"); row[4]=m("FR","N","ap"); row[6]=m("FR","N","bp")
    for i,(p,q) in enumerate(zip(row,row[1:])):
        n.edge("N" if i in (1,2,4,5) else "FR","FR",p,q)
    n.edge("FR","FL",m("FR","FL","Sm"),m("FR","FL","Sp"))
    for x in (-1.3,1.3): n.edge("FR","FR",*seam(x))
    n.edge("FL","BOT",m("FL","BOT","Sm"),m("FL","BOT","Sp"))
    for s,g in (("p",1),("m",-1)):
        S,A,B="S"+s,"a"+s,"b"+s
        n.edge(S,"FR",m(S,"FR","TOP"),row[7 if g>0 else 0]); n.edge(S,"FR",row[7 if g>0 else 0],m(S,"FR","FL")); n.edge(S,"FL",m(S,"FR","FL"),m(S,"FL","BOT"))
        n.edge(S,"BOT",m(S,"FL","BOT"),on(P,S,"BOT",1,3.285)); n.edge(S,"TOP",m(S,"FR","TOP"),on(P,S,"TOP",1,2.89))
        for w in (A,B):
            n.edge(w,"FR",m(w,"FR","TOP"),m(w,"FR","N")); n.edge(w,"N",m(w,"FR","N"),m(w,"N","E")); n.edge(w,"TOP",m(w,"FR","TOP"),m(w,"TOP","E")); n.edge(w,"E",m(w,"N","E"),m(w,"TOP","E"))
        n.edge("N","E",m(A,"N","E"),m(B,"N","E")); n.edge("TOP","FR",m(B,"FR","TOP"),m(S,"FR","TOP"))
        n.edge("TOP","E",m(B,"TOP","E"),on(P,"TOP","E",0,g*3.16)); n.edge("TOP","E",m(A,"TOP","E"),on(P,"TOP","E",0,g*.64))
    n.edge("TOP","FR",m("am","TOP","FR"),m("ap","TOP","FR")); return n


def flange_ring(bm: bmesh.types.BMesh, uv, name: str = "SensorDomeFlange", z: float = 1.05, leg: float = .026) -> None:
    """Fillet round the sensor dome's flange where it stands on the bustle roof."""
    o=D.objects[name]; vs=[o.matrix_world@v.co for v in o.data.vertices]
    c=V(((min(v.x for v in vs)+max(v.x for v in vs))/2,(min(v.y for v in vs)+max(v.y for v in vs))/2,z)); R=max((v-c).xy.length for v in vs)
    an=sorted({round(math.atan2(v.y-c.y,v.x-c.x),3) for v in vs if (v-c).xy.length>R-.0015 and v.z<z+.035}); an=[a for i,a in enumerate(an) if i==0 or a-an[i-1]>.03]
    if an[0]+2*math.pi-an[-1]<.03: an.pop()
    n=len(an); an.append(an[0]+2*math.pi); k=round(2*math.pi*R/REP); lines=[]; H=4
    # the ring starts each repeat at a vertex, so the texture's joints fall between faces
    js=[round(i*n/k) for i in range(k+1)]
    for a in an:
        e=V((math.cos(a),math.sin(a),0)); r=[]
        for j in range(H+1):
            t=j/H*math.pi/2; bulge=.72+.28*abs(math.cos(2*t))
            r.append(c+e*(R+LIFT+leg*math.sin(t)*bulge)+V((0,0,LIFT+leg*math.cos(t)*bulge)))
        lines.append([bm.verts.new(p) for p in r])
    for i in range(n):
        q=next(x for x in range(k) if js[x]<=i<js[x+1]); w=js[q+1]-js[q]
        for j in range(H):
            loops=((i,j),(i,j+1),(i+1,j+1),(i+1,j)); f=bm.faces.new([lines[x][y] for x,y in loops]); f.smooth=True
            for l,(x,y) in zip(f.loops,loops): l[uv].uv=(U0+(U1-U0)*(x-js[q])/w,V0+(V1-V0)*y/H)
            f.normal_update()
            if f.normal.dot(f.calc_center_median()-c)<0: f.normal_flip()
    print("flange ring",n,"segments, R",round(R,3),"repeat",round(2*math.pi*R/k,2))


def clear(bm: bmesh.types.BMesh, nets: tuple[Net, Net], need: float = .0034) -> None:
    """Lift vertices until every face stands `need` off the metal, so the game's vertex rounding cannot sink it."""
    B=[(a,b,1-a-b) for a,b in ((1/3,1/3),(.6,.2),(.2,.6),(.2,.2),(.5,.5),(.5,0),(0,.5),(.8,.1),(.1,.8),(.1,.1))]
    for _ in range(12):
        up={}
        for f in bm.faces:
            T=nets[0].T if f.verts[0].co.y<0 else nets[1].T; vs=[v.co for v in f.verts]
            for tri in ((0,1,2),(0,2,3)):
                for w in B:
                    p=sum((vs[i]*x for i,x in zip(tri,w)),V()); h=T.ray_cast(p+f.normal*.008,-f.normal,.012)
                    if h[0] is None or h[1].dot(f.normal)<.5: continue
                    g=h[3]-.008
                    if g<need-1e-5:
                        for i in tri: v=f.verts[i]; up[v]=max(up.get(v,0),need-g)
        if not up: break
        bm.normal_update()
        for v,d in up.items(): v.co+=v.normal*d*.7
    print("clearance passes",_+1,"still short",len(up))


def build() -> bmesh.types.BMesh:
    sc=D.scenes["GVK_ThorTurret_Az"]; sc.view_layers[0].update()
    bm=bmesh.new(); uv=bm.loops.layers.uv.new("UVMap"); rep=[]
    nets=(bustle(),chin())
    for n in nets: lay(n,bm,uv,rep)
    flange_ring(bm,uv)
    before=len(bm.verts); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-4)
    clear(bm,nets)
    print("beads",len(rep),"faces",len(bm.faces),"joined verts",before-len(bm.verts),"free ends",sum((r[3]!="")+(r[4]!="") for r in rep))
    return bm


if __name__ == "__main__":
    bead_mesh = D.meshes.new(NAME)
    build().to_mesh(bead_mesh)
    bead_mesh.materials.append(D.materials["PanelingDarker"])
    D.objects[NAME].data = bead_mesh
    bpy.ops.wm.save_mainfile()
