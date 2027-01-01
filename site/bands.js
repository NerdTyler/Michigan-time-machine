// Michigan Time Machine — bottom-up county bands (the maintainer 2026-12-29:
// "expand the map, start from the bottom and work up"; cap 10 new
// counties this run). Band data: TM frame lon0=-85.5 lat0=44 k0=1
// (statewide design), 4 km vector tiles, 8 km DEM tiles, aerial
// streamed + draped/molded to DEM, canopy trees matched to NLCD TCC
// satellite coverage (estimated, audited), water at per-body surface
// elevation. Detail region + Port Huron flagship untouched.
import * as THREE from 'three';

export const BAND_TOWNS={
 'Benton Harbor':[42.1165,-86.4542],'St. Joseph':[42.1103,-86.4853],
 'South Haven':[42.4039,-86.2736],'Paw Paw':[42.2178,-85.8914],
 'Niles':[41.8298,-86.2542],'Buchanan':[41.8275,-86.3614],
 'Dowagiac':[41.9839,-86.1089],'Cassopolis':[41.9120,-86.0120],
 'Three Rivers':[41.9445,-85.6317],'Sturgis':[41.7998,-85.4189],
 'Centreville':[41.9223,-85.5266],'Coldwater':[41.9409,-85.0005],
 'Bronson':[41.8739,-85.1936],'Quincy':[41.9364,-84.8850],
 'Hillsdale':[41.9200,-84.6305],'Jonesville':[41.9831,-84.6622],
 'Reading':[41.8431,-84.7458],'Adrian':[41.8975,-84.0372],
 'Tecumseh':[42.0064,-83.9450],'Hudson':[41.8525,-84.3530],
 'Blissfield':[41.8345,-83.8622],'Monroe':[41.9164,-83.3977],
 'Dundee':[41.9564,-83.6597],'Temperance':[41.7950,-83.5627],
 'Jackson':[42.2459,-84.4013],'Grass Lake':[42.2514,-84.2139],
 'Brooklyn':[42.1064,-84.2486],'Ann Arbor':[42.2808,-83.7430],
 'Ypsilanti':[42.2411,-83.6130],'Chelsea':[42.3184,-84.0200],
 'Saline':[42.1667,-83.7814],'Dexter':[42.3384,-83.8880],
 'New Buffalo':[41.7939,-86.7436],'Bridgman':[41.9417,-86.5564],
 'Detroit':[42.3314,-83.0458],'Dearborn':[42.3223,-83.1763],
 'Livonia':[42.3684,-83.3527],'Warren':[42.5145,-83.0147],
 'Sterling Heights':[42.5803,-83.0302],'Troy':[42.6064,-83.1498],
 'Pontiac':[42.6389,-83.2910],'Royal Oak':[42.4895,-83.1446],
 'Mt. Clemens':[42.5973,-82.8779],'St. Clair':[42.8206,-82.4830],
 'Marine City':[42.7189,-82.4930],'Algonac':[42.6200,-82.5347],
 'Grand Rapids':[42.9634,-85.6681],'Wyoming':[42.9134,-85.7053],
 'Kentwood':[42.8695,-85.6445],'Holland':[42.7875,-86.1089],
 'Grand Haven':[43.0631,-86.2284],'Hudsonville':[42.8711,-85.8614],
 'Lansing':[42.7325,-84.5555],'East Lansing':[42.7360,-84.4839],
 'Ionia':[42.9862,-85.0764],'Belding':[43.0978,-85.2286],
 'Charlotte':[42.5637,-84.8358],'Grand Ledge':[42.7539,-84.7467],
 'Howell':[42.6073,-83.9294],'Brighton':[42.5295,-83.7802],
 'Farmington Hills':[42.4986,-83.3677],'Novi':[42.4806,-83.4755],
 'Flint':[43.0125,-83.6875],'Burton':[42.9897,-83.6335],'Grand Blanc':[42.9275,-83.6299],
 'Saginaw':[43.4195,-83.9508],'Frankenmuth':[43.3317,-83.7388],
 'Muskegon':[43.2342,-86.2484],'Whitehall':[43.4075,-86.3462],
 'St. Johns':[43.0011,-84.5608],'Owosso':[42.9934,-84.1594],
 'Lapeer':[43.0514,-83.3088],'Sandusky':[43.4181,-82.8302],
 'Lexington':[43.2681,-82.5319],'Greenville':[43.1784,-85.2512],
 'Alma':[43.3792,-84.6595],'Fremont':[43.4672,-85.9428],'Newaygo':[43.4186,-85.7995]};
export const BAND_COUNTIES=['Berrien','Cass','St Joseph','Branch',
 'Hillsdale','Lenawee','Monroe','Van Buren','Jackson','Washtenaw',
 'Wayne','Ottawa','Kent','Ionia','Eaton','Ingham','Livingston',
 'Oakland','Macomb','St Clair','Clinton','Shiawassee','Genesee',
 'Lapeer','Muskegon','Montcalm','Gratiot','Sanilac','Saginaw','Newaygo'];
const BAND_DIRS=['band1','band2','band3'];

// --- ellipsoidal transverse Mercator, WGS84, lon0 -85.5 lat0 44 k0 1
const A=6378137,F=1/298.257223563,E2=F*(2-F),EP2=E2/(1-E2);
const LAT0=44*Math.PI/180,LON0=-85.5*Math.PI/180;
function meridional(phi){const e=E2;
 return A*((1-e/4-3*e*e/64-5*e*e*e/256)*phi
 -(3*e/8+3*e*e/32+45*e*e*e/1024)*Math.sin(2*phi)
 +(15*e*e/256+45*e*e*e/1024)*Math.sin(4*phi)
 -(35*e*e*e/3072)*Math.sin(6*phi))}
const M0=meridional(LAT0);
export function tmForward(lat,lon){
 const phi=lat*Math.PI/180,lam=lon*Math.PI/180;
 const sp=Math.sin(phi),cp=Math.cos(phi),tp=Math.tan(phi);
 const N=A/Math.sqrt(1-E2*sp*sp),T=tp*tp,C=EP2*cp*cp;
 const a=(lam-LON0)*cp,M=meridional(phi);
 const x=N*(a+(1-T+C)*a*a*a/6+(5-18*T+T*T+72*C-58*EP2)*a*a*a*a*a/120);
 const y=M-M0+N*tp*(a*a/2+(5-T+9*C+4*C*C)*a*a*a*a/24
  +(61-58*T+T*T+600*C-330*EP2)*a*a*a*a*a*a/720);
 return[x,-y]} // x east, z south
export function tmInverse(x,z){
 const y=-z,M=M0+y,mu=M/(A*(1-E2/4-3*E2*E2/64-5*E2*E2*E2/256));
 const e1=(1-Math.sqrt(1-E2))/(1+Math.sqrt(1-E2));
 const fp=mu+(3*e1/2-27*e1*e1*e1/32)*Math.sin(2*mu)
  +(21*e1*e1/16-55*e1*e1*e1*e1/32)*Math.sin(4*mu)
  +(151*e1*e1*e1/96)*Math.sin(6*mu);
 const sp=Math.sin(fp),cp=Math.cos(fp),tp=Math.tan(fp);
 const N1=A/Math.sqrt(1-E2*sp*sp),R1=A*(1-E2)/Math.pow(1-E2*sp*sp,1.5);
 const T1=tp*tp,C1=EP2*cp*cp,D=x/N1;
 const lat=fp-(N1*tp/R1)*(D*D/2-(5+3*T1+10*C1-4*C1*C1-9*EP2)*D*D*D*D/24
  +(61+90*T1+298*C1+45*T1*T1-252*EP2-3*C1*C1)*Math.pow(D,6)/720);
 const lon=LON0+(D-(1+2*T1+C1)*D*D*D/6
  +(5-2*C1+28*T1-8*C1*C1+8*EP2+24*T1*T1)*Math.pow(D,5)/120)/cp;
 return[lat*180/Math.PI,lon*180/Math.PI]}

const ERA_FOREST=[[1830,.80],[1870,.55],[1900,.18],[1920,.12],
 [1940,.16],[1960,.20],[1980,.24],[2000,.27],[2026,.29]];
function eraForest(y){for(let i=1;i<ERA_FOREST.length;i++){
 const[a,fa]=ERA_FOREST[i-1],[b,fb]=ERA_FOREST[i];
 if(y<=b)return fa+(fb-fa)*(y-a)/(b-a)}return .29}
function ageScale(age,life=90){if(age<0||age>life)return 0;
 if(age<40)return .12+.88*(1-Math.exp(-age/14));
 if(age<life*.78)return 1;const t=(age-life*.78)/(life*.22);
 return Math.max(.35,1-.55*t)}

export function initBands(ctx){
 const S={active:false,origin:[0,0],group:new THREE.Group(),
  manifest:null,loaded:new Map(),demTiles:new Map(),demIndex:null,
  canopy:null,addresses:[],places:[],ranges:[],landmarks:[],
  labels:[],weather:null,pois:[],meshes:[],aerial:new Map(),busy:false,
  buildAt:null,nearBuildings:0,vehicles:[],vehMesh:null,ghosts:false,
  boat:null,searchReady:false};
 S.group.visible=false;ctx.scene.add(S.group);
 const texLoader=new THREE.TextureLoader();
 const $=id=>document.getElementById(id);
 async function j(u){const r=await fetch(u);if(!r.ok)throw new Error(u+' '+r.status);return r.json()}
 const local=(lat,lon)=>{const[x,z]=tmForward(lat,lon);
  return[x-S.origin[0],z-S.origin[1]]};
 const proj=p=>p.map(q=>local(q[1],q[0])); // records p=[[lon,lat]]
 function latLon(){return tmInverse(ctx.pos.x+S.origin[0],ctx.pos.z+S.origin[1])}
 function ground(x,z){
  if(!S.demIndex)return 176-260;
  const gx=x+S.origin[0],gz=z+S.origin[1];
  const tx=Math.floor(gx/8000),tz=Math.floor(gz/8000);
  const t=S.demTiles.get(tx+'_'+tz);
  if(!t||!t.h)return t&&t.mean!=null?t.mean-260:176-260;
  const n=t.n||201,fx=(gx-tx*8000)/8000*(n-1),fz=(gz-tz*8000)/8000*(n-1);
  const ix=Math.max(0,Math.min(n-2,Math.floor(fx))),
        iz=Math.max(0,Math.min(n-2,Math.floor(fz)));
  const ax=Math.min(1,Math.max(0,fx-ix)),az=Math.min(1,Math.max(0,fz-iz));
  const h=(a,b)=>{const v=t.h[b*n+a];return v===65535?176:(S.demIndex.datum_m||100)+v/10};
  return h(ix,iz)*(1-ax)*(1-az)+h(ix+1,iz)*ax*(1-az)
        +h(ix,iz+1)*(1-ax)*az+h(ix+1,iz+1)*ax*az-260}
 function clearMeshes(){for(const m of S.meshes){S.group.remove(m);
   m.traverse?m.traverse(o=>{if(o.geometry)o.geometry.dispose();
    if(o.material){if(o.material.map)o.material.map.dispose();o.material.dispose()}}):0}
  S.meshes=[];S.vehMesh=null}
 function addMesh(m){S.group.add(m);S.meshes.push(m);return m}
 function polyVerts(items,yOf){const out=[];
  for(const it of items){const p=it._p;if(!p||p.length<3)continue;
   const sh=new THREE.Shape(p.map(q=>new THREE.Vector2(q[0],q[1])));
   const g=new THREE.ShapeGeometry(sh);g.rotateX(Math.PI/2);
   const pa=g.attributes.position,idx=g.index?g.index.array:[...Array(pa.count).keys()];
   const y=yOf(it);
   for(const i of idx)out.push(pa.getX(i),y,-pa.getZ(i));g.dispose()}
  return out}
 function meshFrom(verts,color,opacity=1,cols=null){
  const g=new THREE.BufferGeometry();
  g.setAttribute('position',new THREE.Float32BufferAttribute(verts,3));
  if(cols)g.setAttribute('color',new THREE.Float32BufferAttribute(cols,3));
  g.computeVertexNormals();
  return new THREE.Mesh(g,new THREE.MeshLambertMaterial(
   cols?{vertexColors:true,side:THREE.DoubleSide}
       :{color,transparent:opacity<1,opacity,side:THREE.DoubleSide}))}

 async function loadManifest(){
  if(S.manifest)return S.manifest;
  const manifests=await Promise.all(BAND_DIRS.map(async b=>{
   const m=await j('data/bands/'+b+'/manifest.json').catch(()=>null);
   if(m)m.band=b;return m}));
  S.manifest={counts:{},layers:{},bands:manifests.filter(Boolean)};
  for(const m of S.manifest.bands){
   for(const[k,v]of Object.entries(m.counts||{}))
    S.manifest.counts[k]=(S.manifest.counts[k]||0)+(typeof v==='number'?v:0);
   for(const[layer,info]of Object.entries(m.layers||{})){
    const L=S.manifest.layers[layer]||(S.manifest.layers[layer]={tiles:[]});
    const keys=Array.isArray(info.tiles)?info.tiles:Object.keys(info.tiles||{});
    for(const k of keys)L.tiles.push(m.band+':'+k)}}
  const parts=await Promise.all(BAND_DIRS.map(async b=>{
   const r=await Promise.allSettled([
    j('data/bands/'+b+'/dem/index.json'),j('data/bands/'+b+'/canopy.json'),
    Promise.resolve([]),Promise.resolve([]),Promise.resolve([]),
    j('data/bands/'+b+'/landmarks.json'),j('data/bands/'+b+'/labels.json'),
    j('data/bands/'+b+'/weather.json'),Promise.resolve([])]);
   return[b,r]}));
  S.demIndex={datum_m:100,tiles:{}};S.canopy={tiles:{}};
  S.weather={stations:[]};
  for(const[b,r]of parts){
   const[di,can,addr,pl,rg,lm,lb,wx,poi]=r;
   if(di.status==='fulfilled'){S.demIndex.datum_m=di.value.datum_m||100;
    for(const[k,v]of Object.entries(di.value.tiles||{}))
     S.demIndex.tiles[k]={...v,band:b}}
   if(can.status==='fulfilled')
    Object.assign(S.canopy.tiles,can.value.tiles||{});
   if(addr.status==='fulfilled')S.addresses.push(...addr.value);
   if(pl.status==='fulfilled')S.places.push(...pl.value);
   if(rg.status==='fulfilled')S.ranges.push(...rg.value);
   if(lm.status==='fulfilled')S.landmarks.push(...(lm.value.landmarks||lm.value));
   if(lb.status==='fulfilled')S.labels.push(...(lb.value.labels||lb.value));
   if(wx.status==='fulfilled'&&wx.value.stations)
    S.weather.stations.push(...wx.value.stations);
   if(poi.status==='fulfilled')S.pois.push(...poi.value)}
  return S.manifest}

 function tileKeysNear(layer,radius){
  const info=S.manifest&&S.manifest.layers&&S.manifest.layers[layer];
  if(!info)return[];
  const keys=Array.isArray(info.tiles)?info.tiles:Object.keys(info.tiles||{});
  return keys.filter(bk=>{const k=bk.split(':')[1]||bk;
   const[tx,tz]=k.split('_').map(Number);
   return Math.hypot((tx+.5)*4000-(ctx.pos.x+S.origin[0]),
                     (tz+.5)*4000-(ctx.pos.z+S.origin[1]))<radius})}
 async function ensureTiles(){
  const layers=['buildings','roads','water','wetlands','signage'];
  const missing=[];
  for(const layer of layers)for(const bk of tileKeysNear(layer,8600)){
   const[band,k]=bk.split(':');const id=band+':'+layer+':'+k;
   if(!S.loaded.has(id))missing.push([band,layer,k,id])}
  if(missing.length){
   const got=await Promise.allSettled(missing.map(([band,layer,k])=>
    j('data/bands/'+band+'/'+layer+'_'+k+'.json')));
   got.forEach((g,i)=>{if(g.status==='fulfilled')
    S.loaded.set(missing[i][3],g.value)})}
  // DEM 8 km tiles
  if(S.demIndex&&S.demIndex.tiles){
   const want=Object.keys(S.demIndex.tiles).filter(k=>{
    const[tx,tz]=k.split('_').map(Number);
    return Math.hypot((tx+.5)*8000-(ctx.pos.x+S.origin[0]),
                      (tz+.5)*8000-(ctx.pos.z+S.origin[1]))<13000});
   const miss=want.filter(k=>!S.demTiles.has(k));
   await Promise.allSettled(miss.map(async k=>{
    const meta=S.demIndex.tiles[k];
    const file=(meta&&meta.file)||('dem/'+k+'.bin');
    const r=await fetch('data/bands/'+(meta&&meta.band||'band1')+'/'+file);
    if(!r.ok)throw new Error(file);
    const buf=await r.arrayBuffer();
    S.demTiles.set(k,{h:new Uint16Array(buf),
     n:Math.round(Math.sqrt(buf.byteLength/2)),
     mean:meta?meta.mean:null})}))}}
 function records(layer){
  const out=[],seen=new Set();
  for(const[id,recs]of S.loaded){if(!id.includes(':'+layer+':'))continue;
   for(const r of recs){
    if(layer==='roads'||layer==='water'||layer==='wetlands'||layer==='buildings'){
     const k=(r.src_id||'')+'|'+(r.p?r.p[0]:'')+'|'+(r.p?r.p.length:0);
     if(seen.has(k))continue;seen.add(k)}
    out.push(r)}}
  return out}

 function build(){
  clearMeshes();const year=ctx.year();
  // terrain from DEM tiles near
  for(const[k,t]of S.demTiles){if(!t.h)continue;
   const[tx,tz]=k.split('_').map(Number);
   const cx=tx*8000+4000-S.origin[0],cz=tz*8000+4000-S.origin[1];
   if(Math.hypot(cx-ctx.pos.x,cz-ctx.pos.z)>13000)continue;
   const seg=100,geo=new THREE.PlaneGeometry(8000,8000,seg,seg);
   geo.rotateX(-Math.PI/2);const pa=geo.attributes.position;
   for(let i=0;i<pa.count;i++)
    pa.setY(i,ground(cx+pa.getX(i),cz+pa.getZ(i)));
   geo.computeVertexNormals();
   const m=new THREE.Mesh(geo,new THREE.MeshLambertMaterial({color:0x6f9a52}));
   m.position.set(cx,0,cz);addMesh(m)}
  // Great Lakes sheet under everything
  const sheet=new THREE.Mesh(new THREE.PlaneGeometry(60000,60000),
   new THREE.MeshLambertMaterial({color:0x1d4e63,transparent:true,opacity:.92}));
  sheet.rotation.x=-Math.PI/2;sheet.position.set(ctx.pos.x,176-260,ctx.pos.z);
  addMesh(sheet);
  // buildings + pitched roofs
  const blds=records('buildings');const verts=[],cols=[];
  const c1=new THREE.Color(0xb8a88e),c2=new THREE.Color(0x8a6f55),
        c3=new THREE.Color(0xa33f2e),tmp=new THREE.Color();
  let shown=0;const ghostVerts=[];
  for(const b of blds){if(!b.p||b.p.length<3)continue;
   const p=proj(b.p);const cx=p[0][0],cz=p[0][1];
   if(Math.hypot(cx-ctx.pos.x,cz-ctx.pos.z)>8600)continue;
   const by=b.year||null;
   const vis=by?by<=year:ctx.stockVisible(cx+S.origin[0],cz+S.origin[1],year);
   if(!vis){if(S.ghosts&&by&&by>year){
     for(let i=0;i<p.length;i++){const a=p[i],d=p[(i+1)%p.length];
      const base=ground(cx,cz);
      ghostVerts.push(a[0],base,a[1],d[0],base,d[1],d[0],base+(b.h||6),d[1],
       a[0],base,a[1],d[0],base+(b.h||6),d[1],a[0],base+(b.h||6),a[1])}}
    continue}
   shown++;const h=b.h||6,base=ground(cx,cz);
   tmp.copy(b.kind&&/school|church|civic/.test(b.kind)?c3:(by&&by<1940?c2:c1));
   for(let i=0;i<p.length;i++){const a=p[i],d=p[(i+1)%p.length];
    verts.push(a[0],base,a[1],d[0],base,d[1],d[0],base+h,d[1],
     a[0],base,a[1],d[0],base+h,d[1],a[0],base+h,a[1]);
    for(let k2=0;k2<6;k2++)cols.push(tmp.r,tmp.g,tmp.b)}
   const roofC=tmp.clone().multiplyScalar(.55);
   const detail=Math.hypot(cx-ctx.pos.x,cz-ctx.pos.z)<3800;
   const r=ctx.roofTris(p,{kind:b.kind||'',h,base,detail});
   if(r.type==='flat'){
    const sh=new THREE.Shape(p.map(q=>new THREE.Vector2(q[0],q[1])));
    const g=new THREE.ShapeGeometry(sh);g.rotateX(Math.PI/2);
    const pa=g.attributes.position,idx=g.index?g.index.array:[...Array(pa.count).keys()];
    for(const i of idx){verts.push(pa.getX(i),base+h,-pa.getZ(i));
     cols.push(roofC.r,roofC.g,roofC.b)}g.dispose()}
   else for(const t of r.tris){
    verts.push(t[0],t[1],t[2],t[3],t[4],t[5],t[6],t[7],t[8]);
    const c=t[9]==='wall'?tmp:roofC;
    for(let k2=0;k2<3;k2++)cols.push(c.r,c.g,c.b)}}
  S.nearBuildings=shown;
  if(verts.length)addMesh(meshFrom(verts,0,1,cols));
  if(ghostVerts.length)addMesh(meshFrom(ghostVerts,0x9fd3f2,.28));
  // roads / rail
  const rv=[];
  for(const rd of records('roads')){const cls=rd.cls||'';
   if((cls==='motorway'||cls==='motorway_link'||cls==='trunk')&&year<1961)continue;
   if(cls==='railway:abandoned'&&(year<1888||year>1937))continue;
   if(!rd.p||rd.p.length<2)continue;const p=proj(rd.p),wd=(rd.width||6)/2;
   for(let i=0;i<p.length-1;i++){const[a1,b1]=p[i],[a2,b2]=p[i+1];
    if(Math.hypot(a1-ctx.pos.x,b1-ctx.pos.z)>9000)continue;
    let dx=a2-a1,dz=b2-b1;const L=Math.hypot(dx,dz)||1;dx/=L;dz/=L;
    const nx=-dz*wd,nz=dx*wd;
    const y1=ground(a1,b1)+.35,y2=ground(a2,b2)+.35;
    rv.push(a1+nx,y1,b1+nz,a1-nx,y1,b1-nz,a2-nx,y2,b2-nz,
            a1+nx,y1,b1+nz,a2-nx,y2,b2-nz,a2+nx,y2,b2+nz)}}
  if(rv.length)addMesh(meshFrom(rv,0x555a5e));
  // water: polygons at per-body elev, lines as ribbons on profile
  const water=records('water');
  const polys=[],wv=[];
  for(const w of water){if(!w.p||w.p.length<2)continue;
   if(w.era_from&&year<w.era_from)continue;
   const p=proj(w.p);
   if(Math.hypot(p[0][0]-ctx.pos.x,p[0][1]-ctx.pos.z)>12000)continue;
   if(w.line){const wd=(w.width_m||(w.kind==='river'?28:4))/2;
    for(let i=0;i<p.length-1;i++){const[a1,b1]=p[i],[a2,b2]=p[i+1];
     let dx=a2-a1,dz=b2-b1;const L=Math.hypot(dx,dz)||1;dx/=L;dz/=L;
     const nx=-dz*wd,nz=dx*wd;
     const e1=(w.elev_profile?w.elev_profile[i]:null),
           e2=(w.elev_profile?w.elev_profile[i+1]:null);
     const y1=(e1!=null?e1-260:ground(a1,b1)+.2),
           y2=(e2!=null?e2-260:ground(a2,b2)+.2);
     wv.push(a1+nx,y1,b1+nz,a1-nx,y1,b1-nz,a2-nx,y2,b2-nz,
             a1+nx,y1,b1+nz,a2-nx,y2,b2-nz,a2+nx,y2,b2+nz)}}
   else polys.push({_p:p,elev_m:w.elev_m})}
  const pv=polyVerts(polys,it=>(it.elev_m!=null?it.elev_m-260:176-260));
  if(pv.length)addMesh(meshFrom(pv,0x2e6f9e,.94));
  if(wv.length)addMesh(meshFrom(wv,0x2e6f9e,.94));
  // wetlands as marsh, era fraction scales visibility share
  const wet=records('wetlands').filter(w=>w.p&&w.p.length>2)
   .map(w=>({_p:proj(w.p),elev_m:w.elev_m,src_id:w.src_id}))
   .filter(w=>ctx.hashU(w._p[0][0],w._p[0][1])<
     Math.min(1,(year<1900?1.6:year<1950?1.25:1)));
  const wetV=polyVerts(wet,it=>it.elev_m!=null?it.elev_m-260:
   ground(it._p[0][0],it._p[0][1])+.15);
  if(wetV.length)addMesh(meshFrom(wetV,0x4a7a5e,.75));
  // landmarks (anchored footprint or estimated box, labelled)
  const lv=[],lc=[];
  for(const lm of S.landmarks){
   if(lm.year_from&&lm.confidence!=='estimated'&&year<lm.year_from)continue;
   const[cx,cz]=local(lm.lat,lm.lon);
   if(Math.hypot(cx-ctx.pos.x,cz-ctx.pos.z)>8600)continue;
   const p=lm.p?proj(lm.p):(()=>{const w=(lm.width_m||24)/2,d=(lm.depth_m||16)/2;
    return[[cx-w,cz-d],[cx+w,cz-d],[cx+w,cz+d],[cx-w,cz+d]]})();
   const h=lm.h||9,base=ground(cx,cz);
   tmp.setHex(0xa33f2e);
   for(let i=0;i<p.length;i++){const a=p[i],d=p[(i+1)%p.length];
    lv.push(a[0],base,a[1],d[0],base,d[1],d[0],base+h,d[1],
     a[0],base,a[1],d[0],base+h,d[1],a[0],base+h,a[1]);
    for(let k2=0;k2<6;k2++)lc.push(tmp.r,tmp.g,tmp.b)}
   const r=ctx.roofTris(p,{kind:lm.kind||'church',h,base,detail:true});
   const roofC=tmp.clone().multiplyScalar(.55);
   if(r.type!=='flat')for(const t of r.tris){
    lv.push(t[0],t[1],t[2],t[3],t[4],t[5],t[6],t[7],t[8]);
    const c=t[9]==='wall'?tmp:roofC;
    for(let k2=0;k2<3;k2++)lc.push(c.r,c.g,c.b)}}
  if(lv.length)addMesh(meshFrom(lv,0,1,lc));
  buildSignage();buildTrees();buildTraffic();
  S.buildAt={x:ctx.pos.x,z:ctx.pos.z};updateStatus()}
 function buildSignage(){
  const year=ctx.year(),pts=[];
  for(const s of records('signage')){
   const[x,z]=local(s.lat,s.lon);
   if(Math.hypot(x-ctx.pos.x,z-ctx.pos.z)>2600)continue;
   const eraGate={'traffic_signals':1930,'stop':1925,'crossing':1950,
    'street_lamp':1900,'bus_stop':1940,'level_crossing':1846}[s.kind]||1880;
   if(year<eraGate)continue;pts.push([x,z,s.kind])}
  if(!pts.length)return;
  const inst=new THREE.InstancedMesh(
   new THREE.CylinderGeometry(.09,.09,3.4,5),
   new THREE.MeshLambertMaterial({color:0x3c4248}),pts.length);
  const M=new THREE.Matrix4();
  pts.forEach((p,i)=>{M.makeTranslation(p[0],ground(p[0],p[1])+1.7,p[1]);
   inst.setMatrixAt(i,M)});
  addMesh(inst);
  const heads=pts.filter(p=>p[2]==='traffic_signals'||p[2]==='street_lamp');
  if(heads.length){const hi=new THREE.InstancedMesh(
    new THREE.BoxGeometry(.5,.9,.5),
    new THREE.MeshLambertMaterial({color:0x222222}),heads.length);
   heads.forEach((p,i)=>{M.makeTranslation(p[0],ground(p[0],p[1])+3.6,p[1]);
    hi.setMatrixAt(i,M)});addMesh(hi)}}
 function buildTrees(){
  if(!ctx.treesOn()||!S.canopy||!S.canopy.tiles)return;
  const year=ctx.year(),eraF=eraForest(year)/eraForest(2026);
  const bld=records('buildings');
  const bGrid=new Map();
  for(const b of bld){if(!b.p)continue;const p=proj(b.p);
   const xs=p.map(q=>q[0]),zs=p.map(q=>q[1]);
   const bb=[Math.min(...xs),Math.min(...zs),Math.max(...xs),Math.max(...zs)];
   const k=Math.floor(bb[0]/100)+'_'+Math.floor(bb[1]/100);
   if(!bGrid.has(k))bGrid.set(k,[]);bGrid.get(k).push(bb)}
  const inBuilding=(x,z)=>{const k=Math.floor(x/100)+'_'+Math.floor(z/100);
   for(const bb of bGrid.get(k)||[])
    if(x>=bb[0]&&x<=bb[2]&&z>=bb[1]&&z<=bb[3])return true;return false};
  const trees=[];
  for(const[k,tile]of Object.entries(S.canopy.tiles)){
   const[tx,tz]=k.split('_').map(Number);
   const cx=tx*4000+2000-S.origin[0],cz=tz*4000+2000-S.origin[1];
   if(Math.hypot(cx-ctx.pos.x,cz-ctx.pos.z)>5200)continue;
   let grid=tile.grid||tile.grid_b64;
   if(typeof grid==='string'){const bin=atob(grid);
    grid=[...bin].map(c=>c.charCodeAt(0))}
   if(!grid||!grid.length)continue;
   const n=Math.round(Math.sqrt(grid.length)),cell=4000/n;
   for(let i=0;i<grid.length;i++){
    const tcc=grid[i];if(!tcc||tcc>100)continue;
    const gx=tx*4000+(i%n)*cell-S.origin[0],
          gz=tz*4000+Math.floor(i/n)*cell-S.origin[1];
    if(Math.hypot(gx-ctx.pos.x,gz-ctx.pos.z)>2600)continue;
    // union-coverage math: raw crown area -ln(1-tcc), effective
    // rendered crown ~45 m2 after age scale (estimated, audited)
    const tf=Math.min(.92,tcc/100);
    let count=Math.round(-Math.log(1-tf)*cell*cell/45*eraF);
    count=Math.min(count,Math.round(cell*cell/20));
    for(let t2=0;t2<count;t2++){
     const seed=ctx.hashU(gx*3+t2*17,gz*3-t2*13);
     const seed2=ctx.hashU(gz*5-t2*7,gx*5+t2*11);
     const x=gx+seed*cell,z=gz+seed2*cell;
     if(inBuilding(x,z))continue;
     const birth=2026-Math.min(110,4+(-Math.log(1-seed*.999))*34);
     let age=year-birth;
     if(age>90)age=age%45; // replant generations, estimated
     const sc=ageScale(age);if(sc<=0)continue;
     trees.push([x,z,sc,seed])}}}
  // far canopy-mass surface (coverage reads beyond individual LOD)
  const massV=[],massC=[];const mc=new THREE.Color();
  for(const[k,tile]of Object.entries(S.canopy.tiles)){
   const[tx,tz]=k.split('_').map(Number);
   let grid=tile.grid||tile.grid_b64;
   if(typeof grid==='string'){const bin=atob(grid);grid=[...bin].map(c=>c.charCodeAt(0))}
   if(!grid)continue;const n=Math.round(Math.sqrt(grid.length)),cell=4000/n;
   for(let i=0;i<grid.length;i++){const tcc=grid[i];if(tcc<4||tcc>100)continue;
    const gx=tx*4000+(i%n)*cell-S.origin[0],gz=tz*4000+Math.floor(i/n)*cell-S.origin[1];
    const d=Math.hypot(gx-ctx.pos.x,gz-ctx.pos.z);
    if(d<2400||d>9000)continue;
    const y=ground(gx+cell/2,gz+cell/2)+7*eraF+2;
    massV.push(gx,y,gz,gx+cell,y,gz,gx+cell,y,gz+cell,gx,y,gz,gx+cell,y,gz+cell,gx,y,gz+cell);
    mc.setHSL(.29,.45,.16+tcc/100*.18);
    for(let k2=0;k2<6;k2++)massC.push(mc.r,mc.g,mc.b)}}
  if(massV.length)addMesh(meshFrom(massV,0,.82,massC));
  if(!trees.length)return;
  trees.sort((a,b)=>Math.hypot(a[0]-ctx.pos.x,a[1]-ctx.pos.z)-
   Math.hypot(b[0]-ctx.pos.x,b[1]-ctx.pos.z));
  const cap=Math.min(trees.length,70000);
  const inst=new THREE.InstancedMesh(new THREE.ConeGeometry(3.2,10,6),
   new THREE.MeshLambertMaterial({color:0xffffff}),cap);
  const M=new THREE.Matrix4(),col=new THREE.Color();
  for(let i=0;i<cap;i++){const[x,z,sc,seed]=trees[i];
   const s=sc*(0.8+seed*0.5);
   M.makeScale(s,s,s);M.setPosition(x,ground(x,z)+5*s,z);
   inst.setMatrixAt(i,M);
   col.setHSL(.29+seed*.06,.42,.22+seed*.14);inst.setColorAt(i,col)}
  inst.visible=ctx.treesOn();addMesh(inst);S.treeCount=cap}
 function buildTraffic(){
  S.vehicles=[];const year=ctx.year();if(year<1900)return;
  const roads=records('roads').filter(r=>r.p&&r.p.length>1&&
   !String(r.cls).startsWith('railway'));
  for(let i=0;i<Math.min(60,roads.length);i++){
   const rd=roads[Math.floor(ctx.hashU(i*31,year)*roads.length)];
   if(!rd)continue;const p=proj(rd.p);
   if(Math.hypot(p[0][0]-ctx.pos.x,p[0][1]-ctx.pos.z)>3000)continue;
   S.vehicles.push({p,seg:0,t:ctx.hashU(i,7),speed:6+ctx.hashU(i,9)*9,
    dir:ctx.hashU(i,11)>.5?1:-1})}
  if(!S.vehicles.length)return;
  S.vehMesh=new THREE.InstancedMesh(new THREE.BoxGeometry(1.8,1.4,4.2),
   new THREE.MeshLambertMaterial({color:0x8a4a3a}),S.vehicles.length);
  addMesh(S.vehMesh)}
 function trafficTick(dt){
  if(!S.active||!S.vehMesh)return;const M=new THREE.Matrix4(),
   q=new THREE.Quaternion(),e=new THREE.Euler(),one=new THREE.Vector3(1,1,1),
   pv=new THREE.Vector3();
  S.vehicles.forEach((v,i)=>{
   v.t+=v.dir*v.speed*dt/60;
   if(v.t>1||v.t<0){v.dir*=-1;v.t=Math.max(0,Math.min(1,v.t))}
   const total=v.p.length-1,f=v.t*total,seg=Math.min(total-1,Math.floor(f)),
    fr=f-seg,a=v.p[seg],b=v.p[seg+1];
   const x=a[0]+(b[0]-a[0])*fr,z=a[1]+(b[1]-a[1])*fr;
   e.set(0,Math.atan2(b[0]-a[0],b[1]-a[1]),0);q.setFromEuler(e);
   pv.set(x,ground(x,z)+.9,z);M.compose(pv,q,one);
   S.vehMesh.setMatrixAt(i,M)});
  S.vehMesh.instanceMatrix.needsUpdate=true}
 function mercX(lon){return lon*20037508.34/180}
 function mercY(lat){return Math.log(Math.tan((90+lat)*Math.PI/360))*20037508.34/Math.PI}
 const EPOCHS=[[1998,'Michigan_NAPP_1998'],[2005,'Michigan_NAIP_2005'],
  [2006,'Michigan_NAIP_2006'],[2009,'Michigan_NAIP_2009'],
  [2010,'Michigan_NAIP_2010'],[2012,'Michigan_NAIP_2012'],
  [2014,'Michigan_NAIP_2014']];
 function updateAerial(){
  const year=ctx.year();
  let epoch=null;for(const[ey,svc]of EPOCHS)if(year>=ey)epoch=[ey,svc];
  const want=ctx.aerialOn()&&(year>=2015||epoch);
  const gx=ctx.pos.x+S.origin[0],gz=ctx.pos.z+S.origin[1];
  const cx0=Math.floor(gx/2000),cz0=Math.floor(gz/2000);
  for(let cx=cx0-3;cx<=cx0+3;cx++)for(let cz=cz0-3;cz<=cz0+3;cz++){
   const key=cx+'_'+cz+(epoch&&year<2015?'@'+epoch[0]:'');
   const ccx=cx*2000+1000-S.origin[0],ccz=cz*2000+1000-S.origin[1];
   if(Math.hypot(ccx-ctx.pos.x,ccz-ctx.pos.z)>4200)continue;
   if(want&&!S.aerial.has(key)){
    const seg=48,geo=new THREE.PlaneGeometry(2000,2000,seg,seg);
    geo.rotateX(-Math.PI/2);const pa=geo.attributes.position;
    for(let i=0;i<pa.count;i++)
     pa.setY(i,ground(ccx+pa.getX(i),ccz+pa.getZ(i))+.18);
    geo.computeVertexNormals();
    const mat=new THREE.MeshLambertMaterial({color:0x8aa873});
    const mesh=new THREE.Mesh(geo,mat);mesh.position.set(ccx,0,ccz);
    S.group.add(mesh);S.aerial.set(key,mesh);
    const[latN,lonW]=tmInverse(cx*2000,cz*2000);
    const[latS,lonE]=tmInverse(cx*2000+2000,cz*2000+2000);
    const bbox=[mercX(lonW),mercY(latS),mercX(lonE),mercY(latN)]
     .map(v=>v.toFixed(1)).join(',');
    const url=(year>=2015?
     'https://basemap.nationalmap.gov/arcgis/rest/services/USGSImageryOnly/MapServer/export?bbox='+bbox+'&bboxSR=3857&imageSR=3857&size=1024,1024&format=jpg&f=image':
     'https://imagery.michigan.gov/server/rest/services/'+epoch[1]+
     '/ImageServer/exportImage?bbox='+bbox+'&bboxSR=3857&imageSR=3857&size=512,512&format=jpg&f=image');
    texLoader.load(url,t=>{t.colorSpace=THREE.SRGBColorSpace;
     mat.map=t;mat.color.setHex(0xffffff);mat.needsUpdate=true},
     undefined,()=>{})}}
  for(const[key,mesh]of[...S.aerial]){
   const[cx,cz]=key.split('@')[0].split('_').map(Number);
   const ccx=cx*2000+1000-S.origin[0],ccz=cz*2000+1000-S.origin[1];
   const cur=year>=2015?!key.includes('@'):key.endsWith('@'+(epoch?epoch[0]:''));
   if(!want||!cur||Math.hypot(ccx-ctx.pos.x,ccz-ctx.pos.z)>6000){
    S.group.remove(mesh);if(mesh.material.map)mesh.material.map.dispose();
    mesh.geometry.dispose();mesh.material.dispose();S.aerial.delete(key)}}}
 function updateStatus(){
  if(!S.active||!S.manifest)return;
  const c=S.manifest.counts||{};
  $('status').textContent=
   'County bands (30 counties: '+BAND_COUNTIES.join(', ')+
   '): '+(c.buildings||0).toLocaleString()+' buildings · '+
   (c.roads||0).toLocaleString()+' roads/rail · '+
   (c.water||0).toLocaleString()+' water · '+
   (c.addresses||0).toLocaleString()+' addresses + '+
   (c.address_ranges||0).toLocaleString()+' TIGER ranges · '+
   S.landmarks.length+' landmarks · canopy matched to satellite TCC '+
   '(estimated, aging with era) · water at per-body elevation · '+
   S.nearBuildings.toLocaleString()+' buildings loaded here';
  $('perf').textContent=S.nearBuildings.toLocaleString()+' buildings loaded here';
  if(S.weather&&S.weather.stations){
   const[la,lo]=latLon();let best=null,bd=1e18;
   for(const st of S.weather.stations){
    const d=Math.hypot(+st.lat-la,+st.lon-lo);if(d<bd){bd=d;best=st}}
   if(best){const yr=String(ctx.year());
    const rec=best.years&&best.years[yr];
    const tmax=rec&&rec[0]&&rec[0][181]!=null?rec[0][181]/10:null;
    $('status').textContent+=' · weather '+best.name+' GHCN documented '+
     best.span.start+'–'+best.span.end+
     (tmax!=null?(' · '+yr+' Jul 1 high '+tmax+'°C recorded')
                :' · no '+yr+' record (estimated fallback labelled)')}}}
 async function refresh(force){
  if(!S.active||S.busy)return;
  // floating-origin rebase when walking far from origin
  if(Math.hypot(ctx.pos.x,ctx.pos.z)>9000){
   const sx=Math.round(ctx.pos.x/4000)*4000,sz=Math.round(ctx.pos.z/4000)*4000;
   S.origin[0]+=sx;S.origin[1]+=sz;ctx.pos.x-=sx;ctx.pos.z-=sz;
   for(const[,mesh]of S.aerial){S.group.remove(mesh);
    if(mesh.material.map)mesh.material.map.dispose();
    mesh.geometry.dispose();mesh.material.dispose()}
   S.aerial.clear();force=true}
  if(!force&&S.buildAt&&Math.hypot(ctx.pos.x-S.buildAt.x,ctx.pos.z-S.buildAt.z)<1400){
   updateAerial();return}
  S.busy=true;
  try{await ensureTiles();build();updateAerial()}
  finally{S.busy=false}}
 async function enter(lat,lon,label){
  await loadManifest();
  const[x,z]=tmForward(lat,lon);
  S.origin=[Math.round(x/4000)*4000,Math.round(z/4000)*4000];
  S.active=true;S.group.visible=true;
  ctx.pos.set(x-S.origin[0],0,z-S.origin[1]);
  await refresh(true);
  ctx.pos.y=ground(ctx.pos.x,ctx.pos.z)+(ctx.fly()?120:2);
  if(label)ctx.setNear(label);
  updateStatus()}
 function exit(){S.active=false;S.group.visible=false}

 // Address search normalization (the maintainer 2026-12-30: all addresses
 // searchable): abbreviation/directional/ZIP variants match.
 const ADDR_CANON={st:'street',str:'street',rd:'road',ave:'avenue',av:'avenue',
  dr:'drive',ln:'lane',ct:'court',blvd:'boulevard',hwy:'highway',
  pkwy:'parkway',sq:'square',ter:'terrace',cir:'circle',trl:'trail',
  pl:'place',n:'north',s:'south',e:'east',w:'west',ne:'northeast',
  nw:'northwest',se:'southeast',sw:'southwest',mi:'michigan',
  pobox:'box',rr:'route',hc:'route'};
 function addrTokens(t){return String(t||'').toLowerCase()
  .replace(/p\.?\s*o\.?\s*box/g,' box ').replace(/[^a-z0-9]+/g,' ')
  .split(/\s+/).filter(Boolean).map(w=>ADDR_CANON[w]||w)}
 function addrMatch(qTokens,recTokens){
  return qTokens.every(t=>recTokens.some(r=>r===t||r.startsWith(t)))}
 function rangeHit(q){
  const m=q.match(/^(\d+)\s+(.+)$/);if(!m)return null;
  const num=+m[1];
  let tokens=addrTokens(m[2]).filter(t=>t!=='michigan');
  const zip=tokens.find(t=>/^\d{5}$/.test(t));
  tokens=tokens.filter(t=>!/^\d{5}(-\d{4})?$/.test(t));
  if(!tokens.length)return null;
  for(const rg of S.ranges){
   const nameT=rg._nt||(rg._nt=addrTokens(rg.name));
   const streetT=tokens.filter(t=>nameT.includes(t));
   // city tokens allowed only when ZIP pins the range; else all
   // query tokens must be street-name tokens
   if(zip){if(rg.zip_l!==zip&&rg.zip_r!==zip)continue;
    if(!streetT.length)continue}
   else if(!tokens.every(t=>nameT.includes(t)))continue;
   for(const side of['l','r']){const r=rg[side];if(!r)continue;
    const lo=Math.min(r[0],r[1]),hi=Math.max(r[0],r[1]);
    if(num<lo||num>hi)continue;
    const par=rg.parity?rg.parity[side==='l'?0:1]:(side==='l'?rg.parity_l:rg.parity_r);
    if(par==='E'&&num%2!==0)continue;if(par==='O'&&num%2===0)continue;
    const f=r[1]===r[0]?0:(num-r[0])/(r[1]-r[0]);
    const pts=rg.p.map(q2=>local(q2[1],q2[0]));
    let total=0;const segs=[];
    for(let i=0;i<pts.length-1;i++){const L=Math.hypot(pts[i+1][0]-pts[i][0],pts[i+1][1]-pts[i][1]);segs.push(L);total+=L}
    let want=f*total,x=pts[0][0],z=pts[0][1];
    for(let i=0;i<segs.length;i++){
     if(want<=segs[i]){const fr=segs[i]?want/segs[i]:0;
      x=pts[i][0]+(pts[i+1][0]-pts[i][0])*fr;
      z=pts[i][1]+(pts[i+1][1]-pts[i][1])*fr;break}
     want-=segs[i];x=pts[i+1][0];z=pts[i+1][1]}
    return{label:num+' '+rg.name,sub:'estimated position — Census TIGER address range, county bands',band:true,x,z,latLon:tmInverse(x+S.origin[0],z+S.origin[1])}}}
  return null}
 let searchLoading=null;
 function loadSearch(){if(S.searchReady||searchLoading)return searchLoading;
  searchLoading=Promise.all(BAND_DIRS.map(async b=>{
   const[addr,pl,rg,poi]=await Promise.allSettled([
    j('data/bands/'+b+'/addresses.json'),j('data/bands/'+b+'/places.json'),
    j('data/bands/'+b+'/address_ranges.json'),
    j('data/bands/'+b+'/pois-index.json')]);
   if(addr.status==='fulfilled')S.addresses.push(...addr.value);
   if(pl.status==='fulfilled')S.places.push(...pl.value);
   if(rg.status==='fulfilled')S.ranges.push(...rg.value);
   if(poi.status==='fulfilled')S.pois.push(...poi.value)}))
   .then(()=>{S.searchReady=true;updateStatus()});
  return searchLoading}
 function searchHits(q){loadSearch();
  const hits=[];
  for(const[n,c]of Object.entries(BAND_TOWNS))
   if(n.toLowerCase().includes(q))
    hits.push({label:n,sub:'town · county bands',band:true,lat:c[0],lon:c[1]});
  for(const lm of S.landmarks)if(lm.name.toLowerCase().includes(q))
   hits.push({label:lm.name,band:true,lat:lm.lat,lon:lm.lon,
    sub:'landmark · '+lm.town+' · '+(lm.year_from?(lm.confidence==='bracketed'?'standing by ':'from ')+lm.year_from:'year not documented')+' · '+lm.confidence,
    note:lm.basis});
  for(const l of S.labels)if((l.title||'').toLowerCase().includes(q))
   hits.push({label:l.title,band:true,lat:l.lat,lon:l.lon,
    sub:'exhibit label · '+l.category+' · '+l.confidence,note:l.text});
  for(const p of S.pois)if((p.name||'').toLowerCase().includes(q))
   hits.push({label:p.name,sub:(p.kind||'place')+' · county bands',band:true,lat:p.lat,lon:p.lon});
  for(const p of S.places)if((p.n||p.name||'').toLowerCase().includes(q))
   hits.push({label:p.n||p.name,sub:'place · county bands',band:true,lat:p.lat,lon:p.lon});
  const qT=addrTokens(q);
  for(const a of S.addresses){
   const rT=a._nt||(a._nt=addrTokens(a.a));
   if(addrMatch(qT,rT))hits.push({label:a.a,sub:'address · county bands',
    band:true,lat:a.lat,lon:a.lon,
    score:(rT[0]===qT[0]?100:0)+qT.length*10-rT.length})}
  const rh=rangeHit(q);if(rh)hits.push(rh);
  hits.sort((x,y)=>(y.score||0)-(x.score||0));
  return hits.slice(0,30)}
 return{enter,exit,refresh,ground,latLon,searchHits,loadManifest,loadSearch,
  searchReady:()=>S.searchReady,
  active:()=>S.active,setGhosts:v=>{S.ghosts=v;refresh(true)},toggleGhosts:()=>{S.ghosts=!S.ghosts;refresh(true);return S.ghosts},
  eraChanged:()=>{if(S.active)refresh(true)},
  tick:dt=>trafficTick(dt),
  towns:BAND_TOWNS,counties:BAND_COUNTIES,
  status:()=>({nearBuildings:S.nearBuildings,trees:S.treeCount||0,
   manifest:S.manifest})};
}
