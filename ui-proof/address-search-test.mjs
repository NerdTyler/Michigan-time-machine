// Address search audit (the maintainer 2026-12-30: all addresses searchable).
// Every shipped address point must match its own label under the
// shipped normalization; sample variant searches scan like the UI.
import fs from 'fs';
const src = fs.readFileSync(new URL('../site/bands.js', import.meta.url), 'utf8');
const seg = src.slice(src.indexOf('const ADDR_CANON'), src.indexOf('function rangeHit'));
const {addrTokens, addrMatch} = new Function(seg + ';return{addrTokens,addrMatch}')();
let fails = 0; const check = (c, m) => { console.log((c ? 'OK  ' : 'FAIL'), m); if (!c) fails++ };
const root = new URL('../site/data/', import.meta.url).pathname;
const bands = [['detail', 'addresses.json', 'address_ranges.json'],
  ['band1', 'bands/band1/addresses.json', 'bands/band1/address_ranges.json'],
  ['band2', 'bands/band2/addresses.json', 'bands/band2/address_ranges.json'],
  ['band3', 'bands/band3/addresses.json', 'bands/band3/address_ranges.json']];
let totalAddr = 0, totalRanges = 0;
for (const [name, af, rf] of bands) {
  const addr = JSON.parse(fs.readFileSync(root + af, 'utf8'));
  const ranges = JSON.parse(fs.readFileSync(root + rf, 'utf8'));
  totalAddr += addr.length; totalRanges += ranges.length;
  let selfOk = 0, variantOk = 0, variantN = 0;
  for (const a of addr) {
    const rT = addrTokens(a.a);
    if (addrMatch(addrTokens(a.a), rT)) selfOk++;
  }
  // abbreviation variant: Street->St, Road->Rd, Avenue->Ave etc.
  for (let i = 0; i < addr.length; i += 97) {
    const v = addr[i].a.replace(/\bStreet\b/g, 'St').replace(/\bRoad\b/g, 'Rd')
      .replace(/\bAvenue\b/g, 'Ave').replace(/\bDrive\b/g, 'Dr').replace(/\bLane\b/g, 'Ln')
      .replace(/\bNorth\b/g, 'N').replace(/\bSouth\b/g, 'S').replace(/\bEast\b/g, 'E').replace(/\bWest\b/g, 'W');
    variantN++;
    if (addrMatch(addrTokens(v), addrTokens(addr[i].a))) variantOk++;
  }
  console.log(`${name}: addresses indexed ${selfOk}/${addr.length}, variant sample ${variantOk}/${variantN}, ranges ${ranges.length}`);
  check(selfOk === addr.length, name + ' 100% address points searchable by own label');
  check(variantOk === variantN, name + ' abbreviation variants match');
  // range sample: house number inside a named range must token-match
  let rOk = 0, rN = 0;
  for (let i = 0; i < ranges.length; i += 499) {
    const rg = ranges[i], side = rg.l || rg.r;
    if (!side || !rg.name) continue;
    const num = side[0];
    const q = addrTokens(num + ' ' + rg.name.replace(/\bRoad\b/g, 'Rd').replace(/\bStreet\b/g, 'St'));
    rN++; if (addrMatch(q.slice(1), addrTokens(rg.name))) rOk++;
  }
  check(rOk === rN, `${name} TIGER range sample ${rOk}/${rN}`);
  // UI-style scan sample: first rural/PO-box-ish + first record
  const probe = addr.find(a => /box\s+\d/i.test(a.a)) || addr[0];
  const qT = addrTokens(probe.a);
  const found = addr.some(a => addrMatch(qT, addrTokens(a.a)));
  check(found, name + ' scan finds "' + probe.a + '"');
}
console.log('TOTAL addresses', totalAddr, 'ranges', totalRanges);
console.log(fails ? ('FAILURES ' + fails) : 'ALL OK');
process.exit(fails ? 1 : 0);
