#!/usr/bin/env python3
"""Audit listing-reference layer: exclusions, tier, private-home boundary."""
import collections, json, math, os, sys
ROOT=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(ROOT,"site","data")
load=lambda n:json.load(open(os.path.join(D,n)))
B,R,W,T=load("buildings.json"),load("roads.json"),load("water.json"),load("trees_listing.json")
def dseg(px,pz,a,b):
    dx,dz=b[0]-a[0],b[1]-a[1]; L=dx*dx+dz*dz
    t=0 if not L else max(0,min(1,((px-a[0])*dx+(pz-a[1])*dz)/L))
    return math.hypot(px-a[0]-t*dx,pz-a[1]-t*dz)
def inp(px,pz,p):
    c=False
    for i in range(len(p)):
        x1,z1=p[i]; x2,z2=p[(i+1)%len(p)]
        if (z1>pz)!=(z2>pz) and px<(x2-x1)*(pz-z1)/(z2-z1)+x1: c=not c
    return c
def grid(items,pad):
    g=collections.defaultdict(list)
    for it in items:
        xs=[q[0] for q in it["p"]]; zs=[q[1] for q in it["p"]]
        for gx in range(int((min(xs)-pad)//100),int((max(xs)+pad)//100)+1):
            for gz in range(int((min(zs)-pad)//100),int((max(zs)+pad)//100)+1):
                g[gx,gz].append(it)
    return g
bg,wg=grid(B,3),grid(W,5); rg=collections.defaultdict(list)
for r in R:
    half=(r.get("width") or 6)/2+2.2
    for a,b in zip(r["p"],r["p"][1:]):
        for gx in range(int((min(a[0],b[0])-half-2)//100),int((max(a[0],b[0])+half+2)//100)+1):
            for gz in range(int((min(a[1],b[1])-half-2)//100),int((max(a[1],b[1])+half+2)//100)+1):
                rg[gx,gz].append((a,b,half))
viol=collections.Counter()
for x,z,s in T:
    k=(int(x//100),int(z//100))
    if any(inp(x,z,b["p"]) for b in bg[k]): viol["building"]+=1
    if any(dseg(x,z,a,b)<h for a,b,h in rg[k]): viol["road"]+=1
    if any((not w.get("line") and inp(x,z,w["p"])) or
           min(dseg(x,z,a,b) for a,b in zip(w["p"],w["p"][1:]))<3.5 for w in wg[k]):
        viol["water"]+=1
fac=[b["facade"] for b in B if b.get("facade")]
bad=[f for f in fac if f.get("confidence")!="estimated" or
     {"addr","address","photo","price","agent","owner","interior","floorplan"} & set(f)]
print(f"trees_listing={len(T)} violations={dict(viol)} facades={len(fac)} bad_facades={len(bad)}")
print("profiles",dict(collections.Counter(f["profile"] for f in fac)))
ok=not viol and not bad and len(T)>0 and len(fac)>0
print("RESULT:", "ALL PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
