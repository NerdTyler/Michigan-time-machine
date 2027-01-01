#!/usr/bin/env python3
"""Aggregate realtor/listing exterior reference -> facade + yard-tree layer.

the maintainer order 2026-12-27: realtor pages may be used especially for outside
images and tree placement. This pipeline uses only aggregate, town-level
patterns recorded in research-listing-reference.md. It stores no listing
address, photo, copy, price, agent, owner, interior, or floorplan data.
Every assignment/placement below is ESTIMATED: listing samples describe
current-condition archetypes, not the documented exterior of a given house.
"""
import collections, hashlib, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import SITE_DATA, RAW, ORIGIN_LAT, ORIGIN_LON, M_LAT, M_LON, write_json

TOWNS = {
    # lat, lon, sample radius m, desired trees/house, tree cap
    "Delton":      (42.4997, -85.4081, 2500, 3, 2400),
    "Prairieville":(42.5048, -85.4551, 3000, 4, 2200),
    "Banfield":    (42.4636, -85.2886, 3000, 2, 1600),
    "Plainwell":   (42.4428, -85.6403, 3000, 3, 3600),
    # 2026-12-28 expansion towns: estimated urban archetypes by analogy
    # (no new listing research; facade src labels say so, see below)
    "Kalamazoo":   (42.2917, -85.5872, 4500, 2, 5000),
    "Portage":     (42.2012, -85.5800, 4000, 3, 4500),
    "Battle Creek":(42.3212, -85.1797, 4500, 2, 5000),
}
LISTING_TOWNS = {"Delton", "Prairieville", "Banfield", "Plainwell"}
PROFILES = {
    "Delton": dict(profile="delton-ranch-wooded", material="vinyl siding",
        walls=[0xd8cfbc,0xc9c2b2,0xb9c0b4,0xe4e0d4,0xaeb8ad], roofs=[0x4a423c,0x5a4a3e,0x3f4448],
        trim=0xf2eee2, porch=0.28, deck=0.58, crown=(7.0,12.0)),
    "Prairieville": dict(profile="prairieville-lake-house", material="vinyl siding / stone accent",
        walls=[0xd6c8ae,0xc4b49a,0xb7c0b2,0xe0d8c8,0xa99f8d], roofs=[0x453d36,0x54463a,0x3d4245],
        trim=0xf4efe0, porch=0.35, deck=0.80, crown=(9.0,15.0)),
    "Banfield": dict(profile="banfield-farmhouse", material="vinyl siding",
        walls=[0xe6e1d2,0xd9d2bd,0xcac0aa,0xf0ead8], roofs=[0x4b443e,0x6a7378,0x7a3f32],
        trim=0xf7f2e4, porch=0.62, deck=0.30, crown=(4.5,11.0)),
    "Plainwell": dict(profile="plainwell-traditional", material="painted wood / vinyl siding",
        walls=[0xe3dcc8,0xd7dfd2,0xc9d2dc,0xe8e2d2,0xb98d76,0xd2c4ae], roofs=[0x403a36,0x55443a,0x363c40],
        trim=0xf6f1e2, porch=0.74, deck=0.28, crown=(8.0,13.0)),
    "Kalamazoo": dict(profile="kalamazoo-urban-traditional", material="painted wood / brick / vinyl siding",
        walls=[0xdccdb4,0xc9b294,0xb98d76,0x9a6a54,0xd8d2c4,0xb7c0b2], roofs=[0x403a36,0x4a423c,0x363c40],
        trim=0xf2eee2, porch=0.68, deck=0.22, crown=(8.0,13.0)),
    "Portage": dict(profile="portage-suburban-ranch", material="vinyl siding / brick accent",
        walls=[0xd8cfbc,0xc9c2b2,0xe4e0d4,0xb9a88e,0xaeb8ad], roofs=[0x4a423c,0x5a4a3e,0x3f4448],
        trim=0xf2eee2, porch=0.30, deck=0.55, crown=(7.0,12.0)),
    "Battle Creek": dict(profile="battle-creek-urban-traditional", material="painted wood / brick / vinyl siding",
        walls=[0xe0d4ba,0xcbb59a,0xb98d76,0xa4745c,0xd8d2c4,0xc4cdbd], roofs=[0x403a36,0x55443a,0x363c40],
        trim=0xf6f1e2, porch=0.66, deck=0.24, crown=(8.0,13.0)),
}

def xy(lat, lon): return ((lon-ORIGIN_LON)*M_LON, (ORIGIN_LAT-lat)*M_LAT)
def load(n): return json.load(open(os.path.join(SITE_DATA,n)))
def cent(p): return (sum(q[0] for q in p)/len(p), sum(q[1] for q in p)/len(p))
def h01(s):
    return int(hashlib.sha256(s.encode()).hexdigest()[:12],16)/float(0xffffffffffff)
def pick(seq,u): return seq[min(len(seq)-1,int(u*len(seq)))]
def dist_seg(px,pz,a,b):
    ax,az=a; bx,bz=b; dx,dz=bx-ax,bz-az; L=dx*dx+dz*dz
    t=0 if L==0 else max(0,min(1,((px-ax)*dx+(pz-az)*dz)/L))
    return math.hypot(px-(ax+t*dx),pz-(az+t*dz))
def in_poly(px,pz,p):
    inside=False
    for i in range(len(p)):
        x1,z1=p[i]; x2,z2=p[(i+1)%len(p)]
        if (z1>pz)!=(z2>pz) and px < (x2-x1)*(pz-z1)/(z2-z1)+x1: inside=not inside
    return inside

class Grid:
    def __init__(self,cell=100): self.cell=cell; self.d=collections.defaultdict(list)
    def add_bbox(self,item,minx,minz,maxx,maxz):
        for gx in range(int(minx//self.cell),int(maxx//self.cell)+1):
            for gz in range(int(minz//self.cell),int(maxz//self.cell)+1):
                self.d[(gx,gz)].append(item)
    def near(self,x,z): return self.d.get((int(x//self.cell),int(z//self.cell)),[])

def main():
    buildings=load("buildings.json"); roads=load("roads.json"); water=load("water.json"); trees=load("trees.json")
    town_xy={n:xy(lat,lon) for n,(lat,lon,_,_,_) in TOWNS.items()}

    # Spatial exclusions: buildings, road carriageways, water.
    bgrid=Grid(); rgrid=Grid(); wgrid=Grid()
    for b in buildings:
        xs=[q[0] for q in b["p"]]; zs=[q[1] for q in b["p"]]
        bgrid.add_bbox(b,min(xs)-3,min(zs)-3,max(xs)+3,max(zs)+3)
    for r in roads:
        p=r["p"]; half=(r.get("width") or 6)/2+2.45
        for a,b in zip(p,p[1:]):
            rgrid.add_bbox((a,b,half),min(a[0],b[0])-half-2,min(a[1],b[1])-half-2,
                           max(a[0],b[0])+half+2,max(a[1],b[1])+half+2)
    for w in water:
        p=w["p"]; xs=[q[0] for q in p]; zs=[q[1] for q in p]
        wgrid.add_bbox(w,min(xs)-5,min(zs)-5,max(xs)+5,max(zs)+5)

    def clear(x,z):
        for b in bgrid.near(x,z):
            if in_poly(x,z,b["p"]): return False
            if min(dist_seg(x,z,a,b2) for a,b2 in zip(b["p"],b["p"][1:]+b["p"][:1]))<2.25: return False
        seen=set()
        for a,b,half in rgrid.near(x,z):
            k=(a[0],a[1],b[0],b[1])
            if k in seen: continue
            seen.add(k)
            if dist_seg(x,z,a,b)<half: return False
        for w in wgrid.near(x,z):
            if not w.get("line") and in_poly(x,z,w["p"]): return False
            if min(dist_seg(x,z,a,b) for a,b in zip(w["p"],w["p"][1:]))<3.75: return False
        return True

    def front_edge(b):
        cx,cz=cent(b["p"]); best=None
        # nearest road segment within the local grid, widening once if needed
        segs=[]
        for dx in (-1,0,1):
            for dz in (-1,0,1):
                segs += rgrid.d.get((int(cx//100)+dx,int(cz//100)+dz),[])
        for a,bb,half in segs:
            d=dist_seg(cx,cz,a,bb)
            if best is None or d<best[0]: best=(d,a,bb)
        p=b["p"]; chosen=None
        for a,bb in zip(p,p[1:]+p[:1]):
            length=math.hypot(bb[0]-a[0],bb[1]-a[1])
            if length<3: continue
            mx,mz=(a[0]+bb[0])/2,(a[1]+bb[1])/2
            score=dist_seg(mx,mz,best[1],best[2]) if best else math.hypot(mx-cx,mz-cz)
            if chosen is None or score<chosen[0]: chosen=(score,a,bb,mx,mz,length)
        if not chosen: return [round(cx,1),round(cz,1),0,-1,6]
        _,a,bb,mx,mz,length=chosen
        tx,tz=(bb[0]-a[0])/length,(bb[1]-a[1])/length
        nx,nz=-tz,tx
        if (mx-cx)*nx+(mz-cz)*nz<0: nx,nz=-nx,-nz
        return [round(mx,1),round(mz,1),round(nx,3),round(nz,3),round(length,1)]

    counts=collections.Counter(); added=[]; added_grid=Grid(20)
    for t in trees: added_grid.add_bbox(t,t[0]-8,t[1]-8,t[0]+8,t[1]+8)
    def spaced(x,z,min_d):
        return all(math.hypot(x-t[0],z-t[1])>=min_d for t in added_grid.near(x,z))

    for b in buildings:
        b.pop("facade",None)
        cx,cz=cent(b["p"])
        town=min(TOWNS,key=lambda n:math.hypot(cx-town_xy[n][0],cz-town_xy[n][1]))
        if math.hypot(cx-town_xy[town][0],cz-town_xy[town][1])>TOWNS[town][2]: continue
        kind=(b.get("kind") or "yes").lower(); area=b.get("area") or 0; height=b.get("h") or 0
        house = 55<=area<=450 and 2.8<=height<=11 and kind in ("yes","house","detached","residential","farm","farmhouse","bungalow")
        outbuilding = 20<=area<180 and height<=8 and kind in ("yes","garage","garages","barn","shed","service","roof")
        if not (house or outbuilding): continue
        seed=f"{town}|{b.get('src_id')}|{cx:.1f}|{cz:.1f}"
        u=[h01(seed+str(i)) for i in range(8)]; prof=PROFILES[town]
        if outbuilding and not house:
            facade=dict(profile="rural-outbuilding",material="metal / vinyl siding",
                wall=pick([0xb9bcb8,0x9aa19d,0x8f4a3c,0xd8d2c2],u[0]),
                roof=pick([0x6d7478,0x596066,0x7a4a3a],u[1]),trim=0xece8da,
                porch=False,deck=False,front=front_edge(b),confidence="estimated",
                src=("aggregate-listing-reference-2026-12-27" if town in LISTING_TOWNS
                     else "estimated-urban-archetype-2026-12-28"))
            counts[town+"_outbuildings"]+=1
        else:
            facade=dict(profile=prof["profile"],material=prof["material"],
                wall=pick(prof["walls"],u[0]),roof=pick(prof["roofs"],u[1]),trim=prof["trim"],
                porch=u[2]<prof["porch"],deck=u[3]<prof["deck"],front=front_edge(b),
                confidence="estimated",
                src=("aggregate-listing-reference-2026-12-27" if town in LISTING_TOWNS
                     else "estimated-urban-archetype-2026-12-28"))
            counts[town+"_houses"]+=1
        b["facade"]=facade
        if not house: continue

        # Yard / street / lake / farm trees: aggregate placement priors only.
        desired=TOWNS[town][3]; cap=TOWNS[town][4]
        xs=[q[0] for q in b["p"]]; zs=[q[1] for q in b["p"]]
        half_diag=math.hypot(max(xs)-min(xs),max(zs)-min(zs))/2
        fx,fz,fnx,fnz,_=facade["front"]
        placed=0
        for attempt in range(48):
            if placed>=desired or counts[town+"_trees"]>=cap: break
            a=h01(seed+"tree"+str(attempt))*math.tau
            # Plainwell: first candidate is a street/yard shade tree, offset
            # laterally so it does not sit in the driveway/front walk.
            if town=="Plainwell" and attempt==0:
                tx,tz=-fnz,fnx; side=1 if u[4]<0.5 else -1
                x=fx+fnx*7+tx*side*(5+u[5]*5); z=fz+fnz*7+tz*side*(5+u[5]*5)
            else:
                rad=half_diag+5+h01(seed+"rad"+str(attempt))*13
                x=cx+math.cos(a)*rad; z=cz+math.sin(a)*rad
                # Keep the front approach mostly open; shade belongs side/rear,
                # lake decks keep a view gap, farmsteads keep work yard open.
                if ((x-cx)*fnx+(z-cz)*fnz)/max(rad,1)>0.45: continue
            if not clear(x,z): continue
            fruit = town=="Banfield" and placed==0
            if not spaced(x,z,5 if fruit else 7): continue
            lo,hi=prof["crown"]
            crown=(4.5+h01(seed+"crown"+str(attempt))*2.5) if fruit else lo+h01(seed+"crown"+str(attempt))*(hi-lo)
            tree=[round(x,1),round(z,1),round(crown,1)]
            added.append(tree); added_grid.add_bbox(tree,x-8,z-8,x+8,z+8)
            placed+=1; counts[town+"_trees"]+=1
        counts[town+"_houses_with_trees"] += 1 if placed else 0

    write_json(os.path.join(SITE_DATA,"buildings.json"),buildings)
    write_json(os.path.join(SITE_DATA,"trees_listing.json"),added)
    summary=dict(counts); summary["facade_total"]=sum(v for k,v in counts.items() if k.endswith(("_houses","_outbuildings")))
    summary["trees_added"]=len(added); summary["trees_existing"]=len(trees)
    summary["confidence"]=("estimated archetypes; Delton-area towns from aggregate "
        "listing-reference 2026-12-27, Kalamazoo/Portage/Battle Creek urban "
        "archetypes by analogy 2026-12-28; no address/photo/interior data")
    write_json(os.path.join(RAW,"listing_reference_counts.json"),summary,compact=False)
    print(json.dumps(summary,indent=1,sort_keys=True))

if __name__=="__main__": main()
