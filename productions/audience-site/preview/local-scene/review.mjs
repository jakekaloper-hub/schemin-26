import * as THREE from 'three';
import { GLTFLoader } from './three/examples/jsm/loaders/GLTFLoader.js';
import { SplatMesh, SparkRenderer } from './@sparkjsdev/spark/dist/spark.module.js';

function inspectGlb(bytes) {
  if (bytes.byteLength < 20) throw Error('Truncated GLB header.');
  const header = new DataView(bytes);
  const size = header.getUint32(12, true);
  if (header.getUint32(0, true) !== 0x46546c67 || header.getUint32(4, true) !== 2 ||
      header.getUint32(8, true) !== bytes.byteLength || header.getUint32(16, true) !== 0x4e4f534a ||
      size > bytes.byteLength - 20) throw Error('Expected a complete binary glTF 2.0 file.');
  const doc = JSON.parse(new TextDecoder().decode(new Uint8Array(bytes,20,size)));
  if ([...(doc.buffers || []), ...(doc.images || [])].some(x => x.uri !== undefined)) {
    throw Error('Export the GLB with embedded buffers and images.');
  }
}

// Bound expansion before handing an uploaded file to a native/WASM decoder.
async function inspectSpz(file,maxPoints) {
  const stream = file.stream().pipeThrough(new DecompressionStream('gzip')).getReader();
  const first = new Uint8Array(16);
  let used = 0, total = 0, expected = 0, points;
  try {
    for (;;) {
      const {value,done} = await stream.read();
      if (done) break;
      const length = Math.min(16-used,value.length);
      first.set(value.subarray(0,length),used); used += length; total += value.length;
      if (used === 16 && !expected) {
        const header = new DataView(first.buffer);
        const version = header.getUint32(4,true), degree = first[12];
        points = header.getUint32(8,true);
        if (header.getUint32(0,true)!==0x5053474e || ![2,3].includes(version) ||
            degree > 3 || first[13] > 24 || (first[14] & ~1)) throw Error('Use gzip SPZ v2/v3 without extensions.');
        if (!points || points > maxPoints) throw Error('SPZ exceeds the review limit of '+maxPoints+' splats.');
        expected = 16 + points*((version===2?19:20)+3*((degree+1)**2-1));
      }
      if (expected && total > expected) throw Error('SPZ attribute length mismatch.');
    }
    if (!expected || total !== expected) throw Error('Incomplete SPZ attributes.');
    return points;
  } finally {
    await stream.cancel().catch(()=>{});
  }
}

async function checkAudio(url) {
  const player = document.createElement('audio');
  player.preload = 'metadata';
  try {
    await new Promise((resolve, reject) => {
      const timer = setTimeout(() => reject(Error('Audio metadata timed out.')), 12000);
      player.onloadedmetadata = () => {
        clearTimeout(timer);
        if (Number.isFinite(player.duration) && player.duration > 0) resolve();
        else reject(Error('MP3 duration is invalid.'));
      };
      player.onerror = () => {clearTimeout(timer); reject(Error('The browser could not decode this MP3.'));};
      player.src = url;
    });
  } finally {
    player.onerror = player.onloadedmetadata = null;
    player.removeAttribute('src');
    player.load();
  }
}

function disposeProp(prop) {
  const assets = new Set();
  prop?.traverse(object => {
    if(object.geometry) assets.add(object.geometry);
    const materials = object.material ? [].concat(object.material) : [];
    for (const material of materials) {
      for(const value of Object.values(material)) if(value?.isTexture) assets.add(value);
      assets.add(material);
    }
    if(object.skeleton) assets.add(object.skeleton);
  });
  for (const asset of assets) {asset.source?.data?.close?.();asset.dispose();}
}

export async function prepareScene(files,view,mobile) {
  const byExtension = new Map(files.map(f=>[f.name.split('.').at(-1).toLowerCase(),f]));
  if(files.length!==3 || !['spz','glb','mp3'].every(k=>byExtension.has(k))) {
    throw Error('Select exactly one SPZ, one GLB and one MP3 together.');
  }
  const cap = (mobile?32:96)*1024*1024;
  if(files.some(f=>!f.size) || files.reduce((n,f)=>n+f.size,0)>cap) throw Error('Scene exceeds the local file budget.');
  const points = await inspectSpz(byExtension.get('spz'),mobile?100000:500000);
  const binary = await byExtension.get('glb').arrayBuffer();
  inspectGlb(binary);
  const manager = new THREE.LoadingManager();
  manager.setURLModifier(url=>{if(!url.startsWith('blob:'))throw Error('External GLB resources are unsupported.');return url;});
  let prop, splats, spark, audioURL, disposed = false;
  const group = new THREE.Group();
  function dispose() {
    if(disposed)return;disposed=true;
    group.removeFromParent();spark?.removeFromParent();spark?.dispose();splats?.dispose();disposeProp(prop);
    if(audioURL)URL.revokeObjectURL(audioURL);
    view.invalidate();
  }
  try {
    audioURL=URL.createObjectURL(byExtension.get('mp3'));
    await checkAudio(audioURL);
    prop = (await new GLTFLoader(manager).parseAsync(binary,'')).scene;
    let meshes = 0;
    prop.traverse(o=>{if(o.isMesh)meshes++;});
    if(!meshes)throw Error('GLB has no visible mesh.');
    splats = new SplatMesh({fileBytes:new Uint8Array(await byExtension.get('spz').arrayBuffer()),fileName:'local.spz',enableLod:false,raycastable:false});
    await splats.initialized;
    if(splats.numSplats!==points)throw Error('SPZ decoded count differs from its header.');
    // Fit both files as one object; their authored relative coordinates are preserved.
    const bounds=splats.getBoundingBox(false).union(new THREE.Box3().setFromObject(prop));
    const sphere=bounds.getBoundingSphere(new THREE.Sphere());
    if(!Number.isFinite(sphere.radius)||sphere.radius<=0)throw Error('Scene bounds are empty.');
    const scale=view.radius/sphere.radius;
    group.add(splats,prop);group.scale.setScalar(scale);
    group.position.fromArray(view.target).addScaledVector(sphere.center,-scale);
    return {audioURL,summary:points+' '+(points===1?'splat':'splats')+' and '+meshes+' GLB '+(meshes===1?'mesh':'meshes'),dispose,
      attach() {
        spark=new SparkRenderer({renderer:view.renderer,enableLod:false,onDirty:view.invalidate});
        view.scene.add(spark,group);view.invalidate();
      }
    };
  } catch(error){dispose();throw error;}
}
