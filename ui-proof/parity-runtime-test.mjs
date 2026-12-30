// DOM-stub runtime proof for site/parity.js (no renderer; logic + wiring)
import fs from 'fs';
let src=fs.readFileSync('site/parity.js','utf8');
src=src.replace("import * as THREE from 'three';",
 "import * as THREE from '../site/vendor/three.module.js';");
fs.writeFileSync('/tmp/parity-test-module.mjs',src);
class El{constructor(tag){this.tagName=tag;this.children=[];this.style={};this.dataset={};
 this.classList={add(){},remove(){},toggle(){}};this._html='';this.textContent='';this.value='';this.checked=false}
 set innerHTML(v){this._html=v;
  for(const m of v.matchAll(/id="([^"]+)"/g))registry[m[1]]=new El('div')}
 get innerHTML(){return this._html}
 appendChild(c){this.children.push(c);return c}
 insertBefore(c){this.children.push(c);return c}
 querySelector(){return new El('div')} remove(){}}
const registry={};
for(const id of ['sliders','status'])registry[id]=new El('div');
global.document={createElement:t=>new El(t),getElementById:id=>registry[id]||(registry[id]=new El('div')),
 body:new El('body')};
global.window={};
global.fetch=async u=>{const path='site/'+u;
 if(!fs.existsSync(path))return{ok:false,status:404,json:async()=>({})};
 return{ok:true,json:async()=>JSON.parse(fs.readFileSync(path,'utf8'))}};
const THREE=await import('../site/vendor/three.module.js');
const {initParity}=await import('/tmp/parity-test-module.mjs');
const scene=new THREE.Scene();
const roads=[];for(let i=0;i<40;i++)roads.push({cls:i%5?'residential':'primary',name:'Test St',
 p:[[-2000+i*90,-1500],[-2000+i*90,1500]],src_id:'way/'+i});
roads.push({cls:'railway:rail',name:'Test Rail',p:[[-2500,300],[2500,300]],src_id:'way/rail'});
const buildings=[];for(let i=0;i<300;i++)buildings.push({p:[[i*7-1000,200],[i*7-990,200],[i*7-990,212],[i*7-1000,212]],h:6,year:null});
const ctx={scene,sun:new THREE.DirectionalLight(),pos:new THREE.Vector3(0,50,0),
 groundHeight:()=>40,hashU:(x,z)=>{let h=Math.imul(Math.round(x*10),374761393)^Math.imul(Math.round(z*10),668265263);h=Math.imul(h^(h>>>13),1274126177);return((h^(h>>>16))>>>0)/4294967296},
 eraShare:y=>y>=2026?1:y<=1830?0:0.5,stockVisible:(x,z,y)=>ctx.hashU(x,z)<ctx.eraShare(y),
 year:()=>2026,region:()=>'mi',tod:()=>10,roads:()=>roads,buildings:()=>buildings,
 landmarks:()=>[{name:'Test Hall',x:60,z:60,h:9,year_from:1900,confidence:'documented',town:'Delton'}],
 water:()=>[{p:[[-400,800],[400,800],[400,1600],[-400,1600]]}],
 pois:()=>[{kind:'amenity:school',x:100,z:100},{kind:'amenity:place_of_worship',x:200,z:0}],
 places:()=>[{n:'Delton',x:0,z:0,population:'3000'}],
 terrain:()=>({material:{color:new THREE.Color(0x6f9a52)}}),
 keys:()=>({}),fly:()=>false,yaw:()=>0,setYaw(){},teleport(){},setYear(){},pad:()=>null};
const par=initParity(ctx);
await new Promise(r=>setTimeout(r,300));
for(let i=0;i<30;i++)par.tick(0.016);
let st=par.state();console.log('state',JSON.stringify(st));
const assert=(c,m)=>{console.log(c?'OK  ':'FAIL',m);if(!c)process.exitCode=1};
assert(st.signage===13933,'signage loaded 13933');
assert(st.wx&&st.wx.tier,'weather resolved tier='+st.wx.tier+' '+st.wx.label);
assert(st.vehicles>0&&st.peds>0,'traffic spawned v='+st.vehicles+' p='+st.peds);
assert(st.trains>0,'trains spawned '+st.trains);
par.key('KeyG');st=par.state();assert(st.ghosts,'ghosts toggle on count='+st.ghostCount);
par.key('KeyI');st=par.state();assert(st.interior,'interior entered');
par.key('KeyI');assert(!par.state().interior,'interior exited');
console.log('RESULT:',process.exitCode?'FAIL':'ALL OK');
