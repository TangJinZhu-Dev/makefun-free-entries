// Fast bulk IBAN checksum validator (Node 22, stdlib only).
// Reads the single /input/<id>.in file, writes one "<CC> VALID|INVALID"
// line per input line to /output/<id>.out. Per line: strip spaces,
// uppercase a-z; if the first two chars are not both A-Z the answer is
// "XX INVALID"; else the IBAN is valid iff it is 15..34 chars, matches
// /^[A-Z]{2}\d{2}[A-Z0-9]+$/, and the rearranged number (first 4 chars
// moved to the end, A-Z -> 10..35) is 1 mod 97.
// One pass over the input bytes: no per-line allocations, the mod-97
// remainder is carried digit by digit and reduced whenever it passes 1e7.
import { readFileSync, writeFileSync, readdirSync } from 'node:fs';

const inDir = process.env.MAKEFUN_INPUT_DIR || '/input';
const outDir = process.env.MAKEFUN_OUTPUT_DIR || '/output';
const name = readdirSync(inDir)[0];
const b = readFileSync(inDir + '/' + name);
let s = 0;
if (b[0] === 0xef && b[1] === 0xbb && b[2] === 0xbf) s = 3; // strip UTF-8 BOM
const out = [];
const n = b.length;
while (s < n) {
  let e = b.indexOf(10, s);
  if (e < 0) e = n;
  // Walk the line's bytes, skipping spaces (0x20).
  let len = 0, ok = true, rem = 0, acc = 0;
  const first = [0, 0, 0, 0];
  for (let j = s; j < e; j++) {
    const c = b[j];
    if (c === 32) continue;
    const u = c >= 97 && c <= 122 ? c - 32 : c; // a-z -> A-Z
    const p = len++;
    if (p < 4) first[p] = u;
    if (p < 2) { if (u < 65 || u > 90) ok = false; }
    else if (p < 4) { if (u < 48 || u > 57) ok = false; }
    else if (!((u >= 48 && u <= 57) || (u >= 65 && u <= 90))) ok = false;
    if (p >= 4 && ok) {
      // Feed this char's digits into the rearranged number's mod 97.
      if (u >= 65) { const v = u - 55; acc = acc * 10 + ((v / 10) | 0); if (acc >= 1e7) acc %= 97; acc = acc * 10 + (v % 10); }
      else acc = acc * 10 + (u - 48);
      if (acc >= 1e7) acc %= 97;
    }
  }
  let ans;
  if (len < 2 || first[0] < 65 || first[0] > 90 || first[1] < 65 || first[1] > 90) {
    ans = 'XX INVALID';
  } else {
    const cc = String.fromCharCode(first[0], first[1]);
    // Feed the first 4 chars (now at the end of the rearranged number).
    for (let k = 0; k < 4 && len >= 4; k++) {
      const u = first[k];
      if (u >= 65) { const v = u - 55; acc = acc * 10 + ((v / 10) | 0); if (acc >= 1e7) acc %= 97; acc = acc * 10 + (v % 10); }
      else acc = acc * 10 + (u - 48);
      if (acc >= 1e7) acc %= 97;
    }
    rem = acc % 97;
    ans = cc + (ok && len >= 15 && len <= 34 && rem === 1 ? ' VALID' : ' INVALID');
  }
  out.push(ans);
  s = e + 1;
}
writeFileSync(outDir + '/' + name.slice(0, -3) + '.out', out.join('\n') + (out.length ? '\n' : ''));
