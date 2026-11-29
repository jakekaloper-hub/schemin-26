import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync,existsSync,mkdtempSync,mkdirSync,rmSync,copyFileSync,symlinkSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {produceWaterEvidence,decodePng,roiDifference,reviewRegions} from '../tools/water-pixel-evidence.mjs';

const captureDir=fileURLToPath(new URL('../evidence/gpu-wetlands-temporal-f31d5ed-20261129/',import.meta.url));
const resultDir=fileURLToPath(new URL('../evidence/gpu-wetlands-water-region-f31d5ed-20261129/',import.meta.url));
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');
const source=JSON.parse(readFileSync(join(captureDir,'manifest.json'),'utf8'));
const pin='27f377ed531feb03d2604988ed7756a7b4d7c20b63a6830fda300d9dd6b41cd5';

test('latest physical capture generates deterministic water-focused region evidence using prior rectangles',()=>{
 const tmp=mkdtempSync(join(tmpdir(),'cw-current-roi-'));
 try{
  const out=join(tmp,'evidence'),result=produceWaterEvidence(captureDir,out);
  assert.equal(result.sourceRevision,'f31d5ed9238466b75efcb1b5931f32da3434bd1d');
  assert.equal(result.captureManifestSha256,pin);
  assert.equal(result.captureManifest,'../gpu-wetlands-temporal-f31d5ed-20261129/manifest.json');
  assert.equal(result.status,'CANDIDATE_NOT_APPROVED');assert.equal(result.publicationAuthorized,false);
  assert.match(result.purpose,/NOT_WATER_ONLY_SEGMENTATION/);
  assert.deepEqual(result.sites.map(s=>s.moving.changed),[45,123,476]);
  assert.equal(result.motionThreshold,12);assert.equal(result.controlThreshold,0);
  for(const s of result.sites){
   assert.deepEqual(s.waterRegion,reviewRegions[s.slug].water);
   assert.deepEqual(s.stableControlRegion,reviewRegions[s.slug].static);
   assert.equal(s.staticControl.peakDelta,0);assert.equal(s.paused.peakDelta,0);
   const file=join(out,s.derivedFile),bytes=readFileSync(file);
   assert.equal(hash(bytes),s.derivedSha256);
   assert.deepEqual(bytes,readFileSync(join(resultDir,s.derivedFile)));
   const png=decodePng(file);assert.deepEqual([png.width,png.height],s.derivedDimensions);
   for(const cap of s.originalFiles){
    const original=source.captures.find(c=>c.file===cap.file);
    assert.equal(cap.sha256,original.sha256);
    assert.equal(hash(readFileSync(join(captureDir,cap.file))),cap.sha256);
   }
  }
  assert.deepEqual(readFileSync(join(out,'manifest.json')),readFileSync(join(resultDir,'manifest.json')));
  assert.throws(()=>produceWaterEvidence(captureDir,out),/EVIDENCE_FOLDER_ALREADY_EXISTS/);
 }finally{rmSync(tmp,{recursive:true,force:true});}
});

test('unknown or modified manifest and tampered PNG fail before emitting artifacts',()=>{
 const tmp=mkdtempSync(join(tmpdir(),'cw-current-roi-negative-'));
 try{
  const input=join(tmp,'input'),out=join(tmp,'out');mkdirSync(input);
  const manifest=join(input,'manifest.json');
  writeFileSync(manifest,JSON.stringify({...source,publicationAuthorized:true}));
  assert.throws(()=>produceWaterEvidence(input,out),/UNVERIFIED_PHYSICAL_CAPTURE_MANIFEST/);
  assert.equal(existsSync(out),false);
  writeFileSync(manifest,JSON.stringify(source));
  assert.throws(()=>produceWaterEvidence(input,out),/UNVERIFIED_PHYSICAL_CAPTURE_MANIFEST/);
  assert.equal(existsSync(out),false);
  copyFileSync(join(captureDir,'manifest.json'),manifest);
  for(const c of source.captures){
   const target=join(input,c.file);
   if(c.file==='temple-01-moving.png')copyFileSync(join(captureDir,c.file),target);
   else symlinkSync(join(captureDir,c.file),target);
  }
  const target=join(input,'temple-01-moving.png'),bytes=readFileSync(target);
  // Append a byte: valid PNG payload but incorrect file hash/length.
  writeFileSync(target,Buffer.concat([bytes,Buffer.from([0])]));
  assert.throws(()=>produceWaterEvidence(input,out),/CAPTURE_HASH_MISMATCH/);
  assert.equal(existsSync(out),false);
 }finally{rmSync(tmp,{recursive:true,force:true});}
});

test('control threshold zero detects subthreshold RGB motion',()=>{
 const image=decodePng(join(captureDir,'temple-01-moving.png'));
 const modified={...image,pixels:Buffer.from(image.pixels)};
 modified.pixels[0]^=1;
 assert.equal(roiDifference(image,modified,[0,0,1,1],12).changed,0);
 assert.equal(roiDifference(image,modified,[0,0,1,1],0).changed,1);
});
