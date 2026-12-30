// Band engine tests: TM frame roundtrip + scale, canopy/water wiring.
import fs from 'fs';
const src=fs.readFileSync(new URL('../site/bands.js',import.meta.url),'utf8');
const idx=fs.readFileSync(new URL('../site/index.html',import.meta.url),'utf8');
let fails=0;const check=(c,m)=>{console.log((c?'OK  ':'FAIL'),m);if(!c)fails++};
// extract TM pure section
const tm=src.slice(src.indexOf('const A=6378137'),src.indexOf('const ERA_FOREST'))
 .replace(/export /g,'');
const {tmForward,tmInverse}=new Function(tm+';return{tmForward,tmInverse}')();
for(const[name,lat,lon]of[['Ann Arbor',42.2808,-83.743],['Monroe',41.9164,-83.3977],
 ['Benton Harbor',42.1165,-86.4542],['Coldwater',41.9409,-85.0005],
 ['Adrian',41.8975,-84.0372],['South Haven',42.4039,-86.2736],
 ['Detroit',42.3314,-83.0458],['Grand Rapids',42.9634,-85.6681],
 ['Lansing',42.7325,-84.5555],['Port Huron',42.9745,-82.4556],
 ['Holland',42.7875,-86.1089],['Flint',43.0125,-83.6875]]){
 const[x,z]=tmForward(lat,lon),[la,lo]=tmInverse(x,z);
 const err=Math.hypot((la-lat)*111000,(lo-lon)*82000);
 check(err<0.01,name+' TM roundtrip err '+err.toFixed(4)+' m');
}
// 1:1 scale: 0.01 deg lon at 42N ~828.5 m true; TM x-distance within 0.2%
const a=tmForward(42,-85),b=tmForward(42,-84.99);
const d=Math.hypot(b[0]-a[0],b[1]-a[1]);
check(Math.abs(d-828.5)/828.5<0.002,'TM east-west scale 0.01deg='+d.toFixed(1)+'m');
const c=tmForward(42,-85),e=tmForward(42.01,-85);
const dn=Math.hypot(e[0]-c[0],e[1]-c[1]);
check(Math.abs(dn-1110.7)/1110.7<0.002,'TM north-south scale 0.01deg='+dn.toFixed(1)+'m');
check(src.includes('BAND_COUNTIES')&&src.includes("'Wayne'")&&
 src.includes("'St Clair'")&&src.includes("'Muskegon'")&&
 src.includes("'Genesee'")&&!src.includes("'Mecosta'")&&
 src.includes("'band3'"),'30-county cap in band module (no county 31)');
check(idx.includes('bands.js')&&idx.includes("region==='band'"),
 'band region wired in index');
check(idx.includes('elev_m-260')&&idx.includes('elev_profile'),
 'detail water per-body elevation renderer');
check(idx.includes('canopyGrid')&&idx.includes('treeAgeScale')&&idx.includes('eraForest'),
 'detail canopy coverage + aging renderer');
check(src.includes('-Math.log(1-tf)*cell*cell/45')&&src.includes('ageScale'),
 'band canopy scatter + aging');
check(src.includes('ground(ccx+pa.getX(i)')&&src.includes('seg=48'),
 'band aerial draped ~42m to DEM');
console.log(fails?('FAILURES '+fails):'ALL OK');
process.exit(fails?1:0);
