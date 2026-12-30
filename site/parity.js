// Michigan Time Machine — Port Huron feature-parity systems.
// Systems parity, not bespoke-content parity: Port Huron is the
// flagship and keeps the specific love; Michigan regions get the same
// capabilities on Michigan data. Honesty: measured OSM signage nodes,
// documented NOAA GHCN daily weather where records exist, estimated
// fallback labelled; ghosts/interiors/traffic residents are labelled
// estimates/archetypes/fictional aggregate, never evidence. Sound is
// 100% procedural WebAudio, off by default, no autoplay (kiosk-safe).
import * as THREE from 'three';

const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const lerp=(a,b,t)=>a+(b-a)*t;
function el(tag,html){const e=document.createElement(tag);if(html!=null)e.innerHTML=html;return e}

export function initParity(ctx){
 const S={signageOn:true,signage:null,signGroup:null,signAt:null,
  weatherOn:true,weatherMode:'auto',month:new Date().getMonth()+1,
  day:new Date().getDate(),weatherData:null,weatherNote:'',precip:null,
  soundOn:false,audio:null,trafficOn:true,density:0.5,vehicles:[],peds:[],
  vehBody:null,vehCab:null,pedMesh:null,trafficAt:null,drive:null,
  ghostsOn:false,ghostMesh:null,interior:null,heroes:null,heroData:null,
  trains:[],trainMesh:null,boat:null,swimming:false,dressGroup:null,
  dressAt:null,photoData:null,photoPanel:null,lastTick:0,eraYear:ctx.year(),
  residentsNote:''};
 const group=new THREE.Group();ctx.scene.add(group);
 const prompt=el('div');prompt.id='parityprompt';
 prompt.style.cssText='position:fixed;left:50%;bottom:96px;transform:translateX(-50%);z-index:9;'+
  'background:rgba(10,18,28,.88);color:#eaf4fb;padding:8px 14px;border-radius:10px;'+
  'font-size:14px;display:none;pointer-events:none;text-align:center;max-width:92vw';
 document.body.appendChild(prompt);
 let promptTimer=0;
 function say(t,hold){prompt.textContent=t;prompt.style.display=t?'block':'none';
  clearTimeout(promptTimer);if(t&&hold!==0)promptTimer=setTimeout(()=>prompt.style.display='none',hold||4200)}

 // ---------- UI section (controls appear as systems prove ready) ----------
 const sliders=document.getElementById('sliders');
 const box=el('details');box.id='paritybox';box.open=true;
 box.appendChild(el('summary','<b>Parity systems</b> (Port Huron capabilities, Michigan data)'));
 const body=el('div');box.appendChild(body);
 const statusEl=document.getElementById('status');
 sliders.insertBefore(box,statusEl);
 function row(html){const l=el('label',html);body.appendChild(l);return l}
 function note(html){const d=el('div',html);d.style.opacity='.82';body.appendChild(d);return d}
 const signRow=row('<span><input type="checkbox" id="parSign" checked> Street signage &amp; lights</span><b>measured</b>');
 const signNote=note('Loading measured OpenStreetMap signage nodes…');
 const wxRow=row('<span><input type="checkbox" id="parWx" checked> Weather &amp; seasons</span><b id="parWxTier">…</b>');
 const wxCtl=el('div');
 wxCtl.innerHTML='<label><span>Month</span><input type="range" id="parMonth" min="1" max="12" step="1" value="'+S.month+'"></label>'+
  '<label><span>Day</span><input type="range" id="parDay" min="1" max="31" step="1" value="'+S.day+'"></label>'+
  '<label><span>Mode</span><select id="parWxMode"><option value="auto">Auto (real daily record)</option>'+
  '<option value="clear">Clear</option><option value="cloud">Cloud</option><option value="rain">Rain</option>'+
  '<option value="snow">Snow</option><option value="fog">Fog</option></select></label>';
 body.appendChild(wxCtl);
 const wxNote=note('Loading NOAA GHCN daily records…');
 const soundRow=row('<span><button id="parSound" type="button">Sound: off</button> procedural soundscape</span><b>no samples</b>');
 const trafRow=row('<span><input type="checkbox" id="parTraf" checked> Traffic &amp; people</span><b>E drive</b>');
 const densRow=row('<span>Density</span><input type="range" id="parDensity" min="0" max="1" step="0.05" value="0.5">');
 const trafNote=note('Era traffic + fictional aggregate residents near you (no real persons).');
 const ghostRow=row('<span><input type="checkbox" id="parGhost"> Demolished / not-yet-built ghosts</span><b>G</b>');
 const ghostNote=note('Translucent estimated stock only — a labelled estimate, not evidence of a demolished building.');
 const actRow=el('div');actRow.style.cssText='display:flex;gap:6px;flex-wrap:wrap;margin-top:6px';
 actRow.innerHTML='<button id="parDrive" type="button">Drive nearest vehicle (E)</button>'+
  '<button id="parEnter" type="button">Enter building (I)</button>'+
  '<button id="parBoat" type="button">Boat / swim</button>';
 body.appendChild(actRow);
 const photoNote=note('Then-and-now photo spots: checking rights-cleared items…');
 const heroNote=note('Hero-landmark system: loading placement manifest…');
 const transitNote=note('Transit: bus stops render from measured signage; rail trains run on mapped lines.');
 const $=id=>document.getElementById(id);
 $('parSign').onchange=e=>{S.signageOn=e.target.checked;rebuildSignage(true)};
 $('parWx').onchange=e=>{S.weatherOn=e.target.checked;applyWeather(true)};
 $('parMonth').oninput=e=>{S.month=+e.target.value;applyWeather(true)};
 $('parDay').oninput=e=>{S.day=+e.target.value;applyWeather(true)};
 $('parWxMode').onchange=e=>{S.weatherMode=e.target.value;applyWeather(true)};
 $('parSound').onclick=()=>toggleSound();
 $('parTraf').onchange=e=>{S.trafficOn=e.target.checked;S.trafficAt=null;updateTrafficVisibility()};
 $('parDensity').oninput=e=>{S.density=+e.target.value;S.trafficAt=null};
 $('parGhost').onchange=e=>setGhosts(e.target.checked);
 $('parDrive').onclick=()=>toggleDrive();
 $('parEnter').onclick=()=>toggleInterior();
 $('parBoat').onclick=()=>toggleBoat();

 // ---------- 1. Signage / lights (measured OSM nodes) ----------
 // Era gates estimated (PH pattern): signals 1930+, stop signs 1925+,
 // marked crossings 1950+, bus stops 1940+, street lamps 1900+,
 // level crossings with rail era, water towers/fountains 1880+.
 const SIGN_ERA=[1930,1925,1846,1950,1940,1900,1880,1880];
 fetch('data/signage.json').then(r=>r.json()).then(d=>{
  S.signage=d;const c=d.counts;
  signNote.textContent=d.total.toLocaleString()+' measured nodes: '+c['highway=traffic_signals']+
   ' signals, '+c['highway=stop']+' stop, '+c['highway=crossing'].toLocaleString()+
   ' crossings, '+c['highway=street_lamp']+' lamps, '+c['highway=bus_stop']+
   ' bus stops, '+c['railway=level_crossing']+' level crossings, '+
   c['man_made=water_tower']+' water towers (OSM, era gates estimated).';
  rebuildSignage(true);
 }).catch(()=>{signNote.textContent='Signage data failed to load — system off, honestly.';
  $('parSign').checked=false;$('parSign').disabled=true;S.signageOn=false});
 function instanced(geo,color,list,place){
  if(!list.length)return null;
  const m=new THREE.InstancedMesh(geo,new THREE.MeshLambertMaterial({color}),list.length);
  const M=new THREE.Matrix4(),q=new THREE.Quaternion(),e=new THREE.Euler(),
   sc=new THREE.Vector3(1,1,1),pv=new THREE.Vector3();
  list.forEach((n,i)=>{place(n,pv,e,sc);q.setFromEuler(e);M.compose(pv,q,sc);m.setMatrixAt(i,M)});
  m.instanceMatrix.needsUpdate=true;return m}
 function rebuildSignage(force){
  if(S.signGroup){group.remove(S.signGroup);
   S.signGroup.traverse(o=>{if(o.geometry)o.geometry.dispose();
    if(o.material)o.material.dispose()});S.signGroup=null}
  S.signAt={x:ctx.pos.x,z:ctx.pos.z};
  if(!S.signageOn||!S.signage||ctx.region()!=='mi')return;
  const year=ctx.year(),R=2600,near=[[],[],[],[],[],[],[],[]];
  for(const n of S.signage.nodes){
   if(year<SIGN_ERA[n[2]])continue;
   if(Math.hypot(n[0]-ctx.pos.x,n[1]-ctx.pos.z)<R)near[n[2]].push(n)}
  const g=new THREE.Group();const gh=(x,z)=>ctx.groundHeight(x,z);
  const add=m=>{if(m)g.add(m)};
  // poles for signals/stop/bus/lamp/level-crossing
  const poleKinds=[0,1,4,5,2],poles=[];
  for(const k of poleKinds)poles.push(...near[k]);
  add(instanced(new THREE.CylinderGeometry(0.09,0.09,1,5),0x3c4248,poles,
   (n,pv,e,sc)=>{const h=n[2]===0?5.2:n[2]===5?6.5:3.1;
    pv.set(n[0],gh(n[0],n[1])+h/2,n[1]);e.set(0,0,0);sc.set(1,h,1)}));
  // signal heads (dark box) + lamps glow spheres (brighter at night via material color set in tick)
  add(instanced(new THREE.BoxGeometry(0.42,1.05,0.42),0x1c1f22,near[0],
   (n,pv,e,sc)=>{pv.set(n[0],gh(n[0],n[1])+4.7,n[1]);e.set(0,ctx.hashU(n[0],n[1])*3.14,0);sc.set(1,1,1)}));
  S.lampMesh=instanced(new THREE.SphereGeometry(0.34,8,6),0xffd98a,near[5],
   (n,pv,e,sc)=>{pv.set(n[0],gh(n[0],n[1])+6.5,n[1]);e.set(0,0,0);sc.set(1,1,1)});
  add(S.lampMesh);
  // stop signs: red octagon-ish disc
  add(instanced(new THREE.CylinderGeometry(0.46,0.46,0.06,8),0xb3231b,near[1],
   (n,pv,e,sc)=>{pv.set(n[0],gh(n[0],n[1])+2.7,n[1]);
    e.set(Math.PI/2,0,ctx.hashU(n[0],n[1])*3.14);sc.set(1,1,1)}));
  // crossings: pale ground discs (marked crossing, estimated era)
  add(instanced(new THREE.CylinderGeometry(1.5,1.5,0.08,10),0xd8d8ce,near[3],
   (n,pv,e,sc)=>{pv.set(n[0],gh(n[0],n[1])+0.42,n[1]);e.set(0,0,0);sc.set(1,1,1)}));
  // bus stop signs
  add(instanced(new THREE.BoxGeometry(0.7,0.9,0.08),0x1f5fa8,near[4],
   (n,pv,e,sc)=>{pv.set(n[0],gh(n[0],n[1])+2.6,n[1]);
    e.set(0,ctx.hashU(n[1],n[0])*3.14,0);sc.set(1,1,1)}));
  // level crossing crossbucks
  add(instanced(new THREE.BoxGeometry(1.7,0.28,0.08),0xf2f2ea,near[2],
   (n,pv,e,sc)=>{pv.set(n[0],gh(n[0],n[1])+3.4,n[1]);
    e.set(0,ctx.hashU(n[0],n[1])*3.14,0.6);sc.set(1,1,1)}));
  add(instanced(new THREE.BoxGeometry(1.7,0.28,0.08),0xf2f2ea,near[2],
   (n,pv,e,sc)=>{pv.set(n[0],gh(n[0],n[1])+3.4,n[1]);
    e.set(0,ctx.hashU(n[0],n[1])*3.14,-0.6);sc.set(1,1,1)}));
  // water towers: tank + legs
  add(instanced(new THREE.CylinderGeometry(6,6,7,12),0x9fb4c0,near[6],
   (n,pv,e,sc)=>{pv.set(n[0],gh(n[0],n[1])+24,n[1]);e.set(0,0,0);sc.set(1,1,1)}));
  add(instanced(new THREE.CylinderGeometry(0.5,0.5,21,6),0x6b7a84,near[6],
   (n,pv,e,sc)=>{pv.set(n[0],gh(n[0],n[1])+10.5,n[1]);e.set(0,0,0);sc.set(1,1,1)}));
  // fountains
  add(instanced(new THREE.CylinderGeometry(2.6,3,0.9,12),0x7fa8bd,near[7],
   (n,pv,e,sc)=>{pv.set(n[0],gh(n[0],n[1])+0.6,n[1]);e.set(0,0,0);sc.set(1,1,1)}));
  S.signCounts=near.map(a=>a.length);
  S.signGroup=g;group.add(g);
 }

 // ---------- 2. Weather & seasons (real GHCN daily + estimated fallback) ----------
 const NORMALS=[[-3.5,.42],[-2.2,.38],[2.4,.40],[8.9,.42],[14.8,.44],[19.9,.42],
  [22.4,.40],[21.6,.42],[17.5,.40],[11.4,.42],[4.8,.46],[-1.2,.46]]; // [tmeanC, precipProb] est.
 fetch('data/weather.json').then(r=>{if(!r.ok)throw new Error(r.status);return r.json()})
 .then(d=>{S.weatherData=d;
  const st=(d.stations||[]).map(s=>s.id+' '+s.name+' '+((s.span&&s.span.start)||'')+'..'+((s.span&&s.span.end)||'')).join('; ');
  wxNote.textContent='NOAA GHCN-Daily documented records: '+st+
   '. Dates with no record use labelled estimated climate fallback — never blended.';
  applyWeather(true);
 }).catch(()=>{wxNote.textContent='GHCN daily pack not loaded — weather runs on labelled estimated climate fallback only.';
  applyWeather(true)});
 function stationDay(st,y,m,d){
  if(!st)return null;const key=y+'-'+String(m).padStart(2,'0')+'-'+String(d).padStart(2,'0');
  if(st.days&&st.days[key])return st.days[key];
  if(st.years&&st.years[y]){const doy=Math.floor((Date.UTC(y,m-1,d)-Date.UTC(y,0,0))/864e5)-1;
   const yr=st.years[y];
   if(Array.isArray(yr[0])){ // packed [field][doy], scaled ints (weather pack)
    const scales=(S.weatherData&&S.weatherData.scales)||[10,10,10,1,1];
    const v=yr.map((f,i)=>f&&f[doy]!=null?f[doy]/scales[i]:null);
    return v.some(x=>x!=null)?v:null}
   return yr[doy]||null}
  if(st.series&&st.series.start){const i=Math.floor((Date.UTC(y,m-1,d)-
   Date.parse(st.series.start))/864e5);return st.series.values[i]||null}
  return null}
 function weatherFor(){
  const year=ctx.year();
  if(S.weatherMode!=='auto'){
   const presets={clear:{cloud:0.05,prcp:0,snow:0,fog:0,tmean:NORMALS[S.month-1][0]},
    cloud:{cloud:0.8,prcp:0,snow:0,fog:0.1,tmean:NORMALS[S.month-1][0]},
    rain:{cloud:0.95,prcp:8,snow:0,fog:0.25,tmean:Math.max(3,NORMALS[S.month-1][0])},
    snow:{cloud:0.9,prcp:4,snow:60,fog:0.2,tmean:-3},
    fog:{cloud:0.7,prcp:0,snow:0,fog:0.9,tmean:NORMALS[S.month-1][0]}};
   return {...presets[S.weatherMode],tier:'preset (your choice, not a record)',
    label:S.weatherMode+' preset'}}
  // nearest anchor station with a record that day
  let best=null;
  if(S.weatherData&&S.weatherData.stations){
   const lat=42.465-ctx.pos.z/111082.29,lon=-85.46+ctx.pos.x/82244.91;
   const sorted=[...S.weatherData.stations].sort((a,b)=>
    Math.hypot(a.lat-lat,a.lon-lon)-Math.hypot(b.lat-lat,b.lon-lon));
   for(const st of sorted){const v=stationDay(st,year,S.month,S.day);
    if(v&&v.some(x=>x!=null)){best={st,v};break}}}
  if(best){const[tmax,tmin,prcp,snow,snwd]=best.v;
   const tmean=(tmax!=null&&tmin!=null)?(tmax+tmin)/2:(tmax??tmin??NORMALS[S.month-1][0]);
   return {cloud:prcp>0?0.92:0.35,prcp:prcp||0,snow:snow||0,snwd:snwd||0,
    fog:prcp>15?0.4:0,tmean,tier:'documented',
    label:best.st.name+' '+best.st.id+' '+year+'-'+S.month+'-'+S.day+
     ': '+(tmax!=null?Math.round(tmax)+'°C max':'')+(tmin!=null?' / '+Math.round(tmin)+'°C min':'')+
     (prcp?' · '+prcp+' mm precip':'')+(snow?' · '+snow+' mm snow':'')+
     (snwd?' · snow depth '+snwd+' mm':'')}}
  const[norm,pp]=NORMALS[S.month-1];
  const h=ctx.hashU(year*12+S.month,S.day*31+S.month);
  const wet=h<pp,tmean=norm+(h-0.5)*9;
  return {cloud:wet?0.9:0.3,prcp:wet?2+h*9:0,snow:wet&&tmean<1?30:0,
   fog:h>0.93?0.7:0,tmean,tier:'estimated',
   label:'estimated climate fallback (no GHCN record for '+year+'-'+S.month+'-'+S.day+' at anchor stations)'};
 }
 function applyWeather(force){
  const w=weatherFor();S.wx=w;
  $('parWxTier').textContent=w.tier;
  if(S.weatherOn)wxNote.dataset.cur=w.label;
  // precipitation particles around camera
  if(S.precip){group.remove(S.precip);S.precip.geometry.dispose();
   S.precip.material.dispose();S.precip=null}
  const wet=S.weatherOn&&w.prcp>0.2&&ctx.region()==='mi';
  if(wet){const N=w.snow>0?900:1400,posArr=new Float32Array(N*3);
   for(let i=0;i<N;i++){posArr[i*3]=(Math.random()-0.5)*160;
    posArr[i*3+1]=Math.random()*70;posArr[i*3+2]=(Math.random()-0.5)*160}
   const g=new THREE.BufferGeometry();
   g.setAttribute('position',new THREE.BufferAttribute(posArr,3));
   S.precip=new THREE.Points(g,new THREE.PointsMaterial({
    color:w.snow>0?0xffffff:0x9fc4e0,size:w.snow>0?0.55:0.32,transparent:true,opacity:0.85}));
   S.precip.position.copy(ctx.pos);group.add(S.precip)}
  // snow cover / season ground tint via terrain material
  const terr=ctx.terrain();
  if(terr&&terr.material){
   const winter=[12,1,2].includes(S.month),fall=[9,10,11].includes(S.month);
   let c=new THREE.Color(0x6f9a52);
   if(S.weatherOn&&((w.snwd||0)>10||w.snow>0||(winter&&w.tmean<0)))c=new THREE.Color(0xe8edf0);
   else if(fall)c=new THREE.Color(0x8a8a4e);
   else if(winter)c=new THREE.Color(0x7d8a6a);
   terr.material.color.copy(c)}
 }
 function weatherTick(dt){
  if(!S.wx)return;
  const w=S.weatherOn?S.wx:{cloud:0.1,prcp:0,fog:0,tmean:15};
  const h=ctx.tod(),a=(h-6)/12*Math.PI,day=Math.max(0,Math.sin(a));
  const sky=new THREE.Color(0x101c2c).lerp(new THREE.Color(0x9fc7e8),Math.min(1,day*1.6));
  sky.lerp(new THREE.Color(0x8b98a3),w.cloud*0.55*day);
  if(w.fog>0)sky.lerp(new THREE.Color(0xc4ccd2),w.fog*0.7);
  if(ctx.scene.background)ctx.scene.background.copy(sky);else ctx.scene.background=sky.clone();
  if(ctx.scene.fog)ctx.scene.fog.color.copy(sky);
  if(ctx.scene.fog){ctx.scene.fog.near=lerp(800,60,w.fog);ctx.scene.fog.far=lerp(9000,900,Math.max(w.fog,w.cloud*0.35))}
  if(ctx.sun)ctx.sun.intensity=(0.15+2.05*day)*(1-w.cloud*0.72);
  if(S.precip){S.precip.position.set(ctx.pos.x,ctx.pos.y-4,ctx.pos.z);
   const pa=S.precip.geometry.attributes.position,fall=S.wx.snow>0?3.2:26;
   for(let i=0;i<pa.count;i++){let y=pa.getY(i)-fall*dt;
    if(y<0)y=70;pa.setY(i,y);
    if(S.wx.snow>0)pa.setX(i,pa.getX(i)+Math.sin(performance.now()/700+i)*dt*1.4)}
   pa.needsUpdate=true}
 }

 // ---------- 3. Soundscape (procedural, off by default) ----------
 function toggleSound(){
  if(S.soundOn){S.soundOn=false;$('parSound').textContent='Sound: off';
   if(S.audio)S.audio.master.gain.value=0;return}
  try{
   if(!S.audio){
    const AC=window.AudioContext||window.webkitAudioContext;if(!AC)throw new Error('no WebAudio');
    const ac=new AC(),master=ac.createGain();master.gain.value=0;master.connect(ac.destination);
    const len=2*ac.sampleRate,buf=ac.createBuffer(1,len,ac.sampleRate),ch=buf.getChannelData(0);
    let last=0;for(let i=0;i<len;i++){const w=Math.random()*2-1;
     last=(last+0.02*w)/1.02;ch[i]=last*3.2}
    const mkNoise=(freq,type,gain)=>{const src=ac.createBufferSource();src.buffer=buf;src.loop=true;
     const f=ac.createBiquadFilter();f.type=type;f.frequency.value=freq;
     const g=ac.createGain();g.gain.value=gain;src.connect(f);f.connect(g);g.connect(master);
     src.start();return g};
    const wind=mkNoise(420,'lowpass',0.16),water=mkNoise(900,'bandpass',0.0),
     town=mkNoise(240,'lowpass',0.0);
    S.audio={ac,master,wind,water,town,nextBird:0,nextBell:20}}
   S.audio.ac.resume();S.audio.master.gain.value=0.5;
   S.soundOn=true;$('parSound').textContent='Sound: on';
   say('Procedural soundscape on — wind, water, town and era sounds synthesised live, no recordings.');
  }catch(e){say('Sound unavailable in this browser ('+e.message+').')}}
 function chirp(ac,dest,f0){const o=ac.createOscillator(),g=ac.createGain();
  o.type='sine';const t=ac.currentTime;
  o.frequency.setValueAtTime(f0,t);o.frequency.exponentialRampToValueAtTime(f0*1.35,t+0.09);
  o.frequency.exponentialRampToValueAtTime(f0*0.9,t+0.2);
  g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(0.05,t+0.03);
  g.gain.exponentialRampToValueAtTime(0.0001,t+0.28);
  o.connect(g);g.connect(dest);o.start(t);o.stop(t+0.3)}
 function bell(ac,dest){[660,990,1320].forEach((f,i)=>{const o=ac.createOscillator(),g=ac.createGain();
  o.type='sine';o.frequency.value=f;const t=ac.currentTime;
  g.gain.setValueAtTime(0.06/(i+1),t);g.gain.exponentialRampToValueAtTime(0.0001,t+2.4);
  o.connect(g);g.connect(dest);o.start(t);o.stop(t+2.5)})}
 function soundTick(dt){
  if(!S.soundOn||!S.audio)return;const A=S.audio,year=ctx.year(),h=ctx.tod();
  const nearWater=ctx.water().some(w=>{const p=w.p;let cx=0,cz=0;
   for(const q of p){cx+=q[0];cz+=q[1]}cx/=p.length;cz/=p.length;
   return Math.hypot(cx-ctx.pos.x,cz-ctx.pos.z)<900});
  A.water.gain.value=nearWater?0.13:0.015;
  const urban=ctx.pois().filter(p=>Math.hypot(p.x-ctx.pos.x,p.z-ctx.pos.z)<700).length;
  A.town.gain.value=S.trafficOn?clamp(urban/900,0,0.14)*(year<1908?0.35:1):0.01;
  A.wind.gain.value=0.10+(S.wx&&S.wx.prcp>0?0.10:0);
  A.nextBird-=dt;A.nextBell-=dt;
  const dayBird=h>5.5&&h<19&&!(S.wx&&S.wx.prcp>2)&&![12,1,2].includes(S.month);
  if(dayBird&&A.nextBird<=0){chirp(A.ac,A.master,2400+Math.random()*1600);
   A.nextBird=1.5+Math.random()*5}
  const church=ctx.pois().some(p=>p.kind==='amenity:place_of_worship'&&
   Math.hypot(p.x-ctx.pos.x,p.z-ctx.pos.z)<1200);
  if(church&&A.nextBell<=0){bell(A.ac,A.master);A.nextBell=55+Math.random()*50}
 }

 // ---------- 4. Traffic & people + census residents (fictional aggregate) ----------
 const DRIVE_CLS={motorway:26,trunk:22,primary:16,secondary:13,tertiary:11,
  residential:8,unclassified:8,living_street:5,service:5};
 function roadSegs(rail){
  const out=[];
  for(const r of ctx.roads()){
   const isRail=(r.cls||'').startsWith('railway');
   if(rail?!isRail||r.cls==='railway:abandoned':!(r.cls in DRIVE_CLS))continue;
   const p=r.p;if(!p||p.length<2)continue;
   const mid=p[Math.floor(p.length/2)];
   if(Math.hypot(mid[0]-ctx.pos.x,mid[1]-ctx.pos.z)>3200)continue;
   let total=0;const segs=[];
   for(let i=0;i<p.length-1;i++){const L=Math.hypot(p[i+1][0]-p[i][0],p[i+1][1]-p[i][1]);
    segs.push(L);total+=L}
   if(total>30)out.push({p,segs,total,cls:r.cls,name:r.name||''})}
  return out}
 function pointAt(rd,d){ // d metres along polyline -> [x,z,dx,dz]
  d=((d%rd.total)+rd.total)%rd.total;
  for(let i=0;i<rd.segs.length;i++){if(d<=rd.segs[i]||i===rd.segs.length-1){
   const[a,b]=[rd.p[i],rd.p[i+1]],L=rd.segs[i]||1,f=clamp(d/L,0,1);
   return[a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f,(b[0]-a[0])/L,(b[1]-a[1])/L]}
   d-=rd.segs[i]}
  const p=rd.p[rd.p.length-1];return[p[0],p[1],1,0]}
 function spawnTraffic(){
  S.trafficAt={x:ctx.pos.x,z:ctx.pos.z};S.vehicles=[];S.peds=[];S.trains=[];
  if(ctx.region()!=='mi')return;
  const year=ctx.year(),roads=roadSegs(false);
  const eraFactor=year<1908?0.16:year<1940?0.45:year<1970?0.75:1;
  const nV=Math.round(150*S.density*eraFactor);
  for(let i=0;i<nV&&roads.length;i++){
   const rd=roads[Math.floor(ctx.hashU(i*7+year,ctx.pos.x)*roads.length)%roads.length];
   const dir=ctx.hashU(i,99)<0.5?1:-1;
   S.vehicles.push({rd,d:ctx.hashU(i*3,7)*rd.total,dir,
    speed:(DRIVE_CLS[rd.cls]||8)*(0.55+ctx.hashU(i,5)*0.5)*(year<1908?0.28:1),
    hue:ctx.hashU(i,11),x:0,z:0,yaw:0})}
  const places=ctx.places?ctx.places():[];
  let pop=0,nearPlace='';
  for(const p of places){const d=Math.hypot(p.x-ctx.pos.x,p.z-ctx.pos.z);
   if(d<3500&&p.population){pop+=+p.population||0;if(!nearPlace)nearPlace=p.n}}
  const nP=Math.round(clamp(pop/220,6,90)*S.density*(year<1900?0.4:1));
  for(let i=0;i<nP&&roads.length;i++){
   const rd=roads[Math.floor(ctx.hashU(i*13,3)*roads.length)%roads.length];
   S.peds.push({rd,d:ctx.hashU(i,17)*rd.total,dir:ctx.hashU(i,19)<0.5?1:-1,
    speed:1.1+ctx.hashU(i,23)*0.7,hue:ctx.hashU(i,29),x:0,z:0,phase:ctx.hashU(i,31)*6.28})}
  S.residentsNote=pop?('Fictional aggregate residents near '+(nearPlace||'here')+
   ' (place population '+pop.toLocaleString()+' within 3.5 km, aggregate only — no real persons).'):
   'Fictional aggregate residents (no place population mapped here).';
  trafNote.textContent='Era traffic near you: '+S.vehicles.length+' vehicles, '+
   S.peds.length+' people. '+S.residentsNote+
   (year<1908?' Horse-era pace and colours (estimated).':'');
  // trains on mapped rail (era-gated: Kalamazoo rail from 1846)
  if(year>=1846){const rails=roadSegs(true);
   for(let i=0;i<Math.min(3,rails.length);i++)
    S.trains.push({rd:rails[i%rails.length],d:ctx.hashU(i,41)*rails[i%rails.length].total,
     dir:i%2?1:-1,speed:year<1950?11:16,cars:5+(i*2)})}
  buildTrafficMeshes();
 }
 function buildTrafficMeshes(){
  for(const m of[S.vehBody,S.vehCab,S.pedMesh,S.trainMesh])if(m){group.remove(m);
   m.geometry.dispose();m.material.dispose()}
  const n=Math.max(S.vehicles.length,1);
  S.vehBody=new THREE.InstancedMesh(new THREE.BoxGeometry(1.8,0.75,4.4),
   new THREE.MeshLambertMaterial({color:0xffffff}),n);
  S.vehCab=new THREE.InstancedMesh(new THREE.BoxGeometry(1.6,0.65,2.1),
   new THREE.MeshLambertMaterial({color:0x2c3844}),n);
  const col=new THREE.Color(),year=ctx.year();
  S.vehicles.forEach((v,i)=>{
   if(year<1908)col.setHSL(0.08,0.4,0.22+v.hue*0.2);
   else if(year<1960)col.setHSL(v.hue,0.25,0.25+v.hue*0.3);
   else col.setHSL(v.hue,0.55,0.38+v.hue*0.25);
   S.vehBody.setColorAt(i,col)});
  S.pedMesh=new THREE.InstancedMesh(new THREE.CylinderGeometry(0.26,0.34,1.72,7),
   new THREE.MeshLambertMaterial({color:0xffffff}),Math.max(S.peds.length,1));
  S.peds.forEach((p,i)=>{col.setHSL(p.hue,0.45,0.3+p.hue*0.35);S.pedMesh.setColorAt(i,col)});
  const tc=S.trains.reduce((a,t)=>a+t.cars+1,0);
  S.trainMesh=new THREE.InstancedMesh(new THREE.BoxGeometry(3,3.6,14),
   new THREE.MeshLambertMaterial({color:0x4a4238}),Math.max(tc,1));
  group.add(S.vehBody,S.vehCab,S.pedMesh,S.trainMesh);
  updateTrafficVisibility();
 }
 function updateTrafficVisibility(){
  const v=S.trafficOn&&ctx.region()==='mi';
  for(const m of[S.vehBody,S.vehCab,S.pedMesh])if(m)m.visible=v;
  if(S.trainMesh)S.trainMesh.visible=ctx.region()==='mi'&&ctx.year()>=1846;
 }
 const _M=new THREE.Matrix4(),_Q=new THREE.Quaternion(),_E=new THREE.Euler(),
  _PV=new THREE.Vector3(),_SC=new THREE.Vector3(1,1,1);
 function setInst(mesh,i,x,y,z,yaw,sx,sy,sz){
  _E.set(0,yaw,0);_Q.setFromEuler(_E);_PV.set(x,y,z);_SC.set(sx||1,sy||1,sz||1);
  _M.compose(_PV,_Q,_SC);mesh.setMatrixAt(i,_M)}
 function trafficTick(dt){
  if(ctx.region()!=='mi')return;
  if(!S.trafficAt||Math.hypot(ctx.pos.x-S.trafficAt.x,ctx.pos.z-S.trafficAt.z)>1600)
   spawnTraffic();
  const year=ctx.year();
  if(S.trafficOn&&S.vehBody){
   S.vehicles.forEach((v,i)=>{
    if(S.drive&&S.drive.vehicle===v){v.x=S.drive.x;v.z=S.drive.z;v.yaw=S.drive.yaw}
    else{v.d+=v.speed*v.dir*dt;
     const[x,z,dx,dz]=pointAt(v.rd,v.d);
     const rx=-dz*v.dir,rz=dx*v.dir; // right-hand lane
     v.x=x+rx*2.6;v.z=z+rz*2.6;v.yaw=Math.atan2(dx*v.dir,dz*v.dir)}
    const gy=ctx.groundHeight(v.x,v.z);
    setInst(S.vehBody,i,v.x,gy+0.62,v.z,v.yaw);
    setInst(S.vehCab,i,v.x-Math.sin(v.yaw)*0.2,gy+1.28,v.z-Math.cos(v.yaw)*0.2,v.yaw)});
   S.vehBody.instanceMatrix.needsUpdate=true;S.vehCab.instanceMatrix.needsUpdate=true;
   const t=performance.now()/1000;
   S.peds.forEach((p,i)=>{p.d+=p.speed*p.dir*dt;
    const[x,z,dx,dz]=pointAt(p.rd,p.d);
    p.x=x-dz*p.dir*4.6;p.z=z+dx*p.dir*4.6;
    const bob=Math.abs(Math.sin(t*5.2+p.phase))*0.07;
    setInst(S.pedMesh,i,p.x,ctx.groundHeight(p.x,p.z)+0.86+bob,p.z,
     Math.atan2(dx*p.dir,dz*p.dir))});
   S.pedMesh.instanceMatrix.needsUpdate=true}
  if(S.trainMesh&&year>=1846){let idx=0;
   for(const tr of S.trains){tr.d+=tr.speed*tr.dir*dt;
    for(let c=0;c<=tr.cars;c++){const[x,z,dx,dz]=pointAt(tr.rd,tr.d-c*15.5*tr.dir);
     setInst(S.trainMesh,idx++,x,ctx.groundHeight(x,z)+2.2,z,
      Math.atan2(dx*tr.dir,dz*tr.dir),1,c===0?1.15:1,1)}}
   S.trainMesh.count=idx;S.trainMesh.instanceMatrix.needsUpdate=true}
 }

 // ---------- 5. Drive (E) ----------
 function toggleDrive(){
  if(S.drive){const v=S.drive.vehicle;
   ctx.pos.x=S.drive.x+Math.cos(S.drive.yaw)*3;
   ctx.pos.z=S.drive.z-Math.sin(S.drive.yaw)*3;
   S.drive=null;$('parDrive').textContent='Drive nearest vehicle (E)';
   say('Out of the vehicle.');return}
  if(ctx.region()!=='mi'){say('Drive works in the Michigan regions; Port Huron flagship drive is in the full build.');return}
  if(!S.trafficOn){S.trafficOn=true;$('parTraf').checked=true;spawnTraffic()}
  let best=null,bd=1e18;
  for(const v of S.vehicles){const d=Math.hypot(v.x-ctx.pos.x,v.z-ctx.pos.z);
   if(d<bd){bd=d;best=v}}
  if(!best||bd>60){say('No vehicle within 60 m — walk to a road with traffic, then press E.');return}
  S.drive={vehicle:best,x:best.x,z:best.z,yaw:best.yaw,speed:0};
  $('parDrive').textContent='Exit vehicle (E)';
  say('Driving. W/S throttle and brake, A/D steer, E to get out. Gamepad left stick steers, triggers throttle/brake.')}
 function driveTick(dt){
  if(!S.drive)return;const k=ctx.keys(),pad=ctx.pad?ctx.pad():null;
  const fwd=(k.w||k.arrowup?1:0)-(k.s||k.arrowdown?1:0)+(pad?pad.rt-pad.lt:0);
  const steer=((k.d||k.arrowright?1:0)-(k.a||k.arrowleft?1:0))+(pad?pad.lx:0);
  const year=ctx.year(),vmax=year<1908?7:year<1940?18:30;
  S.drive.speed=clamp(S.drive.speed+fwd*9*dt,-6,vmax);
  if(!fwd)S.drive.speed*=Math.pow(0.4,dt);
  // steering: right input turns clockwise from above (yaw decreases
  // in this frame, matching look-right) — proven by controls test sign.
  S.drive.yaw-=steer*dt*clamp(Math.abs(S.drive.speed)/7,0,1.6)*Math.sign(S.drive.speed||1);
  S.drive.x+=Math.sin(S.drive.yaw)*S.drive.speed*dt;
  S.drive.z+=Math.cos(S.drive.yaw)*S.drive.speed*dt;
  ctx.pos.x=S.drive.x-Math.sin(S.drive.yaw)*1.2;
  ctx.pos.z=S.drive.z-Math.cos(S.drive.yaw)*1.2;
  ctx.pos.y=ctx.groundHeight(S.drive.x,S.drive.z)+2.1;
  ctx.setYaw(S.drive.yaw);
 }

 // ---------- 6. Ghosts (estimated stock, labelled) ----------
 function setGhosts(on){S.ghostsOn=on;$('parGhost').checked=on;rebuildGhosts();
  if(on)say('Ghosts on: translucent buildings are estimated stock not shown in '+ctx.year()+
   ' — an estimate, not evidence any specific building was demolished.')}
 function rebuildGhosts(){
  if(S.ghostMesh){group.remove(S.ghostMesh);S.ghostMesh.geometry.dispose();
   S.ghostMesh.material.dispose();S.ghostMesh=null}
  if(!S.ghostsOn||ctx.region()!=='mi')return;
  const year=ctx.year(),verts=[];let n=0;
  for(const b of ctx.buildings()){
   if(n>=2600)break;
   const cx=b.p[0][0],cz=b.p[0][1];
   if(Math.hypot(cx-ctx.pos.x,cz-ctx.pos.z)>2400)continue;
   const by=b.year||b.y||null;
   const visible=by?by<=year:ctx.stockVisible(cx,cz,year);
   if(visible)continue;
   n++;const h=b.h||6,base=ctx.groundHeight(cx,cz),p=b.p;
   for(let i=0;i<p.length;i++){const a=p[i],d=p[(i+1)%p.length];
    verts.push(a[0],base,a[1],d[0],base,d[1],d[0],base+h,d[1],
     a[0],base,a[1],d[0],base+h,d[1],a[0],base+h,a[1])}}
  if(!verts.length)return;
  const g=new THREE.BufferGeometry();
  g.setAttribute('position',new THREE.Float32BufferAttribute(verts,3));
  g.computeVertexNormals();
  S.ghostMesh=new THREE.Mesh(g,new THREE.MeshLambertMaterial({color:0xbfd9e8,
   transparent:true,opacity:0.28,side:THREE.DoubleSide,depthWrite:false}));
  group.add(S.ghostMesh);S.ghostCount=n;
  ghostNote.textContent=n.toLocaleString()+' ghost buildings near you in '+year+
   ' (estimated stock share '+Math.round(ctx.eraShare(year)*100)+
   '% shown solid). Documented demolished buildings appear only where sourced — none invented.';
 }

 // ---------- 9. Interiors (archetype, estimated, private-home boundary) ----------
 function toggleInterior(){
  if(S.interior){const it=S.interior;group.remove(it.group);
   it.group.traverse(o=>{if(o.geometry)o.geometry.dispose();
    if(o.material)o.material.dispose()});
   ctx.pos.x=it.exitX;ctx.pos.z=it.exitZ;S.interior=null;
   $('parEnter').textContent='Enter building (I)';
   say('Back outside.');return}
  if(ctx.region()!=='mi'){say('Interiors in the Port Huron flagship live in the full build; Michigan archetype interiors are here.');return}
  let best=null,bd=1e18;
  for(const b of ctx.buildings()){const cx=b.p[0][0],cz=b.p[0][1];
   const d=Math.hypot(cx-ctx.pos.x,cz-ctx.pos.z);if(d<bd){bd=d;best=b}}
  let lm=null,ld=1e18;
  for(const l of ctx.landmarks()){const d=Math.hypot(l.x-ctx.pos.x,l.z-ctx.pos.z);
   if(d<ld){ld=d;lm=l}}
  const useLm=lm&&ld<Math.min(bd,120);
  if(!useLm&&(!best||bd>90)){say('No building within 90 m to enter — walk closer, then press I.');return}
  const cx=useLm?lm.x:best.p[0][0],cz=useLm?lm.z:best.p[0][1];
  const year=ctx.year(),base=ctx.groundHeight(cx,cz);
  const seed=ctx.hashU(cx,cz);
  const style=year<1920?'Victorian/early':year<1946?'interwar':year<1970?'postwar':
   year<2000?'late-century':'modern';
  // style persistence: some homes keep older style (PH keeper model, estimated)
  const keep=seed<0.18,gradual=seed>=0.18&&seed<0.70;
  const shownStyle=keep&&year>1960?'kept older style (keeper, estimated)':
   gradual&&year>1960?style+' with older pieces (gradual, estimated)':style;
  const g=new THREE.Group();
  const W=11,D=9,H=3.1;
  const wallC=year<1946?0xd8cdb4:year<1970?0xcfe0d2:0xe8e4da;
  const mkBox=(w,h,d,x,y,z,c)=>{const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),
   new THREE.MeshLambertMaterial({color:c}));m.position.set(x,y,z);g.add(m);return m};
  mkBox(W,0.2,D,cx,base+0.1,cz,0x8a6a4c); // floor
  mkBox(W,H,0.25,cx,base+H/2,cz-D/2,wallC);mkBox(W,H,0.25,cx,base+H/2,cz+D/2,wallC);
  mkBox(0.25,H,D,cx-W/2,base+H/2,cz,wallC);mkBox(0.25,H,D,cx+W/2,base+H/2,cz,wallC);
  mkBox(W,0.2,D,cx,base+H,cz,0xf0ece2); // ceiling
  mkBox(0.18,H,D*0.55,cx+1.5,base+H/2,cz-D*0.2,wallC); // partition
  // era furniture archetypes: table, chairs, sofa/bed, stove/fridge, lamp
  mkBox(2.2,0.12,1.1,cx-2.4,base+0.78,cz+1.6,0x7a5a3c);
  mkBox(0.5,0.9,0.5,cx-3.6,base+0.45,cz+1.6,0x6b4e34);
  mkBox(0.5,0.9,0.5,cx-1.2,base+0.45,cz+1.6,0x6b4e34);
  mkBox(2.6,0.85,1.0,cx+3.4,base+0.45,cz+2.8,year<1960?0x7a4a3a:0x4a6a7a);
  mkBox(1.1,1.5,0.8,cx-4.4,base+0.75,cz-3.2,year<1940?0x2c2c2c:0xdfe4e6);
  mkBox(0.9,1.9,0.4,cx+4.6,base+0.95,cz-3.4,0x8a6a4c);
  if(year>=1950)mkBox(1.3,0.85,0.25,cx+0.2,base+1.35,cz-D/2+0.35,0x1c242c); // TV
  const lamp=new THREE.PointLight(0xffd9a0,18,16);lamp.position.set(cx,base+2.6,cz);g.add(lamp);
  // basement stair hint + labelled lower room outline
  mkBox(2.4,0.18,1.0,cx-3.8,base-0.9,cz-2.2,0x9a938a);
  group.add(g);
  S.interior={group:g,cx,cz,base,W,D,exitX:ctx.pos.x,exitZ:ctx.pos.z};
  ctx.pos.x=cx;ctx.pos.z=cz+2.6;ctx.pos.y=base+1.7;
  $('parEnter').textContent='Exit building (I)';
  say((useLm?lm.name+' — ':'Building — ')+'archetype interior, '+shownStyle+
   ', estimated. Not this address\'s real interior (private-home boundary); '+
   'landmark interiors are documented only where sourced. I to exit, basement stair at the back.',7000);
 }
 function interiorTick(){
  if(!S.interior)return;const it=S.interior;
  ctx.pos.x=clamp(ctx.pos.x,it.cx-it.W/2+0.7,it.cx+it.W/2-0.7);
  ctx.pos.z=clamp(ctx.pos.z,it.cz-it.D/2+0.7,it.cz+it.D/2-0.7);
  if(!ctx.fly())ctx.pos.y=it.base+1.7;
 }

 // ---------- 10. Hero-landmark system (placement manifest + builders) ----------
 fetch('data/heroes.json').then(r=>{if(!r.ok)throw new Error(r.status);return r.json()})
 .then(d=>{S.heroData=d;
  heroNote.textContent='Hero-landmark system live: '+d.placements.length+
   ' placements in manifest (builders: '+Object.keys(d.builders).join(', ')+
   '). System parity now; bespoke hero depth stays Port Huron-first, Michigan models by attention.';
  rebuildHeroes();
 }).catch(()=>{heroNote.textContent='Hero placement manifest not loaded — landmark records still render.'});
 function rebuildHeroes(){
  if(S.heroes){group.remove(S.heroes);
   S.heroes.traverse(o=>{if(o.geometry)o.geometry.dispose();
    if(o.material)o.material.dispose()});S.heroes=null}
  if(!S.heroData||ctx.region()!=='mi')return;
  const year=ctx.year(),g=new THREE.Group();
  const lmByName={};for(const l of ctx.landmarks())lmByName[l.name]=l;
  for(const pl of S.heroData.placements){
   const lm=lmByName[pl.name];if(!lm)continue;
   if(lm.year_from&&lm.confidence!=='estimated'&&year<lm.year_from)continue;
   if(Math.hypot(lm.x-ctx.pos.x,lm.z-ctx.pos.z)>3200)continue;
   const base=ctx.groundHeight(lm.x,lm.z),h=lm.h||7;
   const add=(geo,c,x,y,z,ry)=>{const m=new THREE.Mesh(geo,
    new THREE.MeshLambertMaterial({color:c}));m.position.set(x,y,z);
    if(ry)m.rotation.y=ry;g.add(m)};
   // builder registry: system-level dressing by kind, not bespoke models
   if(pl.builder==='mill'){add(new THREE.CylinderGeometry(1.1,1.5,17,10),0x9a4a38,
     lm.x+8,base+8.5,lm.z-4)} // chimney
   if(pl.builder==='civic'||pl.builder==='library'||pl.builder==='school'){
    for(let i=-2;i<=2;i++)add(new THREE.CylinderGeometry(0.32,0.32,4.6,8),0xf2eee2,
     lm.x+i*2.6,base+2.3,lm.z+7.5)} // portico columns (estimated placement)
   if(pl.builder==='church'){add(new THREE.ConeGeometry(1.7,6.5,4),0x5a4a3c,
     lm.x,base+h+7.5,lm.z,Math.PI/4)} // spire cap
   if(pl.builder==='theatre'||pl.builder==='commercial'){
    add(new THREE.BoxGeometry(7,1.5,0.5),0x8a2f2a,lm.x,base+4.6,lm.z+6.5)} // sign band, no lettering invented
   if(pl.builder==='tower'||pl.builder==='stadium'||pl.builder==='zoo'||pl.builder==='castle'){
    add(new THREE.CylinderGeometry(0.12,0.12,7,6),0x3c4248,lm.x,base+h+3.5,lm.z);
    add(new THREE.BoxGeometry(2.2,1.2,0.06),0x2a4a8a,lm.x+1.1,base+h+6.2,lm.z)} // flag
  }
  S.heroes=g;group.add(g);
 }

 // ---------- 12a. Dressing: flags, utility poles (derived), animals ----------
 function rebuildDressing(){
  S.dressAt={x:ctx.pos.x,z:ctx.pos.z};
  if(S.dressGroup){group.remove(S.dressGroup);
   S.dressGroup.traverse(o=>{if(o.geometry)o.geometry.dispose();
    if(o.material)o.material.dispose()});S.dressGroup=null}
  if(ctx.region()!=='mi')return;
  const year=ctx.year(),g=new THREE.Group(),gh=(x,z)=>ctx.groundHeight(x,z);
  // flags at civic/school/worship POIs (era: US flag; no invented insignia)
  const flagPois=ctx.pois().filter(p=>
   /school|place_of_worship|townhall|library|fire_station|police/.test(p.kind)&&
   Math.hypot(p.x-ctx.pos.x,p.z-ctx.pos.z)<2600).slice(0,90);
  const add=m=>{if(m)g.add(m)};
  add(instanced(new THREE.CylinderGeometry(0.09,0.09,8,6),0xd8dde2,flagPois,
   (p,pv,e,sc)=>{pv.set(p.x+4,gh(p.x,p.z)+4,p.z+4);e.set(0,0,0);sc.set(1,1,1)}));
  add(instanced(new THREE.BoxGeometry(2.4,1.3,0.05),0x2a4a8a,flagPois,
   (p,pv,e,sc)=>{pv.set(p.x+5.2,gh(p.x,p.z)+7.2,p.z+4);
    e.set(0,ctx.hashU(p.x,p.z)*3.14,0);sc.set(1,1,1)}));
  // utility poles derived along roads (labelled derived; 1900+ electric era)
  if(year>=1900){const poles=[];
   for(const r of ctx.roads()){if(!(r.cls in DRIVE_CLS))continue;
    const p=r.p;let acc=0;
    for(let i=0;i<p.length-1&&poles.length<420;i++){
     const L=Math.hypot(p[i+1][0]-p[i][0],p[i+1][1]-p[i][1]);acc+=L;
     if(acc>55){acc=0;const mx=(p[i][0]+p[i+1][0])/2,mz=(p[i][1]+p[i+1][1])/2;
      if(Math.hypot(mx-ctx.pos.x,mz-ctx.pos.z)<2200)poles.push([mx+6,mz+6])}}}
   add(instanced(new THREE.CylinderGeometry(0.16,0.2,9.5,6),0x5a4632,poles,
    (n,pv,e,sc)=>{pv.set(n[0],gh(n[0],n[1])+4.75,n[1]);e.set(0,0,0);sc.set(1,1,1)}));
   add(instanced(new THREE.BoxGeometry(2.6,0.18,0.18),0x5a4632,poles,
    (n,pv,e,sc)=>{pv.set(n[0],gh(n[0],n[1])+8.9,n[1]);
     e.set(0,ctx.hashU(n[0],n[1])*3.14,0);sc.set(1,1,1)}));
   S.poleCount=poles.length}
  // animals: deer/cow archetypes in rural spots (estimated dressing)
  const animals=[];
  for(let i=0;i<26;i++){const a=ctx.hashU(i,71)*6.28,d=180+ctx.hashU(i,73)*1500;
   const x=ctx.pos.x+Math.cos(a)*d,z=ctx.pos.z+Math.sin(a)*d;
   const urban=ctx.pois().filter(p=>Math.hypot(p.x-x,p.z-z)<260).length;
   if(urban<4)animals.push([x,z])}
  add(instanced(new THREE.BoxGeometry(0.65,0.85,1.7),0x8a6a4e,animals,
   (n,pv,e,sc)=>{pv.set(n[0],gh(n[0],n[1])+0.95,n[1]);
    e.set(0,ctx.hashU(n[0],n[1])*6.28,0);sc.set(1,1,1)}));
  add(instanced(new THREE.BoxGeometry(0.4,0.5,0.7),0x7a5c42,animals,
   (n,pv,e,sc)=>{const ry=ctx.hashU(n[0],n[1])*6.28;
    pv.set(n[0]+Math.sin(ry)*1.05,gh(n[0],n[1])+1.45,n[1]+Math.cos(ry)*1.05);
    e.set(0,ry,0);sc.set(1,1,1)}));
  // storefront / civic dressing from POI points (estimated placement)
  const shops=ctx.pois().filter(p=>/fast_food|restaurant|shop:|amenity:cafe|amenity:bar|amenity:bank|amenity:fuel/.test(p.kind)&&
   Math.hypot(p.x-ctx.pos.x,p.z-ctx.pos.z)<2400).slice(0,160);
  if(year>=1900){
   add(instanced(new THREE.BoxGeometry(6,1.1,0.4),0x8a5a3a,shops,
    (p,pv,e,sc)=>{pv.set(p.x,gh(p.x,p.z)+3.6,p.z+4.5);
     e.set(0,ctx.hashU(p.x,p.z)*3.14,0);sc.set(1,1,1)}));
   add(instanced(new THREE.BoxGeometry(6.4,0.18,2.2),0x4a6a7a,shops,
    (p,pv,e,sc)=>{pv.set(p.x,gh(p.x,p.z)+3.0,p.z+5.2);
     e.set(0.25,ctx.hashU(p.x,p.z)*3.14,0);sc.set(1,1,1)}))}
  const pools=ctx.pois().filter(p=>p.kind==='leisure:swimming_pool'&&
   Math.hypot(p.x-ctx.pos.x,p.z-ctx.pos.z)<2400).slice(0,80);
  if(year>=1950)add(instanced(new THREE.CylinderGeometry(4.5,4.5,0.35,14),0x3a9ac4,pools,
   (p,pv,e,sc)=>{pv.set(p.x,gh(p.x,p.z)+0.35,p.z);e.set(0,0,0);sc.set(1,1,1)}));
  const plays=ctx.pois().filter(p=>p.kind==='leisure:playground'&&
   Math.hypot(p.x-ctx.pos.x,p.z-ctx.pos.z)<2400).slice(0,80);
  if(year>=1930)add(instanced(new THREE.BoxGeometry(3.4,2.2,0.5),0xc45a3a,plays,
   (p,pv,e,sc)=>{pv.set(p.x,gh(p.x,p.z)+1.1,p.z);
    e.set(0,ctx.hashU(p.x,p.z)*3.14,0);sc.set(1,1,1)}));
  S.shopCount=shops.length;S.poolCount=pools.length;S.playCount=plays.length;
  S.flagCount=flagPois.length;S.animalCount=animals.length;
  S.dressGroup=g;group.add(g);
 }

 // ---------- 12b. Boat / swim ----------
 function inWater(x,z){
  for(const w of ctx.water()){const p=w.p;let inside=false;
   for(let i=0,j=p.length-1;i<p.length;j=i++){
    const[xi,zi]=p[i],[xj,zj]=p[j];
    if((zi>z)!==(zj>z)&&x<(xj-xi)*(z-zi)/(zj-zi)+xi)inside=!inside}
   if(inside)return true}
  return false}
 function toggleBoat(){
  if(S.boat){ctx.pos.x=S.boat.x+4;ctx.pos.z=S.boat.z;
   group.remove(S.boat.mesh);S.boat=null;
   $('parBoat').textContent='Boat / swim';say('Out of the boat.');return}
  if(ctx.region()!=='mi'){say('Boats in the Port Huron flagship are in the full build.');return}
  if(inWater(ctx.pos.x,ctx.pos.z)){
   const g=new THREE.Group();
   const hull=new THREE.Mesh(new THREE.BoxGeometry(2.2,0.8,6.5),
    new THREE.MeshLambertMaterial({color:0x7a4a32}));
   hull.position.y=0.4;g.add(hull);
   const cab=new THREE.Mesh(new THREE.BoxGeometry(1.7,1.0,2.2),
    new THREE.MeshLambertMaterial({color:0xe8e2d4}));
   cab.position.set(0,1.2,-0.6);g.add(cab);
   g.position.set(ctx.pos.x,1.0,ctx.pos.z);group.add(g);
   S.boat={mesh:g,x:ctx.pos.x,z:ctx.pos.z,yaw:ctx.yaw(),speed:0};
   $('parBoat').textContent='Leave boat';
   say('In the boat. W/S throttle, A/D steer. Swim by walking into water without a boat.');
  }else say('Walk or fly to a lake or river first — Gull Lake, the Kalamazoo River — then Boat / swim. '+
   'Walking into water swims automatically.')}
 function boatTick(dt){
  const wet=ctx.region()==='mi'&&inWater(ctx.pos.x,ctx.pos.z);
  S.swimming=wet&&!S.boat&&!ctx.fly();
  if(S.swimming){const sy=ctx.waterSurface?ctx.waterSurface(ctx.pos.x,ctx.pos.z):null;
   ctx.pos.y=Math.max(ctx.pos.y,(sy!=null?sy:1.2)+0.35)}
  if(!S.boat)return;const k=ctx.keys();
  const fwd=(k.w||k.arrowup?1:0)-(k.s||k.arrowdown?1:0);
  const steer=(k.d||k.arrowright?1:0)-(k.a||k.arrowleft?1:0);
  S.boat.speed=clamp(S.boat.speed+fwd*4.5*dt,-2,11);
  if(!fwd)S.boat.speed*=Math.pow(0.55,dt);
  S.boat.yaw-=steer*dt*clamp(Math.abs(S.boat.speed)/6,0,1.1)*Math.sign(S.boat.speed||1);
  const nx=S.boat.x+Math.sin(S.boat.yaw)*S.boat.speed*dt;
  const nz=S.boat.z+Math.cos(S.boat.yaw)*S.boat.speed*dt;
  if(inWater(nx,nz)){S.boat.x=nx;S.boat.z=nz}else S.boat.speed=0;
  const bsy=ctx.waterSurface?ctx.waterSurface(S.boat.x,S.boat.z):null;
  S.boat.mesh.position.set(S.boat.x,(bsy!=null?bsy:1.2)-0.2+Math.sin(performance.now()/900)*0.08,S.boat.z);
  S.boat.mesh.rotation.y=S.boat.yaw;
  ctx.pos.x=S.boat.x-Math.sin(S.boat.yaw)*1.6;
  ctx.pos.z=S.boat.z-Math.cos(S.boat.yaw)*1.6;
  ctx.pos.y=(bsy!=null?bsy:1.2)+1.4;ctx.setYaw(S.boat.yaw);
 }

 // ---------- 7. Photo spots (rights-cleared only) ----------
 fetch('data/photo-spots.json').then(r=>{if(!r.ok)throw new Error(r.status);return r.json()})
 .then(d=>{S.photoData=d;
  const spots=d.spots||[];
  if(!spots.length){photoNote.textContent='Then-and-now photo spots: no rights-cleared '+
   'items yet — candidates stay unshipped until per-item rights clear. System ready.';
   return}
  photoNote.textContent='Then-and-now photo spots: '+spots.length+
   ' rights-cleared LOC items shipped (36 cleared of 48 checked; 89 candidates still rights=check, unshipped; viewpoints estimated). ';
  for(const sp of spots){const b=el('button',sp.title.slice(0,44)+' ('+(sp.era_year||sp.year||'n.d.')+')');
   b.type='button';b.style.margin='2px';
   b.onclick=()=>openPhoto(sp);photoNote.appendChild(b)}
 }).catch(()=>{photoNote.textContent='Then-and-now photo spots: no cleared pack loaded — '+
  '137 LOC candidates remain rights=check and unshipped until verified per item.'});
 function openPhoto(sp){
  if(S.photoPanel)S.photoPanel.remove();
  const vx=sp.viewpoint?sp.viewpoint.x:sp.x,vz=sp.viewpoint?sp.viewpoint.z:sp.z;
  ctx.teleport(vx,vz,sp.title);
  if(sp.yaw!=null)ctx.setYaw(sp.yaw);
  if(sp.era_year||sp.year)ctx.setYear(sp.era_year||sp.year);
  const p=el('div');p.id='parphoto';
  p.style.cssText='position:fixed;right:12px;top:12px;z-index:10;width:min(420px,92vw);'+
   'background:rgba(10,18,28,.92);color:#eaf4fb;border-radius:12px;padding:10px';
  p.innerHTML='<b></b><div style="position:relative"><img alt="" style="width:100%;border-radius:8px"></div>'+
   '<label>Then / now fade <input type="range" min="0" max="1" step="0.01" value="0.75" style="width:100%"></label>'+
   '<div class="cap" style="opacity:.85;font-size:12.5px"></div>'+
   '<button type="button">Close photo</button>';
  p.querySelector('b').textContent=sp.title;
  const img=p.querySelector('img');img.src=sp.image;img.alt=sp.title;
  p.querySelector('.cap').textContent=(sp.credit||'')+' Rights: '+(sp.rights_advisory_verbatim||sp.rights||'cleared')+
   ' '+(sp.loc_url||'')+'. Viewpoint estimated; era set to '+(sp.era_year||sp.year||'photo year')+'. '+(sp.note||'');
  p.querySelector('input').oninput=e=>{img.style.opacity=e.target.value};
  img.style.opacity=0.75;
  p.querySelector('button').onclick=()=>{p.remove();S.photoPanel=null};
  document.body.appendChild(p);S.photoPanel=p;
 }

 // ---------- 11. Transit note (GTFS if licence-clear pack exists) ----------
 fetch('data/transit.json').then(r=>{if(!r.ok)throw new Error(r.status);return r.json()})
 .then(d=>{S.transitData=d;
  transitNote.textContent='Transit: '+d.counts.stops.toLocaleString()+' GTFS stops, '+
   d.counts.routes+' routes (Kalamazoo Metro + Battle Creek Transit, FTA public-domain '+
   'GTFS, agency credit). Modern service only, shown 2020+, not back-dated. '+
   'Rail trains run on mapped lines (1846+).';
  rebuildTransit();
 }).catch(()=>{transitNote.textContent='Transit: 250 measured OSM bus stops render; '+
  'GTFS pack failed to load. Rail trains run on mapped lines (1846+).'});
 function rebuildTransit(){
  if(S.transitGroup){group.remove(S.transitGroup);
   S.transitGroup.traverse(o=>{if(o.geometry)o.geometry.dispose();
    if(o.material)o.material.dispose()});S.transitGroup=null}
  if(!S.transitData||ctx.region()!=='mi'||ctx.year()<2020)return;
  const g=new THREE.Group(),gh=(x,z)=>ctx.groundHeight(x,z);
  const near=S.transitData.stops.filter(st=>
   Math.hypot(st[0]-ctx.pos.x,st[1]-ctx.pos.z)<3000);
  const poles=instanced(new THREE.CylinderGeometry(0.07,0.07,3,5),0x3c4248,near,
   (st,pv,e,sc)=>{pv.set(st[0],gh(st[0],st[1])+1.5,st[1]);e.set(0,0,0);sc.set(1,1,1)});
  if(poles)g.add(poles);
  const signs=instanced(new THREE.BoxGeometry(0.85,0.6,0.08),0x14663c,near,
   (st,pv,e,sc)=>{pv.set(st[0],gh(st[0],st[1])+2.8,st[1]);
    e.set(0,ctx.hashU(st[0],st[1])*3.14,0);sc.set(1,1,1)});
  if(signs)g.add(signs);
  for(const r of S.transitData.routes){
   for(const shape of r.shapes){
    const pts=shape.filter(q=>Math.hypot(q[0]-ctx.pos.x,q[1]-ctx.pos.z)<6000);
    if(pts.length<2)continue;
    const arr=[];
    for(let i=0;i<pts.length-1;i++){
     if(Math.hypot(pts[i+1][0]-pts[i][0],pts[i+1][1]-pts[i][1])>900)continue;
     arr.push(pts[i][0],gh(pts[i][0],pts[i][1])+0.55,pts[i][1],
      pts[i+1][0],gh(pts[i+1][0],pts[i+1][1])+0.55,pts[i+1][1])}
    if(!arr.length)continue;
    const geo=new THREE.BufferGeometry();
    geo.setAttribute('position',new THREE.Float32BufferAttribute(arr,3));
    const col=r.color?parseInt(r.color,16):0x2a7a4a;
    g.add(new THREE.LineSegments(geo,new THREE.LineBasicMaterial({color:col})))}}
  S.transitNear=near.length;S.transitGroup=g;group.add(g);
 }

 // ---------- frame / era / region hooks ----------
 let signCheck=0;
 function tick(dt){
  const inMi=ctx.region()==='mi';
  group.visible=inMi;
  if(!inMi){if(S.soundOn)soundTick(dt);return}
  signCheck-=dt;
  if(signCheck<=0){signCheck=1.2;
   if(S.signageOn&&S.signage&&(!S.signAt||
    Math.hypot(ctx.pos.x-S.signAt.x,ctx.pos.z-S.signAt.z)>1100))rebuildSignage();
   if(!S.dressAt||Math.hypot(ctx.pos.x-S.dressAt.x,ctx.pos.z-S.dressAt.z)>1100)
    rebuildDressing();
   if(S.transitData&&ctx.year()>=2020&&(!S.transitAt||Math.hypot(ctx.pos.x-S.transitAt.x,ctx.pos.z-S.transitAt.z)>1400)){S.transitAt={x:ctx.pos.x,z:ctx.pos.z};rebuildTransit()}
   if(S.lampMesh){const night=ctx.tod()<6.5||ctx.tod()>19;
    S.lampMesh.material.color.setHex(night?0xffe9a8:0xb8a888)}}
  trafficTick(dt);driveTick(dt);boatTick(dt);interiorTick();
  weatherTick(dt);soundTick(dt);
 }
 function eraChanged(){S.eraYear=ctx.year();
  rebuildSignage(true);S.trafficAt=null;rebuildGhosts();rebuildHeroes();
  rebuildDressing();applyWeather(true);updateTrafficVisibility();rebuildTransit()}
 function tilesChanged(){S.trafficAt=null;rebuildGhosts();rebuildDressing()}
 function regionChanged(){group.visible=ctx.region()==='mi';
  if(ctx.region()==='mi'){rebuildSignage(true);S.trafficAt=null;
   rebuildHeroes();rebuildDressing();applyWeather(true);rebuildTransit()}
  updateTrafficVisibility()}
 function key(code){
  if(code==='KeyG')setGhosts(!S.ghostsOn);
  else if(code==='KeyE')toggleDrive();
  else if(code==='KeyI')toggleInterior();
 }
 function padEdge(i){ // D-pad down (13) ghosts, matching Port Huron
  if(i===13)setGhosts(!S.ghostsOn);
 }
 // initial builds (data may still be streaming; tilesChanged refreshes)
 rebuildDressing();applyWeather(true);
 return {tick,eraChanged,tilesChanged,regionChanged,key,padEdge,
  state:()=>({signage:S.signage?S.signage.total:0,signNear:S.signCounts||[],
   wx:S.wx?{tier:S.wx.tier,label:S.wx.label}:null,sound:S.soundOn,
   vehicles:S.vehicles.length,peds:S.peds.length,trains:S.trains.length,
   ghosts:S.ghostsOn,ghostCount:S.ghostCount||0,drive:!!S.drive,
   interior:!!S.interior,boat:!!S.boat,swimming:S.swimming,
   flags:S.flagCount||0,poles:S.poleCount||0,animals:S.animalCount||0,
   shops:S.shopCount||0,pools:S.poolCount||0,playgrounds:S.playCount||0,
   heroes:S.heroData?S.heroData.placements.length:0,
   photos:S.photoData?(S.photoData.spots||[]).length:0,
   transitStops:S.transitData?S.transitData.counts.stops:0,transitNear:S.transitNear||0})};
}
