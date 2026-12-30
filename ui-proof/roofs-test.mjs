#!/usr/bin/env node
// Deterministic pitched-roof geometry test. Extracts the pure ROOFS
// section from site/index.html and asserts roof form on sample
// footprints + a real building-tile sample (classification counts,
// vertex delta, build-time benchmark).
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const src = fs.readFileSync(path.join(root, 'site/index.html'), 'utf8');
const m = src.match(/\/\/ ROOFS-BEGIN[\s\S]*?\/\/ ROOFS-END/);
if (!m) { console.log('FAIL roofs section present'); process.exit(1); }
const roofTris = new Function(m[0] + '\n;return roofTris;')();

let fails = 0;
const check = (c, msg) => { console.log((c ? 'OK   ' : 'FAIL ') + msg); if (!c) fails++; };
const rect = (cx, cz, w, d, rot = 0) => {
  const c = Math.cos(rot), s = Math.sin(rot);
  return [[-w/2,-d/2],[w/2,-d/2],[w/2,d/2],[-w/2,d/2]]
    .map(([x,z]) => [cx + x*c - z*s, cz + x*s + z*c]);
};
function audit(name, r, eave) {
  let nan = 0, below = 0, maxY = -1e18, upNormals = 0, tris = 0;
  for (const t of r.tris) {
    tris++;
    for (let i = 0; i < 9; i++) if (!Number.isFinite(t[i])) nan++;
    for (const y of [t[1], t[4], t[7]]) { if (y < eave - 0.001) below++; maxY = Math.max(maxY, y); }
    const ux = t[3]-t[0], uy = t[4]-t[1], uz = t[5]-t[2];
    const vx = t[6]-t[0], vy = t[7]-t[1], vz = t[8]-t[2];
    const ny = uz*vx - ux*vz;
    if (Math.abs(ny) > 0.001) upNormals++;
  }
  check(nan === 0, `${name}: no NaN`);
  check(below === 0, `${name}: no roof vertex below wall top`);
  if (r.type !== 'flat') {
    check(maxY > eave + 0.9, `${name}: ridge above eave (rise ${(maxY-eave).toFixed(2)}m)`);
    check(upNormals >= Math.ceil(tris/2), `${name}: slope normals have vertical component (${upNormals}/${tris})`);
  }
  return r;
}

// house rect -> pitched
let r = audit('house rect', roofTris(rect(0,0,14,9), {kind:'house',h:5,base:100,profile:'plainwell-traditional',detail:true}), 105);
check(r.type === 'gable' || r.type === 'hip', `house rect pitched (${r.type})`);
check(r.tris.some(t => t[9] === 'wall') || r.type === 'hip', 'gable ends wall colour (or hip)');
// rotated house
r = audit('house rotated', roofTris(rect(500,500,16,10,0.6), {kind:'yes',h:4.6,base:0,detail:true}), 4.6);
check(r.type !== 'flat', `rotated unknown pitched (${r.type})`);
// L-shape -> hip tent over polygon, never broken
const L = [[0,0],[20,0],[20,6],[7,6],[7,16],[0,16]];
r = audit('L-shape house', roofTris(L, {kind:'house',h:5,base:0,detail:true}), 5);
check(r.type === 'hip', `L-shape hip fallback (${r.type}, fill ${r.fill?.toFixed(2)})`);
// large commercial / industrial / school -> flat retained
for (const [kind,w,d,h] of [['commercial',60,40,7],['industrial',80,45,9],['school',70,35,8],['warehouse',55,40,8],['office',30,24,18]]) {
  r = roofTris(rect(0,0,w,d), {kind,h,base:0,detail:true});
  check(r.type === 'flat' && r.tris.length === 0, `${kind} flat retained`);
}
// large unknown -> flat; small unknown -> pitched
check(roofTris(rect(0,0,50,34), {kind:'yes',h:8,base:0,detail:true}).type === 'flat', 'large unknown flat');
check(roofTris(rect(0,0,12,9), {kind:'yes',h:4.5,base:0,detail:true}).type !== 'flat', 'small unknown pitched');
// church steep gable
r = audit('church', roofTris(rect(0,0,30,16), {kind:'church',h:9,base:0,detail:true}), 9);
check(r.type === 'gable' && r.rise > 3.5, `church steep gable (rise ${r.rise.toFixed(2)})`);
// barn, garage, ranch
check(roofTris(rect(0,0,18,11), {kind:'barn',h:6,base:0,detail:true}).type === 'gable', 'barn gable');
check(roofTris(rect(0,0,7,6), {kind:'garage',h:3,base:0,detail:true}).type !== 'flat', 'garage pitched');
r = roofTris(rect(0,0,18,10), {kind:'house',h:4.2,base:0,profile:'portage-suburban-ranch',detail:true});
check(r.type !== 'flat' && r.rise < 2.6, `ranch low pitch (${r.type}, rise ${r.rise.toFixed(2)})`);
// far LOD -> flat; degenerate -> flat, no crash
check(roofTris(rect(0,0,14,9), {kind:'house',h:5,base:0,detail:false}).type === 'flat', 'far LOD flat cap');
check(roofTris([[0,0],[1,1]], {kind:'house',h:5,base:0,detail:true}).type === 'flat', 'degenerate flat');
check(roofTris(rect(0,0,2,2), {kind:'shed',h:2.4,base:0,detail:true}).type === 'flat', 'tiny shed flat');
// deterministic
const a = JSON.stringify(roofTris(rect(123,456,15,10,0.3), {kind:'yes',h:5,base:0,detail:true}));
const b = JSON.stringify(roofTris(rect(123,456,15,10,0.3), {kind:'yes',h:5,base:0,detail:true}));
check(a === b, 'deterministic seeded form');

// real tile sample: classification + vertex delta + benchmark
const tileDir = path.join(root, 'site/data/tiles');
const files = fs.readdirSync(tileDir).filter(f => f.startsWith('buildings_')).sort();
let sample = [];
for (const f of files) {
  sample.push(...JSON.parse(fs.readFileSync(path.join(tileDir, f), 'utf8')));
  if (sample.length >= 20000) break;
}
sample = sample.slice(0, 20000);
const counts = {gable:0, hip:0, flat:0};
let roofVerts = 0, capVertsApprox = 0, bad = 0;
const t0 = performance.now();
for (const bd of sample) {
  const rr = roofTris(bd.p, {kind:bd.kind, h:bd.h||6, base:0,
    profile:bd.facade?bd.facade.profile:'', detail:true});
  counts[rr.type]++;
  roofVerts += rr.tris.length * 3;
  capVertsApprox += Math.max(3, (bd.p.length - 2)) * 3;
  for (const t of rr.tris) for (let i = 0; i < 9; i++) if (!Number.isFinite(t[i])) bad++;
}
const ms = performance.now() - t0;
console.log(`sample ${sample.length} buildings: gable ${counts.gable}, hip ${counts.hip}, flat ${counts.flat}`);
console.log(`roof verts ${roofVerts} vs flat-cap approx ${capVertsApprox} (delta ${roofVerts-capVertsApprox})`);
console.log(`roofTris benchmark: ${ms.toFixed(1)}ms for ${sample.length} buildings`);
check(counts.gable + counts.hip > sample.length * 0.5, 'majority of real sample pitched');
check(bad === 0, 'real sample: no NaN vertices');
check(ms < 5000, 'benchmark within budget');

console.log(fails ? `RESULT: ${fails} FAIL` : 'RESULT: ALL OK');
process.exit(fails ? 1 : 0);
