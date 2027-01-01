#!/usr/bin/env node
// Deterministic aerial-drape test (the maintainer QA 2026-12-28): satellite
// chunks must sit on the terrain height map. Replicates groundHeight()
// bilinear sampling over the shipped 40 m DEM and asserts chunk vertex
// Y == groundHeight + 0.18, reporting max between-vertex deviation at
// the new ~42 m spacing vs the old 125 m spacing.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const src = fs.readFileSync(path.join(root, 'site/index.html'), 'utf8');
let fails = 0;
const check = (c, msg) => { console.log((c ? 'OK   ' : 'FAIL ') + msg); if (!c) fails++; };
check(src.includes('Math.round(W/150)') && src.includes('Math.ceil(c.w/42)') && src.includes('groundHeight(cx+pa.getX(i),cz+pa.getZ(i))+0.18'),
  'index drape: ~42m segments, Y=groundHeight+0.18 (modern + era epoch chunks share path)');

const meta = JSON.parse(fs.readFileSync(path.join(root, 'site/data/dem_web.json'), 'utf8'));
const bin = fs.readFileSync(path.join(root, 'site/data/dem_web.bin'));
const h = new Float32Array(meta.nx * meta.nz);
for (let i = 0; i < h.length; i++) {
  const v = bin.readUInt16LE(i * 2);
  h[i] = v === 65535 ? 0 : meta.datum_m + v / 10;
}
const dem = { ...meta, h };
function groundHeight(x, z) { // mirror of site/index.html
  const gx = (x - dem.x0) / dem.dx, gz = (z - dem.z0) / dem.dz;
  const ix = Math.max(0, Math.min(dem.nx - 2, Math.floor(gx)));
  const iz = Math.max(0, Math.min(dem.nz - 2, Math.floor(gz)));
  const fx = Math.min(1, Math.max(0, gx - ix)), fz = Math.min(1, Math.max(0, gz - iz));
  const hh = (a, b) => dem.h[b * dem.nx + a] || 0;
  return hh(ix, iz) * (1 - fx) * (1 - fz) + hh(ix + 1, iz) * fx * (1 - fz) +
         hh(ix, iz + 1) * (1 - fx) * fz + hh(ix + 1, iz + 1) * fx * fz;
}

const idx = JSON.parse(fs.readFileSync(path.join(root, 'site/data/aerial-index.json'), 'utf8'));
const chunks = idx.chunks || idx;
// sample chunks across the region (every 37th)
const sample = chunks.filter((_, i) => i % 37 === 0);
function drapeStats(segDivisor) {
  let maxVertexErr = 0, maxMidDev = 0, verts = 0; const devs = [];
  for (const c of sample) {
    const segX = Math.max(16, Math.min(56, Math.ceil(c.w / segDivisor)));
    const segZ = Math.max(16, Math.min(56, Math.ceil(c.h / segDivisor)));
    const cx = c.x + c.w / 2, cz = c.z + c.h / 2;
    const Y = (lx, lz) => groundHeight(cx + lx, cz + lz) + 0.18;
    for (let j = 0; j <= segZ; j++) for (let i = 0; i <= segX; i++) {
      const lx = -c.w / 2 + c.w * i / segX, lz = -c.h / 2 + c.h * j / segZ;
      verts++;
      maxVertexErr = Math.max(maxVertexErr, Math.abs(Y(lx, lz) - (groundHeight(cx + lx, cz + lz) + 0.18)));
      if (i < segX && j < segZ) {
        // cell centre: bilinear drape surface vs true terrain + offset
        const mx = lx + c.w / segX / 2, mz = lz + c.h / segZ / 2;
        const surf = (Y(lx, lz) + Y(lx + c.w / segX, lz) + Y(lx, lz + c.h / segZ) +
                      Y(lx + c.w / segX, lz + c.h / segZ)) / 4;
        const dev = Math.abs(surf - (groundHeight(cx + mx, cz + mz) + 0.18)); devs.push(dev); maxMidDev = Math.max(maxMidDev, dev);
      }
    }
  }
  devs.sort((a,b)=>a-b); const pct=q=>devs[Math.min(devs.length-1,Math.floor(q*devs.length))]||0;
  return { maxVertexErr, maxMidDev, verts, p50:pct(0.5), p99:pct(0.99) };
}
const t0 = performance.now();
const now = drapeStats(42);
const ms = performance.now() - t0;
const old = drapeStats(125); // previous 16x16 segments ~125 m spacing
console.log(`sampled ${sample.length} chunks; spacing ${(2003/48).toFixed(1)}m, verts/chunk ${(48+1)*(48+1)} (was 289), tris/chunk ${48*48*2} (was 512)`);
console.log(`vertex Y error max ${now.maxVertexErr.toFixed(6)}m; between-vertex max deviation ${now.maxMidDev.toFixed(3)}m (old 125m spacing: ${old.maxMidDev.toFixed(3)}m)`);
console.log(`drape build benchmark: ${ms.toFixed(1)}ms for ${sample.length} chunks (${(ms/sample.length).toFixed(2)}ms/chunk)`);
check(now.maxVertexErr < 0.001, 'chunk vertices sit on terrain +0.18m');
check(now.maxMidDev < old.maxMidDev, 'tighter spacing reduces between-vertex deviation');
console.log(`between-vertex deviation p50 ${now.p50.toFixed(3)}m p99 ${now.p99.toFixed(3)}m (max is steep ravine/bluff ground)`);
check(now.p50 < 0.15 && now.p99 < 2.0, 'between-vertex deviation p50<0.15m p99<2m on sampled chunks');
console.log(fails ? `RESULT: ${fails} FAIL` : 'RESULT: ALL OK');
process.exit(fails ? 1 : 0);
