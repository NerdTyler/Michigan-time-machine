#!/usr/bin/env python3
"""Coordinator merge band2 (next 10 counties): water elevations into
water tiles + final manifest. Adapted from band_merge.py (band1)."""
import glob, json, math, os, struct
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B=os.path.join(ROOT,"site","data","bands","band2")
COUNTIES=["Wayne","Ottawa","Kent","Ionia","Eaton","Ingham",
          "Livingston","Oakland","Macomb","St Clair"]
# TM forward (Snyder) for DEM sampling of line profiles
A=6378137;F=1/298.257223563;E2=F*(2-F);EP2=E2/(1-E2)
LAT0=math.radians(44);LON0=math.radians(-85.5)
def merid(phi):
    e=E2;return A*((1-e/4-3*e*e/64-5*e**3/256)*phi
      -(3*e/8+3*e*e/32+45*e**3/1024)*math.sin(2*phi)
      +(15*e*e/256+45*e**3/1024)*math.sin(4*phi)
      -(35*e**3/3072)*math.sin(6*phi))
M0=merid(LAT0)
def tm(lat,lon):
    phi=math.radians(lat);lam=math.radians(lon)
    sp,cp,tp=math.sin(phi),math.cos(phi),math.tan(phi)
    N=A/math.sqrt(1-E2*sp*sp);T=tp*tp;C=EP2*cp*cp;a=(lam-LON0)*cp
    x=N*(a+(1-T+C)*a**3/6+(5-18*T+T*T+72*C-58*EP2)*a**5/120)
    y=merid(phi)-M0+N*tp*(a*a/2+(5-T+9*C+4*C*C)*a**4/24
      +(61-58*T+T*T+600*C-330*EP2)*a**6/720)
    return x,-y
_dem={}
def dem_at(lat,lon):
    x,z=tm(lat,lon);tx,tz=math.floor(x/8000),math.floor(z/8000)
    k=f"{tx}_{tz}"
    if k not in _dem:
        p=os.path.join(B,"dem",k+".bin")
        if not os.path.exists(p): _dem[k]=None
        else:
            raw=open(p,"rb").read()
            _dem[k]=struct.unpack("<%dH"%(len(raw)//2),raw)
    h=_dem[k]
    if h is None: return None
    n=201;fx=(x-tx*8000)/8000*(n-1);fz=(z-tz*8000)/8000*(n-1)
    ix=min(n-2,max(0,int(fx)));iz=min(n-2,max(0,int(fz)))
    v=h[iz*n+ix]
    return None if v==65535 else 100+v/10
def main():
    elev=json.load(open(os.path.join(B,"water-elev.json")))
    elevations=elev.get("elevations",{})
    merged=missing=profiles=0
    for f in glob.glob(os.path.join(B,"water_*.json")):
        recs=json.load(open(f))
        for r in recs:
            e=elevations.get(r.get("src_id"))
            if e:
                r["elev_m"]=e.get("elev_m");r["elev_src"]=e.get("elev_src")
                merged+=1
            else: missing+=1
            if r.get("line"):
                prof=[]
                for lon,lat in r["p"]:
                    v=dem_at(lat,lon)
                    prof.append(round(v,1) if v is not None else
                                (prof[-1] if prof else r.get("elev_m") or 200))
                if len(prof)>=2 and prof[-1]>prof[0]:
                    prof=prof[::-1]
                for i in range(1,len(prof)):
                    prof[i]=min(prof[i],prof[i-1])
                r["elev_profile"]=prof
                r["width_m"]={"river":28,"canal":10,"stream":4,
                              "ditch":2,"drain":2.5}.get(r.get("kind"),4)
                profiles+=1
        json.dump(recs,open(f,"w"),separators=(",",":"))
    print("water merged",merged,"missing",missing,"profiles",profiles)
    vec=json.load(open(os.path.join(B,"vector-manifest.json")))
    layers={}
    for layer,info in vec["layers"].items():
        layers[layer]={"records":info["records"],"bytes":info["bytes"],
                       "tiles":sorted(info["tile_counts"].keys())}
    # wetlands layer from files
    wet=sorted(os.path.basename(f)[len("wetlands_"):-5]
               for f in glob.glob(os.path.join(B,"wetlands_*.json")))
    wet_records=0
    # count from terrain audit if present else sample-count files is slow; use log value file
    audit_path=os.path.join(ROOT,"raw","band2-terrain","audit.json")
    terrain_audit={}
    if os.path.exists(audit_path):
        terrain_audit=json.load(open(audit_path))
    layers["wetlands"]={"records":terrain_audit.get("wetlands",{}).get("kept_records"),
                        "tiles":wet}
    counts=dict(vec["counts"])
    counts["wetlands"]=layers["wetlands"]["records"]
    lm_path=os.path.join(B,"landmarks.json")
    counts["landmarks"]=len(json.load(open(lm_path)).get("landmarks",[])) if os.path.exists(lm_path) else 0
    dem_index=json.load(open(os.path.join(B,"dem","index.json")))
    canopy=json.load(open(os.path.join(B,"canopy.json")))
    manifest={
      "band":2,"name":"Next 10 counties (bottom-up: Wayne..St Clair)",
      "counties":COUNTIES,"county_cap_note":"the maintainer 2026-12-29: do the next 10; county 21 not started. St Clair band overlay does not duplicate Port Huron flagship depth (live-synced, never rebaked)",
      "bbox":vec.get("bbox_wsen"),"frame":vec.get("frame"),
      "layers":layers,"counts":counts,
      "point_files":vec.get("point_files"),
      "dem_tiles":len(dem_index.get("tiles",{})),
      "canopy_tiles":canopy.get("tile_count"),
      "canopy_audit":canopy.get("audit"),
      "water_elev_samples":elev.get("samples"),
      "water_elev_merged":merged,"water_elev_missing":missing,
      "sources":(vec.get("sources") or [])+[
        {"dataset":"USGS 3DEP DEM","licence":"USGS public domain","retrieved":"2026-12-29","note":dem_index.get("source")},
        {"dataset":"USDA Forest Service NLCD Tree Canopy Cover 2021","licence":"USFS public data; cite USDA Forest Service NLCD TCC","retrieved":"2026-12-29","note":canopy.get("source")},
        {"dataset":"USFWS National Wetlands Inventory","licence":"public; USFWS/NWI acknowledgement requested","retrieved":"2026-12-29","note":terrain_audit.get("wetlands",{}).get("source")},
        {"dataset":"NOAA NCEI GHCN-Daily stations (see weather.json)","licence":"NOAA NCEI public data (U.S. Government); cite NOAA NCEI GHCN-Daily","retrieved":"2026-12-29"},
        {"dataset":"Band landmarks/labels research","licence":"per-label cited sources; tiers documented/bracketed/estimated","retrieved":"2026-12-29","note":"research-band2.md; Street View was not viewed"}],
      "gaps":[
        "building year only where OSM tagged; other era stock is estimated share (counts in manifest)",
        "address points OSM only; TIGER ranges are potential ranges, interpolation estimated",
        "water elevation per-body documented/DEM-estimated tiers in elev_src; records lacking elev_m use renderer fallback (merged/missing counts in manifest)",
        "band drive/interiors/boat/transit/photo spots/hero bespoke depth queued",
        "Microsoft licence conflict flagged in sources: fetched licence says CDLA Permissive 2.0, CONTRIBUTING records ODbL"],
      "rules_version":"1.3.0"}
    json.dump(manifest,open(os.path.join(B,"manifest.json"),"w"),
              separators=(",",":"))
    print("manifest counts",counts)
    print("dem tiles",manifest["dem_tiles"],"canopy",manifest["canopy_tiles"],
          "wetland tiles",len(wet))
if __name__=="__main__": main()
