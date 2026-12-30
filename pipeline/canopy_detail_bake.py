#!/usr/bin/env python3
"""Detail-region canopy grid from NLCD TCC (USFS GeoPlatform).
4 km tiles in detail local frame, 20x20 cells (200 m) mean TCC %.
Renderer scatters estimated trees to satellite coverage + aging."""
import io, json, math, os, urllib.parse, urllib.request
import numpy as np
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERVICE=("https://imagery.geoplatform.gov/iipp/rest/services/"
         "Vegetation/USFS_EDW_NLCD_TCC_CONUS/ImageServer")
ORIGIN_LAT,ORIGIN_LON=42.465,-85.46
M_LAT,M_LON=111082.29,82244.91
BBOX=(-85.78,42.05,-85.12,42.74)
def merc_x(lon): return lon*20037508.34/180
def merc_y(lat): return math.log(math.tan((90+lat)*math.pi/360))*20037508.34/math.pi
def fetch_tile(args):
    tx,tz=args
    lon_w=ORIGIN_LON+tx*4000/M_LON; lon_e=ORIGIN_LON+(tx+1)*4000/M_LON
    lat_n=ORIGIN_LAT-tz*4000/M_LAT; lat_s=ORIGIN_LAT-(tz+1)*4000/M_LAT
    bbox=[merc_x(lon_w),merc_y(lat_s),merc_x(lon_e),merc_y(lat_n)]
    t0=int((2021-1970)*365.25*86400*1000)
    q=urllib.parse.urlencode({"bbox":",".join(f"{v:.1f}" for v in bbox),
        "bboxSR":3857,"imageSR":3857,"size":"80,80","format":"tiff",
        "pixelType":"U8","time":f"{t0},{t0+86400000*364}","f":"image"})
    cache=os.path.join(ROOT,"raw",f"tcc_detail_{tx}_{tz}.tif")
    if os.path.exists(cache): data=open(cache,"rb").read()
    else:
        req=urllib.request.Request(SERVICE+"/exportImage?"+q,
            headers={"User-Agent":"michigan-time-machine canopy"})
        data=urllib.request.urlopen(req,timeout=90).read()
        open(cache,"wb").write(data)
    arr=np.array(Image.open(io.BytesIO(data))).astype(float)
    if arr.ndim==3: arr=arr[:,:,0]
    arr[arr>100]=np.nan
    grid=[]
    for r in range(20):
        for c in range(20):
            v=np.nanmean(arr[r*4:(r+1)*4,c*4:(c+1)*4])
            grid.append(0 if np.isnan(v) else int(round(v)))
    mean=float(np.nanmean(arr)) if np.isfinite(np.nanmean(arr)) else 0
    return f"{tx}_{tz}",{"tcc_mean_pct":round(mean,1),"grid":grid}
def main():
    tiles={}
    # local extent
    x0=(BBOX[0]-ORIGIN_LON)*M_LON; x1=(BBOX[2]-ORIGIN_LON)*M_LON
    z0=(ORIGIN_LAT-BBOX[3])*M_LAT; z1=(ORIGIN_LAT-BBOX[1])*M_LAT
    jobs=[(tx,tz) for tx in range(math.floor(x0/4000),math.floor(x1/4000)+1)
          for tz in range(math.floor(z0/4000),math.floor(z1/4000)+1)]
    from concurrent.futures import ThreadPoolExecutor,as_completed
    with ThreadPoolExecutor(max_workers=8) as ex:
        for i,f in enumerate(as_completed([ex.submit(fetch_tile,j) for j in jobs]),1):
            k,v=f.result();tiles[k]=v
            if i%40==0: print(i,"/",len(jobs),flush=True)
    out={"source":"USDA Forest Service NLCD Tree Canopy Cover 2021 via GeoPlatform ImageServer, accessed 2026-12-29",
         "tile_m":4000,"cell_m":200,"grid_n":20,"frame":"detail local metres",
         "tiles":tiles}
    json.dump(out,open(os.path.join(ROOT,"site/data/canopy.json"),"w"),
              separators=(",",":"))
    print("tiles",len(tiles),"mean tcc",
          round(sum(t["tcc_mean_pct"] for t in tiles.values())/len(tiles),1))
if __name__=="__main__": main()
