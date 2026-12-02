/** Authored regional visualization candidates. No new locations, characters or canon.
 * Geometry is local to existing Atlas anchors; all dimensions remain illustrative.
 * THREE is injected so the same asset code can be inspected in Node and rendered offline.
 */
/** Periodic curved grain for the existing repeating regional wood texture.
 * Pure optical relief; no geometry, material ownership, or source changes.
 */
export function regionalWoodGrain(u,v){
  const turn=2*Math.PI;
  const bend=1.2*Math.sin(turn*2*v)+.24*Math.sin(turn*(u+3*v));
  return Math.pow(.5+.5*Math.sin(turn*18*u+bend),7)*48;
}
/** Smooth shoulders on the existing staggered masonry mortar field.
 * Coordinates are normalized to the existing 128-texel repeat tile.
 * Full mortar and stone face levels remain unchanged; no geometry or canon.
 */
export function regionalStoneFace(u,v){
  const x=u*128,y=v*128,course=Math.floor(y/32);
  const distance=(p,period)=>{
    const q=p-period*Math.floor(p/period);
    return Math.min(q,period-q);
  };
  const bevel=d=>{
    const t=Math.max(0,Math.min(1,(d-1)/2));
    return t*t*(3-2*t);
  };
  return bevel(distance(x+Math.abs(course%2)*32-1,64))
    *bevel(distance(y-1,32));
}
/** Periodic multiscale reflectance for the existing regional repeat tile.
 * Coherent broad variation survives mip filtering; fine variation is bounded.
 * This is optical candidate detail, not a record of weathering or history.
 */
export function regionalSurfaceVariation(u,v){
  const turn=2*Math.PI;
  const broad=Math.sin(turn*(3*u+2*v)+.35)*Math.cos(turn*(u-3*v)+.8);
  const mid=Math.sin(turn*(7*u-5*v)+.1)*Math.cos(turn*(5*u+4*v)+.7);
  const fine=Math.sin(turn*(23*u+17*v)+.4)*Math.cos(turn*(19*u-21*v)+.2);
  return .60*broad+.25*mid+.15*fine;
}
export function buildRegionalAssets(THREE, bindings, height, {templeHero=false,templeChannel=false,templeTerrain=false,templeMasonry=false,templeCascade=false,visualGround=height}={}) {
  templeMasonry=templeMasonry&&templeHero&&templeChannel;
  templeCascade=templeCascade&&templeMasonry;
  const root=new THREE.Group(); root.name='Southern Wetlands · candidate environment';
  const locations=[],water=[],ambientMotion=[],materials=new Map(),geometries=new Set(),textures=new Set(); let disposed=false;
  // Shared illumination for the four unlit, animated Wetlands plant materials.
  // Keep this independent of the ordinary motion clock and explicit pause.
  const ambientLight={value:1};
  function texture(kind){const n=128,a=new Uint8Array(n*n*4);for(let y=0;y<n;y++)for(let x=0;x<n;x++){const noise=regionalSurfaceVariation((x+.5)/n,(y+.5)/n);let v=220+noise*16;if(kind==='stone'){const face=regionalStoneFace((x+.5)/n,(y+.5)/n);v=128+92*face+noise*(10+6*face);}else if(kind==='wood')v-=regionalWoodGrain((x+.5)/n,(y+.5)/n);const i=(y*n+x)*4;a[i]=a[i+1]=a[i+2]=Math.max(0,Math.min(255,v));a[i+3]=255;}const t=new THREE.DataTexture(a,n,n);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(2,2);t.magFilter=THREE.LinearFilter;t.minFilter=THREE.LinearMipmapLinearFilter;t.generateMipmaps=true;t.colorSpace=THREE.SRGBColorSpace;t.needsUpdate=true;textures.add(t);return t;}
  const stoneTexture=texture('stone'),woodTexture=texture('wood');
  const mat=(color,roughness=.88)=>{const key=color+':'+roughness;if(!materials.has(key)){const stoneColors=['#b4ad89','#ddd2a6','#e4d8b3','#997856'];const woody=['#6b4c33','#665340'];const t=stoneColors.includes(color)?stoneTexture:woody.includes(color)?woodTexture:null;materials.set(key,new THREE.MeshStandardMaterial({color,roughness,metalness:0,map:t,bumpMap:t,bumpScale:t?.08:0}));}return materials.get(key);};
  const stone=mat('#b4ad89'),edge=mat('#ddd2a6'),moss=mat('#4d6d3b'),dark=mat('#54604a'),wood=mat('#6b4c33'),trunk=mat('#665340'),leaf=mat('#35684a'),leafLight=mat('#77944b'),leafDark=mat('#234d43');
  const mesh=(g,geo,material,x,y,z)=>{geometries.add(geo);const o=new THREE.Mesh(geo,material);o.position.set(x,y,z);o.castShadow=true;o.receiveShadow=true;g.add(o);return o;};
  const box=(g,x,y,z,w,h,d,m)=>mesh(g,new THREE.BoxGeometry(w,h,d),m,x,y+h/2,z);
  const cyl=(g,x,y,z,r1,r2,h,m,n=10)=>mesh(g,new THREE.CylinderGeometry(r1,r2,h,n),m,x,y+h/2,z);
  const rock=(g,x,y,z,sx,sy,sz,m=stone)=>{const o=mesh(g,new THREE.IcosahedronGeometry(1,2),m,x,y,z);o.scale.set(sx,sy,sz);o.rotation.set(.19+x*.07,z*.16,.1);return o;};
  const branch=(g,a,b,r,m=trunk)=>{const av=new THREE.Vector3(...a),bv=new THREE.Vector3(...b),v=bv.clone().sub(av);const o=mesh(g,new THREE.CylinderGeometry(r*.62,r,v.length(),7),m,...av.clone().add(bv).multiplyScalar(.5).toArray());o.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),v.normalize());return o;};
  function canopy(g,x,y,z,scale=1,tint=leaf){
    // Preserve the original tapered trunk and branch attachments; add only
    // illustrative bark relief inside its radius, with both end rings held.
    const h=2.5*scale,geo=new THREE.CylinderGeometry(.15*scale,.30*scale,h,24,12);
    const pos=geo.getAttribute('position'),colors=[],seed=x*.71+z*.43;
    for(let k=0;k<pos.count;k++){
      const px=pos.getX(k),py=pos.getY(k),pz=pos.getZ(k),r=Math.hypot(px,pz);
      const t=Math.max(0,Math.min(1,py/h+.5)),angle=r>1e-6?Math.atan2(pz,px):0;
      const flute=.5+.5*Math.cos(angle*7+seed+.45*Math.sin(t*7));
      const grain=.5+.5*Math.sin(angle*11-seed+t*17);
      const hold=Math.sin(Math.PI*t)**2;
      const inset=(.125*flute**2+.035*grain)*hold;
      pos.setXYZ(k,px*(1-inset),py,pz*(1-inset));
      const tone=.60+.26*(1-flute)+.10*grain;
      colors.push(tone,tone*.94,tone*.85+.06);
    }
    pos.needsUpdate=true;geo.setAttribute('color',new THREE.Float32BufferAttribute(colors,3));
    geo.computeVertexNormals();geo.computeBoundingSphere();
    reconcileCylinderSideSeam(geo);
    if(!materials.has('temple-bark')){const m=trunk.clone();m.vertexColors=true;materials.set('temple-bark',m);}
    const stem=mesh(g,geo,materials.get('temple-bark'),x,y+h/2,z);
    geo.name='Candidate Temple recessed bark trunk';stem.name=geo.name;
    stem.userData={templeCanopyPart:'trunk',sourceLandmark:'dense vegetation',
      visualAuthority:'CANDIDATE_NOT_APPROVED',originalRadiusEnvelopePreserved:true,
      navigable:false,routeIds:[],principalCharacters:[]};
    // Temple-only dense vegetation: retain the three original crown lobes per
    // stand, sculpting irregular leaf clusters within their original envelopes.
    for(let j=0;j<3;j++){
      const a=j*2.1+.3;
      branch(g,[x,y+1.5*scale,z],[x+Math.cos(a)*.7*scale,y+2.7*scale,z+Math.sin(a)*.7*scale],.09*scale);
      const base=j===1?leafLight:tint,key='temple-canopy:'+base.color.getHexString();
      if(!materials.has(key)){const m=base.clone();m.vertexColors=true;materials.set(key,m);}
      const o=rock(g,x+Math.cos(a)*.65*scale,y+3.05*scale,z+Math.sin(a)*.65*scale,1.1*scale,.75*scale,.95*scale,materials.get(key));
      const geo=o.geometry,p=geo.getAttribute('position'),colors=[];
      const seed=x*.71+z*.43+j*1.37;
      for(let k=0;k<p.count;k++){
        const px=p.getX(k),py=p.getY(k),pz=p.getZ(k);
        // Continuous Cartesian fields avoid azimuth seams and pole artifacts.
        const cluster=.5+.5*Math.sin(px*8.7+pz*4.1+seed)*Math.cos(py*9.3-pz*5.7);
        const leafGrain=.5+.5*Math.sin(px*17.2+py*11.6-seed)*Math.sin(pz*15.3-py*6.8);
        const inset=.145*(.65*cluster*cluster+.35*leafGrain);
        p.setXYZ(k,px*(1-inset),py*(1-inset),pz*(1-inset));
        const sunward=.5+.5*py;
        const tone=.56+.23*sunward+.12*(1-cluster)+.09*leafGrain;
        colors.push(tone*.95,tone,tone*.87+.065);
      }
      p.needsUpdate=true;geo.setAttribute('color',new THREE.Float32BufferAttribute(colors,3));
      smoothSculptedCrownNormals(geo);
      geo.name='Candidate Temple irregular dense canopy crown';o.name=geo.name;
      o.userData={templeCanopyPart:'crown',sourceLandmark:'dense vegetation',
        visualAuthority:'CANDIDATE_NOT_APPROVED',originalLobeEnvelopePreserved:true,
        navigable:false,routeIds:[],principalCharacters:[]};
    }
  }
  // Shared finite polar phase for all regional water and landing-ring shaders.
  const wetlandPolarGLSL=`float wetlandPolarAngle(float y,float x){
          // GLSL atan(y,x) is undefined for x=0. Keep cardinal axes finite,
          // including the exact disk center, before applying existing masks.
          if(x==0.)return sign(y)*1.5707963267948966;
          return atan(y,x);
        }`;
  function waterMaterial(kind,color){
    // Local candidate current direction/speed: visualization only, no new hydrology canon.
    const wetland=kind==='swamp'||kind==='channel';
    const flow=kind==='channel'?new THREE.Vector2(-.034,.013):kind==='swamp'?new THREE.Vector2(.012,-.009):new THREE.Vector2(0,0);
    const m=new THREE.ShaderMaterial({fog:true,uniforms:{...THREE.UniformsUtils.clone(THREE.UniformsLib.fog),uTime:{value:0},uLightLevel:{value:1},uColor:{value:new THREE.Color(color)},uFall:{value:kind==='waterfall'?1:0},uRiver:{value:kind==='river'?1:0},uWetland:{value:wetland?1:0},uChannel:{value:kind==='channel'?1:0},uPond:{value:kind==='pond'?1:0},uPlunge:{value:kind==='pool'?1:0},uFlow:{value:flow},uSheenGain:{value:kind==='swamp'?.42:kind==='channel'?.62:0},uBankContact:{value:kind==='swamp'?.76:kind==='channel'?.42:0},uRootSiteCount:{value:0},uRootSites:{value:Array.from({length:5},()=>new THREE.Vector2(0,0))},uPadSiteCount:{value:0},uPadSites:{value:Array.from({length:12},()=>new THREE.Vector2(0,0))},uIslandSiteCount:{value:0},uIslandSites:{value:Array.from({length:4},()=>new THREE.Vector4(0,0,0,0))},uTimberContact:{value:0},uTimberSegment:{value:new THREE.Vector4(0,0,0,0)}},transparent:true,depthWrite:false,side:THREE.DoubleSide,
      vertexShader:`uniform float uTime;uniform float uWetland;uniform float uFall;uniform float uRiver;uniform float uPlunge;uniform float uPond;uniform float uChannel;uniform float uRootSiteCount;uniform vec2 uRootSites[5];uniform float uPadSiteCount;uniform vec2 uPadSites[12];uniform float uIslandSiteCount;uniform vec4 uIslandSites[4];uniform float uTimberContact;uniform vec4 uTimberSegment;uniform vec2 uFlow;varying vec2 vUv;varying vec3 vWorld;
        #include <fog_pars_vertex>
        ${wetlandPolarGLSL}
          void main(){
          vec3 p=position;
          if(uFall>.5){
            // Flex the EXISTING falling sheet without moving source-bounded edges.
            float sideHold=sin(uv.x*3.14159265);
            float endHold=sin(uv.y*3.14159265);
            float folds=sin(uv.x*17.-uTime*2.2+uv.y*7.8)
              +.38*sin(uv.x*29.+uTime*1.45-uv.y*9.3);
            p.z+=.10*sideHold*endHold*folds;
            // Source-bounded sheet shear: two downstream flow harmonics move
            // ONLY interior vertices laterally. Its original crest, landing,
            // and both side edges stay fixed, and it runs on ordinary water
            // time even when El Niño suppresses regional storm weather.
            float lateralCurrent=sin(uv.y*12.6-uTime*2.35+uv.x*5.4)
              +.34*sin(uv.y*24.1-uTime*3.9-uv.x*8.1);
            p.x+=.019*sideHold*sideHold*endHold*lateralCurrent;
          }
          if(uWetland>.5){
            // Animated surface relief, NOT a storm or revised current/topology claim.
            vec2 heading=normalize(uFlow+vec2(.0001,.0001));
            float phase=dot(uv-vec2(.5),heading)*30.-uTime*1.16;
            float crest=sin(phase)+.35*sin((uv.x+uv.y)*57.+uTime*.71);
            float shoreHold=1.-smoothstep(.65,.96,length((uv-vec2(.5))*2.));
            p.z+=crest*.018*shoreHold;
            // Existing channel flow ribbons now have a restrained moving surface.
            // Edge falloff retains the old water disk and unchanged shoreline.
            if(uChannel>.5){
              vec2 channelAlong=normalize(uFlow);
              vec2 channelAcross=vec2(-channelAlong.y,channelAlong.x);
              vec2 channelP=(uv-vec2(.5))*2.;
              float channelDistance=length(channelP);
              float channelLong=dot(channelP,channelAlong);
              float channelCross=dot(channelP,channelAcross);
              float channelBend=sin(channelLong*8.-uTime*.26)*.036;
              float channelPhase=(channelCross+channelBend)*31.
                +channelLong*7.-uTime*.90;
              float channelShear=smoothstep(.12,.68,abs(channelCross))
                *(1.-smoothstep(.75,.98,channelDistance));
              p.z+=.009*sin(channelPhase)*channelShear*shoreHold;
              // Physical contact at the existing optical bank crest; a wider
              // ridge reaches the coarse near-bank ring, never the outer rim.
              float channelBankAngle=wetlandPolarAngle(channelP.y,channelP.x);
              float channelBankWobble=sin(channelBankAngle*9.+uTime*.31)*.009
                +sin(channelBankAngle*17.-uTime*.20)*.006;
              float channelBankDistance=channelDistance-(.90+channelBankWobble);
              float channelBankRidge=1.-smoothstep(0.,.075,abs(channelBankDistance));
              float channelBankBreakup=.45+.55*(.5+.5*sin(channelBankAngle*13.+uTime*.63));
              float channelBankHold=smoothstep(.76,.84,channelDistance)
                *(1.-smoothstep(.94,.99,channelDistance));
              p.z+=.006*channelBankRidge*channelBankBreakup*channelBankHold;
            }
            // Mud Dogs bank-contact water physically laps against the EXISTING
            // circular shoreline. Only this swamp has rooted stand sites;
            // this separate lap component leaves all outer edge vertices fixed.
            // Ordinary uTime is independent of El Niño's weather calm.
            if(uRootSiteCount>.5){
              vec2 bankPoint=(uv-vec2(.5))*2.;
              float lapRadius=length(bankPoint);
              float lapAngle=wetlandPolarAngle(bankPoint.y,bankPoint.x);
              float lapBand=smoothstep(.76,.84,lapRadius)
                *(1.-smoothstep(.94,.99,lapRadius));
              float lapPhase=lapRadius*55.-uTime*2.15-1.7
                +.43*sin(lapAngle*7.+uTime*.27);
              float lapBreak=.55+.45*sin(lapAngle*11.-uTime*.43);
              float lapCrest=pow(max(sin(lapPhase),0.),3.);
              // Broader physical crest for the inherited coarse near-bank ring.
              // Align at r=.90; keep fine peaks, original envelope and cap.
              float lapBroadCrest=pow(max(sin(lapPhase-(lapRadius-.90)*37.),0.),2.);
              lapCrest=max(lapCrest,.65*lapBroadCrest);
              p.z+=.010*lapBand*lapBreak*lapCrest;
            }
            // Root ripples physically affect only the existing swamp mesh.
            // Reuse the five tree-wake sites, phase and perimeter fade; no added surface.
            if(uRootSiteCount>.5){
              float rootRelief=0.;
              for(int i=0;i<5;i++){
                if(float(i)>=uRootSiteCount)break;
                float rootDistance=length((uv-uRootSites[i])*vec2(21.,16.4));
                float rootFade=1.-smoothstep(.55,3.25,rootDistance);
                float rootPulse=pow(max(sin(rootDistance*7.1-uTime*1.6),0.),6.);
                // A longer physical wavelength reaches the inherited coarse
                // disk vertices between fine optical crests. Retain the same
                // root envelope, fine peaks, maximum relief and ordinary clock.
                float rootBroadCrest=pow(max(sin(rootDistance*2.4-uTime*1.6),0.),2.);
                rootRelief=max(rootRelief,max(rootPulse,.65*rootBroadCrest)*rootFade);
              }
              p.z+=.006*rootRelief*shoreHold;
            }
            // Existing twelve drifting foliage pads also disturb the same swamp
            // water vertices; the pad centers and pulse phase are shared with
            // fragment-stage contact light. No new surface, shoreline or weather.
            if(uPadSiteCount>.5){
              float padRelief=0.;
              for(int i=0;i<12;i++){
                if(float(i)>=uPadSiteCount)break;
                float padDistance=length((uv-uPadSites[i])*vec2(21.,16.4));
                if(padDistance<1.65){
                  float padInterior=1.-smoothstep(.32,1.05,padDistance);
                  float padCrest=pow(max(sin(padDistance*12.-uTime*2.05),0.),8.);
                  // The inherited coarse disk undersamples the narrow optical crest.
                  // A broad, lower-frequency contact wave reaches adjacent vertices
                  // without replacing fine peaks or increasing the amplitude cap.
                  float padBroadEnvelope=1.-smoothstep(.45,1.65,padDistance);
                  float padBroadCrest=pow(max(sin(padDistance*3.2-uTime*2.05),0.),2.);
                  padRelief=max(padRelief,max(padInterior*padCrest,.65*padBroadEnvelope*padBroadCrest));
                }
              }
              p.z+=.0045*padRelief*shoreHold;
            }
            // Four inherited raised-ground banks disturb only adjacent existing water.
            // The footprint and island centers come directly from the local relief mesh.
            if(uIslandSiteCount>.5){
              float islandLap=0.;
              for(int i=0;i<4;i++){
                if(float(i)>=uIslandSiteCount)break;
                vec2 delta=(uv-uIslandSites[i].xy)/max(uIslandSites[i].zw,vec2(.00001));
                float islandRadius=length(delta);
                float contactBand=smoothstep(.86,.97,islandRadius)
                  *(1.-smoothstep(1.04,1.22,islandRadius));
                float lapPhase=islandRadius*24.-uTime*1.85+wetlandPolarAngle(delta.y,delta.x)*2.;
                float fineLap=pow(max(sin(lapPhase),0.),4.);
                // Broader physical crests reach the inherited coarse disk.
                // Keep phase aligned at the relief edge (r=1), and retain
                // the existing fine crest, contact envelope and amplitude.
                float broadLap=pow(max(sin(lapPhase-(islandRadius-1.)*16.),0.),2.);
                islandLap=max(islandLap,contactBand*max(fineLap,.65*broadLap));
              }
              p.z+=.007*islandLap*shoreHold;
            }
            // Broad, low-frequency surface wake around the EXISTING immersed
            // timber. Fine fragment crests are too narrow for the coarse disk.
            // Same local centerline and ordinary clock; no new water geometry.
            if(uTimberContact>.5){
              vec2 timberPoint=(uv-vec2(.5))*vec2(21.,-16.4);
              vec2 timberAxis=uTimberSegment.zw-uTimberSegment.xy;
              float timberAlong=clamp(dot(timberPoint-uTimberSegment.xy,timberAxis)/max(dot(timberAxis,timberAxis),.00001),0.,1.);
              float timberDistance=length(timberPoint-(uTimberSegment.xy+timberAxis*timberAlong));
              float timberEnvelope=smoothstep(.22,.48,timberDistance)
                *(1.-smoothstep(1.,1.85,timberDistance));
              float timberBroadPhase=timberDistance*2.6-uTime*1.8+timberAlong*2.4;
              float timberBroadCrest=pow(max(sin(timberBroadPhase),0.),2.);
              p.z+=.008*timberEnvelope*timberBroadCrest*shoreHold;
            }
          }
          if(uRiver>.5){
            // Low-amplitude running surface on the EXISTING Temple upstream disc.
            // Physical motion fades before the unchanged source-bounded perimeter.
            float riverRadius=length((uv-vec2(.5))*2.);
            float riverHold=1.-smoothstep(.68,.96,riverRadius);
            float riverPhase=sin(uv.y*26.-uTime*1.9+sin(uv.x*8.)*.35);
            float riverCross=sin((uv.x+uv.y)*35.-uTime*2.2);
            p.z+=(.026*riverPhase+.009*riverCross)*riverHold;
          }
          if(uPlunge>.5){
            // Subtle water relief within the EXISTING Temple receiving-pool disc.
            // Rim vertices stay fixed: scenic motion, not new shoreline geometry.
            float plungeRadius=length((uv-vec2(.5))*2.);
            float plungeHold=1.-smoothstep(.64,.96,plungeRadius);
            float plungeWave=sin(plungeRadius*29.-uTime*1.75+sin(uv.x*13.)*.23);
            float plungeCross=sin((uv.x*16.-uv.y*12.)+uTime*.88);
            p.z+=(.017*plungeWave+.006*plungeCross)*plungeHold;
            // Physical crest at the SAME existing Temple impact UV as its
            // receiving-water foam. Animate only pool interior vertices;
            // shore/footprint stay pinned and storm calm does not freeze water.
            float impactDistance=length((uv-vec2(.5,.554))*vec2(2.,2.2));
            float impactFalloff=1.-smoothstep(.13,.52,impactDistance);
            float impactCrest=pow(max(sin(impactDistance*34.-uTime*2.8
              +sin(uv.x*19.+uTime*.3)*.28),0.),3.);
            // Broader physical impact crests sample the existing coarse pool.
            // Keep the fine crest, phase at the impact center, and amplitude cap.
            float impactBroadCrest=pow(max(sin(impactDistance*13.-uTime*2.8
              +sin(uv.x*19.+uTime*.3)*.28),0.),2.);
            impactCrest=max(impactCrest,.65*impactBroadCrest);
            p.z+=.010*impactCrest*impactFalloff*plungeHold;
          }
          if(uPond>.5){
            // Existing Country Club Jackson pond; keep the inherited circular bank fixed.
            // The two already visible radial ripples now move interior vertices as water.
            vec2 pondP=(uv-vec2(.5))*2.;
            float pondRadius=length(pondP);
            float pondHold=1.-smoothstep(.66,.97,pondRadius);
            float pondA=sin(length((pondP-vec2(-.19,.08))*vec2(1.,1.25))*33.-uTime*2.4);
            float pondB=sin(length((pondP-vec2(.25,-.18))*vec2(1.2,1.))*25.-uTime*1.75);
            // Low-frequency signed components reach the existing coarse disk
            // between fine radial crests. Convex mixing retains the displacement
            // ceiling, phase at each existing center and fixed outer bank.
            float pondBroadA=sin(length((pondP-vec2(-.19,.08))*vec2(1.,1.25))*12.-uTime*2.4);
            float pondBroadB=sin(length((pondP-vec2(.25,-.18))*vec2(1.2,1.))*9.-uTime*1.75);
            pondA=mix(pondA,pondBroadA,.35);
            pondB=mix(pondB,pondBroadB,.35);
            p.z+=(.012*pondA+.007*pondB)*pondHold;
            // Two existing illustrated Week 9 bridge facades meet this same pond:
            // candidate local x=-.88,+.71, inherited pond radius x=3.8 and z=2.3.
            // Their subtle contact wavelets do not infer actual bridge foundations.
            vec2 bridgeA=vec2(-.88/3.8,0.);
            vec2 bridgeB=vec2(.71/3.8,0.);
            float bridgeDistA=length((pondP-bridgeA)*vec2(1.,1.28));
            float bridgeDistB=length((pondP-bridgeB)*vec2(1.,1.28));
            float bridgeHoldA=1.-smoothstep(.08,.39,bridgeDistA);
            float bridgeHoldB=1.-smoothstep(.08,.39,bridgeDistB);
            float bridgePulseA=sin(bridgeDistA*37.-uTime*2.05);
            float bridgePulseB=sin(bridgeDistB*33.-uTime*1.82+1.2);
            p.z+=.0035*(bridgePulseA*bridgeHoldA+bridgePulseB*bridgeHoldB)*pondHold;
          }
          vUv=uv;vWorld=(modelMatrix*vec4(p,1.)).xyz;
          vec4 mvPosition=modelViewMatrix*vec4(p,1.);
          gl_Position=projectionMatrix*mvPosition;
          #include <fog_vertex>
        }`,
      fragmentShader:`uniform float uTime;uniform float uLightLevel;uniform vec3 uColor;uniform float uFall;uniform float uRiver;uniform float uWetland;uniform float uChannel;uniform float uPond;uniform float uPlunge;uniform vec2 uFlow;uniform float uSheenGain;uniform float uBankContact;uniform float uRootSiteCount;uniform vec2 uRootSites[5];uniform float uPadSiteCount;uniform vec2 uPadSites[12];uniform float uIslandSiteCount;uniform vec4 uIslandSites[4];uniform float uTimberContact;uniform vec4 uTimberSegment;varying vec2 vUv;varying vec3 vWorld;
          #include <fog_pars_fragment>
          ${wetlandPolarGLSL}
          void main(){
        // Condition the derivative cross products by their tangent lengths.
        // The degeneracy threshold is angular, not a world-area-per-pixel cutoff;
        // close inspection and higher pixel density retain physical wave normals.
        float waterDerivativeArea=max(length(dFdx(vWorld))*length(dFdy(vWorld)),1e-24);
        float stripe;if(uFall>.5){
        stripe=pow(.5+.5*sin(vUv.x*21.+sin(vUv.y*9.-uTime*3.8)*1.9),3.);
        float foam=pow(.5+.5*sin(vUv.y*35.+uTime*9.+sin(vUv.x*13.)),4.);
        // The broad falling-sheet bands retain their original periodic energy
        // when a pixel can no longer resolve their phase. Resolved foam and
        // fold motion remain unchanged; this adjusts optical response only.
        float fallStripePhase=vUv.x*21.+sin(vUv.y*9.-uTime*3.8)*1.9;
        float fallFoamPhase=vUv.y*35.+uTime*9.+sin(vUv.x*13.);
        stripe=mix(stripe,.3125,smoothstep(.35,1.15,fwidth(fallStripePhase)));
        foam=mix(foam,.2734375,smoothstep(.35,1.15,fwidth(fallFoamPhase)));
        // The EXISTING physically displaced sheet now shades from its real screen-space
        // geometry. No new lighting or climate authority: only a restrained candidate
        // view response to folding, with no added geometry or transparency layers.
        vec3 faceCross=cross(dFdx(vWorld),dFdy(vWorld));
        faceCross/=waterDerivativeArea;
        float faceSize=length(faceCross);
        vec3 sheetNormal=faceSize>.00001?faceCross/faceSize:vec3(0.,0.,1.);
        vec3 eyeRay=normalize(cameraPosition-vWorld);
        float grazing=pow(1.-clamp(abs(dot(sheetNormal,eyeRay)),0.,1.),3.);
        float foldFacet=clamp(abs(sheetNormal.z),0.,1.);
        vec3 fallBase=mix(uColor,vec3(.84,.96,.89),.27+stripe*.14+foam*.17);
        vec3 fallTint=clamp(fallBase*(.945+.055*foldFacet)+vec3(.08,.10,.08)*(grazing*.32),0.,1.);
        // Narrow foam threads travel over the EXISTING folded falling sheet.
        // Bounded visual turbulence; no invented watercourse or climate input.
        float threadCoordinate=vUv.x*47.+sin(vUv.y*13.-uTime*1.17)*1.1;
        float foamThread=pow(max(sin(threadCoordinate),0.),10.);
        float brokenThread=.5+.5*sin(vUv.y*25.-uTime*3.6+vUv.x*8.);
        // The longitudinal mask has a distinct footprint from the narrow thread.
        // Preserve mean mask energy when unresolved, without reviving the carrier.
        float threadBreakPhase=vUv.y*25.-uTime*3.6+vUv.x*8.;
        brokenThread=mix(brokenThread,.5,smoothstep(.35,1.15,fwidth(threadBreakPhase)));
        float sideFade=smoothstep(.02,.13,vUv.x)*(1.-smoothstep(.87,.98,vUv.x));
        float endFade=smoothstep(.025,.16,vUv.y)*(1.-smoothstep(.86,.985,vUv.y));
        // Suppress unresolved narrow threads at distance; the displaced
        // falling sheet and broad moving foam remain visible at every scale.
        float threadFootprint=fwidth(threadCoordinate);
        float threadLight=foamThread*brokenThread*sideFade*endFade
          *(1.-smoothstep(.35,1.15,threadFootprint));
        fallTint=clamp(fallTint+vec3(.055,.071,.061)*threadLight,0.,1.);
        // Candidate sky glint follows the ACTUAL folded sheet normal and the
        // spectator camera, with foam-dependent intensity and edge suppression.
        // It adds no texture, water layer, new lighting source or climate input.
        vec3 skyKey=normalize(vec3(.19,.32,.93));
        vec3 halfRay=normalize(eyeRay+skyKey);
        float glancingSpecular=pow(clamp(abs(dot(sheetNormal,halfRay)),0.,1.),24.);
        float specularInterior=smoothstep(.03,.18,vUv.x)*(1.-smoothstep(.82,.97,vUv.x));
        float sprayGlint=glancingSpecular*(.48+.52*foam)*specularInterior;
        fallTint=clamp(fallTint+vec3(.085,.11,.092)*sprayGlint,0.,1.);
        // The existing sheet was a uniformly opaque rectangular billboard at
        // lateral edges. Feather ONLY its middle-span sides in the same
        // material: crest and landing stay unchanged, and no geometry moves.
        // Sparse low-energy side breakup is tied to ordinary waterfall time,
        // never climate or external conditions.
        float lateralEdge=smoothstep(0.,.16,vUv.x)
          *(1.-smoothstep(.84,1.,vUv.x));
        float spanHold=smoothstep(.02,.12,vUv.y)
          *(1.-smoothstep(.88,.98,vUv.y));
        float edgeFlutter=.55+.45*sin(vUv.y*31.-uTime*2.1+sin(vUv.x*9.)*.65);
        // Filter only the unresolved side-opacity oscillation, retaining its mean.
        // This leaves the displaced sheet, crest, landing and resolved flutter intact.
        float edgeFlutterPhase=vUv.y*31.-uTime*2.1+sin(vUv.x*9.)*.65;
        edgeFlutter=mix(edgeFlutter,.55,smoothstep(.35,1.15,fwidth(edgeFlutterPhase)));
        float fallingAlpha=.88*(1.-.50*(1.-lateralEdge)*spanHold*edgeFlutter);
        gl_FragColor=vec4(fallTint,fallingAlpha);
      }else if(uWetland>.5){
      // Broken, low-contrast elongated reflections rather than high-frequency luminous grids.
      // Sample upstream so the optical field travels in the existing uFlow direction.
      vec2 wetlandUv = vUv - uFlow * uTime;
      float meander=sin(wetlandUv.y*10.+sin(wetlandUv.x*6.)*.5)*.024;
      float currentBreakupPhase=wetlandUv.y*17.+sin(wetlandUv.x*13.)*1.2;
      float breakup=.5+.5*sin(currentBreakupPhase);
      // Keep narrow optical crests at resolved scales; broader moving relief and
      // sediment remain independent of these screen-footprint filters.
      float currentCoordinate=(wetlandUv.x+meander)*44.+wetlandUv.y*11.+sin(wetlandUv.x*9.)*.8;
      float currentPattern=sin(currentCoordinate);
      float currentMask=smoothstep(.45,.9,breakup);
      // The advected mask can alias independently of the narrow carrier.
      // Its phase-mean value preserves resolved carrier energy at coarse mask footprints.
      currentMask=mix(currentMask,.38313846,smoothstep(.35,1.15,fwidth(currentBreakupPhase)));
      float currentSheen=pow(max(currentPattern,0.),13.)*currentMask
        *(1.-smoothstep(.35,1.15,fwidth(currentCoordinate)));
      // Local eddy stays within the existing disk; only its radial phase advances.
      // Unlimited current advection would eventually carry its entire envelope off-screen.
      float eddyCoordinate=length((vUv-vec2(.52,.44))*vec2(1.,1.4))*30.-uTime*.15;
      float eddy=pow(max(sin(eddyCoordinate),0.),12.)
        *(1.-smoothstep(.35,1.15,fwidth(eddyCoordinate)));
      float eddyFade=1.-smoothstep(.12,.42,length(vUv-vec2(.52,.44)));
      float sediment=.5+.5*sin((wetlandUv.x-wetlandUv.y)*10.+sin(wetlandUv.y*6.)*.6);
      // Advected sediment retains its mean tint when the phase is unresolved.
      float sedimentPhase=(wetlandUv.x-wetlandUv.y)*10.+sin(wetlandUv.y*6.)*.6;
      sediment=mix(sediment,.5,smoothstep(.35,1.15,fwidth(sedimentPhase)));
      vec3 waterTint=mix(uColor,uColor*vec3(.84,.92,.80),sediment*.13);
      vec3 lowSheen=vec3(.13,.16,.14)*(currentSheen * uSheenGain);
      vec3 quietEddy=vec3(.04,.06,.05)*(eddy*eddyFade*.5*uSheenGain);
      // Local wavelets respond to five pre-existing illustrated tree stands.
      // Their size and phase remain scenic candidates; no extra water surface or flow.
      float rootWake=0.;
      // Five already illustrated root/stand anchors also project broken, subtle
      // canopy-tone patches onto the EXISTING swamp disc. Water-fragmented shade
      // is only scenic rendering; it is not measured light, wind or new ecology.
      float canopyShade=0.;
       // Five inherited root-wake stations produce candidate, broken dark
       // reflections on this SAME water surface. Other waters have zero sites.
       float trunkReflection=0.;
      for(int i=0;i<5;i++){
        if(float(i)>=uRootSiteCount)break;
        vec2 delta=(vUv-uRootSites[i])*vec2(21.,16.4);
        float rootDistance=length(delta);
        float wakeFade=1.-smoothstep(.55,3.25,rootDistance);
        float rootWakeCoordinate=rootDistance*7.1-uTime*1.6;
        float wakeCrest=pow(max(sin(rootWakeCoordinate),0.),6.)
          *(1.-smoothstep(.35,1.15,fwidth(rootWakeCoordinate)));
        // Match the existing broad physical root wave at coarser viewing footprints.
        // Filter it separately and retain the original fine optical crest and cap.
        float rootBroadCoordinate=rootDistance*2.4-uTime*1.6;
        float rootBroadGain=1.-smoothstep(.35,1.15,fwidth(rootBroadCoordinate));
        float rootBroadCrest=pow(max(sin(rootBroadCoordinate),0.),2.)*rootBroadGain;
        rootWake=max(rootWake,wakeFade*max(wakeCrest,.32*rootBroadCrest));
        // The channel has no stand anchors; only the Mud Dogs swamp is affected.
        float canopyFade=1.-smoothstep(1.05,2.50,rootDistance);
        float wateryBreakup=.5+.5*sin(delta.x*3.8-uTime*.27)
                           *sin(delta.y*4.4+uTime*.21);
        // Filter the two diagonal frequencies independently; oblique views can
        // still resolve one diagonal when the other has become undersampled.
        float canopyPhaseX=delta.x*3.8-uTime*.27;
        float canopyPhaseY=delta.y*4.4+uTime*.21;
        float canopySum=canopyPhaseX+canopyPhaseY;
        float canopyDifference=canopyPhaseX-canopyPhaseY;
        float canopySumBlend=smoothstep(.35,1.15,fwidth(canopySum));
        float canopyDifferenceBlend=smoothstep(.35,1.15,fwidth(canopyDifference));
        wateryBreakup+=.25*(cos(canopySum)*canopySumBlend-cos(canopyDifference)*canopyDifferenceBlend);
        canopyShade=max(canopyShade,canopyFade*(.66+.34*wateryBreakup));
         // The inherited tree locations, not invented mirror anchors, drive
         // slender reflections broken by ordinary local water time.
         float mirrorAcross=abs(delta.x+.12*sin(delta.y*1.3-uTime*.21));
         float mirrorAlong=abs(delta.y);
         float mirrorStreak=(1.-smoothstep(.12,.58,mirrorAcross))
           *(1.-smoothstep(.60,2.10,mirrorAlong));
         float mirrorBreakup=.55+.45*sin(delta.y*10.+uTime*.51+delta.x*4.);
         // Retain the broad trunk mirror while undersampled ripple breakup tends to its mean.
         float mirrorPhase=delta.y*10.+uTime*.51+delta.x*4.;
         mirrorBreakup=mix(mirrorBreakup,.55,smoothstep(.35,1.15,fwidth(mirrorPhase)));
         trunkReflection=max(trunkReflection,mirrorStreak*mirrorBreakup);
      }
      float bankFade=1.-smoothstep(.78,.99,length((vUv-vec2(.5))*2.));
      // Water contact wakes follow the EXISTING twelve drifting foliage discs.
      // This is a scenic water shader response, not new source hydrology.
      float padContactWake=0.;
      if(uPadSiteCount>.5){
        for(int i=0;i<12;i++){
          if(float(i)>=uPadSiteCount)break;
          vec2 padDelta=(vUv-uPadSites[i])*vec2(21.,16.4);
          float padDistance=length(padDelta);
          // Derivatives require uniform control flow; evaluate before the varying radius guard.
          float padWakeCoordinate=padDistance*12.-uTime*2.05;
          float padWakeGain=1.-smoothstep(.35,1.15,fwidth(padWakeCoordinate));
          // Match existing broad physical pad crests, filtering both phases
          // before varying control flow and retaining the original fine peaks.
          float padBroadCoordinate=padDistance*3.2-uTime*2.05;
          float padBroadGain=1.-smoothstep(.35,1.15,fwidth(padBroadCoordinate));
          if(padDistance<1.65){
            float padInterior=1.-smoothstep(.32,1.05,padDistance);
            float padCrest=pow(max(sin(padWakeCoordinate),0.),8.)*padWakeGain;
            float padBroadEnvelope=1.-smoothstep(.45,1.65,padDistance);
            float padBroadCrest=pow(max(sin(padBroadCoordinate),0.),2.)*padBroadGain;
            padContactWake=max(padContactWake,max(padInterior*padCrest,.32*padBroadEnvelope*padBroadCrest));
          }
        }
      }
      vec3 padContactSheen=vec3(.10,.14,.11)*(padContactWake*.42*bankFade);
      vec3 rootSheen=vec3(.13,.17,.13)*(rootWake*.68*bankFade);
      // Match the same four local raised-ground margins and vertex wave phases.
      // This modest animated contact light never creates a new shoreline.
      float islandLap=0.;
      if(uIslandSiteCount>.5){
        for(int i=0;i<4;i++){
          if(float(i)>=uIslandSiteCount)break;
          vec2 delta=(vUv-uIslandSites[i].xy)/max(uIslandSites[i].zw,vec2(.00001));
          float islandRadius=length(delta);
          float contactBand=smoothstep(.86,.97,islandRadius)
            *(1.-smoothstep(1.04,1.22,islandRadius));
          float lapPhase=islandRadius*24.-uTime*1.85+wetlandPolarAngle(delta.y,delta.x)*2.;
          // Local phase derivative avoids an artificial footprint spike across
          // the atan branch cut. Filter optical crests without changing vertex motion.
          vec2 lapGradient=24.*delta/max(islandRadius,.00001)
            +2.*vec2(-delta.y,delta.x)/max(dot(delta,delta),.00001);
          float lapFootprint=abs(dot(lapGradient,dFdx(delta)))
            +abs(dot(lapGradient,dFdy(delta)));
          float fineLap=pow(max(sin(lapPhase),0.),4.)
            *(1.-smoothstep(.35,1.15,lapFootprint));
          // The physical broad lap uses the same angular phase and a lower radial
          // frequency. Filter it independently without widening the contact band.
          float broadLapPhase=lapPhase-(islandRadius-1.)*16.;
          vec2 broadLapGradient=lapGradient-16.*delta/max(islandRadius,.00001);
          float broadLapFootprint=abs(dot(broadLapGradient,dFdx(delta)))
            +abs(dot(broadLapGradient,dFdy(delta)));
          float broadLap=pow(max(sin(broadLapPhase),0.),2.)
            *(1.-smoothstep(.35,1.15,broadLapFootprint));
          islandLap=max(islandLap,contactBand*max(fineLap,.32*broadLap));
        }
      }
      vec3 islandSheen=vec3(.095,.13,.10)*(islandLap*.30*bankFade);
      // Candidate moving channel-only glints, aligned to the EXISTING illustrative
      // flow vector. Water footprint, shoreline and topology remain unchanged.
      float channelRibbons=0.;
      if(uChannel>.5){
        vec2 alongAxis=normalize(uFlow);
        vec2 crossAxis=vec2(-alongAxis.y,alongAxis.x);
        vec2 p=(vUv-vec2(.5))*2.;
        float across=dot(p,crossAxis);
        float along=dot(p,alongAxis);
        float bend=sin(along*8.-uTime*.26)*.036;
        float channelRibbonCoordinate=(across+bend)*31.+along*7.-uTime*.90;
        float fineLine=pow(max(sin(channelRibbonCoordinate),0.),12.)
          *(1.-smoothstep(.35,1.15,fwidth(channelRibbonCoordinate)));
        float gapCoordinate=along*23.-uTime*.53+sin(across*11.)*.72;
        float gaps=.5+.5*sin(gapCoordinate);
        float interior=1.-smoothstep(.70,.98,length(p));
        channelRibbons=fineLine*smoothstep(.34,.80,gaps)*interior;
        // The longitudinal gap phase has a different footprint than the carrier.
        // Preserve the phase-mean mask when unresolved, never revive a faded carrier.
        channelRibbons=mix(channelRibbons,fineLine*.45424*interior,
          smoothstep(.35,1.15,fwidth(gapCoordinate)));
      }
      vec3 channelSheen=vec3(.12,.17,.13)*(channelRibbons*.75);
      // Broken near-bank lapping light, confined to the existing wetland disc.
      // This is candidate visual depth, not a new shoreline or current record.
      float bankRadius=length((vUv-vec2(.5))*2.);
      float bankAngle=wetlandPolarAngle(vUv.y-.5,vUv.x-.5);
      float bankWobble=sin(bankAngle*9.+uTime*.31)*.009
                     +sin(bankAngle*17.-uTime*.20)*.006;
      // Fade only unresolved contact glints; the signed distance avoids an abs() cusp.
      float bankDistance=bankRadius-(.90+bankWobble);
      float bankOpticalGain=1.-smoothstep(.35,1.15,fwidth(bankDistance/.022));
      float bankCrest=1.-smoothstep(.0,.022,abs(bankRadius-(.90+bankWobble)));
      float bankBreakup=.45+.55*(.5+.5*sin(bankAngle*13.+uTime*.63));
      // Filter the angular breakup independently of the radial crest.
      // Use the local gradient rather than differentiating atan across its seam.
      vec2 bankDelta=vUv-vec2(.5);
      vec2 bankBreakGradient=13.*vec2(-bankDelta.y,bankDelta.x)/max(dot(bankDelta,bankDelta),.00001);
      float bankBreakFootprint=abs(dot(bankBreakGradient,dFdx(vUv)))
        +abs(dot(bankBreakGradient,dFdy(vUv)));
      bankBreakup=mix(bankBreakup,.725,smoothstep(.35,1.15,bankBreakFootprint));
      float bankMask=smoothstep(.73,.84,bankRadius)
                     *(1.-smoothstep(.955,.995,bankRadius));
      float bankShelf=smoothstep(.79,.95,bankRadius)
                      *(1.-smoothstep(.965,1.,bankRadius));
      vec3 contactTint=waterTint*(1.-.055*bankShelf*uBankContact);
      // A shallow, bounded shadow-tone variation from EXISTING tree positions.
      // Keep the old water footprint and root-wake/perimeter masks unchanged.
      contactTint*=1.-.072*canopyShade*bankFade;
      vec3 contactLight=vec3(.09,.12,.073)*bankCrest*bankOpticalGain*bankBreakup*bankMask*uBankContact;
      // Channel-only wider contact light follows the existing physical bank ridge.
      // Independent signed-distance filtering keeps it visible after fine glints
      // become unresolved, without changing the swamp or the original intensity cap.
      if(uChannel>.5){
        float channelBankBroadGain=1.-smoothstep(.35,1.15,fwidth(bankDistance/.075));
        float channelBankBroadRidge=1.-smoothstep(0.,.075,abs(bankDistance));
        float channelBankBroadHold=smoothstep(.76,.84,bankRadius)
          *(1.-smoothstep(.94,.99,bankRadius));
        float channelBankBroadOptical=.32*channelBankBroadRidge*channelBankBroadGain*channelBankBroadHold;
        contactLight=max(contactLight,vec3(.09,.12,.073)*channelBankBroadOptical*bankBreakup*uBankContact);
      }
      // Mud Dogs' broad optical lap follows its existing physical bank wave.
      // Use local polar gradients rather than differentiating the atan seam.
      if(uRootSiteCount>.5){
        float swampLapPhase=bankRadius*55.-uTime*2.15-1.7
          +.43*sin(bankAngle*7.+uTime*.27)-(bankRadius-.90)*37.;
        vec2 swampLapGradient=36.*bankDelta/max(length(bankDelta),.00001)
          +(.43*7./13.)*cos(bankAngle*7.+uTime*.27)*bankBreakGradient;
        float swampLapFootprint=abs(dot(swampLapGradient,dFdx(vUv)))
          +abs(dot(swampLapGradient,dFdy(vUv)));
        float swampLapCrest=pow(max(sin(swampLapPhase),0.),2.)
          *(1.-smoothstep(.35,1.15,swampLapFootprint));
        float swampLapBreak=.55+.45*sin(bankAngle*11.-uTime*.43);
        swampLapBreak=mix(swampLapBreak,.55,smoothstep(.35,1.15,bankBreakFootprint*11./13.));
        float swampLapHold=smoothstep(.76,.84,bankRadius)
          *(1.-smoothstep(.94,.99,bankRadius));
        float swampLapOptical=.32*swampLapCrest*swampLapBreak*swampLapHold;
        contactLight=max(contactLight,vec3(.09,.12,.073)*swampLapOptical*uBankContact);
      }
      // Illustrative surface reflectance grows at grazing view angles.
      // Camera-facing tint affects only the EXISTING wetland material branch;
      // no water boundary, current, clock input, or lighting authority changes.
      // Share the actual displaced two-sided surface normal between reflectance
      // and relief. Flat water keeps its original world-up incidence response.
      vec3 wetlandFace=cross(dFdx(vWorld),dFdy(vWorld));
        wetlandFace/=waterDerivativeArea;
      float wetlandFaceSize=length(wetlandFace);
      vec3 wetlandNormal=wetlandFaceSize>.00001?wetlandFace/wetlandFaceSize:vec3(0.,1.,0.);
      vec3 viewToEye=normalize(cameraPosition-vWorld);
      float viewIncidence=clamp(abs(dot(wetlandNormal,viewToEye)),0.,1.);
      float grazingGain=.035+.21*pow(1.-viewIncidence,2.);
      contactTint=mix(contactTint,vec3(.31,.41,.37),grazingGain);
       // Reflections fade toward overhead cameras and the existing bank.
       // Illustrative canopy optics only; no canon lighting or climate assertion.
       float trunkView=smoothstep(.22,.80,1.-viewIncidence);
       float trunkMirrorMix=clamp(trunkReflection*.20*trunkView*bankFade,0.,.20);
       contactTint=mix(contactTint,vec3(.11,.19,.17),trunkMirrorMix);
      // Existing moving surface contributes restrained geometry-derived relief light.
      float reliefSlope=clamp((1.-clamp(abs(wetlandNormal.y),0.,1.))*14.,0.,.42);
      float reliefFacing=clamp(abs(dot(wetlandNormal,normalize(vec3(.30,.91,.27)))),0.,1.);
      vec3 reliefLight=vec3(.10,.15,.12)*reliefSlope*(.4+.6*reliefFacing)*bankFade;
      contactTint+=reliefLight+padContactSheen+islandSheen;
      // Fine contact optics around the EXISTING partly immersed timber; broad relief is vertex-stage.
      // Convert rotated disk UV to local X/Z, using the exact timber endpoints.
      if(uTimberContact>.5){
        vec2 timberPoint=(vUv-vec2(.5))*vec2(21.,-16.4);
        vec2 timberAxis=uTimberSegment.zw-uTimberSegment.xy;
        float timberAlong=clamp(dot(timberPoint-uTimberSegment.xy,timberAxis)/max(dot(timberAxis,timberAxis),.00001),0.,1.);
        float timberDistance=length(timberPoint-(uTimberSegment.xy+timberAxis*timberAlong));
        float timberNear=1.-smoothstep(.17,.68,timberDistance);
        float timberBand=smoothstep(.14,.27,timberDistance)*(1.-smoothstep(.45,.85,timberDistance));
        float timberPhase=timberDistance*15.-uTime*1.8+timberAlong*9.;
        float timberGain=1.-smoothstep(.35,1.15,fwidth(timberPhase));
        float timberCrest=pow(max(sin(timberPhase),0.),6.)*timberGain;
        contactTint*=1.-.055*timberNear*bankFade;
        // Match the existing broad physical wake so its moving optical response
        // survives medium-distance inspection after the fine crest is unresolved.
        // Both bands retain independent footprint filters and one intensity cap.
        float timberBroadEnvelope=smoothstep(.22,.48,timberDistance)
          *(1.-smoothstep(1.,1.85,timberDistance));
        float timberBroadPhase=timberDistance*2.6-uTime*1.8+timberAlong*2.4;
        float timberBroadGain=1.-smoothstep(.35,1.15,fwidth(timberBroadPhase));
        float timberBroadCrest=pow(max(sin(timberBroadPhase),0.),2.)*timberBroadGain;
        float timberOpticalCrest=max(timberBand*timberCrest,.32*timberBroadEnvelope*timberBroadCrest);
        contactTint+=vec3(.052,.072,.059)*timberOpticalCrest*bankFade;
      }
      gl_FragColor=vec4(contactTint+lowSheen+quietEddy+rootSheen+contactLight+channelSheen,.92);
      }else if(uRiver>.5){
       // Broken light on the EXISTING upstream sheet, not a flow/topology record.
       vec2 runningUv=vUv+vec2(0.,-uTime*.023);
       float runCoordinate=runningUv.y*44.+sin(runningUv.x*11.)*1.15;
       float broken=sin(runCoordinate);
       // Resolve narrow optical crests only when their screen footprint permits.
       // The broad physical displacement and geometry-derived light remain.
       float runGlint=pow(max(broken,0.),11.)
         *(1.-smoothstep(.35,1.15,fwidth(runCoordinate)));
       // A resolved broader glint follows the actual upstream displacement crest.
       // Keep the fine running texture; each frequency has its own pixel footprint.
       float riverPhysicalCoordinate=vUv.y*26.-uTime*1.9+sin(vUv.x*8.)*.35;
       float riverPhysicalGlint=pow(max(sin(riverPhysicalCoordinate),0.),2.)
         *(1.-smoothstep(.35,1.15,fwidth(riverPhysicalCoordinate)));
       runGlint=max(runGlint,.34*riverPhysicalGlint);
       float riverInterior=1.-smoothstep(.72,.96,length((vUv-vec2(.5))*2.));
       // Geometry-informed, two-sided glints follow the EXISTING displaced water.
        // This changes no river boundary or authoritative physical flow.
        vec3 riverFace=cross(dFdx(vWorld),dFdy(vWorld));
        riverFace/=waterDerivativeArea;
        float riverFaceSize=length(riverFace);
        vec3 riverNormal=riverFaceSize>.00001?riverFace/riverFaceSize:vec3(0.,1.,0.);
        float riverSlope=clamp((1.-clamp(abs(riverNormal.y),0.,1.))*12.,0.,.32);
        vec3 riverEye=normalize(cameraPosition-vWorld);
        float riverGrazing=pow(1.-clamp(abs(dot(riverNormal,riverEye)),0.,1.),2.);
        // Narrow broken foam lines move with inherited ordinary water time;
        // keep both existing water geometry and the quiet shoreline untouched.
        float riverFoamCoordinate=runningUv.x*42.+sin(runningUv.y*13.)*.7;
        float riverFoamLine=pow(max(sin(riverFoamCoordinate),0.),14.)
          *(1.-smoothstep(.35,1.15,fwidth(riverFoamCoordinate)));
        float riverFoamBreak=smoothstep(.47,.86,.5+.5*sin(runningUv.y*29.+vUv.x*6.-uTime*.72));
        // Retain resolved foam lines when their independent breakup is subpixel.
        // Periodic mean of smoothstep(.47,.86,(1+sin(phase))/2).
        float riverFoamBreakPhase=runningUv.y*29.+vUv.x*6.-uTime*.72;
        riverFoamBreak=mix(riverFoamBreak,.3909107415,smoothstep(.35,1.15,fwidth(riverFoamBreakPhase)));
        float riverFoam=riverFoamLine*riverFoamBreak*riverInterior;
        vec3 riverOptics=vec3(.06,.085,.07)*riverFoam
          +vec3(.055,.075,.062)*(riverSlope*(.45+.55*riverGrazing)*riverInterior);
        gl_FragColor=vec4(clamp(uColor+vec3(.10,.15,.13)*(runGlint*riverInterior)+riverOptics,0.,1.),.88);
       }else if(uPond>.5){
      // Two gently expanding wave trains on the existing pond; no new source hydrology.
      vec2 p=(vUv-vec2(.5))*2.;
      float r1=length((p-vec2(-.19,.08))*vec2(1.,1.25));
      float r2=length((p-vec2(.25,-.18))*vec2(1.2,1.));
      // Fade unresolved narrow optical crests without altering physical pond waves.
      float pondWaveCoordinateA=r1*33.0-uTime*2.4;
      float pondWaveCoordinateB=r2*25.0-uTime*1.75;
      float wave1=pow(max(sin(pondWaveCoordinateA),0.),12.)
        *(1.-smoothstep(.35,1.15,fwidth(pondWaveCoordinateA)));
      float wave2=pow(max(sin(pondWaveCoordinateB),0.),12.)
        *(1.-smoothstep(.35,1.15,fwidth(pondWaveCoordinateB)));
      // Match the two lower-frequency physical pond components with separately
      // filtered broad glints. Fine optical crests and their peak cap survive.
      float pondBroadCoordinateA=r1*12.-uTime*2.4;
      float pondBroadCoordinateB=r2*9.-uTime*1.75;
      float pondBroadGlintA=pow(max(sin(pondBroadCoordinateA),0.),2.)
        *(1.-smoothstep(.35,1.15,fwidth(pondBroadCoordinateA)));
      float pondBroadGlintB=pow(max(sin(pondBroadCoordinateB),0.),2.)
        *(1.-smoothstep(.35,1.15,fwidth(pondBroadCoordinateB)));
      wave1=max(wave1,.35*pondBroadGlintA);
      wave2=max(wave2,.35*pondBroadGlintB);
      float bank=1.-smoothstep(.68,.95,length(p));
      float ripple=(wave1*.6+wave2*.4)*bank;
      float micro=.5+.5*sin(p.x*7.3+sin(p.y*8.2+uTime*.17));
      // Preserve mean brightness when the ordinary-time micro phase is unresolved.
      float pondMicroPhase=p.x*7.3+sin(p.y*8.2+uTime*.17);
      micro=mix(micro,.5,smoothstep(.35,1.15,fwidth(pondMicroPhase)));
      // Scenic deep-center to bank-tone transition on the ORIGINAL pond disc.
      // This does not assert pond bathymetry, a new waterline or repaired history.
      // Subtle variation uses the ordinary water clock, not regional climate.
      float shoreRadius=length(p);
      float shoreBand=smoothstep(.43,.96,shoreRadius);
      float shoreGrain=.5+.5*sin(p.x*17.3+uTime*.14)
        *sin(p.y*15.1-uTime*.11);
      // The product contains independent sum/difference frequencies. Filter each
      // component separately, retaining a resolved diagonal band at oblique views.
      float shorePhaseX=p.x*17.3+uTime*.14;
      float shorePhaseY=p.y*15.1-uTime*.11;
      float shoreSum=shorePhaseX+shorePhaseY;
      float shoreDifference=shorePhaseX-shorePhaseY;
      float shoreSumBlend=smoothstep(.35,1.15,fwidth(shoreSum));
      float shoreDifferenceBlend=smoothstep(.35,1.15,fwidth(shoreDifference));
      shoreGrain+=.25*(cos(shoreSum)*shoreSumBlend-cos(shoreDifference)*shoreDifferenceBlend);
      float shoreMix=clamp(shoreBand*(.91+.09*shoreGrain),0.,1.);
      vec3 pondTint=mix(uColor*vec3(.80,.86,.90),
        uColor*vec3(1.17,1.12,.91),shoreMix);
      pondTint*=.98+.04*micro;
      // Low-intensity view response derives from the SAME displaced pond surface.
      // No new light source, current, shoreline or second water body.
      vec3 pondCross=cross(dFdx(vWorld),dFdy(vWorld));
        pondCross/=waterDerivativeArea;
      float pondCrossSize=length(pondCross);
      vec3 pondNormal=pondCrossSize>.00001?pondCross/pondCrossSize:vec3(0.,1.,0.);
      float pondRelief=clamp((1.-clamp(abs(pondNormal.y),0.,1.))*18.,0.,.34);
      vec3 pondLight=vec3(.08,.12,.10)*pondRelief*bank;
      // Bounded grazing-view response to the EXISTING physically displaced pond.
      // Candidate reflected-sky tint only; not a new light, climate signal or water source.
      vec3 pondEye=normalize(cameraPosition-vWorld);
      float pondGrazing=pow(1.-clamp(abs(dot(pondNormal,pondEye)),0.,1.),2.);
      float pondReflectMix=(.035+.19*pondGrazing)*bank;
      pondTint=mix(pondTint,vec3(.40,.52,.48),pondReflectMix);
      // Soft, local contact occlusion under the inherited NON-NAVIGABLE
      // Week 9 stone-arch bridge deck. Both axes reuse its existing pond-local
      // placement/footprint; this changes neither bridge nor water geometry.
      // Small broken tones follow ordinary water time, not climatic conditions.
      float bridgeDeckShadow=(1.-smoothstep(.14,.27,abs(p.x)))
        *(1.-smoothstep(.62,.96,abs(p.y)))*bank;
      float bridgeShadowPhase=p.y*27.-uTime*.59+p.x*13.;
      float bridgeShadowDapple=.90+.10*(.5+.5*sin(bridgeShadowPhase));
      bridgeShadowDapple=mix(bridgeShadowDapple,.95,smoothstep(.35,1.15,fwidth(bridgeShadowPhase)));
      pondTint*=1.-.17*bridgeDeckShadow*bridgeShadowDapple;
      // Narrow broken contact light follows the same two candidate masonry
      // arch bases, with the SAME local transforms as the physical wavelets.
      // No new light source, waterbody, current, shoreline or climate input.
      vec2 bridgeA=vec2(-.88/3.8,0.);
      vec2 bridgeB=vec2(.71/3.8,0.);
      float bridgeDistA=length((p-bridgeA)*vec2(1.,1.28));
      float bridgeDistB=length((p-bridgeB)*vec2(1.,1.28));
      float bridgeWaveCoordinateA=bridgeDistA*37.-uTime*2.05;
      float bridgeWaveCoordinateB=bridgeDistB*33.-uTime*1.82+1.2;
      float bridgeCrestA=(1.-smoothstep(.08,.43,bridgeDistA))
        *pow(max(sin(bridgeWaveCoordinateA),0.),10.)
        *(1.-smoothstep(.35,1.15,fwidth(bridgeWaveCoordinateA)));
      float bridgeCrestB=(1.-smoothstep(.08,.43,bridgeDistB))
        *pow(max(sin(bridgeWaveCoordinateB),0.),10.)
        *(1.-smoothstep(.35,1.15,fwidth(bridgeWaveCoordinateB)));
      float bridgeContactPhase=p.y*27.+uTime*.68+p.x*11.;
      float bridgeBreak=.5+.5*sin(bridgeContactPhase);
      bridgeBreak=mix(bridgeBreak,.5,smoothstep(.35,1.15,fwidth(bridgeContactPhase)));
      float bridgeContact=clamp((bridgeCrestA+bridgeCrestB)*bridgeBreak*bank,0.,1.);
      vec3 pondBridgeLight=vec3(.042,.061,.052)*bridgeContact;
      // Broken mirror tones follow ONLY the two existing illustrated bridge faces.
      // The inherited pond bank, sky reflection and ordinary ripple clock remain.
      float bridgeMirrorA=1.-smoothstep(.012,.089,
        abs(p.x-bridgeA.x+.012*sin(p.y*27.-uTime*.46)));
      float bridgeMirrorB=1.-smoothstep(.012,.089,
        abs(p.x-bridgeB.x+.012*sin(p.y*24.-uTime*.39+1.3)));
      float bridgeMirrorLength=1.-smoothstep(.38,.83,abs(p.y));
      float bridgeMirrorPhase=p.y*42.-uTime*.84+p.x*12.;
      float bridgeMirrorBreak=.48+.52*(.5+.5*sin(bridgeMirrorPhase));
      bridgeMirrorBreak=mix(bridgeMirrorBreak,.74,smoothstep(.35,1.15,fwidth(bridgeMirrorPhase)));
      float bridgeMirrorGrazing=smoothstep(.02,.5,pondGrazing);
      float bridgeMirrorMix=clamp(max(bridgeMirrorA,bridgeMirrorB)
        *bridgeMirrorLength*bridgeMirrorBreak*bridgeMirrorGrazing*bank*.17,0.,.17);
      pondTint=mix(pondTint,vec3(.17,.23,.20),bridgeMirrorMix);
      gl_FragColor=vec4(clamp(pondTint+vec3(.09,.13,.11)*ripple+pondLight+pondBridgeLight,0.,1.),.88);
      }else if(uPlunge>.5){
      // Small moving eddies beneath the EXISTING Temple plunge; not a new waterbody.
      vec2 p=(vUv-vec2(.5))*2.;
      float r=length(p*vec2(1.,1.16));
      float plungeRingCoordinate=r*31.-uTime*2.1+.7*sin(vUv.x*14.+uTime*.35);
      float moving=sin(plungeRingCoordinate);
      // Preserve broad pool foam while fading unresolved narrow radial crests.
      float ring=pow(max(moving,0.),10.)
        *(1.-smoothstep(.35,1.15,fwidth(plungeRingCoordinate)));
      // Ambient pool glints follow the existing physical radial displacement.
      // Keep the narrow ornamental ring and its ceiling; the independently
      // filtered broader crest remains visible where the fine ring is unresolved.
      float poolPhysicalRadius=length(p);
      float poolPhysicalCoordinate=poolPhysicalRadius*29.-uTime*1.75+sin(vUv.x*13.)*.23;
      float poolPhysicalCrest=pow(max(sin(poolPhysicalCoordinate),0.),2.)
        *(1.-smoothstep(.35,1.15,fwidth(poolPhysicalCoordinate)));
      float poolPhysicalHold=1.-smoothstep(.64,.96,poolPhysicalRadius);
      ring=max(ring,.36*poolPhysicalCrest*poolPhysicalHold);
      float plungeCore=1.-smoothstep(.08,.45,r);
      float scatterPhaseX=p.x*34.+uTime*1.1;
      float scatterPhaseY=p.y*29.-uTime*.87;
      float scatterX=sin(scatterPhaseX),scatterY=sin(scatterPhaseY);
      float scatter=.5+.5*scatterX*scatterY;
      float foam=pow(scatter,3.)*plungeCore;
      // Average the existing cubic scatter toward its analytic periodic mean
      // on each unresolved axis. Retain the resolved axis and pool foam energy,
      // instead of erasing the receiving-pool turbulence at coarse footprints.
      float scatterBlendX=smoothstep(.35,1.15,fwidth(scatterPhaseX));
      float scatterBlendY=smoothstep(.35,1.15,fwidth(scatterPhaseY));
      float scatterMeanX=.125+.1875*scatterY*scatterY;
      float scatterMeanY=.125+.1875*scatterX*scatterX;
      foam=mix(mix(foam,scatterMeanX*plungeCore,scatterBlendX),
        mix(scatterMeanY,.21875,scatterBlendX)*plungeCore,scatterBlendY);
      float boundary=1.-smoothstep(.63,.94,length(p));
      // Local candidate impact follows the EXISTING falling sheet, landing
      // rings and receiving pool; it does not establish new water geography.
      // Broken moving foam stays within the original plunge-water footprint.
      vec2 impactUv=vec2(.5,.554);
      vec2 impactOffset=(vUv-impactUv)*vec2(2.,2.2);
      float impactRadius=length(impactOffset);
      float impactField=1.-smoothstep(.13,.52,impactRadius);
      float impactCoordinate=impactRadius*34.-uTime*2.8+sin(vUv.x*19.+uTime*.3)*.28;
      float impactCrest=pow(max(sin(impactCoordinate),0.),9.)
        *(1.-smoothstep(.35,1.15,fwidth(impactCoordinate)));
      // Follow the broader physical impact crest on the same receiving pool.
      // Filter its lower-frequency phase independently before max compositing;
      // unresolved fine foam must not erase resolved, ordinary water motion.
      float impactBroadCoordinate=impactRadius*13.-uTime*2.8+sin(vUv.x*19.+uTime*.3)*.28;
      float impactBroadOptical=pow(max(sin(impactBroadCoordinate),0.),2.)
        *(1.-smoothstep(.35,1.15,fwidth(impactBroadCoordinate)));
      impactCrest=max(impactCrest,.38*impactBroadOptical);
      float impactBreakupPhase=vUv.x*27.-vUv.y*17.+uTime*.57;
      float impactBreakup=.45+.55*(.5+.5*sin(impactBreakupPhase));
      // Fade only unresolved modulation to its mean, not the moving crest.
      impactBreakup=mix(impactBreakup,.725,smoothstep(.35,1.15,fwidth(impactBreakupPhase)));
      float impactFoam=impactCrest*impactBreakup*impactField;
      vec3 plungeTint=uColor+vec3(.10,.14,.12)*(ring*.55+foam*.45)*boundary
        +vec3(.10,.15,.13)*impactFoam*boundary;
      // Optics follow the existing physically displaced receiving pool, not climate.
      vec3 plungeFace=cross(dFdx(vWorld),dFdy(vWorld));
        plungeFace/=waterDerivativeArea;
      float plungeFaceSize=length(plungeFace);
      vec3 plungeNormal=plungeFaceSize>.00001?plungeFace/plungeFaceSize:vec3(0.,1.,0.);
      float plungeSlope=clamp((1.-clamp(abs(plungeNormal.y),0.,1.))*15.,0.,.34);
      vec3 plungeEye=normalize(cameraPosition-vWorld);
      float plungeGrazing=pow(1.-clamp(abs(dot(plungeNormal,plungeEye)),0.,1.),2.);
      float plungeFacet=plungeSlope*(.35+.65*plungeGrazing)*boundary;
      // Narrow, broken wake light follows the already-modeled waterfall impact.
      // Rim and bank remain dark; no new water mesh or hydrological path.
      vec2 wakeUv=(vUv-impactUv)*vec2(2.,2.2);
      // Differentiate the angular phase locally instead of differentiating atan:
      // its +/-pi branch cut would otherwise create an artificial dark seam.
      // The existing wake field masks the center; guard the local gradient there.
      vec2 wakeAngleGradient=vec2(-wakeUv.y,wakeUv.x)/max(dot(wakeUv,wakeUv),.00001);
      float wakePhaseFootprint=abs(6.*dot(wakeAngleGradient,dFdx(wakeUv))+28.*dFdx(impactRadius))
        +abs(6.*dot(wakeAngleGradient,dFdy(wakeUv))+28.*dFdy(impactRadius));
      float wakeSpoke=pow(max(sin(wetlandPolarAngle(wakeUv.y,wakeUv.x)*6.+impactRadius*28.-uTime*1.64),0.),12.)
        *(1.-smoothstep(.35,1.15,wakePhaseFootprint));
      float wakeBreakPhase=impactRadius*37.-uTime*2.28+vUv.x*19.;
      float wakeBreak=.5+.5*sin(wakeBreakPhase);
      // Filter after sqrt: the periodic mean of sqrt((1+sin(p))/2) is 2/pi.
      float wakeAmplitude=mix(sqrt(wakeBreak),.6366197724,smoothstep(.35,1.15,fwidth(wakeBreakPhase)));
      float wakeField=smoothstep(.20,.34,impactRadius)
        *(1.-smoothstep(.59,.76,impactRadius))*boundary;
      float wakeGlint=wakeSpoke*wakeAmplitude*wakeField;
      plungeTint=clamp(plungeTint+vec3(.062,.088,.074)*plungeFacet
        +vec3(.042,.063,.052)*wakeGlint,0.,1.);
      gl_FragColor=vec4(plungeTint,.88);
      }else{float a=sin(vWorld.x*3.+uTime*.6+sin(vWorld.z*2.2))*sin(vWorld.z*3.8-uTime*.34);float rim=pow(clamp(a,0.,1.),6.);gl_FragColor=vec4(uColor+vec3(.25,.34,.24)*rim,.88);}
      // Match the existing base-water light response without changing opacity or motion.
      gl_FragColor.rgb*=.45+.55*clamp(uLightLevel,0.,1.);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
          #include <fog_fragment>
      }`});
    materials.set('water-'+water.length,m);return m;
  }
  function wetlandWaterDisk(name='Candidate wetland water surface',segments=48){
    // Reversible candidate mesh: exact same unit-circle perimeter, denser interior.
    // The edge is stationary under displacement so source-bound water footprints stay put.
    const rings=8,position=[0,0,0],uv=[.5,.5],indices=[];
    for(let r=1;r<=rings;r++)for(let i=0;i<segments;i++){
      const angle=i*2*Math.PI/segments,radius=r/rings;
      const x=radius*Math.cos(angle),y=radius*Math.sin(angle);
      position.push(x,y,0);uv.push(.5+.5*x,.5+.5*y);
    }
    for(let i=0;i<segments;i++)indices.push(0,1+i,1+(i+1)%segments);
    for(let r=1;r<rings;r++)for(let i=0;i<segments;i++){
      const next=(i+1)%segments;
      const a=1+(r-1)*segments+i,b=1+(r-1)*segments+next;
      const c=1+r*segments+i,d=1+r*segments+next;
      indices.push(a,c,d,a,d,b);
    }
    const geometry=new THREE.BufferGeometry();
    geometry.name=name;
    geometry.setAttribute('position',new THREE.Float32BufferAttribute(position,3));
    geometry.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));
    geometry.setIndex(indices);geometry.computeVertexNormals();geometry.computeBoundingSphere();
    return geometry;
  }
  function templeCascadePoolDisk(name){
    // Reversible candidate mesh: exact same unit-circle perimeter, denser interior.
    // The edge is stationary under displacement so source-bound water footprints stay put.
    const segments=100,rings=28,position=[0,0,0],uv=[.5,.5],indices=[];
    for(let r=1;r<=rings;r++)for(let i=0;i<segments;i++){
      const angle=i*2*Math.PI/segments,radius=r/rings;
      const x=radius*Math.cos(angle),y=radius*Math.sin(angle);
      position.push(x,y,0);uv.push(.5+.5*x,.5+.5*y);
    }
    for(let i=0;i<segments;i++)indices.push(0,1+i,1+(i+1)%segments);
    for(let r=1;r<rings;r++)for(let i=0;i<segments;i++){
      const next=(i+1)%segments;
      const a=1+(r-1)*segments+i,b=1+(r-1)*segments+next;
      const c=1+r*segments+i,d=1+r*segments+next;
      indices.push(a,c,d,a,d,b);
    }
    const geometry=new THREE.BufferGeometry();
    geometry.name=name;
    geometry.setAttribute('position',new THREE.Float32BufferAttribute(position,3));
    geometry.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));
    geometry.setIndex(indices);geometry.computeVertexNormals();geometry.computeBoundingSphere();
    return geometry;
  }
  function pool(g,kind,x,y,z,rx,rz,color='#387e75'){
    const m=templeCascade&&kind==='pool'?templeCascadeMaterial('pool'):waterMaterial(kind,color);
    const geometry=kind==='swamp'||kind==='channel'?wetlandWaterDisk():kind==='river'?wetlandWaterDisk('Candidate Temple upstream river surface'):kind==='pool'?(templeCascade?templeCascadePoolDisk('Candidate Temple plunge pool surface'):wetlandWaterDisk('Candidate Temple plunge pool surface',40)):kind==='pond'?wetlandWaterDisk('Candidate Country Club pond surface',40):new THREE.CircleGeometry(1,40);
    if(templeHero&&templeChannel&&kind==='pool'){
      // Preserve inherited impact UVs and deform the candidate basin to meet its banks.
      const p=geometry.attributes.position;
      for(let i=0;i<p.count;i++){
        const a=Math.atan2(-p.getY(i),p.getX(i)),r=Math.hypot(p.getX(i),p.getY(i));
        const edge=1+(templeBasinEdge(a)-1)*r*r;
        p.setXY(i,p.getX(i)*edge,p.getY(i)*edge);
      }
      geometry.computeVertexNormals();geometry.computeBoundingSphere();
      geometry.name='Temple hero irregular receiving-water mesh';
    }
    const o=mesh(g,geometry,m,x,y,z);o.rotation.x=-Math.PI/2;o.scale.set(rx,rz,1);o.castShadow=false;o.renderOrder=2;water.push({kind,material:m,mesh:o});return o;
  }
  function templeFallingSheetGeometry(width,drop){
    // Contour ONLY the inherited Waterfall Temple sheet. The original entire
    // perimeter (including crest and landing) stays fixed. Interior depth
    // varies modestly without extra water meshes, routes or hydrology claims.
    const geometry=new THREE.PlaneGeometry(width,drop,24,32);
    geometry.name='Candidate Temple contoured waterfall sheet geometry';
    const position=geometry.getAttribute('position'),uv=geometry.getAttribute('uv');
    for(let i=0;i<position.count;i++){
      const u=uv.getX(i),v=uv.getY(i);
      const sideHold=Math.pow(Math.sin(Math.PI*u),2);
      const endHold=Math.pow(Math.sin(Math.PI*v),2);
      const trough=Math.pow(Math.sin(u*15.5+v*8.3),2);
      const depth=sideHold*endHold*(.078+.085*(.55+.45*trough));
      position.setZ(i,Math.min(.17,Math.max(0,depth)));
    }
    position.needsUpdate=true;geometry.computeVertexNormals();geometry.computeBoundingSphere();
    return geometry;
  }
  // Opt-in local flow volume and receiving water, derived from the inherited
  // crest and pool coordinates. No new hydrology, external texture or live feed.
  // The sky/forest colors are analytic optical approximations, not scene reflections.
  function templeCascadeMaterial(kind){
    const fall=kind==='waterfall';
    const m=new THREE.ShaderMaterial({fog:true,side:THREE.DoubleSide,depthWrite:true,
      uniforms:{...THREE.UniformsUtils.clone(THREE.UniformsLib.fog),uTime:{value:0},uLightLevel:{value:1},uCascade:{value:fall?1:0}},
      vertexShader:`uniform float uTime;uniform float uCascade;varying vec2 vUv;varying vec3 vWorld;
        #include <fog_pars_vertex>
        void main(){
          vec3 p=position;vUv=uv;
          if(uCascade>.5){
            float hold=sin(3.14159265*uv.y);
            p.z+=hold*(.035*sin(uv.y*45.-uTime*8.+uv.x*31.)+.018*sin(uv.y*83.-uTime*13.+uv.x*61.));
            p.x+=hold*.016*sin(uv.y*37.-uTime*7.+uv.x*19.);
          }else{
            vec2 q=(uv-.5)*2.;float edge=1.-smoothstep(.68,.99,length(q));
            vec2 impact=(uv-vec2(.5,.7142857))*vec2(2.7,2.);
            float r=length(impact);
            p.z+=edge*(.023*sin(r*43.-uTime*5.)*exp(-r*3.)+.012*sin(q.x*23.+q.y*17.-uTime*1.8)+.008*sin(q.x*9.-q.y*27.+uTime*2.4));
          }
          vWorld=(modelMatrix*vec4(p,1.)).xyz;vec4 mvPosition=modelViewMatrix*vec4(p,1.);
          gl_Position=projectionMatrix*mvPosition;
          #include <fog_vertex>
        }`,
      fragmentShader:`uniform float uTime;uniform float uLightLevel;uniform float uCascade;
        varying vec2 vUv;varying vec3 vWorld;
        #include <fog_pars_fragment>
        float hash21(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
        float noise2(vec2 p){
          vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
          return mix(mix(hash21(i),hash21(i+vec2(1,0)),f.x),mix(hash21(i+vec2(0,1)),hash21(i+vec2(1,1)),f.x),f.y);
        }
        float fbm(vec2 p){return .54*noise2(p)+.29*noise2(p*2.07+7.)+.17*noise2(p*4.13-11.);}
        void main(){
          vec3 n=cross(dFdx(vWorld),dFdy(vWorld));
          n=length(n)>1e-9?normalize(n):vec3(0.,1.,0.);
          vec3 eye=normalize(cameraPosition-vWorld);if(dot(n,eye)<0.)n=-n;
          float light=clamp(uLightLevel,0.,1.);
          vec3 key=normalize(vec3(-.36,.72,.59));vec3 h=normalize(key+eye);
          float fresnel=.02+.98*pow(1.-clamp(dot(n,eye),0.,1.),5.);
          vec3 col;
          if(uCascade>.5){
            // Advected, elongated aeration pockets; high-frequency detail
            // loses contrast at distance rather than turning into a static grid.
            vec2 q=vec2(vWorld.x*14.+vWorld.z*7.,vUv.y*14.-uTime*2.9);
            float flow=fbm(q),filament=fbm(vec2(q.x*2.6,q.y*.48)+flow*2.);
            float aeration=smoothstep(.30,.75,flow*.64+filament*.36+.10*vUv.y);
            float aa=smoothstep(.30,1.5,max(length(dFdx(q)),length(dFdy(q))));
            aeration=mix(aeration,.52,aa*.75);
            vec3 body=mix(vec3(.055,.19,.17),vec3(.67,.78,.76),aeration);
            float diffuse=.52+.48*max(dot(n,key),0.);
            float sparkle=pow(max(dot(n,h),0.),38.)*.16;
            col=body*diffuse+vec3(.40,.50,.54)*fresnel*.38+sparkle;
          }else{
            vec2 uv=vUv;vec2 q=(uv-.5)*2.;
            vec2 d=(uv-vec2(.5,.7142857))*vec2(2.7,2.);
            float r=length(d),rim=smoothstep(.70,1.,length(q));
            float current=fbm(vec2(d.x*9.,d.y*9.-uTime*.46));
            float wave=sin(r*39.-uTime*4.8+current*5.);
            float field=exp(-r*4.1);
            float breaking=smoothstep(.42,.77,current+wave*.17)*field;
            float impact=(1.-smoothstep(.045,.24,r))*(.60+.40*current);
            float foam=clamp(max(impact,breaking*.78)+rim*smoothstep(.53,.82,current)*.13,0.,1.);
            // Dark deep water, sediment at the fixed bank, normal-dependent
            // Fresnel sky/woodland approximation and broad micro-wave sheen.
            vec3 refl=reflect(-eye,n);
            float sky=smoothstep(.02,.72,refl.y);
            vec3 reflection=mix(vec3(.055,.095,.060),vec3(.36,.49,.59),sky);
            vec3 depth=mix(vec3(.019,.079,.067),vec3(.16,.19,.096),rim*.72);
            col=mix(depth,reflection,fresnel*.82+.08);
            col+=vec3(.34,.39,.36)*pow(max(dot(n,h),0.),52.)*.20;
            col=mix(col,vec3(.68,.77,.72),foam);
          }
          gl_FragColor=vec4(col*(.22+.78*light),1.);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
          #include <fog_fragment>
        }`});
    materials.set('temple-cascade-'+kind,m);return m;
  }
  function templeCascadeVolume(width,drop){
    const p=[],uv=[],ix=[],sides=72,levels=72;
    // A thick corrugated continuous body plus four narrow, curved surface
    // streams. All start at the inherited crest and meet the original pool.
    function flow(cx,rx,rz,phase,segments){
      const base=p.length/3;
      for(let j=0;j<=levels;j++){
        const t=j/levels,hold=Math.sin(Math.PI*t),spread=1+.12*hold+.05*t;
        for(let i=0;i<=segments;i++){
          const a=i/segments*Math.PI*2,cs=Math.cos(a),sn=Math.sin(a);
          const corr=1+hold*(.09*Math.sin(a*11+t*15+phase)+.04*Math.sin(a*23-t*26+phase));
          const x=cx+rx*spread*cs*corr+hold*.055*Math.sin(t*16+phase);
          const z=(.04+.17*t*t+.12*hold)+rz*sn*corr+hold*.027*Math.sin(a*7+t*22+phase);
          p.push(x,drop*(.5-t),z);uv.push(i/segments,t);
          if(j&&i){const k=base+j*(segments+1)+i;ix.push(k-segments-2,k-1,k,k-segments-2,k,k-segments-1);}
        }
      }
      for(const end of [0,levels]){
        const k=p.length/3,t=end/levels;p.push(cx,drop*(.5-t),.04+.17*t*t);uv.push(.5,t);
        for(let i=0;i<segments;i++){const a=base+end*(segments+1)+i;ix.push(...(end?[k,a,a+1]:[k,a+1,a]));}
      }
    }
    flow(0,width*.49,.125,0,sides);
    for(let i=0;i<4;i++)flow(width*(-.36+i*.24),width*.048,.09,1.7+i*2.3,12);
    const geo=new THREE.BufferGeometry();geo.name='Temple cascade closed flow volumes';
    geo.setAttribute('position',new THREE.Float32BufferAttribute(p,3));
    geo.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));
    geo.setIndex(ix);geo.computeVertexNormals();geo.computeBoundingSphere();return geo;
  }
  function waterfall(g,x,y,z,width,drop){
    const m=templeCascade?templeCascadeMaterial('waterfall'):waterMaterial('waterfall','#67aaa0');
    const o=mesh(g,templeCascade?templeCascadeVolume(width,drop):templeFallingSheetGeometry(width,drop),m,x,y-drop/2,z);
    o.name=templeCascade?'Temple candidate continuous cascade volume':'Candidate Temple contoured animated waterfall sheet';
    o.userData={visualAuthority:'CANDIDATE_NOT_APPROVED',sourceLandmark:'waterfall',
      originalDimensions:[width,drop],originalPerimeterPreserved:!templeCascade,
      navigable:false,routeIds:[],principalCharacters:[]};
    o.castShadow=false;o.renderOrder=2;water.push({kind:'waterfall',material:m,mesh:o});
    // The candidate's impact is integrated in its receiving-water shader.
    if(templeCascade)return;
    // Moving landing ripples, not frozen metallic-looking torus props.
    // Candidate local detail only: no claim about actual approved hydrology geometry.
    for(let i=0;i<4;i++){
      const m=new THREE.ShaderMaterial({fog:true,uniforms:{...THREE.UniformsUtils.clone(THREE.UniformsLib.fog),uTime:{value:0},uLightLevel:{value:1},uPhase:{value:i/4}},transparent:true,depthWrite:false,side:THREE.DoubleSide,
        // Each EXISTING expanding landing ring now carries a shallow 3D crest.
        // Keep the original inner/outer radii and XY expansion; subdivide only
        // its interior so age-fading vertical relief can rise above the pool.
        // This is water contact motion, not El Niño storm/weather animation.
        vertexShader:`uniform float uTime;uniform float uPhase;
          varying float vFade;varying float vCrest;varying float vFoam;varying vec2 vRingDirection;varying vec3 vRingWorld;
          #include <fog_pars_vertex>
          ${wetlandPolarGLSL}
          void main(){
            float progress=fract(uTime*.19+uPhase);
            float radial=clamp((length(position.xy)-.89)/.11,0.,1.);
            float crest=sin(radial*3.14159265);
            float azimuth=wetlandPolarAngle(position.y,position.x);
            float pulse=.70+.30*sin(azimuth*7.-uTime*.42+uPhase*6.2831853);
            vec3 p=position;
            p.xy*=.55+progress*2.65;
            p.z+=.033*crest*pulse*pow(1.-progress,1.6);
            vCrest=crest;
            vRingDirection=normalize(position.xy);
            vRingWorld=(modelMatrix*vec4(p,1.)).xyz;
            vFoam=.5+.5*sin(azimuth*9.-uTime*.56+uPhase*6.2831853);
            // Fade in at emission so a recycled ring never pops into view.
            vFade=smoothstep(0.,.12,progress)*pow(1.-progress,1.5);
            vec4 mvPosition=modelViewMatrix*vec4(p,1.);
          gl_Position=projectionMatrix*mvPosition;
          #include <fog_vertex>
          }`,
        // Broken, feathered foam instead of a continuous uniform luminous hoop.
        fragmentShader:`uniform float uLightLevel;varying float vFade;varying float vCrest;varying float vFoam;varying vec2 vRingDirection;varying vec3 vRingWorld;
          #include <fog_pars_fragment>
          void main(){
            // The interpolated unit direction is continuous at the ring seam.
            // Filter unresolved nine-cycle foam without flattening close-up motion.
            vec2 ringDirection=normalize(vRingDirection);
            vec2 ringTangent=vec2(-ringDirection.y,ringDirection.x);
            float foamFootprint=9.*(abs(dot(ringTangent,dFdx(ringDirection)))
              +abs(dot(ringTangent,dFdy(ringDirection))));
            float foamFilter=smoothstep(.35,1.15,foamFootprint);
            // Mean of the inherited 48-segment linearly interpolated foam^1.5.
            float broken=.30+.70*mix(pow(vFoam,1.5),.40882256,foamFilter);
            float foamTint=mix(vFoam,.5,foamFilter);
            // Fade the inner and outer physical annulus edges without dimming its crown.
            float feather=(.24+.76*vCrest)*smoothstep(0.,.70710678,vCrest);
            float alpha=.43*vFade*broken*feather;
            vec3 tint=vec3(.72,.91,.82)+vec3(.055,.045,.035)*vCrest*foamTint;
            // Reuse the displaced surface's real slope, not a new light or water layer.
            // Normalize derivative area before the angular degeneracy check.
            vec3 ringDx=dFdx(vRingWorld),ringDy=dFdy(vRingWorld);
            float ringArea=max(length(ringDx)*length(ringDy),1e-24);
            vec3 ringFace=cross(ringDx,ringDy)/ringArea;
            float ringFaceSize=length(ringFace);
            vec3 ringNormal=ringFaceSize>.00001?ringFace/ringFaceSize:vec3(0.,1.,0.);
            vec3 ringEye=normalize(cameraPosition-vRingWorld);
            float ringSlope=clamp((1.-clamp(abs(ringNormal.y),0.,1.))*12.,0.,.32);
            float ringGrazing=pow(1.-clamp(abs(dot(ringNormal,ringEye)),0.,1.),2.);
            float ringFacet=ringSlope*(.35+.65*ringGrazing)*vCrest;
            tint=clamp(tint+vec3(.055,.075,.062)*ringFacet,0.,1.);
            gl_FragColor=vec4(tint,alpha);
            gl_FragColor.rgb*=.45+.55*clamp(uLightLevel,0.,1.);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
          #include <fog_fragment>
          }`});
      materials.set('landing-ripple-'+i,m);
      const ringGeometry=new THREE.RingGeometry(.89,1,48,4);
      // Three culls against CPU bounds before GLSL runs. The existing ripple
      // expands to radius 3.2 with up to .033 crest height; retain a conservative
      // local sphere for all phases without disabling offscreen culling.
      ringGeometry.boundingSphere=new THREE.Sphere(new THREE.Vector3(),3.201);
      const ring=mesh(g,ringGeometry,m,x,y-drop+.10+i*.008,z+.9);
      ring.rotation.x=-Math.PI/2;ring.castShadow=false;ring.receiveShadow=false;ring.renderOrder=3;
      water.push({kind:'landing-ripple',material:m,mesh:ring});
    }
  }
  function waterfallMist(g,x,y,z,drop){
    // Diffuse spray at the EXISTING candidate waterfall plunge, not a weather storm.
    // Illustrative environmental detail: no new watercourse, climate fact, or Atlas geometry.
    const pos=[],phase=[],drift=[];
    for(let i=0;i<144;i++){
      const a=i*2.39996323,spread=.16+.83*(.5+.5*Math.sin(i*7.37));
      const dx=Math.cos(a)*spread*1.46,dz=Math.sin(a)*spread*1.02;
      pos.push(x+dx, y-drop+.20+.62*(.5+.5*Math.sin(i*3.13)),z+.83+dz);
      phase.push((i*.61803398875)%1);
      drift.push(Math.sin(i*1.73),.5+.5*Math.cos(i*2.11),Math.cos(i*.97));
    }
    const geo=new THREE.BufferGeometry();
    geo.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));
    geo.setAttribute('aPhase',new THREE.Float32BufferAttribute(phase,1));
    geo.setAttribute('aDrift',new THREE.Float32BufferAttribute(drift,3));
    geo.computeBoundingSphere();geometries.add(geo);
    const m=new THREE.ShaderMaterial({fog:true,
      uniforms:{...THREE.UniformsUtils.clone(THREE.UniformsLib.fog),uTime:{value:0},uLightLevel:{value:1},uPixelRatio:{value:1}},transparent:true,depthWrite:false,blending:THREE.NormalBlending,
      vertexShader:`
        #include <fog_pars_vertex>
        uniform float uTime;uniform float uPixelRatio;attribute float aPhase;attribute vec3 aDrift;varying float vOpacity;varying float vViewFade;varying vec2 vSprayAxis;
        void main(){
          float age=fract(aPhase+uTime*(.105+.048*aDrift.y));
          vec3 p=position;
          // Existing plunge spray follows a small rise-and-fall arc instead of
          // rising forever. All motion is local to the existing emitter.
          // Driven only by inherited uTime; no additional input or object.
          float launch=age*(.95+.35*aDrift.y);
          float fall=age*age*(.90+.20*aDrift.y);
          p.x+=aDrift.x*age*(.12+.34*age)
            +sin(uTime*.31+aPhase*35.)*.08*age;
          p.y+=launch-fall;
          p.z+=aDrift.z*age*(.10+.32*age);
          // Orient existing soft mist sprites along the ballistic droplet's
          // view-projected trajectory. This changes optics only, not travel,
          // point count, draw calls, weather input or the original emitter.
          float ageRate=.105+.048*aDrift.y;
          float oscillation=uTime*.31+aPhase*35.;
          vec3 tangent=vec3(aDrift.x*(.12+.68*age)
            +.08*sin(oscillation)+.08*age*.31*cos(oscillation)/ageRate,
            (.95+.35*aDrift.y)-2.*age*(.90+.20*aDrift.y),
            aDrift.z*(.10+.64*age));
          vec4 mvPosition=modelViewMatrix*vec4(p,1.);
          vec4 view=mvPosition;
          vec3 viewTangent=(modelViewMatrix*vec4(tangent,0.)).xyz;
          // Perspective derivative in square-pixel units. gl_PointCoord has
          // an upper-left origin, unlike the camera's upward-positive Y.
          vec2 screenTangent=viewTangent.xy+view.xy*viewTangent.z/max(.001,-view.z);
          screenTangent.y=-screenTangent.y;
          vSprayAxis=length(screenTangent)>.0001?normalize(screenTangent):vec2(0.,1.);
          // Point sizes are framebuffer pixels; preserve the original CSS footprint.
          gl_PointSize=clamp(650./max(12.,-view.z),2.4,25.)*(1.-age*.22)*uPixelRatio;
          gl_Position=projectionMatrix*view;
          #include <fog_vertex>
          vOpacity=pow(max(sin(age*3.14159265),0.),.75)*(.50+.38*aDrift.y);
          // Mist stays locally animated; modest camera-depth extinction is optical only.
          vViewFade=1.-.25*smoothstep(7.,85.,-view.z);
        }`,
      fragmentShader:`
        #include <fog_pars_fragment>
        uniform float uLightLevel;varying float vOpacity;varying float vViewFade;varying vec2 vSprayAxis;
        void main(){
          // Feather a restrained, velocity-oriented droplet within the SAME
          // original point square. The .98 longitudinal scale guarantees
          // its alpha reaches zero at every square boundary; the 1.45
          // transverse scale adds motion character without a new sprite.
          vec2 drop=gl_PointCoord-vec2(.5);
          vec2 transverse=vec2(-vSprayAxis.y,vSprayAxis.x);
          float radial=length(vec2(dot(drop,vSprayAxis)*.98,
            dot(drop,transverse)*1.45));
          // Soft finite spray core with a faint depth-scattered brighter center.
          // Shared illustrative scene light changes radiance only, not opacity or motion.
          float core=1.-smoothstep(.02,.30,radial);
          float feather=1.-smoothstep(.08,.49,radial);
          vec3 scatter=mix(vec3(.68,.82,.78),vec3(.91,.96,.88),core*.42);
          float alpha=feather*vOpacity*(.16+.07*core)*vViewFade;
          gl_FragColor=vec4(scatter*clamp(uLightLevel,.30,1.),alpha);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
          #include <fog_fragment>
        }`
    });
    materials.set('candidate-temple-plunge-mist',m);ambientMotion.push(m);
    const o=new THREE.Points(geo,m);o.name='Candidate waterfall plunge mist';
    o.userData={visualAuthority:'CANDIDATE_NOT_APPROVED',sourceLandmark:'waterfall',navigable:false,routeIds:[]};
    o.frustumCulled=false;o.renderOrder=4;g.add(o);
  }
  function templeStoneTread(g,j){
    // Sculpt ONLY the nine pre-existing Temple stair treads, not their footprint,
    // elevation, materials, circulation, chronology or any Atlas topology.
    const width=2.8,thickness=.24,depth=.55;
    const geometry=new THREE.BoxGeometry(width,thickness,depth,28,1,8);
    geometry.name='Candidate Temple recessed stone stair tread';
    const position=geometry.getAttribute('position');
    for(let i=0;i<position.count;i++){
      const x=position.getX(i),y=position.getY(i),z=position.getZ(i);
      // All top/perimeter edges and the complete bottom remain identical.
      if(y<thickness/2-.000001||Math.abs(x)>=width/2-.000001||Math.abs(z)>=depth/2-.000001)continue;
      const seamDistance=Math.min(Math.abs(x+.9),Math.abs(x),Math.abs(x-.9));
      const joint=Math.max(0,1.-seamDistance/.12);
      const mineralWear=.0035*(.5+.5*Math.sin(x*19.1+j*1.7)*Math.sin(z*23.8-j*.93));
      position.setY(i,y-Math.min(.026,.021*joint+mineralWear));
    }
    position.needsUpdate=true;
    geometry.computeVertexNormals();geometry.computeBoundingSphere();
    const tread=mesh(g,geometry,j%2?stone:edge,1,j*.24+thickness/2,5.3-j*.43);
    tread.name='Candidate Temple stone tread relief';
    tread.userData={visualAuthority:'CANDIDATE_NOT_APPROVED',sourceLandmark:'temple stone',
      originalDimensions:[width,thickness,depth],originalStepIndex:j,
      staticRelief:true,navigable:false,routeIds:[],principalCharacters:[]};
    return tread;
  }
  function templeCliff(g,x,y,z,sx,sy,sz,m,index){
    // Sculpt ONLY the three existing Temple cliff rocks. Retain each original
    // transform, material and enclosing unit-sphere footprint (inward cuts only).
    // Bedding is illustrative relief, not a geological or new-landmark claim.
    const geo=new THREE.IcosahedronGeometry(1,4);
    geo.name='Candidate Temple cliff strata geometry';
    const p=geo.getAttribute('position'),colors=[];
    for(let i=0;i<p.count;i++){
      const px=p.getX(i),py=p.getY(i),pz=p.getZ(i);
      const bedding=(py+.08*Math.sin(px*5.+pz*2.3+index*.4))*22.;
      const seam=Math.pow(Math.max(0,Math.cos(bedding)),10);
      const chipped=.5+.5*Math.sin(px*11.7+py*8.9+pz*13.5+index*1.5);
      const inset=.009+.048*seam+.013*chipped;
      const radius=1-inset;
      p.setXYZ(i,px*radius,py*radius,pz*radius);
      // Color follows the actual recessed bedding; a broad moisture-like
      // field and fine chips break uniform reflectance without new relief.
      const damp=.5+.5*Math.sin(px*3.7+pz*4.2+index*.8)*Math.cos(py*4.6-pz*2.1);
      const tone=.98-.18*seam-.13*damp-.07*chipped;
      colors.push(tone*(.96+.04*damp),tone,tone*(.93+.07*damp));
    }
    p.needsUpdate=true;geo.setAttribute('color',new THREE.Float32BufferAttribute(colors,3));
    m.vertexColors=true; // All three existing cliff material slots are exclusive.
    geo.computeVertexNormals();geo.computeBoundingSphere();
    const o=mesh(g,geo,m,x,y,z);
    o.scale.set(sx,sy,sz);o.rotation.set(.19+x*.07,z*.16,.1);
    o.name='Candidate Temple cliff strata relief';
    o.userData={visualAuthority:'CANDIDATE_NOT_APPROVED',sourceLandmark:'waterfall',
      originalDimensions:[sx,sy,sz],originalCliffIndex:index,
      staticRelief:true,navigable:false,routeIds:[],principalCharacters:[]};
    return o;
  }
  function reconcileCylinderSideSeam(geometry){
    const position=geometry.getAttribute("position");
    // The cylindrical side has duplicate vertices at its UV wrap, not a
    // physical ridge. Reconcile their area-weighted normals after carving.
    // Separate cap vertices, all positions, UVs and triangle indices stay fixed.
    const normal=geometry.getAttribute('normal'),index=geometry.getIndex();
    const radial=geometry.parameters.radialSegments,rows=geometry.parameters.heightSegments+1;
    const stride=radial+1,sideCount=stride*rows;
    const sums=Array.from({length:rows},()=>new THREE.Vector3());
    const a=new THREE.Vector3(),b=new THREE.Vector3(),c=new THREE.Vector3();
    for(let k=0;k<index.count;k+=3){
      const i0=index.getX(k),i1=index.getX(k+1),i2=index.getX(k+2);
      if(i0>=sideCount||i1>=sideCount||i2>=sideCount)continue;
      const seamRows=[i0,i1,i2].filter(v=>v%stride===0||v%stride===radial)
        .map(v=>Math.floor(v/stride));
      if(!seamRows.length)continue;
      a.fromBufferAttribute(position,i0);b.fromBufferAttribute(position,i1);
      c.fromBufferAttribute(position,i2);b.sub(a).cross(c.sub(a));
      for(const row of new Set(seamRows))sums[row].add(b);
    }
    for(let row=0;row<rows;row++){
      const n=sums[row].normalize(),first=row*stride,last=first+radial;
      normal.setXYZ(first,n.x,n.y,n.z);normal.setXYZ(last,n.x,n.y,n.z);
    }
    normal.needsUpdate=true;
  }
  function templeFlutedPillar(g,i){
    // Existing five Temple shafts only: original stone material, location,
    // height, capitals and enclosing radii. Scenic sculpting, not new canon.
    const h=3.1,top=.23,base=.29;
    const geometry=new THREE.CylinderGeometry(top,base,h,32,8);
    geometry.name='Candidate Temple fluted stone pillar geometry';
    const position=geometry.getAttribute('position');
    for(let j=0;j<position.count;j++){
      const x=position.getX(j),y=position.getY(j),z=position.getZ(j);
      // Preserve both original end rings and caps without modification.
      if(Math.abs(y)>=h/2-.000001)continue;
      const angle=Math.atan2(z,x);
      const flute=Math.pow(.5+.5*Math.cos(angle*8+i*.15),6);
      const endHold=Math.pow(Math.sin(Math.PI*(y/h+.5)),2);
      const depth=.046*flute*endHold*(.82+.18*(.5+.5*Math.sin(y*7+i)));
      position.setXYZ(j,x*(1-depth),y,z*(1-depth));
    }
    position.needsUpdate=true;geometry.computeVertexNormals();geometry.computeBoundingSphere();
    reconcileCylinderSideSeam(geometry);
    const o=mesh(g,geometry,stone,1+i*1.05,2.3+h/2,1.1);
    o.name='Candidate Temple fluted stone pillar';
    o.userData={visualAuthority:'CANDIDATE_NOT_APPROVED',sourceLandmark:'temple stone',
      originalDimensions:[top,base,h],originalPillarIndex:i,staticRelief:true,
      navigable:false,routeIds:[],principalCharacters:[]};
    return o;
  }
  function templeSteppedTier(g,j){
    // Sculpt only the four EXISTING Temple raised-stone foundation tiers.
    // Local candidate flagstone joints are physically recessed into their tops:
    // no perimeter/volume growth, new route, archaeology, or cleanup assertion.
    const width=9-j*1.1,thickness=.58,depth=7-j*.75;
    const geo=new THREE.BoxGeometry(width,thickness,depth,32,1,24);
    geo.name='Candidate Temple inward-seamed stepped tier';
    const p=geo.getAttribute('position');
    for(let i=0;i<p.count;i++){
      const x=p.getX(i),y=p.getY(i),z=p.getZ(i);
      // The exterior tier rim, vertical faces and bottom retain original positions.
      if(y<thickness/2-1e-6||Math.abs(x)>=width/2-1e-6||Math.abs(z)>=depth/2-1e-6)continue;
      const across=(x+width/2)*8/width,along=(z+depth/2)*6/depth;
      const row=Math.max(0,Math.min(5,Math.floor(along+1e-6)));
      const stagger=(row%2)*.5;
      const seamAcross=Math.abs(across+stagger-Math.round(across+stagger));
      const seamAlong=Math.abs(along-Math.round(along));
      const jointAcross=Math.max(0,1-seamAcross/.28);
      const jointAlong=Math.max(0,1-seamAlong/.28);
      const grain=.5+.5*Math.sin(x*9.3+j*.71)*Math.cos(z*8.1-j*.53);
      const recess=Math.min(.050,.029*jointAcross+.025*jointAlong+.006*grain);
      p.setY(i,y-recess);
    }
    p.needsUpdate=true;geo.computeVertexNormals();geo.computeBoundingSphere();
    const o=mesh(g,geo,j%2?edge:stone,1,j*.58+thickness/2,-.8);
    o.name='Candidate Temple seamed stepped tier';
    o.userData={visualAuthority:'CANDIDATE_NOT_APPROVED',sourceLandmark:'temple stone',
      originalTierIndex:j,originalDimensions:[width,thickness,depth],
      originalPerimeterPreserved:true,navigable:false,routeIds:[],principalCharacters:[]};
    return o;
  }
  function templeEntranceHallWall(g){
    // Rework ONLY the existing dark Temple entrance-hall wall's stone surface.
    // This is illustrative masonry, not a new architectural/route/history claim.
    const width=5.2,h=2.8,depth=3.6;
    const geo=new THREE.BoxGeometry(width,h,depth,32,24,20);
    geo.name='Candidate Temple inward-recessed entrance masonry';
    const p=geo.getAttribute('position');
    for(let i=0;i<p.count;i++){
      const x=p.getX(i),y=p.getY(i),z=p.getZ(i);
      if(Math.abs(y)>=h/2-1e-6)continue;
      const front=Math.abs(Math.abs(z)-depth/2)<1e-6&&Math.abs(x)<width/2-1e-6;
      const side=Math.abs(Math.abs(x)-width/2)<1e-6&&Math.abs(z)<depth/2-1e-6;
      if(!front&&!side)continue; // preserve roof, floor and every outside edge
      const along=front?x:z,span=front?width:depth;
      const course=(y+h/2)/.35,row=Math.floor(course+1e-6);
      const horizontal=Math.max(0,1-Math.abs(course-Math.round(course))/.24);
      const across=(along+span/2)/.65+(row%2)*.5;
      const vertical=Math.max(0,1-Math.abs(across-Math.round(across))/.24);
      const grain=.5+.5*Math.sin(along*7.1+y*12.3);
      const inset=Math.min(.034,.021*horizontal+.016*vertical+.0015*grain);
      if(front)p.setZ(i,z-Math.sign(z)*inset);
      else p.setX(i,x-Math.sign(x)*inset);
    }
    p.needsUpdate=true;geo.computeVertexNormals();geo.computeBoundingSphere();
    const o=mesh(g,geo,dark,1,2.3+h/2,-1);
    o.name='Candidate Temple recessed entrance masonry';
    o.userData={visualAuthority:'CANDIDATE_NOT_APPROVED',
      sourceLandmark:'temple stone',originalDimensions:[width,h,depth],
      originalPerimeterPreserved:true,staticRelief:true,
      navigable:false,routeIds:[],principalCharacters:[]};
    return o;
  }

  function templeEntranceDoor(g){
    // Existing entrance object only. Four shallow illustrated panels are not
    // evidence of historic joinery, a new entrance or an Atlas route.
    const w=1.25,h=2.3,d=.15;
    const geo=new THREE.BoxGeometry(w,h,d,40,48,1);
    geo.name='Candidate Temple inward-carved entrance door geometry';
    const p=geo.getAttribute('position'),colors=[];
    for(let i=0;i<p.count;i++){
      const x=p.getX(i),y=p.getY(i),z=p.getZ(i);
      if(Math.abs(z-d/2)>1e-6||Math.abs(x)>=w/2-1e-6||Math.abs(y)>=h/2-1e-6)
        {colors.push(1,1,1);continue;} // back, sides, cap and original perimeter stay neutral
      let inset=0;
      for(const cx of [-.28,.28])for(const cy of [-.54,.54]){
        const inside=Math.min(.205-Math.abs(x-cx),.38-Math.abs(y-cy));
        if(inside<=0)continue;
        const t=Math.min(1,inside/.045);
        const eased=t*t*(3-2*t);
        inset=Math.max(inset,.027*eased);
      }
      if(inset>0)p.setZ(i,z-inset);
      // The actual carved panel depth controls reflectance; subtle broad and
      // fine tonal variation follows the surface, not a new material or joinery claim.
      const hold=Math.min(1,(w/2-Math.abs(x))/.09,(h/2-Math.abs(y))/.09);
      const wear=.5+.5*Math.sin(x*15.7+y*3.2)*Math.cos(y*17.1-x*2.4);
      const tone=1-hold*(.22*inset/.027+.055*wear);
      colors.push(tone,tone,tone*(1-.025*hold*wear));
    }
    p.needsUpdate=true;geo.setAttribute('color',new THREE.Float32BufferAttribute(colors,3));
    geo.computeVertexNormals();geo.computeBoundingSphere();
    const material=mat('#263c35');material.vertexColors=true; // existing exclusive entrance slot
    const o=mesh(g,geo,material,1,2.32+h/2,1.02);
    o.name='Candidate Temple recessed entrance door panels';
    o.userData={visualAuthority:'CANDIDATE_NOT_APPROVED',
      sourceLandmark:'temple stone',originalDimensions:[w,h,d],
      originalPerimeterPreserved:true,staticRelief:true,navigable:false,
      routeIds:[],principalCharacters:[]};
    return o;
  }
  function templeLowerRoofCornice(g){
    // Recess the existing lower roof slab's vertical faces, not its footprint,
    // architectural canon, top/bottom, route geometry, or weather behavior.
    const w=6.7,h=.4,d=5,geometry=new THREE.BoxGeometry(w,h,d,40,8,32);
    geometry.name='Candidate Temple inward-incised lower roof cornice';
    const p=geometry.getAttribute('position');
    for(let i=0;i<p.count;i++){
      const x=p.getX(i),y=p.getY(i),z=p.getZ(i);
      if(Math.abs(y)>=h/2-1e-6)continue; // original top, bottom and horizontal rim
      const front=Math.abs(Math.abs(z)-d/2)<1e-6&&Math.abs(x)<w/2-1e-6;
      const side=Math.abs(Math.abs(x)-w/2)<1e-6&&Math.abs(z)<d/2-1e-6;
      if(!front&&!side)continue; // unchanged outer corner/perimeter
      const along=front?x:z,span=front?w:d;
      const tooth=.5+.5*Math.cos((along+span/2)*Math.PI*2/.52);
      const incised=Math.pow(tooth,8);
      const course=Math.pow(.5+.5*Math.cos((y+.01)*Math.PI*2/.17),6);
      const endHold=Math.pow(Math.sin(Math.PI*(y+h/2)/h),2);
      const inward=Math.min(.036,(.031*incised+.007*course)*endHold);
      if(front)p.setZ(i,z-Math.sign(z)*inward);
      else p.setX(i,x-Math.sign(x)*inward);
    }
    p.needsUpdate=true;geometry.computeVertexNormals();geometry.computeBoundingSphere();
    const o=mesh(g,geometry,edge,1,5.5+h/2,-.1);
    o.name='Candidate Temple recessed lower roof cornice';
    o.userData={visualAuthority:'CANDIDATE_NOT_APPROVED',sourceLandmark:'temple stone',
      originalDimensions:[w,h,d],originalPerimeterPreserved:true,staticRelief:true,
      navigable:false,routeIds:[],principalCharacters:[]};
    return o;
  }
  function templeUpperRoofCourse(g){
    // Cut shallow staggered masonry joints into the existing upper slab only.
    // Keep both horizontal planes, every corner, material and outer envelope.
    const w=6.1,h=.32,d=4.5,geometry=new THREE.BoxGeometry(w,h,d,40,10,30);
    const p=geometry.getAttribute('position');
    for(let i=0;i<p.count;i++){
      const x=p.getX(i),y=p.getY(i),z=p.getZ(i);
      if(Math.abs(y)>=h/2-1e-6)continue;
      const front=Math.abs(Math.abs(z)-d/2)<1e-6&&Math.abs(x)<w/2-1e-6;
      const side=Math.abs(Math.abs(x)-w/2)<1e-6&&Math.abs(z)<d/2-1e-6;
      if(!front&&!side)continue;
      const grid=front?(x+w/2)/w*40:(z+d/2)/d*30;
      const t=y/h+.5,stagger=t<.5?0:2.5;
      const joint=Math.pow(.5+.5*Math.cos((grid-stagger)*Math.PI*2/5),10);
      const bed=Math.pow(.5+.5*Math.cos((t-.5)*Math.PI*2),10);
      const hold=Math.pow(Math.sin(Math.PI*t),2);
      const inset=hold*Math.max(.023*joint,.019*bed);
      if(front)p.setZ(i,z-Math.sign(z)*inset);
      else p.setX(i,x-Math.sign(x)*inset);
    }
    p.needsUpdate=true;geometry.computeVertexNormals();geometry.computeBoundingSphere();
    const o=mesh(g,geometry,stone,1,5.9+h/2,-.1);
    o.name=geometry.name='Candidate Temple staggered upper roof stone course';
    o.userData={visualAuthority:'CANDIDATE_NOT_APPROVED',sourceLandmark:'temple stone',
      originalDimensions:[w,h,d],originalPerimeterPreserved:true,staticRelief:true,
      navigable:false,routeIds:[],principalCharacters:[]};
    return o;
  }
  // Opt-in integrated Temple structural candidate. Authored meshes, no imported
  // assets or new landmarks. The Atlas anchor and existing moving water are unchanged.
  // Local visual representations only, not new hydrological or route records.
  function templeBasinEdge(a){
    return .95+.065*Math.sin(a*3+.3)+.041*Math.sin(a*5-1.1)+.024*Math.cos(a*9);
  }
  function templeChannelShape(t){
    const hold=1-t;
    return {x:-5.8+hold*(.42*Math.sin(t*4.8)-.36),
      z:-5.65+7.45*t,half:1.075+hold*(.29+.38*Math.pow(Math.sin(t*Math.PI*1.25),2))};
  }
  function templeHeroChannel(g){
    const steps=48,across=16,positions=[],uv=[],indices=[];
    for(let j=0;j<=steps;j++){
      const t=j/steps,{x,z,half}=templeChannelShape(t);
      for(let i=0;i<=across;i++){
        const u=i/across;
        positions.push(x+(2*u-1)*half,-z,0);
        // The v coordinate increases downstream; crest is the final row.
        uv.push(u,t);
        if(j<steps&&i<across){const k=j*(across+1)+i;indices.push(k,k+across+1,k+1,k+1,k+across+1,k+across+2);}
      }
    }
    const geo=new THREE.BufferGeometry();
    geo.setAttribute('position',new THREE.Float32BufferAttribute(positions,3));
    geo.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));geo.setIndex(indices);
    geo.computeVertexNormals();geo.computeBoundingSphere();
    geo.name='Temple hero continuous upstream water channel';
    const material=waterMaterial('river','#458c7d');
    const waterMesh=mesh(g,geo,material,0,7.2,0);
    waterMesh.name=geo.name;waterMesh.rotation.x=-Math.PI/2;
    waterMesh.castShadow=false;waterMesh.renderOrder=2;
    waterMesh.userData={visualAuthority:'CANDIDATE_NOT_APPROVED',sourceLandmark:'waterfall',navigable:false,routeIds:[],principalCharacters:[]};
    water.push({kind:'river',material,mesh:waterMesh});
    // Continuous rocky shoulders follow the precise channel cross sections.
    const p=[],c=[],u=[],ix=[],strips=7;
    const wet=new THREE.Color('#414940'),dry=new THREE.Color('#777568'),green=new THREE.Color('#4c6542');
    for(const sign of [-1,1]){
      const base=p.length/3;
      for(let j=0;j<=steps;j++){
        const t=j/steps,{x,z,half}=templeChannelShape(t);
        for(let k=0;k<strips;k++){
          const f=k/(strips-1);
          const spread=(1.12+.28*Math.sin(t*13+sign))*Math.pow(f,.9);
          const xx=x+sign*(half-.018+spread);
          const yy=7.17+(.46+.18*Math.sin(t*11+sign))*Math.sin(f*Math.PI)
            +.11*Math.sin(t*26+f*9)*Math.sin(f*Math.PI)-.48*Math.pow(f,5);
          p.push(xx,yy,z-(.17*Math.sin(f*Math.PI)*(1-t)));
          u.push(xx*.42,z*.42);
          const col=wet.clone().lerp(dry,Math.sin(f*Math.PI*.9)).lerp(green,.42*f*(.5+.5*Math.sin(t*23+sign)));
          c.push(col.r,col.g,col.b);
          if(j<steps&&k<strips-1){
            const a=base+j*strips+k,b=a+1,cc=a+strips,dd=cc+1;
            ix.push(...(sign>0?[a,cc,b,b,cc,dd]:[a,b,cc,b,dd,cc]));
          }
        }
      }
    }
    const banks=new THREE.BufferGeometry();
    banks.setAttribute('position',new THREE.Float32BufferAttribute(p,3));
    banks.setAttribute('color',new THREE.Float32BufferAttribute(c,3));
    banks.setAttribute('uv',new THREE.Float32BufferAttribute(u,2));banks.setIndex(ix);
    banks.computeVertexNormals();banks.computeBoundingSphere();
    const bankMaterial=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.91,bumpMap:stoneTexture,bumpScale:.10,side:THREE.DoubleSide});
    materials.set('temple-hero-channel-banks',bankMaterial);
    const o=mesh(g,banks,bankMaterial,0,0,0);o.name=banks.name='Temple hero contiguous rocky channel shoulders';
    o.userData={visualAuthority:'CANDIDATE_NOT_APPROVED',sourceLandmark:'waterfall',heroStructuralCandidate:true,navigable:false,routeIds:[],principalCharacters:[]};
  }
  function templeHeroLandforms(g){
    const material=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.94,...(templeMasonry?{bumpMap:templeMineralTexture(),bumpScale:.14}:{} )});
    const plantMaterial=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.83,side:THREE.DoubleSide});
    materials.set('temple-hero-landform',material);
    materials.set('temple-hero-foliage',plantMaterial);
    const palette=['#434b41','#66685a','#77766a','#505e45','#897e64'].map(c=>new THREE.Color(c));
    const green=['#314c32','#53713d','#6f8245','#264638'].map(c=>new THREE.Color(c));
    const noise=(a,b,c)=>.5+.5*Math.sin(a*12.9898+b*78.233+c*37.719);
    const make=(name,landmark,positions,colors,uvs,indices,mat)=>{
      const geo=new THREE.BufferGeometry();
      geo.setAttribute('position',new THREE.Float32BufferAttribute(positions,3));
      geo.setAttribute('color',new THREE.Float32BufferAttribute(colors,3));
      geo.setAttribute('uv',new THREE.Float32BufferAttribute(uvs,2));
      geo.setIndex(indices);geo.computeVertexNormals();geo.computeBoundingSphere();
      const o=mesh(g,geo,mat,0,0,0);o.name=geo.name=name;
      o.userData={visualAuthority:'CANDIDATE_NOT_APPROVED',sourceLandmark:landmark,
        heroStructuralCandidate:true,navigable:false,routeIds:[],principalCharacters:[]};
      return o;
    };
    // A continuous irregular escarpment, rather than three isolated ellipsoids.
    // The upper shelf sits beneath the inherited river (7.2), the front face
    // behind the inherited falling sheet (z=1.8). Closed, stepped ring mesh.
    const rp=[],rc=[],ru=[],ri=[],sides=templeMasonry?112:48,levels=templeMasonry?48:18;
    for(let j=0;j<=levels;j++){
      const t=j/levels,y=.12+7.02*t;
      const shelf=1-.16*t+.024*Math.cos(t*9*Math.PI)+.023*Math.sin(t*27);
      for(let i=0;i<=sides;i++){
        const a=i/sides*Math.PI*2,cs=Math.cos(a),sn=Math.sin(a);
        const fracture=.105*Math.sin(a*7+t*1.6)+.062*Math.sin(a*13-t*3.2)+.018*Math.sin(a*23+j*.9);
        const bedding=templeMasonry?(.042*Math.tanh(3*Math.sin(t*19*Math.PI+.32*Math.sin(a*4)))+.024*Math.sin(a*31+t*16)+.021*Math.sin(a*11-t*45)):0;
        const edge=shelf+fracture+bedding;
        const x=-6.35+4.45*cs*edge+.16*Math.sin(t*9);
        let z=-2.8+3.45*sn*edge+.13*Math.cos(t*12+a*5)+Math.pow(Math.max(0,sn),6)*(1.02+.35*t);
        // Clearance for the inherited falling sheet including its moving crest.
        if(x>-7.15&&x<-4.45)z=Math.min(z,1.61);
        const yy=y+(j===0||j===levels?0:.12*Math.sin(a*5+j*.6));
        rp.push(x,yy,z);ru.push(templeMasonry?i/sides*7:i/sides,templeMasonry?j/levels*2:j/levels);
        const seam=Math.pow(.5+.5*Math.cos(t*13*Math.PI),5);
        const col=palette[1].clone().lerp(palette[0],.62*seam)
          .lerp(palette[3],.44*Math.max(0,Math.sin(a*4+t*8)))
          .lerp(palette[2],.28*noise(cs,sn,j));
        rc.push(col.r,col.g,col.b);
        if(i<sides&&j<levels){const k=j*(sides+1)+i;ri.push(k,k+sides+1,k+1,k+1,k+sides+1,k+sides+2);}
      }
    }
    // Close both ends; the top is a rocky shelf rather than a hole.
    for(const [j,up] of [[0,false],[levels,true]]){
      const center=rp.length/3;rp.push(-6.35,.12+7.02*j/levels,-2.8);
      rc.push(palette[1].r,palette[1].g,palette[1].b);ru.push(.5,.5);
      for(let i=0;i<sides;i++){const k=j*(sides+1)+i;ri.push(...(up?[center,k+1,k]:[center,k,k+1]));}
    }
    make('Temple hero connected escarpment','waterfall',rp,rc,ru,ri,material);
    // Raised, scalloped sediment/stone shelves around the original pool;
    // open at the falls and the approach to the existing temple steps.
    const bp=[],bc=[],bu=[],bi=[],segments=templeMasonry?144:72,rings=templeMasonry?13:5;
    const soil=new THREE.Color('#6a6248'),wet=new THREE.Color('#454d3f');
    for(let i=0;i<=segments;i++){
      const a=.12+i/segments*(Math.PI*1.83),ca=Math.cos(a),sa=Math.sin(a);
      for(let j=0;j<rings;j++){
        const t=j/(rings-1),r=templeChannel?templeBasinEdge(a)-.009+t*.48+.045*Math.sin(a*7)*t:1.015+t*.26+.035*Math.sin(a*7)*t;
        const x=-5.8+3.8*r*ca,z=3+2.8*r*sa;
        const y=templeChannel?.275+.43*Math.sin(Math.PI*t)+.085*Math.sin(a*9+j)*Math.sin(Math.PI*t)-.30*Math.pow(t,3):.22+.38*Math.sin(Math.PI*t)+.045*Math.sin(a*9+j)*Math.sin(Math.PI*t);
        bp.push(x,y+(templeMasonry?.13*Math.sin(Math.PI*t)*Math.sin(a*29+t*7):0),z);bu.push(templeMasonry?x*.45:i/segments,templeMasonry?z*.45:t);
        const col=wet.clone().lerp(soil,t).lerp(palette[3],.32*noise(ca,sa,j));
        bc.push(col.r,col.g,col.b);
        if(i<segments&&j<rings-1){const k=i*rings+j;bi.push(k,k+rings,k+1,k+1,k+rings,k+rings+1);}
      }
    }
    make('Temple hero scalloped plunge-bank shelves','waterfall',bp,bc,bu,bi,material);
    // Actual leaf silhouettes on branching fern fronds, not shaded rock crowns.
    // All clumps avoid the falling sheet, entrance and existing stairs.
    const fp=[],fc=[],fu=[],fi=[];
    const clumps=[[-9.9,0,1.9],[-8.9,0,5.8],[-5.4,0,6.6],[-3.1,0,6.3],
      [-10.3,0,-.5],[-2.7,0,-5.7],[5.9,0,-3.9],[6.7,0,2.1],[5.8,0,5.8]];
    for(let k=0;k<clumps.length;k++){
      const [x,y,z]=clumps[k];
      for(let f=0;f<8;f++){
        const angle=f*Math.PI/4+k*.62,dx=Math.cos(angle),dz=Math.sin(angle);
        const len=.65+.48*noise(k,f,1);
        for(let j=1;j<=9;j++){
          const t=j/10,reach=t*len,h=.12+Math.sin(t*Math.PI*.86)*(.43+.14*noise(k,f,2));
          for(const sign of [-1,1]){
            const width=(.19*Math.sin(Math.PI*t)+.025)*(1+.15*noise(k,f,j));
            const cx=x+dx*reach,cz=z+dz*reach,cy=y+h;
            const px=-dz*sign,pz=dx*sign,idx=fp.length/3;
            fp.push(cx,cy,cz,cx+dx*.08+px*width*.53,cy+.035,cz+dz*.08+pz*width*.53,
              cx+dx*.12+px*width,cy+.025,cz+dz*.12+pz*width,
              cx-dx*.05+px*width*.50,cy-.015,cz-dz*.05+pz*width*.50);
            const col=green[(k+f+j)%green.length];
            for(let v=0;v<4;v++){const c=col.clone().multiplyScalar(v===0?.72:1);fc.push(c.r,c.g,c.b);}
            fu.push(0,0,.5,1,1,0,.5,0);fi.push(idx,idx+1,idx+2,idx,idx+2,idx+3);
          }
        }
      }
    }
    make('Temple hero articulated fern understory','dense vegetation',fp,fc,fu,fi,plantMaterial);
  }
  function templeHeroCanopies(g,stands){
    const material=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.78,side:THREE.DoubleSide});
    materials.set('temple-hero-tree-leaves',material);
    const positions=[],colors=[],uvs=[],indices=[];
    const palette=['#263f2c','#385532','#50723c','#6a8447','#879650'].map(c=>new THREE.Color(c));
    // Deterministic bounded pseudo-random samples, no procedural geography writes.
    const sample=(a,b,c)=>{const v=Math.sin(a*127.1+b*311.7+c*74.7)*43758.5453;return v-Math.floor(v);};
    const leaf=(center,sz,angle,tilt,col)=>{
      const [x,y,z]=center,dx=Math.cos(angle),dz=Math.sin(angle),wx=-dz,wz=dx;
      const half=sz*.36,idx=positions.length/3;
      positions.push(x-dx*sz*.56,y-tilt*.4*sz,z-dz*sz*.56,
        x+wx*half,y,z+wz*half,x,y+sz*.16,z,
        x+dx*sz*.62,y+tilt*.6*sz,z+dz*sz*.62,x-wx*half,y,z-wz*half);
      for(let j=0;j<5;j++){const c=col.clone().multiplyScalar(j===2?1.10:j===0?.76:.94);colors.push(c.r,c.g,c.b);}
      uvs.push(0,.5,.5,0,.5,.5,1,.5,.5,1);
      indices.push(idx,idx+1,idx+2,idx+1,idx+3,idx+2,idx+3,idx+4,idx+2,idx+4,idx,idx+2);
    };
    stands.forEach(([x,z,s],i)=>{
      const h=2.75*s,top=[x+.13*s,h,z-.1*s];
      branch(g,[x,0,z],[x+.05*s,h*.58,z+.08*s],.24*s);
      branch(g,[x+.05*s,h*.58,z+.08*s],top,.14*s);
      for(let b=0;b<6;b++){
        const angle=b*2.399+i*.37,dist=(.52+.36*sample(i,b,1))*s;
        const attach=[x+.04*s,h*(.47+.055*b),z];
        const end=[x+Math.cos(angle)*dist,h*(.84+.045*(b%3)),z+Math.sin(angle)*dist];
        branch(g,attach,end,.09*s);
        for(let f=0;f<3;f++){
          const a=angle+(f-1)*.86,tip=[end[0]+Math.cos(a)*.51*s,end[1]+(.21+.16*sample(i,b,f))*s,end[2]+Math.sin(a)*.51*s];
          branch(g,end,tip,.037*s);
          // Distributed articulated leaf geometry across irregular branch-tip volumes.
          for(let n=0;n<54;n++){
            const u=sample(i*17+b,f*31+n,2),v=sample(i+b*9,f+n*3,3),w=sample(i+b,f+n*9,4);
            const r=Math.cbrt(u)*(.49+.16*sample(i,b,f))*s,az=v*Math.PI*2,yy=2*w-1;
            const horizontal=r*Math.sqrt(Math.max(0,1-yy*yy));
            const center=[tip[0]+Math.cos(az)*horizontal,tip[1]+yy*r*.78,tip[2]+Math.sin(az)*horizontal];
            const size=(.20+.13*sample(i+n,b,f))*s;
            leaf(center,size,az+n*.7,(sample(i,b,n)-.5)*1.4,palette[Math.floor(sample(i+n,b,f+1)*palette.length)]);
          }
        }
      }
    });
    const geo=new THREE.BufferGeometry();
    geo.setAttribute('position',new THREE.Float32BufferAttribute(positions,3));
    geo.setAttribute('color',new THREE.Float32BufferAttribute(colors,3));
    geo.setAttribute('uv',new THREE.Float32BufferAttribute(uvs,2));geo.setIndex(indices);
    geo.computeVertexNormals();geo.computeBoundingSphere();
    const o=mesh(g,geo,material,0,0,0);o.name=geo.name='Temple hero branching tree crowns';
    o.userData={visualAuthority:'CANDIDATE_NOT_APPROVED',sourceLandmark:'dense vegetation',
      heroStructuralCandidate:true,navigable:false,routeIds:[],principalCharacters:[]};
  }
  function templeGroundCover(g){
    // Source-described dense vegetation, anchored to the exact candidate
    // terrain sampler. A single mesh of folded leaves and arching fronds,
    // no new trees/landmarks, routes, imported assets or state assertions.
    const material=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.82,side:THREE.DoubleSide});
    materials.set('temple-hero-ground-cover',material);
    const p=[],c=[],uv=[],ix=[],colors=['#2c4932','#3f6341','#507345','#647b47','#839453'].map(v=>new THREE.Color(v));
    const rand=(a,b,d)=>{const n=Math.sin(a*127.1+b*311.7+d*74.7)*43758.5453;return n-Math.floor(n);};
    const leaf=(x,y,z,angle,len,w,tilt,col)=>{
      const dx=Math.cos(angle),dz=Math.sin(angle),a=p.length/3;
      p.push(x,y,z,x+dx*len*.44-dz*w,y+tilt*.46,z+dz*len*.44+dx*w,
        x+dx*len*.47,y+tilt*.55+w*.2,z+dz*len*.47,
        x+dx*len,y+tilt,z+dz*len,
        x+dx*len*.44+dz*w,y+tilt*.46,z+dz*len*.44-dx*w);
      for(let k=0;k<5;k++){const cc=col.clone().multiplyScalar(k===2?1.05:k===0?.72:.9);c.push(cc.r,cc.g,cc.b);}
      uv.push(0,.5,.44,0,.47,.5,1,.5,.44,1);ix.push(a,a+1,a+2,a+1,a+3,a+2,a+3,a+4,a+2,a+4,a,a+2);
    };
    const centers=[[-10.3,1],[-9.8,3.8],[-8.9,6.1],[-7.4,7.6],[-5.6,8.4],[-3.6,9],[-1.5,9.2],[.9,8.7],[3.6,8.2],[5.7,7.6],[7.3,6.3],[8.4,4.2],[8.9,1.4],[8.9,-1.4],[8.0,-3.5],[7,-5.7],[5.5,-7.4],[3.2,-8.7],[.7,-9.2],[-1.6,-9],[-3.8,-8.8],[-7.6,-7.4],[-9.2,-5.5],[-10.4,-3.6]];
    centers.forEach(([x,z],k)=>{
      const y=visualGround(g.position.x+x,g.position.z+z)-g.position.y;
      if(!Number.isFinite(y))throw Error('INVALID_TEMPLE_GROUND_COVER');
      const scale=.72+.56*rand(k,1,1);
      for(let f=0;f<9;f++){
        const a=f*2.399+k*.63,dx=Math.cos(a),dz=Math.sin(a);
        const len=(.52+.62*rand(k,f,2))*scale;
        for(let j=1;j<=10;j++){
          const t=j/10,h=Math.sin(t*Math.PI*.85)*.60*scale;
          const cx=x+dx*t*len,cz=z+dz*t*len,cy=y+h+.02;
          for(const side of [-1,1]){
            const size=(.075+.24*Math.sin(t*Math.PI))*scale;
            leaf(cx,cy,cz,a+side*1.14,size,size*.32,.03*scale,colors[(k+f+j)%colors.length]);
          }
        }
        // Broad, rising basal leaves intermingle with finer fern silhouettes.
        leaf(x,y+.025,z,a,len*.72,.12*scale,.34*scale,colors[(k+f)%colors.length]);
      }
    });
    const geo=new THREE.BufferGeometry();
    geo.setAttribute('position',new THREE.Float32BufferAttribute(p,3));
    geo.setAttribute('color',new THREE.Float32BufferAttribute(c,3));
    geo.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));
    geo.setIndex(ix);geo.computeVertexNormals();geo.computeBoundingSphere();
    const o=mesh(g,geo,material,0,0,0);o.name=geo.name='Temple terrain-grounded layered understory';
    o.userData={visualAuthority:'CANDIDATE_NOT_APPROVED',sourceLandmark:'dense vegetation',navigable:false,routeIds:[],principalCharacters:[]};
  }
  // Deterministic periodic mineral relief; source-authored, no external maps.
  let templeMinerals;
  function templeMineralTexture(){
    if(templeMinerals)return templeMinerals;
    const n=128,bytes=new Uint8Array(n*n*4),tau=2*Math.PI;
    for(let y=0;y<n;y++)for(let x=0;x<n;x++){
      const u=(x+.5)/n,v=(y+.5)/n;
      const grain=.45*Math.sin(tau*(7*u+3*v))+.22*Math.sin(tau*(19*u-13*v))+.18*Math.cos(tau*(29*u+23*v))+.15*Math.cos(tau*(3*u-2*v));
      const k=4*(y*n+x),value=Math.round(165+64*grain);
      bytes.set([value,value,value,255],k);
    }
    const t=new THREE.DataTexture(bytes,n,n);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.magFilter=THREE.LinearFilter;t.minFilter=THREE.LinearMipmapLinearFilter;t.generateMipmaps=true;t.needsUpdate=true;textures.add(t);return templeMinerals=t;
  }
  // Reusable beveled stone units physically resolve the inherited hall and
  // foundation into individual load-bearing-looking courses. No extra room,
  // entrance, route, inscription, or historic architecture is asserted.
  function templeMasonryAndBasin(g){
    const mineral=templeMineralTexture(),palette=['#8c8777','#77796a','#aaa18a','#6b6b5c','#99917c'].map(c=>new THREE.Color(c));
    const material=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.93,bumpMap:mineral,bumpScale:.075});
    materials.set('temple-masonry-candidate',material);
    const p=[],n=[],uv=[],colors=[],index=[];
    let seed=306314;const rnd=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;};
    function append(geo,x,y,z,rotation,tone){
      geo.rotateY(rotation);geo.translate(x,y,z);geo.computeVertexNormals();
      const base=p.length/3,a=geo.attributes;
      for(let i=0;i<a.position.count;i++){
        p.push(a.position.getX(i),a.position.getY(i),a.position.getZ(i));
        n.push(a.normal.getX(i),a.normal.getY(i),a.normal.getZ(i));
        uv.push(a.uv.getX(i),a.uv.getY(i));colors.push(tone.r,tone.g,tone.b);
      }
      for(const i of geo.index.array)index.push(base+i);
      geo.dispose();
    }
    function block(x,y,z,w,h,d,rotation){
      const geo=new THREE.BoxGeometry(w,h,d,4,3,2),a=geo.attributes.position;
      const bevel=Math.min(.036,w*.12,h*.18,d*.22);
      const c=new THREE.Vector3(),v=new THREE.Vector3();
      for(let i=0;i<a.count;i++){
        v.fromBufferAttribute(a,i);
        c.set(THREE.MathUtils.clamp(v.x,-w/2+bevel,w/2-bevel),THREE.MathUtils.clamp(v.y,-h/2+bevel,h/2-bevel),THREE.MathUtils.clamp(v.z,-d/2+bevel,d/2-bevel));
        v.sub(c).normalize().multiplyScalar(bevel).add(c);
        a.setXYZ(i,v.x,v.y,v.z);
      }
      append(geo,x,y,z,rotation,palette[Math.floor(rnd()*palette.length)].clone().multiplyScalar(.88+.18*rnd()));
    }
    function course(cx,cy,cz,width,height,depth,rot,row,skipDoor=false){
      // Stagger adjacent courses, including bounded half-blocks at corners.
      const nominal=.64,shift=row%2?nominal*.5:0;
      for(let left=-width/2-shift;left<width/2;left+=nominal){
        const lo=Math.max(-width/2,left),hi=Math.min(width/2,left+nominal);
        if(hi-lo<.1)continue;
        if(skipDoor&&lo<.66&&hi>-.66&&cy<4.62)continue;
        const mid=(lo+hi)/2;
        block(cx+Math.cos(rot)*mid,cy,cz-Math.sin(rot)*mid,hi-lo-.027,height-.026,depth,rot);
      }
    }
    for(let row=0;row<8;row++){
      const y=2.3+(row+.5)*.35;
      course(1,y,.86,5.2,.35,.18,0,row,true);
      course(1,y,-2.86,5.2,.35,.18,Math.PI,row);
      course(-1.66,y,-1,3.6,.35,.18,-Math.PI/2,row);
      course(3.66,y,-1,3.6,.35,.18,Math.PI/2,row);
    }
    for(let tier=0;tier<4;tier++){
      const w=9-tier*1.1,d=7-tier*.75;
      for(let row=0;row<2;row++){
        const y=tier*.58+(row+.5)*.29;
        course(1,y,-.8+d/2+.035,w,.29,.13,0,row);
        course(1,y,-.8-d/2-.035,w,.29,.13,Math.PI,row);
        course(1-w/2-.035,y,-.8,d,.29,.13,-Math.PI/2,row);
        course(1+w/2+.035,y,-.8,d,.29,.13,Math.PI/2,row);
      }
    }
    function finish(name,landmark){
      const geo=new THREE.BufferGeometry();
      geo.setAttribute('position',new THREE.Float32BufferAttribute(p,3));geo.setAttribute('normal',new THREE.Float32BufferAttribute(n,3));geo.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));geo.setAttribute('color',new THREE.Float32BufferAttribute(colors,3));geo.setIndex(index);geo.computeBoundingSphere();
      const o=mesh(g,geo,material,0,0,0);o.name=geo.name=name;
      o.userData={visualAuthority:'CANDIDATE_NOT_APPROVED',sourceLandmark:landmark,navigable:false,routeIds:[],principalCharacters:[]};
      p.length=n.length=uv.length=colors.length=index.length=0;
    }
    finish('Temple candidate structural masonry courses','temple stone');
    // Angular jointed talus follows the existing receiving-water perimeter.
    // Keep the falling sheet and temple approach open; partly bury each rock.
    for(let i=0;i<56;i++){
      const a=.18+i/56*5.55;
      const r=templeBasinEdge(a)+.12+.17*rnd(),x=-5.8+3.8*r*Math.cos(a),z=3+2.8*r*Math.sin(a);
      if(x>-2.4||z<1.9&&x>-7.2&&x<-4.4)continue;
      const geo=new THREE.BoxGeometry(.48+.88*rnd(),.35+.52*rnd(),.42+.65*rnd(),3,3,3),pos=geo.attributes.position;
      for(let k=0;k<pos.count;k++){
        const x=pos.getX(k),y=pos.getY(k),z=pos.getZ(k);
        const f=.81+.14*Math.sin(x*8+z*9+i)+.07*Math.cos(y*12-x*11);
        pos.setXYZ(k,x*f,y*f,z*f);
      }
      append(geo,x,.27+.08*rnd(),z,a+.24*(rnd()-.5),palette[1].clone().lerp(palette[3],rnd()));
    }
    finish('Temple candidate grounded plunge-bank talus','waterfall');
  }
  function temple(g){
    // Source-supported raised stone temple, vegetation and falling water; exact forms are candidates.
    if(templeHero)templeHeroLandforms(g);
    else {templeCliff(g,-6,3,-3,4,6,3,mat('#677163'),0);templeCliff(g,-8,2,-4,3.6,4.8,3.2,mat('#777b6a'),1);templeCliff(g,-5,1,-5,4,4,3.6,mat('#596955'),2);}
    for(let j=0;j<4;j++)templeSteppedTier(g,j);
    for(let j=0;j<9;j++)templeStoneTread(g,j);
    templeEntranceHallWall(g);
    for(let i=-2;i<=2;i++){templeFlutedPillar(g,i);box(g,1+i*1.05,5.34,1.1,.7,.22,.65,edge);}
    templeLowerRoofCornice(g);templeUpperRoofCourse(g);box(g,1,6.22,-.1,5.2,.3,3.9,dark);
    templeEntranceDoor(g);
    for(let i=0;i<15;i++)box(g,-2.1+i*.44,5.52,2.43,.16,.25,.15,dark);
    for(let i=0;i<12;i++){const a=i*2.399;rock(g,Math.cos(a)*(5+i%3),.3,Math.sin(a)*(4+i%2),.7,.45,.6,i%3?stone:moss);}
    if(templeHero&&templeChannel)templeHeroChannel(g);else pool(g,'river',-5.8,7.2,-1.5,2.2,templeHero?3.35:2.6,'#458c7d');waterfall(g,-5.8,7.2,1.8,2.15,6.9);pool(g,'pool',-5.8,.30,3,3.8,2.8,'#3b8c7e');waterfallMist(g,-5.8,7.2,1.8,6.9);
    const stands=[[-10,-1,1.5],[-9,5,1.25],[-2,-6,1.4],[6,-4,1.5],[7,1,1.3],[6,6,1.1],[-2,7,.9]];
    if(templeHero&&templeChannel&&templeMasonry)templeMasonryAndBasin(g);
    if(templeHero)templeHeroCanopies(g,stands);
    else for(const [x,z,s]of stands)canopy(g,x,0,z,s);
    box(g,2.7,2.31,1.9,.8,.05,.6,moss);box(g,-1.8,1.16,2.2,1.1,.04,.8,moss);
  }
  function wetlandShoreline(g,landformMaterial){
    // Source supports mud channels, raised ground and cypress-like wetlands.
    // This bank is ONLY a local candidate transition around the existing visual pool:
    // it creates no river/shoreline topology and deliberately leaves the water ellipse visible.
    const sides=96,rings=5,positions=[],colors=[],faces=[];
    const tones=['#414c3a','#5e6547','#354d39'].map(c=>new THREE.Color(c));
    const wetSilt=new THREE.Color('#3e392d'),drySilt=new THREE.Color('#88775a');
    for(let i=0;i<=sides;i++){
      const a=i/sides*Math.PI*2;
      const waviness=Math.sin(a*7+.3)*.018+Math.sin(a*13-.8)*.009;
      const radii=[1.019+Math.sin(a*11)*.006,1.079+waviness,1.188+waviness*1.6+Math.sin(a*5)*.012];
      const levels=[.102,.235+Math.sin(a*9)*.018,.105+Math.cos(a*6)*.018];
      for(let j=0;j<rings;j++){
        const lo=Math.floor(j/2),hi=Math.ceil(j/2),r=(radii[lo]+radii[hi])*.5;
        let y=(levels[lo]+levels[hi])*.5;
        const tone=tones[lo].clone().lerp(tones[hi],.5);
        // Subdivide the existing bank slopes, leaving all three original rings
        // intact. Recess two irregular sediment bands within the inherited bank.
        if(j%2){
          const wash=.5+.5*Math.sin(a*17+j*.71)*Math.cos(a*9-j*.43);
          const runnel=Math.pow(.5+.5*Math.sin(a*29+j*1.4),3);
          y-=.006+.016*wash+.017*runnel;
          tone.lerp(j===1?wetSilt:drySilt,.23+.34*wash);
          tone.multiplyScalar(1-.13*runnel);
        }
        positions.push(Math.cos(a)*10.5*r,y,Math.sin(a)*8.2*r);
        tone.multiplyScalar(.965+.035*Math.sin(a*8+.8));
        colors.push(tone.r,tone.g,tone.b);
      }
      if(i<sides)for(let j=0;j<rings-1;j++){
        const p=i*rings+j,q=p+rings;faces.push(p,q,p+1,p+1,q,q+1);
      }
    }
    const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.Float32BufferAttribute(positions,3));
    geo.setAttribute('color',new THREE.Float32BufferAttribute(colors,3));geo.setIndex(faces);geo.computeVertexNormals();
    // The duplicate azimuth endpoints share a normalized seam normal.
    const normal=geo.getAttribute('normal');
    for(let j=0;j<rings;j++){
      const k=sides*rings+j;
      const n=new THREE.Vector3().fromBufferAttribute(normal,j)
        .add(new THREE.Vector3().fromBufferAttribute(normal,k)).normalize();
      normal.setXYZ(j,n.x,n.y,n.z);normal.setXYZ(k,n.x,n.y,n.z);
    }
    normal.needsUpdate=true;
    // Opaque shared vertex-color material: landform depth and palettes survive batching.
    const bank=mesh(g,geo,landformMaterial,0,0,0);bank.name='Candidate wetland shoreline transition';
    bank.userData={visualAuthority:'CANDIDATE_NOT_APPROVED',sourceLandmarks:['mud channels','raised ground'],
      originalRingsPreserved:true,sedimentBands:2,navigable:false,routeIds:[]};
    bank.castShadow=false;bank.renderOrder=1;
  }
  function wetlandEmergentVegetation(g){
    // Read-only visualization of vegetation on the EXISTING candidate bank.
    // No new botanical species, river boundary, crossing, named landmark or canon.
    // Fold the existing blades around a midrib; one GPU draw, stationary roots.
    const pos=[],sway=[],tints=[],faces=[];
    const palette=['#496944','#65815a','#55754b','#778962','#5b7657'].map(c=>new THREE.Color(c));
    const bladesPerTuft=4,tufts=96;
    for(let i=0;i<tufts;i++){
      const patch=Math.floor(i/6),within=i%6;
      const a=patch/16*Math.PI*2+(within-2.5)*.033+Math.sin(i*7.17)*.009;
      const r=1.105+.067*(.5+.5*Math.sin(i*2.19));
      const x=Math.cos(a)*10.5*r,z=Math.sin(a)*8.2*r;
      const y=.175+.042*(.5+.5*Math.sin(a*9.));
      for(let j=0;j<bladesPerTuft;j++){
        const phase=i*2.399+j*2.04;
        const b=a+j*2.094+Math.sin(i*.82)*.25;
        const dx=Math.cos(b),dz=Math.sin(b);
        const h=.38+((i*13+j*7)%19)*.043;
        const width=.047+(i+j*3)%5*.012;
        const tipX=x+Math.sin(b*2.+i)*.10,tipZ=z+Math.cos(b*2.+i)*.07;
        const tint=palette[(i+j)%palette.length];
        // Keep both original root vertices and the original tip. Split the
        // interpolated blade cross-section into two faces around a modest ridge.
        const start=pos.length/3,mx=(x+tipX)*.5,mz=(z+tipZ)*.5,my=y+h*.5;
        const fold=.018+.004*((i+j)%5),half=width*.5;
        pos.push(x-dx*width,y,z-dz*width,x+dx*width,y,z+dz*width,
          mx-dx*half,my,mz-dz*half,mx+dx*half,my,mz+dz*half,
          mx-dz*fold,my,mz+dx*fold,tipX,y+h,tipZ);
        for(const t of [0,0,.5,.5,.5,1])sway.push(phase,t);
        for(const scale of [.78,.84,.79,.98,1.04,.92])
          tints.push(tint.r*scale,tint.g*scale,tint.b*scale);
        faces.push(start,start+2,start+4,start,start+4,start+1,
          start+1,start+4,start+3,start+2,start+5,start+4,start+4,start+5,start+3);
      }
    }
    const geo=new THREE.BufferGeometry();
    geo.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));
    geo.setAttribute('aSway',new THREE.Float32BufferAttribute(sway,2));
    geo.setAttribute('aTint',new THREE.Float32BufferAttribute(tints,3));
    geo.setIndex(faces);geo.computeVertexNormals();geo.computeBoundingSphere();
    // Preserve the culling envelope for the inherited shader displacement.
    geo.boundingSphere.radius+=.24;
    const m=new THREE.ShaderMaterial({fog:true,
      uniforms:{...THREE.UniformsUtils.clone(THREE.UniformsLib.fog),uTime:{value:0},uLightLevel:ambientLight},side:THREE.DoubleSide,depthWrite:true,
      vertexShader:`
        #include <fog_pars_vertex>
        uniform float uTime;attribute vec2 aSway;attribute vec3 aTint;varying vec3 vTint;varying float vHeight;varying vec3 vBladePosition;
      void main(){vTint=aTint;vHeight=aSway.y;
      float flutter=sin(uTime*.77+aSway.x)+.32*sin(uTime*1.29+aSway.x*1.41);
      vec3 p=position;p.x+=flutter*aSway.y*.16;p.z+=flutter*aSway.y*.07;
      vBladePosition=p;
      vec4 mvPosition=modelViewMatrix*vec4(p,1.);
          gl_Position=projectionMatrix*mvPosition;
          #include <fog_vertex>
          }`,
      fragmentShader:`
        #include <fog_pars_fragment>
        uniform float uLightLevel;varying vec3 vTint;varying float vHeight;varying vec3 vBladePosition;
      void main(){
          // Shade the actual displaced folded faces; never change root or tip motion.
          vec3 bladeDx=dFdx(vBladePosition),bladeDy=dFdy(vBladePosition);
          vec3 bladeFace=cross(bladeDx/max(length(bladeDx),1.e-20),bladeDy/max(length(bladeDy),1.e-20));
          float bladeArea=length(bladeFace);
          float bladeRelief=1.;
          if(bladeArea>.00001){
            bladeRelief=.82+.18*abs(dot(bladeFace/bladeArea,normalize(vec3(.55,.78,.30))));
          }
          gl_FragColor=vec4(vTint*(.78+.16*vHeight)*bladeRelief,1.);
          gl_FragColor.rgb*=.45+.55*clamp(uLightLevel,0.,1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
          #include <fog_fragment>
      }`
    });
    materials.set('candidate-wetland-emergent',m);ambientMotion.push(m);
    const o=mesh(g,geo,m,0,0,0);o.name='Candidate wetland emergent vegetation';
    o.userData={visualAuthority:'CANDIDATE_NOT_APPROVED',sourceEnvironment:['cypress-like wetlands','raised ground'],navigable:false,routeIds:[]};
    o.castShadow=false;o.receiveShadow=false;
  }
  function wetlandRaisedGround(g,islands,landformMaterial){
    // Source: permanent Mud Dogs raised ground and Southern Wetlands mudflats.
    // Only the pre-existing FOUR local illustrative island footprints are sculpted;
    // this creates no canonical shoreline, path, travel route or new waterway.
    const sides=28,radii=[.27,.53,.77,.955],heights=[.88,.73,.36,-.12];
    const positions=[],colors=[],islandIds=[],faces=[];
    const strata=['#697456','#626952','#555844','#393e35'].map(v=>new THREE.Color(v));
    // Scenic material transitions on the SAME four raised-ground footprints.
    // Lower shelves retain a dark wet-mud wash; higher terraces show broken silt.
    const marginMud=new THREE.Color('#26382d'),siltDust=new THREE.Color('#84775b');
    islands.forEach(([cx,cy,cz,sx,sy,sz],island)=>{
      const start=positions.length/3;
      function vertex(x,y,z,color){positions.push(x,y,z);colors.push(color.r,color.g,color.b);islandIds.push(island);}
      vertex(cx,cy+sy*(1.03+.035*Math.sin(island*3.3)),cz,strata[0]);
      for(let r=0;r<radii.length;r++)for(let i=0;i<sides;i++){
        const theta=i*2*Math.PI/sides;
        const jostle=1+Math.sin(theta*5+island*1.4)*.038+Math.sin(theta*9-island*.8)*.021;
        const radial=radii[r]*jostle;
        const yVariation=(Math.sin(theta*4+island*.7)*.046+Math.cos(theta*7-island*1.2)*.029)*(1-r*.20);
        const elevation=cy+sy*(heights[r]+yVariation);
        const wetWeight=(r===3?.34:r===2?.15:0)*(.86+.14*Math.sin(theta*6.8+island*.91));
        const siltWeight=(r===1?.12:r===2?.085:0)*(.5+.5*Math.sin(theta*11.+island*1.3));
        const tint=strata[r].clone().lerp(marginMud,wetWeight).lerp(siltDust,siltWeight)
          .multiplyScalar(.90+.095*(.5+.5*Math.sin(theta*8+island+r)));
        vertex(cx+Math.cos(theta)*sx*radial,elevation,cz+Math.sin(theta)*sz*radial,tint);
      }
      for(let i=0;i<sides;i++)faces.push(start,start+1+(i+1)%sides,start+1+i);
      for(let r=0;r<radii.length-1;r++)for(let i=0;i<sides;i++){
        const a=start+1+r*sides+i,b=start+1+r*sides+(i+1)%sides;
        const c=a+sides,d=b+sides;faces.push(a,b,c,b,d,c);
      }
    });
    const geo=new THREE.BufferGeometry();
    geo.setAttribute('position',new THREE.Float32BufferAttribute(positions,3));
    geo.setAttribute('color',new THREE.Float32BufferAttribute(colors,3));
    geo.setAttribute('aIsland',new THREE.Float32BufferAttribute(islandIds,1));
    geo.setIndex(faces);geo.computeVertexNormals();geo.computeBoundingSphere();
    // Color strata are compiled with the shoreline in the opaque vertex-color pass.
    const relief=mesh(g,geo,landformMaterial,0,0,0);
    relief.name='Candidate wetland raised-ground relief';
    relief.userData={visualAuthority:'CANDIDATE_NOT_APPROVED',sourceEnvironment:['raised ground','mudflats'],
      islandCount:islands.length,routeIds:[],navigable:false};
    relief.renderOrder=1;
  }
  function wetlandWaterlineRoots(g,stands){
    // Candidate tapering root projections around ONLY existing illustrated tree stands.
    // This is not a species identification, new hydrological feature or navigable ground.
    const positions=[],uv=[],indices=[],sides=7,rings=3;let rootCount=0;
    for(let i=0;i<stands.length;i++){
      const [cx,cz]=stands[i];
      for(let j=0;j<5;j++){
        const a=j/5*Math.PI*2+i*.39,reach=.53+.17*((i+j)%4);
        const x=cx+Math.cos(a)*reach,z=cz+Math.sin(a)*reach;
        // Keep all projected roots INSIDE the existing illustrative swamp-water rim.
        if(Math.hypot(x/10.5,z/8.2)>.91)continue;
        const start=positions.length/3,h=.35+.065*((i*3+j)%6);
        const broad=.11+.02*(i%3);
        for(let r=0;r<rings;r++){
          const t=r/(rings-1),radius=r===0?broad:r===1?broad*.73:.008;
          const bend=.045*t*t;
          for(let k=0;k<sides;k++){
            const theta=k/sides*Math.PI*2;
            positions.push(x+Math.cos(theta)*radius+Math.cos(a+.7)*bend,
              .105+h*t,z+Math.sin(theta)*radius+Math.sin(a+.7)*bend);
            uv.push(k/sides,t);
          }
        }
        for(let r=0;r<rings-1;r++)for(let k=0;k<sides;k++){
          const next=(k+1)%sides,a0=start+r*sides+k,b0=start+r*sides+next;
          const c0=a0+sides,d0=b0+sides;
          indices.push(a0,c0,b0,b0,c0,d0);
        }
        rootCount++;
      }
    }
    const geo=new THREE.BufferGeometry();
    geo.setAttribute('position',new THREE.Float32BufferAttribute(positions,3));
    geo.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));
    geo.setIndex(indices);geo.computeVertexNormals();
    // Duplicate only the UV wrap after computing the original smooth normals.
    // A shared u=0 corner otherwise stretches the wood texture across the last face.
    const normals=Array.from(geo.getAttribute('normal').array),stride=sides*rings;
    for(let root=0;root<rootCount;root++){
      const start=root*stride,seamStart=positions.length/3;
      for(let r=0;r<rings;r++){
        const v=start+r*sides;
        positions.push(...positions.slice(v*3,v*3+3));
        normals.push(...normals.slice(v*3,v*3+3));
        uv.push(1,r/(rings-1));
      }
      // Only the final sector of each ring strip uses the duplicate u=1 corner.
      for(let r=0;r<rings-1;r++){
        const faceStart=((root*(rings-1)+r)*sides+sides-1)*6;
        for(let k=faceStart;k<faceStart+6;k++){
          const v=indices[k];
          if((v-start)%sides===0)indices[k]=seamStart+(v-start)/sides;
        }
      }
    }
    geo.setAttribute('position',new THREE.Float32BufferAttribute(positions,3));
    geo.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));
    geo.setAttribute('normal',new THREE.Float32BufferAttribute(normals,3));
    geo.setIndex(indices);geo.computeBoundingSphere();
    // Existing trunk material/UVs let the static batcher reuse an existing draw group.
    const knees=mesh(g,geo,trunk,0,0,0);
    knees.name='Candidate wetland waterline root knees';
    knees.userData={visualAuthority:'CANDIDATE_NOT_APPROVED',
      sourceEnvironment:['cypress-like wetlands','mud channels'],
      sourceStands:stands.length,rootCount,navigable:false,routeIds:[]};
    return knees;
  }
  function wetlandCanopyFringe(g,crowns){
    // Read-only hanging fringe of the SAME 14 illustrated Mud Dogs tree crowns.
    // Foliage profile is a local scenic candidate, not a plant species or ecology claim.
    // Opaque ribbons reuse existing foliage material and the static foliage draw batch.
    const positions=[],uv=[],indices=[],sway=[];let strands=0;
    for(const {i,x,y,z,h} of crowns){
      for(let k=0;k<4;k++){
        const a=k*Math.PI/2+i*.31+.18,r=.84+.06*((k+i)%3);
        const cx=x+Math.cos(a)*r,cz=z+Math.sin(a)*r;
        const top=y+h-.22+.10*(k%2),length=1.08+.12*((k+2*i)%5);
        const phase=i*1.17+k*2.399;
        // Two crossed planes, each with a separately wound front and back.
        // This avoids changing the shared foliage material's face-culling contract.
        for(let plane=0;plane<2;plane++)for(let face=0;face<2;face++){
          const axis=a+plane*Math.PI/2+.37,dx=Math.cos(axis),dz=Math.sin(axis);
          const nx=-dz,nz=dx,offset=(face===0?1:-1)*.003;
          const start=positions.length/3;
          for(let row=0;row<4;row++){
            const t=row/3,bend=.085*Math.sin(t*Math.PI)+.035*t*t;
            const bx=cx+Math.cos(a+Math.PI/2)*bend+nx*offset;
            const bz=cz+Math.sin(a+Math.PI/2)*bend+nz*offset;
            const width=(.18+.024*((i+k)%3))*(1-.80*t)*(row===2?1.12:1);
            const yy=top-length*t;
            positions.push(bx-dx*width,yy,bz-dz*width,bx+dx*width,yy,bz+dz*width);
            uv.push(0,1-t,1,1-t);
            sway.push(phase,t,length,phase,t,length);
          }
          for(let row=0;row<3;row++){
            const p=start+row*2,q=p+2;
            if(face===0)indices.push(p,q,p+1,p+1,q,q+1);
            else indices.push(p,p+1,q,p+1,q+1,q);
          }
        }
        strands++;
      }
    }
    const geo=new THREE.BufferGeometry();
    geo.setAttribute('position',new THREE.Float32BufferAttribute(positions,3));
    geo.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));
    geo.setAttribute('aSway',new THREE.Float32BufferAttribute(sway,3));
    geo.setIndex(indices);geo.computeVertexNormals();geo.computeBoundingSphere();
    // Preserve GPU culling even as hanging tips lean within their inherited crown area.
    geo.boundingSphere.radius+=.22;
    // One independent GPU animated mesh for the PRE-EXISTING 56 strands.
    // The former static foliage batch remains unchanged; this adds exactly one
    // deliberately budgeted draw instead of reauthoring the 14 tree crowns.
    const fringeMaterial=new THREE.ShaderMaterial({fog:true,
      uniforms:{...THREE.UniformsUtils.clone(THREE.UniformsLib.fog),uTime:{value:0},uLightLevel:ambientLight,uFoliage:{value:new THREE.Color('#607b54')}},
      side:THREE.DoubleSide,transparent:false,depthWrite:true,
      vertexShader:`
        #include <fog_pars_vertex>
        uniform float uTime;attribute vec3 aSway;varying float vLower;varying vec3 vFringeNormal;
        void main(){
          vLower=aSway.y;
          vec3 p=position;
          // Top row remains stationary. Ordinary ambient motion is NOT storm-driven.
          float tipWeight=aSway.y*aSway.y;
          float oscillation=.12*sin(uTime*.62+aSway.x)
                           +.04*sin(uTime*1.07+aSway.x*1.57);
          p.x+=oscillation*tipWeight;
          p.z+=oscillation*tipWeight*.62;
          // Downward strand weight has derivative -1/length along local Y.
          // Correct the existing two-sided ribbon normals for the quadratic shear.
          float slope=2.*oscillation*aSway.y/aSway.z;
          vec3 n=normal;
          n.y+=slope*(n.x+.62*n.z);
          vFringeNormal=normalize(n);
          vec4 mvPosition=modelViewMatrix*vec4(p,1.);
          gl_Position=projectionMatrix*mvPosition;
          #include <fog_vertex>
          
        }`,
      fragmentShader:`
        #include <fog_pars_fragment>
        uniform float uLightLevel;uniform vec3 uFoliage;varying float vLower;varying vec3 vFringeNormal;
        void main(){
          // Both ribbon faces receive the same bounded local relief, without a new light.
          float fringeRelief=.80+.20*abs(dot(normalize(vFringeNormal),normalize(vec3(.55,.78,.30))));
          gl_FragColor=vec4(uFoliage*(.94-.10*vLower)*fringeRelief,1.);
          gl_FragColor.rgb*=.45+.55*clamp(uLightLevel,0.,1.);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
          #include <fog_fragment>
        }`
    });
    materials.set('candidate-wetland-canopy-fringe',fringeMaterial);
    ambientMotion.push(fringeMaterial);
    const fringe=mesh(g,geo,fringeMaterial,0,0,0);
    // Dynamic vegetation must not claim a refreshed static shadow map each tick.
    fringe.castShadow=false;fringe.receiveShadow=false;
    fringe.name='Candidate Mud Dogs canopy fringe';
    fringe.userData={visualAuthority:'CANDIDATE_NOT_APPROVED',sourceStands:crowns.length,
      strands,triangles:indices.length/3,navigable:false,routeIds:[],principalCharacters:[],
      ambientClock:'ORDINARY_ENVIRONMENT',illustrativeMaxTipDisplacement:.19,drawBudgetDelta:1};
    return fringe;
  }


  function wetlandWaterlineStems(g){
    // Animate only the 26 pre-existing, green cylindrical waterline stems.
    // Keep every established illustrative root, height, radius and 4-sided tube.
    const positions=[],normals=[],sway=[],faces=[],count=26;
    for(let i=0;i<count;i++){
      const a=i*2.399,r=6.8+Math.sin(i)*.8,x=Math.cos(a)*r,z=Math.sin(a)*r;
      const h=.55+(i%3)*.15,base=.1,phase=i*2.399;
      const original=new THREE.CylinderGeometry(.04,.06,h,4);
      const p=original.getAttribute('position'),n=original.getAttribute('normal'),idx=original.getIndex();
      const start=positions.length/3;
      for(let j=0;j<p.count;j++){
        const y=p.getY(j),weight=Math.max(0,Math.min(1,(y+h/2)/h));
        positions.push(p.getX(j)+x,base+h/2+y,p.getZ(j)+z);
        normals.push(n.getX(j),n.getY(j),n.getZ(j));
        sway.push(phase,weight,h);
      }
      for(let j=0;j<idx.count;j++)faces.push(start+idx.getX(j));
      original.dispose();
    }
    const geo=new THREE.BufferGeometry();
    geo.setAttribute('position',new THREE.Float32BufferAttribute(positions,3));
    geo.setAttribute('normal',new THREE.Float32BufferAttribute(normals,3));
    geo.setAttribute('aSway',new THREE.Float32BufferAttribute(sway,3));
    geo.setIndex(faces);geo.computeBoundingSphere();
    // Maximum tip sway < .091 local units, so retain a .10 culling envelope.
    geo.boundingSphere.radius+=.10;
    const m=new THREE.ShaderMaterial({fog:true,
      uniforms:{...THREE.UniformsUtils.clone(THREE.UniformsLib.fog),uTime:{value:0},uLightLevel:ambientLight,uStem:{value:new THREE.Color('#77944b')}},
      transparent:false,depthWrite:true,side:THREE.DoubleSide,
      vertexShader:`
        #include <fog_pars_vertex>
        uniform float uTime;attribute vec3 aSway;varying float vTip;varying vec3 vStemNormal;
        void main(){
          vTip=aSway.y;vec3 p=position;
          float bend=.060*sin(uTime*.65+aSway.x)+.018*sin(uTime*1.17+aSway.x*1.33);
          float rooted=aSway.y*aSway.y;
          p.x+=bend*rooted;p.z+=bend*rooted*.58;
          // Inverse-transpose of the local quadratic shear preserves the cylinder normals.
          // Height travels with each existing stem; no change to its positions or motion.
          float stemSlope=2.*bend*aSway.y/aSway.z;
          vec3 n=normal;
          n.y-=stemSlope*(n.x+.58*n.z);
          vStemNormal=normalize(n);
          vec4 mvPosition=modelViewMatrix*vec4(p,1.);
          gl_Position=projectionMatrix*mvPosition;
          #include <fog_vertex>
          
        }`,
      fragmentShader:`
        #include <fog_pars_fragment>
        uniform float uLightLevel;uniform vec3 uStem;varying float vTip;varying vec3 vStemNormal;
        void main(){
          // Bounded local shape relief; shared Eastern illumination still owns brightness.
          float stemRelief=.82+.18*max(dot(normalize(vStemNormal),normalize(vec3(.55,.78,.30))),0.);
          gl_FragColor=vec4(uStem*(.90+.08*vTip)*stemRelief,1.);
          gl_FragColor.rgb*=.45+.55*clamp(uLightLevel,0.,1.);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
          #include <fog_fragment>
        }`
    });
    materials.set('candidate-wetland-waterline-stems',m);ambientMotion.push(m);
    const stems=mesh(g,geo,m,0,0,0);
    stems.castShadow=false;stems.receiveShadow=false;
    stems.name='Candidate Mud Dogs waterline stems';
    stems.userData={visualAuthority:'CANDIDATE_NOT_APPROVED',
      sourceEnvironment:['mud channels','cypress-like wetlands'],
      stems:count,rootStationsPreserved:true,navigable:false,routeIds:[],principalCharacters:[],
      ambientClock:'ORDINARY_ENVIRONMENT',illustrativeMaxTipDisplacement:.091,drawBudgetDelta:1};
    return stems;
  }

  // One shared set of the pre-existing foliage-disc centers and independent phases.
  const floatingFoliageSites=Array.from({length:12},(_,i)=>({
    x:Math.sin(i*5)*7,z:Math.cos(i*9)*5,r:.18+(i%3)*.08,phase:i*2.399
  }));
  let floatingContactSites=null;
  function syncFloatingContactSites(time){
    if(!floatingContactSites)return;
    for(let i=0;i<floatingFoliageSites.length;i++){
      const site=floatingFoliageSites[i];
      const drift=.075*Math.sin(time*.35+site.phase)+.025*Math.sin(time*.79+site.phase*1.71);
      // Existing pool plane is X-rotated -PI/2: world +Z maps to texture -V.
      floatingContactSites[i].set(.5+(site.x+drift)/21,.5-(site.z+drift*.57)/16.4);
    }
  }
  function wetlandFloatingFoliage(g){
    // Rework ONLY the twelve existing leaf-colored water discs, at their original
    // candidate centers and radii. No additional pads, wetland habitat or canon.
    const positions=[],phases=[],edges=[],tints=[],indices=[];
    const palette=['#5a774f','#6e8257','#536f50','#637e55'].map(v=>new THREE.Color(v));
    const count=floatingFoliageSites.length,sides=9;
    for(let i=0;i<count;i++){
      const {x:cx,z:cz,r,phase}=floatingFoliageSites[i];
      const start=positions.length/3,tint=palette[i%palette.length];
      // Each former flat circle becomes an irregular but never larger fan.
      const add=(x,z,edge)=>{
        positions.push(x,.16,z);phases.push(phase);edges.push(edge);
        tints.push(tint.r,tint.g,tint.b);
      };
      add(cx,cz,0);
      for(let k=0;k<sides;k++){
        const angle=k*2*Math.PI/sides;
        const radius=r*(.91+.07*Math.sin(angle*3+i*1.37));
        add(cx+Math.cos(angle)*radius,cz+Math.sin(angle)*radius,1);
      }
      for(let k=0;k<sides;k++)indices.push(start,start+1+(k+1)%sides,start+1+k);
    }
    const geo=new THREE.BufferGeometry();
    geo.setAttribute('position',new THREE.Float32BufferAttribute(positions,3));
    geo.setAttribute('aPhase',new THREE.Float32BufferAttribute(phases,1));
    geo.setAttribute('aEdge',new THREE.Float32BufferAttribute(edges,1));
    geo.setAttribute('aTint',new THREE.Float32BufferAttribute(tints,3));
    geo.setIndex(indices);geo.computeVertexNormals();geo.computeBoundingSphere();
    // Max horizontal drift <= .1, vertical relief <= .019 in local units.
    geo.boundingSphere.radius+=.12;
    const m=new THREE.ShaderMaterial({fog:true,
      uniforms:{...THREE.UniformsUtils.clone(THREE.UniformsLib.fog),uTime:{value:0},uLightLevel:ambientLight},side:THREE.DoubleSide,transparent:false,depthWrite:true,
      vertexShader:`
        #include <fog_pars_vertex>
        uniform float uTime;attribute float aPhase;attribute float aEdge;attribute vec3 aTint;
        varying vec3 vTint;varying float vEdge;varying vec3 vPadPosition;
        void main(){
          vTint=aTint;vEdge=aEdge;
          float drift=.075*sin(uTime*.35+aPhase)+.025*sin(uTime*.79+aPhase*1.71);
          vec3 p=position;
          p.x+=drift;p.z+=drift*.57;
          p.y+=.010*sin(uTime*.90+aPhase)+.009*aEdge*sin(uTime*.52+aPhase*1.30);
          vPadPosition=p;
          vec4 mvPosition=modelViewMatrix*vec4(p,1.);
          gl_Position=projectionMatrix*mvPosition;
          #include <fog_vertex>
          
        }`,
      fragmentShader:`
        #include <fog_pars_fragment>
        uniform float uLightLevel;varying vec3 vTint;varying float vEdge;varying vec3 vPadPosition;
        void main(){
          // Existing rim bob bends each fan. Shade its actual displaced face
          // without changing the flat baseline, silhouette or contact wake.
          vec3 padDx=dFdx(vPadPosition),padDy=dFdy(vPadPosition);
          vec3 padFace=cross(padDx/max(length(padDx),1.e-20),padDy/max(length(padDy),1.e-20));
          float padArea=length(padFace);
          float padRelief=1.;
          if(padArea>.00001){
            vec3 padLight=normalize(vec3(.55,.78,.30));
            padRelief=clamp(1.+.65*(abs(dot(padFace/padArea,padLight))-padLight.y),.88,1.12);
          }
          gl_FragColor=vec4(vTint*(.94-.08*vEdge)*padRelief,1.);
          gl_FragColor.rgb*=.45+.55*clamp(uLightLevel,0.,1.);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
          #include <fog_fragment>
        }`
    });
    materials.set('candidate-wetland-floating-foliage',m);ambientMotion.push(m);
    const o=mesh(g,geo,m,0,0,0);o.name='Candidate Mud Dogs floating foliage';
    o.castShadow=false;o.receiveShadow=false;
    o.userData={visualAuthority:'CANDIDATE_NOT_APPROVED',
      sourceEnvironment:['mud channels','cypress-like wetlands'],
      discs:count,localCenterPreserved:true,navigable:false,routeIds:[],principalCharacters:[],
      ambientClock:'ORDINARY_ENVIRONMENT',illustrativeMaxHorizontalDrift:.1,drawBudgetDelta:1};
    return o;
  }
  function wetlandButtressRoot(g,a,b,r,standIndex,rootIndex){
    // The 56 EXISTING root arms keep identical endpoints, radial limits and material.
    // Inward-only bark recesses replace seven-sided struts without inventing roots.
    const av=new THREE.Vector3(...a),bv=new THREE.Vector3(...b);
    const direction=bv.clone().sub(av),length=direction.length();
    const geometry=new THREE.CylinderGeometry(r*.62,r,length,18,6);
    geometry.name='Candidate Mud Dogs contoured buttress root';
    const p=geometry.getAttribute('position');
    for(let j=0;j<p.count;j++){
      const xx=p.getX(j),yy=p.getY(j),zz=p.getZ(j);
      if(Math.hypot(xx,zz)<.000001)continue; // Cap centers remain fixed.
      const vertical=yy/length+.5;
      const endHold=Math.pow(Math.sin(vertical*Math.PI),2);
      const angle=Math.atan2(zz,xx);
      const groove=Math.pow(.5+.5*Math.cos(angle*7+standIndex*.29+rootIndex*.43),3);
      const inset=.105*groove*endHold;
      p.setXYZ(j,xx*(1-inset),yy,zz*(1-inset));
    }
    p.needsUpdate=true;geometry.computeVertexNormals();geometry.computeBoundingSphere();
    reconcileCylinderSideSeam(geometry);
    const o=mesh(g,geometry,trunk,...av.clone().add(bv).multiplyScalar(.5).toArray());
    o.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),direction.normalize());
    o.name='Candidate Mud Dogs contoured buttress root';
    o.userData={visualAuthority:'CANDIDATE_NOT_APPROVED',sourceEnvironment:['cypress-like wetlands'],
      originalEndpointsPreserved:true,originalRadiusEnvelopePreserved:true,
      navigable:false,routeIds:[],principalCharacters:[]};
    return o;
  }
  function cypressTrunk(g,x,y,z,h,standIndex){
    // Sculpt ONLY the existing 14 candidate Mud Dogs tree cylinders.
    // Keep the same height and .20 top/.45 base radius envelope, with no new mesh
    // or material: deep vertical bark flutes are illustrative, not botanical canon.
    const geo=new THREE.CylinderGeometry(.20,.45,h,16,6);
    geo.name='Candidate Mud Dogs fluted cypress-like trunk';
    const p=geo.getAttribute('position'),colors=[];
    for(let k=0;k<p.count;k++){
      const xx=p.getX(k),yy=p.getY(k),zz=p.getZ(k),radius=Math.hypot(xx,zz);
      // Cap centers use the mean bark tone, avoiding an undefined azimuth.
      if(radius<.000001){colors.push(.82,.79,.75);continue;}
      const angle=Math.atan2(zz,xx),lower=(h*.5-yy)/h;
      const flutes=Math.sin(angle*7+standIndex*.37+yy*.15)*(.50+.50*lower);
      const crossGrain=Math.sin(angle*13-standIndex*.23+yy*.47);
      const factor=.93+.055*flutes+.014*crossGrain; // <= .999, never beyond old rim.
      p.setXYZ(k,xx*factor,yy,zz*factor);
      // Reflectance follows the inherited flutes, with broad wet-base darkening.
      // Integer angular frequencies keep duplicate cylinder seams continuous.
      const groove=.5+.5*Math.sin(angle*7+standIndex*.37+yy*.15);
      const grain=.5+.5*Math.sin(angle*13-standIndex*.23+yy*.47);
      const dry=1-Math.max(0,Math.min(1,lower))**3;
      const tone=.69+.15*groove+.06*grain+.10*dry;
      colors.push(tone,tone*(.96+.04*dry),tone*(.90+.08*dry));
    }
    p.needsUpdate=true;
    geo.setAttribute('color',new THREE.Float32BufferAttribute(colors,3));
    geo.computeVertexNormals();geo.computeBoundingSphere();
    reconcileCylinderSideSeam(geo);
    const o=mesh(g,geo,trunk,x,y+h/2,z);
    o.userData={...o.userData,visualAuthority:'CANDIDATE_NOT_APPROVED',
      sourceEnvironment:['cypress-like wetlands'],originalRadiusEnvelopePreserved:true};
    return o;
  }
  function smoothSculptedCrownNormals(geo){
    // The inherited detail-2 icosahedron is non-indexed. Recomputing face-local
    // normals would reintroduce faceting at duplicated, coincident corners.
    // Sum incident triangle areas at exact shared positions without welding UVs.
    const p=geo.getAttribute('position');
    const normal=geo.getAttribute('normal'),sums=new Map(),keys=[];
    const a=new THREE.Vector3(),b=new THREE.Vector3(),c=new THREE.Vector3();
    for(let i=0;i<p.count;i+=3){
      a.fromBufferAttribute(p,i);b.fromBufferAttribute(p,i+1);c.fromBufferAttribute(p,i+2);
      const area=b.sub(a).cross(c.sub(a));
      for(let j=i;j<i+3;j++){
        const key=[p.getX(j),p.getY(j),p.getZ(j)].join(',');keys[j]=key;
        if(!sums.has(key))sums.set(key,new THREE.Vector3());
        sums.get(key).add(area);
      }
    }
    for(const sum of sums.values())sum.normalize();
    for(let i=0;i<p.count;i++){const n=sums.get(keys[i]);normal.setXYZ(i,n.x,n.y,n.z);}
    normal.needsUpdate=true;geo.computeBoundingSphere();
  }
  function sculptMudDogsCanopyLobe(lobe,standIndex,lobeIndex){
    // Inward-only physical relief on the 56 EXISTING candidate crown meshes.
    // Their transforms, enclosing radii, materials and triangle counts stay fixed.
    const geo=lobe.geometry,p=geo.getAttribute('position'),colors=[];
    for(let k=0;k<p.count;k++){
      const x=p.getX(k),y=p.getY(k),z=p.getZ(k),radius=Math.hypot(x,y,z);
      if(radius<.000001){colors.push(.74,.78,.70);continue;}
      const azimuth=Math.atan2(z,x);
      const belt=Math.sqrt(Math.max(0,1-y*y/(radius*radius)));
      const grain=Math.sin(azimuth*7+standIndex*.41+lobeIndex*.67+y*4.2);
      const fold=Math.pow(.5+.5*grain,2);
      const inset=.086*(.28+.72*belt)*fold;
      p.setXYZ(k,x*(1-inset),y*(1-inset),z*(1-inset));
      // Continuous Cartesian, vertically layered needle-cluster reflectance.
      // Dark inner foliage and muted upper tips preserve the inherited swamp palette.
      const seed=standIndex*.41+lobeIndex*.67;
      const upper=.5+.5*y/radius;
      const spray=.5+.5*Math.sin(5.2*x+2.4*z+seed)*Math.cos(7.1*y-2.8*z);
      const detail=.5+.5*Math.sin(10.3*x-6.4*y-seed)*Math.cos(8.2*z+4.7*y);
      const tone=.67+.14*upper+.13*spray+.06*detail;
      colors.push(tone*(.92+.06*upper),tone,tone*(.86+.12*spray));
    }
    p.needsUpdate=true;
    geo.setAttribute('color',new THREE.Float32BufferAttribute(colors,3));
    geo.name='Candidate Mud Dogs inward-scalloped canopy lobe';
    smoothSculptedCrownNormals(geo);
    lobe.userData={...lobe.userData,visualAuthority:'CANDIDATE_NOT_APPROVED',
      sourceEnvironment:['cypress-like wetlands'],originalLobeEnvelopePreserved:true,
      navigable:false,routeIds:[],principalCharacters:[]};
    return lobe;
  }
  function sculptMudDogsHangingVegetation(g,x,y,z,verticalSpan,standIndex,strandIndex){
    // Replace only each of the 28 inherited five-sided hanging foliage cones.
    // More local faces permit inward relief: no new strand, transform or silhouette.
    const originalRadius=.085;
    const geo=new THREE.ConeGeometry(originalRadius,verticalSpan,16,8);
    geo.name='Candidate Mud Dogs folded hanging vegetation';
    const p=geo.getAttribute('position');
    for(let j=0;j<p.count;j++){
      const xx=p.getX(j),yy=p.getY(j),zz=p.getZ(j);
      if(Math.hypot(xx,zz)<1e-8)continue;
      const along=Math.max(0,Math.min(1,yy/verticalSpan+.5));
      const endHold=Math.pow(Math.sin(Math.PI*along),2);
      const angle=Math.atan2(zz,xx);
      const crease=Math.pow(.5+.5*Math.sin(angle*5+standIndex*.33+strandIndex*.51+yy*7.3),2);
      const inset=.24*crease*endHold;
      p.setXYZ(j,xx*(1-inset),yy,zz*(1-inset));
    }
    p.needsUpdate=true;geo.computeVertexNormals();geo.computeBoundingSphere();
    reconcileCylinderSideSeam(geo);
    const o=mesh(g,geo,moss,x,y,z);
    o.name='Candidate Mud Dogs folded hanging vegetation';
    o.userData={visualAuthority:'CANDIDATE_NOT_APPROVED',
      sourceEnvironment:['cypress-like wetlands'],originalRadiusEnvelopePreserved:true,
      originalVerticalSpan:verticalSpan,navigable:false,routeIds:[],principalCharacters:[]};
    return o;
  }
  function mudDogsFallenTimber(g,swampSurface){
    // Refine the single inherited candidate branch, not a new crossing or landmark.
    // Subdivide its exact seven-sided taper; recess grain strictly within that
    // polygon, retaining both end-face profiles and shared bark. The inherited
    // candidate floated entirely above water; lower only the vertical endpoints
    // into the existing swamp surface (not an Atlas position or new crossing).
    const a=new THREE.Vector3(-5,.30,1),b=new THREE.Vector3(0,.23,4);
    // Same centerline as the actual mesh; only the existing swamp receives the cue.
    swampSurface.material.uniforms.uTimberSegment.value.set(a.x,a.z,b.x,b.z);
    swampSurface.material.uniforms.uTimberContact.value=1;
    const direction=b.clone().sub(a),length=direction.length(),r=.32;
    const radial=56,axial=24,step=2*Math.PI/7;
    const geo=new THREE.CylinderGeometry(r*.62,r,length,radial,axial);
    const p=geo.getAttribute('position');
    for(let i=0;i<p.count;i++){
      const x=p.getX(i),y=p.getY(i),z=p.getZ(i),radius=Math.hypot(x,z);
      if(radius<1e-8)continue;
      const angle=Math.atan2(x,z),phase=((angle%step)+step)%step;
      const polygon=Math.cos(step/2)/Math.cos(phase-step/2);
      const t=Math.max(0,Math.min(1,y/length+.5));
      const hold=Math.sin(Math.PI*t)**2;
      const furrow=Math.pow(.5+.5*Math.cos(angle*14+.6*Math.sin(t*8)),3);
      const grain=.5+.5*Math.sin(angle*21-t*19);
      const factor=polygon*(1-hold*(.15*furrow+.045*grain));
      p.setXYZ(i,x*factor,y,z*factor);
    }
    p.needsUpdate=true;geo.computeVertexNormals();geo.computeBoundingSphere();
    reconcileCylinderSideSeam(geo);
    const o=mesh(g,geo,trunk,...a.clone().add(b).multiplyScalar(.5).toArray());
    o.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),direction.normalize());
    o.name=geo.name='Candidate Mud Dogs recessed fallen timber';
    o.userData={visualAuthority:'CANDIDATE_NOT_APPROVED',sourceEnvironment:['cypress-like wetlands'],
      originalPlanEndpointsPreserved:true,originalCrossSectionEnvelopePreserved:true,
      verticalPlacement:"CANDIDATE_WATER_CONTACT",
      navigable:false,routeIds:[],principalCharacters:[]};
    return o;
  }
  function swamp(g){
    // Raised ground and channels; no principal character or invented settlement.
    pool(g,'swamp',0,.12,0,10.5,8.2,'#375e50');pool(g,'channel',-6,.14,7,4.2,4.5,'#467767');
    const landformMaterial=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.985,metalness:0,
      side:THREE.DoubleSide,transparent:false,depthWrite:true});
    materials.set('candidate-wetland-landform',landformMaterial);
    wetlandShoreline(g,landformMaterial);wetlandEmergentVegetation(g);
    const islands=[[1,.1,1,4,1.2,3],[-6,.1,-3,3,.9,2.7],[6,.2,-4,3.5,1,2.8],[-4,.1,5,2.7,.8,2]];
    wetlandRaisedGround(g,islands,landformMaterial);
    // These three base foliage materials are exclusive to the swamp crowns;
    // Temple canopy uses independent clones. Keep exactly three opaque batches.
    for(const m of [leaf,leafLight,leafDark])m.vertexColors=true;
    const illustratedTreeStands=[],illustratedTreeCrowns=[];
    for(let i=0;i<14;i++){
      // Two candidate cypress-like crown profiles break the old flat, repeated tree-disc silhouette.
      // All meshes remain direct children so the existing opaque batching path still applies.
      const a=i*2.4,r=3.8+(i%4)*1.5,x=Math.cos(a)*r,z=Math.sin(a)*r,y=.12,h=3.3+(i%3)*.9;
      illustratedTreeStands.push([x,z]);illustratedTreeCrowns.push({i,x,y,z,h});
      const mark=(o,part)=>{o.userData.wetlandStand=i;o.userData.wetlandPart=part;return o;};
      mark(cypressTrunk(g,x,y,z,h,i),'trunk');
      for(let k=0;k<4;k++){
        const b=k*Math.PI/2+i*.31,reach=.85+(i%3)*.15;
        mark(wetlandButtressRoot(g,[x,y+.67,z],[x+Math.cos(b)*reach,y+.045,z+Math.sin(b)*reach],.11,i,k),'buttress-root');
      }
      for(let j=0;j<4;j++){
        const width=(1.42-j*.24)*(i%3===1?.87:i%3===2?1.09:1);
        const rise=(.92-j*.09)*(i%3===1?1.17:.95);
        const drift=Math.sin(i*1.7+j*1.3)*.24;
        const lobe=rock(g,x+drift,y+h+.24+j*.44,z+Math.cos(i+j*2.1)*.23,width,rise,width*.82,j%3===0?leafDark:j%2?leafLight:leaf);
        mark(sculptMudDogsCanopyLobe(lobe,i,j),'canopy-lobe');
      }
      for(let k=0;k<2;k++){
        const b=k*Math.PI+i*.29;
        mark(branch(g,[x,y+h-.6,z],[x+Math.cos(b)*.72,y+h+.28,z+Math.sin(b)*.72],.11),'upper-branch');
        const t=sculptMudDogsHangingVegetation(g,
          x+Math.cos(b)*.74,y+h-.18,z+Math.sin(b)*.74,
          .65+(i%3)*.12,i,k);
        t.rotation.z=(k?-.12:.12);mark(t,'hanging-vegetation');
      }
    }
    // A small, bounded shader field is anchored to the EXISTING illustrated stands,
    // not to an invented location, route or new moving water geometry.
    // The -PI/2 water plane rotation reverses world Z along texture V. Keep
    // wake and canopy-shadow sites on their original tree stands, not mirrored.
    const rootWakeSites=illustratedTreeStands.filter((_,i)=>i%3===0)
      .map(([x,z])=>new THREE.Vector2(.5+x/21,.5-z/16.4));
    const swampSurface=water.find(w=>w.kind==='swamp');
    swampSurface.material.uniforms.uRootSiteCount.value=rootWakeSites.length;
    swampSurface.material.uniforms.uRootSites.value=rootWakeSites;
    // Same four relief ellipses, projected through the existing rotated water disk.
    // Only this source-defined Mud Dogs candidate has island-contact wave sites.
    swampSurface.material.uniforms.uIslandSiteCount.value=islands.length;
    swampSurface.material.uniforms.uIslandSites.value=islands.map(([x,,z,sx,,sz])=>
      new THREE.Vector4(.5+x/21,.5-z/16.4,sx*.955/21,sz*.955/16.4));
    swampSurface.material.uniforms.uPadSiteCount.value=floatingFoliageSites.length;
    floatingContactSites=swampSurface.material.uniforms.uPadSites.value;
    syncFloatingContactSites(0);
    swampSurface.mesh.userData={visualAuthority:'CANDIDATE_NOT_APPROVED',
      sourceStands:illustratedTreeStands.length,illustrativeWakeSites:rootWakeSites.length};
    wetlandWaterlineRoots(g,illustratedTreeStands);
    wetlandCanopyFringe(g,illustratedTreeCrowns);
    wetlandWaterlineStems(g);
    wetlandFloatingFoliage(g);
    mudDogsFallenTimber(g,swampSurface);
    // Replace the existing swamp trunk batch material, not its draw groups.
    // Unrelated roots, branches and timber retain neutral vertex reflectance.
    const bark=trunk.clone();bark.vertexColors=true;materials.set('candidate-swamp-bark',bark);
    for(const o of g.children){
      if(o.material!==trunk)continue;
      o.material=bark;
      if(!o.geometry.getAttribute('color')){
        const neutral=new Float32Array(o.geometry.getAttribute('position').count*3).fill(1);
        o.geometry.setAttribute('color',new THREE.Float32BufferAttribute(neutral,3));
      }
    }
  }
  function estateSculptedCourseGrass(index){
    // The THREE existing Jackson course discs retain their elliptical outlines
    // and positions. Only their interior gains bounded candidate turf relief.
    // The Week 3 contamination/cleanup state is NOT resolved by this sculpt.
    const segments=30,rings=7,pos=[0,0,0],uv=[.5,.5],indices=[];
    for(let ring=1;ring<=rings;ring++){
      const radius=ring/rings;
      for(let k=0;k<segments;k++){
        const angle=k*Math.PI*2/segments,x=radius*Math.cos(angle),y=radius*Math.sin(angle);
        const hold=(1-radius*radius)*(1-radius*radius);
        const z=(.028*Math.sin(x*2.9+index*.41)+.015*Math.cos(y*3.7-index*.59))*hold;
        pos.push(x,y,z);
        uv.push(.5+.5*x,.5+.5*y);
      }
    }
    for(let k=0;k<segments;k++)indices.push(0,1+k,1+(k+1)%segments);
    for(let ring=1;ring<rings;ring++)for(let k=0;k<segments;k++){
      const next=(k+1)%segments;
      const a=1+(ring-1)*segments+k,b=1+(ring-1)*segments+next;
      const c=1+ring*segments+k,d=1+ring*segments+next;
      indices.push(a,c,d,a,d,b);
    }
    const geometry=new THREE.BufferGeometry();
    geometry.name='Candidate Jackson bounded golf-ground relief';
    // Broad muted turf variation is illustrative, not an assertion of a
    // maintained/cleaned course. Fade to the exact inherited base at the edge.
    const colors=[];
    for(let i=0;i<pos.length;i+=3){
      const x=pos[i],y=pos[i+1],r2=x*x+y*y;
      const hold=Math.max(0,1-r2)**2;
      const band=.5+.5*Math.sin(13*(x*.36+y*.93)+index*.43);
      const mottling=.5+.5*Math.sin(x*5.1-y*4.3+index*.91)*Math.cos(y*7.2+x*3.4);
      const shade=hold*(.055+.16*band+.055*mottling);
      colors.push(1-shade,1-shade*.94,1-shade*.82);
    }
    geometry.setAttribute('color',new THREE.Float32BufferAttribute(colors,3));
    geometry.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));
    geometry.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));
    geometry.setIndex(indices);
    geometry.computeVertexNormals();
    geometry.computeBoundingSphere();
    return geometry;
  }
  function estateRecessedSand(index){
    // Only the TWO inherited Jackson sand discs. Keep 20 boundary points,
    // their material, footprint and transforms: illustrative shallow relief only.
    // It neither adds a bunker nor implies Week 3 contamination was cleaned.
    const segments=20,rings=8,pos=[0,0,-.024],uv=[.5,.5],indices=[];
    for(let ring=1;ring<=rings;ring++){
      const radius=ring/rings,hold=(1-radius)*(1-radius);
      for(let k=0;k<segments;k++){
        const angle=k*Math.PI*2/segments;
        const x=radius*Math.cos(angle),y=radius*Math.sin(angle);
        const grain=.0035*Math.pow(Math.sin(angle*5+radius*24+index*.77),2)
          *radius*(1-radius);
        pos.push(x,y,-(.024*hold+grain));
        uv.push(.5+.5*x,.5+.5*y);
      }
    }
    for(let k=0;k<segments;k++)indices.push(0,1+k,1+(k+1)%segments);
    for(let ring=1;ring<rings;ring++)for(let k=0;k<segments;k++){
      const next=(k+1)%segments;
      const a=1+(ring-1)*segments+k,b=1+(ring-1)*segments+next;
      const c=1+ring*segments+k,d=1+ring*segments+next;
      indices.push(a,c,d,a,d,b);
    }
    const geometry=new THREE.CircleGeometry(1,segments);
    geometry.name='Candidate Jackson recessed sand surface';
    // Shallow granular tonal variation on the inherited disc only. The exact
    // perimeter stays neutral; this is not evidence of course cleanup.
    const colors=[];
    for(let i=0;i<pos.length;i+=3){
      const x=pos[i],y=pos[i+1],r2=x*x+y*y;
      const hold=Math.max(0,1-r2)**2;
      const fine=.5+.5*Math.sin(x*19.7+y*13.1+index*.91)*Math.cos(y*17.3-x*7.2);
      const broad=.5+.5*Math.cos(x*7.1-y*5.3+index*1.37);
      const shade=hold*(.035+.115*fine+.08*broad);
      colors.push(1-shade*.83,1-shade*.94,1-shade);
    }
    geometry.setAttribute('color',new THREE.Float32BufferAttribute(colors,3));
    geometry.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));
    geometry.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));
    geometry.setIndex(indices);
    geometry.computeVertexNormals();geometry.computeBoundingSphere();
    return geometry;
  }
  function sculptJacksonAutumnGroveCrown(crown,treeIndex,lobeIndex){
    // Recess only the EXISTING folio-referenced crowns; never enlarge their original silhouette.
    // Illustrative leaf-cluster relief is not a permanent-season or botanical canon assertion.
    const geometry=crown.geometry,p=geometry.getAttribute('position'),colors=[];
    for(let k=0;k<p.count;k++){
      const x=p.getX(k),y=p.getY(k),z=p.getZ(k),radius=Math.hypot(x,y,z);
      if(radius<1e-8){colors.push(.8,.8,.8);continue;}
      const azimuth=Math.atan2(z,x);
      const wave=.72*Math.sin(azimuth*8.5+treeIndex*.61+lobeIndex*.37)
        +.28*Math.cos(y*9.2+treeIndex*.27-lobeIndex*.44);
      const scallop=Math.pow(.5+.5*wave,2);
      const midCrown=1-Math.pow(Math.abs(y)/radius,4);
      const inset=.082*(.26+.74*midCrown)*scallop;
      p.setXYZ(k,x*(1-inset),y*(1-inset),z*(1-inset));
      // Broad leaf-cluster reflectance with finer variation; Cartesian
      // coordinates keep duplicate triangle vertices and poles continuous.
      // Modulate the five inherited autumn tones, not their material identity.
      const phase=treeIndex*.61+lobeIndex*.37;
      const sunward=.5+.5*y/radius;
      const cluster=.5+.5*Math.sin(4.8*x+3.1*z+phase)*Math.cos(4.2*y-2.5*z);
      const grain=.5+.5*Math.sin(11*x+7*y-phase)*Math.cos(9*z-6*y);
      const tone=.68+.15*sunward+.10*cluster+.07*grain;
      colors.push(tone,tone*(.94+.06*sunward),tone*(.90+.10*cluster));
    }
    p.needsUpdate=true;
    geometry.setAttribute('color',new THREE.Float32BufferAttribute(colors,3));
    geometry.name='Candidate Jackson inward-scalloped autumn crown';
    smoothSculptedCrownNormals(geometry);
    crown.name='Candidate Jackson inward-scalloped autumn crown';
    crown.userData={...crown.userData,visualAuthority:'CANDIDATE_NOT_APPROVED',
      historicalReference:'W09-COUNTRY-CLUB-FOLIOS-05-08',
      originalCrownEnvelopePreserved:true,navigable:false,routeIds:[],principalCharacters:[]};
    return crown;
  }
  function jacksonBrickWing(g,x,z,index,brick){
    // Physical mortar recesses on ONLY the two inherited Jackson brick-wing boxes.
    // Preserve all original centers, envelope edges, material, mesh count and footprint.
    // These candidate courses do not assert approved masonry or completed Week 3 cleanup.
    const w=2.2,h=2.2,d=3.6,geo=new THREE.BoxGeometry(w,h,d,32,24,16);
    const p=geo.getAttribute('position');
    for(let k=0;k<p.count;k++){
      const px=p.getX(k),py=p.getY(k),pz=p.getZ(k);
      if(Math.abs(py)>=h/2-1e-5)continue;
      // Shared BoxGeometry perimeter vertices must not split or change silhouette.
      const facade=Math.abs(Math.abs(pz)-d/2)<1e-5&&Math.abs(px)<w/2-1e-5;
      const flank=Math.abs(Math.abs(px)-w/2)<1e-5&&Math.abs(pz)<d/2-1e-5;
      if(!facade&&!flank)continue;
      const along=facade?px:pz,span=facade?w:d;
      const courses=(py+h/2)*6/h;
      const row=Math.max(0,Math.min(5,Math.floor(courses+1e-6)));
      const horizontal=Math.max(0,1-Math.abs(courses-Math.round(courses))/.23);
      const bricks=(along+span/2)*4/span+(row%2)*.5;
      const vertical=Math.max(0,1-Math.abs(bricks-Math.round(bricks))/.18);
      const inset=Math.min(.025,.017*horizontal+.009*vertical*(1-.5*horizontal));
      if(facade)p.setZ(k,pz-Math.sign(pz)*inset);
      else p.setX(k,px-Math.sign(px)*inset);
    }
    p.needsUpdate=true;geo.name='Candidate Jackson inward-recessed brick-wing mortar';
    geo.computeVertexNormals();geo.computeBoundingSphere();
    const o=mesh(g,geo,brick,x,.15+h/2,z);
    o.name='Candidate Jackson recessed masonry wing';
    o.userData={visualAuthority:'CANDIDATE_NOT_APPROVED',estateWingPart:'mortar-relief',
      originalWingIndex:index,originalWingDimensions:[w,h,d],
      sourceLandmark:'clubhouse',navigable:false,routeIds:[],principalCharacters:[]};
    return o;
  }
  function jacksonWindowGlass(g,x,glass){
    // Physically recess only the fronts of five EXISTING clubhouse windows.
    // The double-panel glazing is illustrative, not approved Jackson architecture
    // or evidence that the unresolved Week 3 cleanup has occurred.
    const w=.55,h=1.05,d=.04,geo=new THREE.BoxGeometry(w,h,d,24,32,1);
    geo.name='Candidate Jackson inward-recessed clubhouse glazing';
    const p=geo.getAttribute('position');
    for(let i=0;i<p.count;i++){
      const px=p.getX(i),py=p.getY(i),pz=p.getZ(i);
      if(Math.abs(pz-d/2)>1e-6||Math.abs(px)>=w/2-1e-6||
        Math.abs(py)>=h/2-1e-6)continue; // entire back, sides and rim preserved
      let inset=0;
      for(const center of [-.138,.138]){
        const inside=Math.min(.109-Math.abs(px-center),.432-Math.abs(py));
        if(inside<=0)continue;
        const t=Math.min(1,inside/.055);
        inset=Math.max(inset,.014*t*t*(3-2*t));
      }
      if(inset>0)p.setZ(i,pz-inset);
    }
    p.needsUpdate=true;geo.computeVertexNormals();geo.computeBoundingSphere();
    const o=mesh(g,geo,glass,x,.85+h/2,2.12);
    o.name='Candidate Jackson recessed clubhouse glazing';
    o.userData={visualAuthority:'CANDIDATE_NOT_APPROVED',
      estateWindowPart:'glazing-relief',sourceLandmark:'clubhouse',
      originalDimensions:[w,h,d],originalPerimeterPreserved:true,
      navigable:false,routeIds:[],principalCharacters:[]};
    return o;
  }
  function jacksonEntranceDoor(g,doorMaterial){
    // Relief on the ONE existing Jackson clubhouse entrance box. Four bounded
    // inward panels preserve the door silhouette, reverse, sides and footprint.
    // Decorative candidate only: not a navigable door, repaired scene or canon.
    const w=.9,h=1.9,d=.05;
    const geo=new THREE.BoxGeometry(w,h,d,48,48,1);
    geo.name='Candidate Jackson inward-recessed entrance-door panels';
    const p=geo.getAttribute('position');
    for(let i=0;i<p.count;i++){
      const x=p.getX(i),y=p.getY(i),z=p.getZ(i);
      if(Math.abs(z-d/2)>1e-6||Math.abs(x)>=w/2-1e-6||
        Math.abs(y)>=h/2-1e-6)continue; // back, sides and entire original rim
      let inset=0;
      for(const cx of [-.22,.22])for(const cy of [-.47,.47]){
        const inside=Math.min(.166-Math.abs(x-cx),.371-Math.abs(y-cy));
        if(inside<=0)continue;
        const t=Math.min(1,inside/.047);
        inset=Math.max(inset,.018*t*t*(3-2*t));
      }
      if(inset>0)p.setZ(i,z-inset);
    }
    p.needsUpdate=true;geo.computeVertexNormals();geo.computeBoundingSphere();
    const o=mesh(g,geo,doorMaterial,0,.4+h/2,2.14);
    o.name='Candidate Jackson recessed clubhouse entrance door';
    o.userData={visualAuthority:'CANDIDATE_NOT_APPROVED',
      estateDoorPart:'panel-relief',sourceLandmark:'clubhouse',
      originalDimensions:[w,h,d],originalPerimeterPreserved:true,
      navigable:false,routeIds:[],principalCharacters:[]};
    return o;
  }
  function jacksonEntranceStep(g,i,stepMaterial){
    // Sculpt ONLY the three inherited entry step boxes. The shallow top-joint
    // and riser scores push inward; no added object, route or repaired-scene claim.
    const w=3,h=.1,d=.4,geo=new THREE.BoxGeometry(w,h,d,48,8,24);
    const p=geo.getAttribute('position');
    for(let k=0;k<p.count;k++){
      const x=p.getX(k),y=p.getY(k),z=p.getZ(k);
      const innerX=Math.abs(x)<w/2-1e-6;
      const joint=Math.max(0,1-Math.abs(Math.abs(x)-.5)/.125);
      if(innerX&&Math.abs(y-h/2)<1e-6&&Math.abs(z)<d/2-1e-6){
        const edgeScore=Math.max(0,1-Math.abs(z-.108)/.058);
        const inset=Math.min(.012,.010*joint*joint
          +.005*edgeScore*edgeScore*(1-.3*joint));
        if(inset>0)p.setY(k,y-inset);
      }else if(innerX&&Math.abs(z-d/2)<1e-6&&Math.abs(y)<h/2-1e-6){
        const riserScore=Math.max(0,1-Math.abs(y+.0125)/.021);
        const inset=Math.min(.009,.006*joint*joint+.005*riserScore*riserScore);
        if(inset>0)p.setZ(k,z-inset);
      }
    }
    p.needsUpdate=true;geo.name='Candidate Jackson entrance step incised stone';
    geo.computeVertexNormals();geo.computeBoundingSphere();
    const o=mesh(g,geo,stepMaterial,0,-.05+i*.1+h/2,4.8-i*.34);
    o.name='Candidate Jackson recessed entrance step';
    o.userData={visualAuthority:'CANDIDATE_NOT_APPROVED',
      estateStepPart:'joint-relief',originalStepIndex:i,
      originalDimensions:[w,h,d],originalPerimeterPreserved:true,
      sourceLandmark:'clubhouse',navigable:false,routeIds:[],principalCharacters:[]};
    return o;
  }
  function jacksonPorchColumn(g,x,columnMaterial){
    // Six INHERITED octagonal porch supports, one mesh each. The original eight
    // corner rays, caps, taper and exterior polygon remain fixed. Only shallow
    // recessed vertical stone flutes between the original eight faces are new.
    const top=.13,bottom=.16,h=2.3,sides=8,seg=sides*8;
    const geo=new THREE.CylinderGeometry(top,bottom,h,seg,12);
    const p=geo.getAttribute('position'),sector=Math.PI*2/sides;
    for(let i=0;i<p.count;i++){
      const px=p.getX(i),py=p.getY(i),pz=p.getZ(i),radius=Math.hypot(px,pz);
      if(radius<1e-8)continue;
      const angle=Math.atan2(px,pz);
      let offset=angle%sector;
      if(offset>sector/2)offset-=sector;
      if(offset<-sector/2)offset+=sector;
      // Exact radial intersection with the original 8-sided cylinder hull.
      const octagon=Math.cos(sector/2)/Math.cos(sector/2-Math.abs(offset));
      const axial=Math.pow(Math.sin(Math.PI*(py+h/2)/h),2);
      const flute=Math.pow(Math.max(0,-Math.cos(sides*angle)),4);
      const recess=.068*flute*axial;
      const scale=octagon*(1-recess);
      p.setXYZ(i,px*scale,py,pz*scale);
    }
    p.needsUpdate=true;geo.computeVertexNormals();geo.computeBoundingSphere();
    reconcileCylinderSideSeam(geo);
    geo.name='Candidate Jackson porch inward-fluted octagonal shaft';
    const o=mesh(g,geo,columnMaterial,x,.37+h/2,3.6);
    o.name='Candidate Jackson fluted porch support';
    o.userData={visualAuthority:'CANDIDATE_NOT_APPROVED',
      sourceLandmark:'clubhouse',estatePorchPart:'shaft-fluting',
      originalDimensions:[top,bottom,h],originalSides:sides,
      originalPerimeterPreserved:true,navigable:false,routeIds:[],
      principalCharacters:[]};
    return o;
  }
  function jacksonArchStoneRelief(geometry,archShape){
    // Carve ONLY the two inherited Week 9 arch facade surfaces. Subdivide
    // their existing triangles; keep the original shape contour, extruded
    // thickness, side walls, material and mesh/draw-call count untouched.
    const position=geometry.getAttribute('position');
    const uv=geometry.getAttribute('uv');
    const normal=geometry.getAttribute('normal');
    const outline=archShape.getPoints(64).map(p=>new THREE.Vector2(-p.x,p.y));
    const sculpted=[],mapped=[];
    const steps=5;
    const smooth=(a,b,v)=>{
      const t=Math.max(0,Math.min(1,(v-a)/(b-a)));
      return t*t*(3-2*t);
    };
    const distanceToOutline=(z,y)=>{
      let nearest=Infinity;
      for(let i=0;i<outline.length;i++){
        const a=outline[i],b=outline[(i+1)%outline.length];
        const dx=b.x-a.x,dy=b.y-a.y,den=dx*dx+dy*dy;
        const t=den>0?Math.max(0,Math.min(1,((z-a.x)*dx+(y-a.y)*dy)/den)):0;
        nearest=Math.min(nearest,Math.hypot(z-a.x-t*dx,y-a.y-t*dy));
      }
      return nearest;
    };
    const point=(tri,u,v,facade)=>{
      const w=1-u-v;
      const a=tri*3,b=a+1,c=a+2;
      const x=w*position.getX(a)+u*position.getX(b)+v*position.getX(c);
      const y=w*position.getY(a)+u*position.getY(b)+v*position.getY(c);
      const z=w*position.getZ(a)+u*position.getZ(b)+v*position.getZ(c);
      const tx=w*uv.getX(a)+u*uv.getX(b)+v*uv.getX(c);
      const ty=w*uv.getY(a)+u*uv.getY(b)+v*uv.getY(c);
      if(!facade)return [x,y,z,tx,ty];
      const borderHold=smooth(.001,.13,distanceToOutline(z,y));
      const course=Math.pow(Math.max(0,Math.cos(y*17.8+.17*Math.sin(z*3.4))),14);
      const voussoir=Math.pow(Math.max(0,Math.cos(Math.atan2(z,y+.65)*15.)),18)
        *smooth(.04,.38,y);
      const stoneJoint=Math.min(.013,borderHold*(.009*course+.006*voussoir));
      // Facade normal points away from the extrusion; move only inward.
      return [x-Math.sign(normal.getX(a))*stoneJoint,y,z,tx,ty];
    };
    const append=(v)=>{sculpted.push(v[0],v[1],v[2]);mapped.push(v[3],v[4]);};
    for(let tri=0;tri<position.count/3;tri++){
      const facade=Math.abs(normal.getX(tri*3))>.99;
      if(!facade){
        append(point(tri,0,0,false));
        append(point(tri,1,0,false));
        append(point(tri,0,1,false));
        continue;
      }
      for(let i=0;i<steps;i++)for(let j=0;j<steps-i;j++){
        const a=point(tri,i/steps,j/steps,true);
        const b=point(tri,(i+1)/steps,j/steps,true);
        const c=point(tri,i/steps,(j+1)/steps,true);
        append(a);append(b);append(c);
        if(i+j<steps-1){
          const d=point(tri,(i+1)/steps,(j+1)/steps,true);
          append(b);append(d);append(c);
        }
      }
    }
    geometry.setIndex(null);
    geometry.clearGroups(); // Both original extruded material groups use shared stone.
    geometry.setAttribute('position',new THREE.Float32BufferAttribute(sculpted,3));
    geometry.setAttribute('uv',new THREE.Float32BufferAttribute(mapped,2));
    geometry.deleteAttribute('normal');
    geometry.computeVertexNormals();geometry.computeBoundingBox();geometry.computeBoundingSphere();
    geometry.name='Candidate Jackson inward-jointed original stone arch';
    return geometry;
  }
  function jacksonBalustrade(g,x,z,base,y,w,h,d){
    // Existing rail components only: preserve the original stone roles and hulls.
    // The seven-sided baluster profile is retained, with recesses INSIDE each facet.
    const post=d===undefined,geo=post?new THREE.CylinderGeometry(w,h,.50,28,12):
      new THREE.BoxGeometry(w,h,d,4,4,48);
    const pos=geo.getAttribute('position'),colors=[];
    for(let k=0;k<pos.count;k++){
      const px=pos.getX(k),py=pos.getY(k),pz=pos.getZ(k);
      let shade=1;
      if(post){
        const t=Math.max(0,Math.min(1,py/.50+.5));
        const angle=Math.atan2(px,pz);
        const facet=((angle%(2*Math.PI/7))+2*Math.PI/7)%(2*Math.PI/7);
        const profile=Math.cos(Math.PI/7)/Math.cos(facet-Math.PI/7);
        const hold=Math.sin(Math.PI*t)**2;
        const flute=.5+.5*Math.cos(angle*7);
        const collar=Math.pow(.5+.5*Math.cos(t*Math.PI*8),6);
        const inset=hold*(.085+.10*flute+.07*collar);
        pos.setXYZ(k,px*profile*(1-inset),py,pz*profile*(1-inset));
        shade=.83+.12*(1-flute)-.08*hold*collar;
      }else{
        const u=(pz/d+.5)*12,groove=Math.pow(Math.max(0,1-Math.abs(u-Math.round(u))/.27),2);
        const hold=Math.max(0,Math.min(1,(d/2-Math.abs(pz))/.15));
        const xHold=Math.max(0,1-Math.abs(px)/(w/2));
        const yHold=Math.max(0,1-Math.abs(py)/(h/2));
        if(Math.abs(py-h/2)<1e-6)pos.setY(k,py-.013*groove*hold*xHold);
        else if(Math.abs(Math.abs(px)-w/2)<1e-6)pos.setX(k,px-Math.sign(px)*.009*groove*hold*yHold);
        shade=1-.24*groove*hold*Math.max(xHold,yHold);
      }
      colors.push(shade,shade*.985,shade*.96);
    }
    pos.needsUpdate=true;geo.setAttribute('color',new THREE.Float32BufferAttribute(colors,3));
    geo.computeVertexNormals();geo.computeBoundingBox();geo.computeBoundingSphere();
    if(post)reconcileCylinderSideSeam(geo);
    const key=post?'jackson-baluster-stone':'jackson-coping-stone';
    if(!materials.has(key)){const m=base.clone();m.vertexColors=true;materials.set(key,m);}
    const o=mesh(g,geo,materials.get(key),x,y+(post?.25:h/2),z);
    o.name=geo.name=post?'Candidate Jackson recessed stone baluster':'Candidate Jackson jointed stone coping';
    o.userData={bridgePart:post?'baluster':'coping',originalDimensions:post?[w,h,.50]:[w,h,d],
      visualAuthority:'CANDIDATE_NOT_APPROVED',historicalReference:'W09-COUNTRY-CLUB-FOLIOS-05-08',
      navigable:false,routeIds:[],principalCharacters:[]};
    return o;
  }
  function jacksonBridgeDeck(g,deckMaterial){
    // The ONE inherited Week 9 stone-arch bridge deck keeps its original
    // rectangular hull and material. Shallow transverse tread joints are
    // recessed into its top face; they imply no new route or approved design.
    const w=1.80,h=.19,d=5.48,joints=13;
    const geo=new THREE.BoxGeometry(w,h,d,8,2,joints*4);
    const p=geo.getAttribute('position'),pitch=d/joints;
    for(let i=0;i<p.count;i++){
      const x=p.getX(i),y=p.getY(i),z=p.getZ(i);
      if(Math.abs(y-h/2)>1e-6||Math.abs(x)>=w/2-1e-6||
        Math.abs(z)>=d/2-1e-6)continue; // side walls and entire original rim
      const course=(z+d/2)/pitch;
      const nearestJoint=Math.abs(course-Math.round(course));
      const groove=Math.pow(Math.max(0,1-nearestJoint/.27),2);
      const xHold=Math.min(1,Math.max(0,(w/2-Math.abs(x))/.16));
      const zHold=Math.min(1,Math.max(0,(d/2-Math.abs(z))/.14));
      const inset=.013*groove*xHold*zHold;
      if(inset>1e-7)p.setY(i,y-inset);
    }
    p.needsUpdate=true;geo.computeVertexNormals();geo.computeBoundingBox();
    geo.computeBoundingSphere();geo.name='Candidate Jackson bridge inset tread joints';
    const o=mesh(g,geo,deckMaterial,0,1.47+h/2,0);
    o.name='Candidate Jackson bridge deck surface';
    o.userData={visualAuthority:'CANDIDATE_NOT_APPROVED',
      bridgePart:'deck',sourceLandmark:'Week 9 pond-side stone arch',
      originalDimensions:[w,h,d],originalPerimeterPreserved:true,
      treadJointCount:joints-1,navigable:false,routeIds:[],principalCharacters:[]};
    return o;
  }
  function estate(g){
    const cream=mat('#e4d8b3'),brick=mat('#997856'),roof=mat('#45605b'),glass=mat('#385953',.30),grass=mat('#648c43'),sand=mat('#c7ad76');
    const ground=cyl(g,0,-1.6,2,11.8,12.6,1.6,moss,48);ground.scale.z=1.15;ground.name='Candidate raised estate ground';
    box(g,0,-.15,0,12,.3,9,stone);box(g,0,.15,0,8,2.8,4.2,cream);jacksonBrickWing(g,-5,.1,0,brick);jacksonBrickWing(g,5,.1,1,brick);
    let roofIndex=0;
    const hip=(x,y,z,w,h,d)=>{
      // Recess courses INTO only the four EXISTING square-pyramid hip roofs.
      // Subdivision follows the original square profile: four roof silhouettes,
      // their tips, eaves, materials, transforms and static draw budget remain.
      const index=roofIndex++,geo=new THREE.CylinderGeometry(0,1,h,32,24);
      const p=geo.getAttribute('position');
      for(let k=0;k<p.count;k++){
        const px=p.getX(k),py=p.getY(k),pz=p.getZ(k),radius=Math.hypot(px,pz);
        if(radius<1e-8)continue;
        const angle=Math.atan2(px,pz);
        // The previous four-side cone had corners at 0,90,180,270 degrees.
        // Its straight facets have a radial limit of 1 at each corner and
        // 1/sqrt(2) at the midpoint, before the inherited 45-degree rotation.
        const squareProfile=1/(Math.SQRT2*Math.max(
          Math.abs(Math.cos(angle+Math.PI/4)),Math.abs(Math.sin(angle+Math.PI/4))));
        const fraction=Math.max(0,Math.min(1,(h/2-py)/h));
        const endHold=Math.pow(Math.sin(Math.PI*fraction),2);
        const course=Math.pow(.5+.5*Math.cos(fraction*Math.PI*16+index*.11),8);
        const joint=Math.pow(.5+.5*Math.sin(angle*15.5-index*.29),10);
        const inset=endHold*(.027*course+.009*joint);
        p.setXYZ(k,px*squareProfile*(1-inset),py,pz*squareProfile*(1-inset));
      }
      p.needsUpdate=true;
      // Split the three interior angular ridges before recomputing normals.
      // CylinderGeometry already separates the fourth (UV seam) and bottom cap.
      // Every triangle keeps its exact positions and UVs; only normal sharing changes.
      const stride=33,sideCount=geo.groups[0].count,idx=geo.index,duplicates=new Map();
      for(let j=0;j<sideCount;j+=3){
        const corners=[idx.getX(j),idx.getX(j+1),idx.getX(j+2)];
        const firstColumn=Math.min(...corners.map(k=>k%stride));
        for(let k=0;k<3;k++){
          const original=corners[k],column=original%stride;
          if(column===0||column===32||column%8!==0||firstColumn>=column)continue;
          if(!duplicates.has(original))duplicates.set(original,p.count+duplicates.size);
          idx.setX(j+k,duplicates.get(original));
        }
      }
      for(const [name,attribute] of Object.entries(geo.attributes)){
        const size=attribute.itemSize,values=new attribute.array.constructor((attribute.count+duplicates.size)*size);
        values.set(attribute.array);
        for(const [original,copy] of duplicates)values.set(attribute.array.subarray(original*size,(original+1)*size),copy*size);
        geo.setAttribute(name,new THREE.BufferAttribute(values,size,attribute.normalized));
      }
      idx.needsUpdate=true;geo.rotateY(Math.PI/4);
      geo.name='Candidate Jackson recessed hip-roof courses';
      geo.computeVertexNormals();geo.computeBoundingSphere();
      const o=mesh(g,geo,roof,x,y+h/2,z);
      o.scale.set(w/Math.SQRT2,1,d/Math.SQRT2);
      o.name='Candidate Jackson recessed hip roof';
      o.userData={visualAuthority:'CANDIDATE_NOT_APPROVED',estateRoofPart:'hip-course',
        originalRoofIndex:index,originalRoofDimensions:[w,h,d],sourceLandmark:'clubhouse',
        navigable:false,routeIds:[],principalCharacters:[]};
    };
    hip(0,2.95,0,8.8,1.6,5.2);hip(-5,2.35,.1,2.7,1.1,4.2);hip(5,2.35,.1,2.7,1.1,4.2);
    box(g,0,.12,3,9,.25,2.4,edge);for(let x=-4;x<=4;x+=1.34)jacksonPorchColumn(g,x,cream);box(g,0,2.65,3.1,9.4,.25,2.5,cream);hip(0,2.9,3.1,9.6,.75,2.7);
    for(let x=-3;x<=3;x+=1.5){jacksonWindowGlass(g,x,glass);box(g,x-.38,.78,2.16,.12,1.23,.06,roof);box(g,x+.38,.78,2.16,.12,1.23,.06,roof);}
    jacksonEntranceDoor(g,roof);for(let i=0;i<3;i++)jacksonEntranceStep(g,i,edge);
    // Candidate course massing does not certify a pristine post-contamination state.
    grass.vertexColors=true; // Exclusive to the three existing course discs.
    for(let i=0;i<3;i++){
      const o=mesh(g,estateSculptedCourseGrass(i),grass,-4+i*4,.02,7.5+(i%2));
      o.name='Candidate Jackson sculpted course grass';
      o.userData={visualAuthority:'CANDIDATE_NOT_APPROVED',sourceLandmark:'golf grounds',
        originalDiscRadius:1,originalSegments:30,originalGreenIndex:i,
        navigable:false,routeIds:[],principalCharacters:[]};
      o.rotation.x=-Math.PI/2;o.scale.set(2.7,1.8,1);o.castShadow=false;
    }
    sand.vertexColors=true; // Exclusive to the two inherited sand discs.
    for(const [index,[x,z]] of [[-6,6],[3,9]].entries()){
      const o=mesh(g,estateRecessedSand(index),sand,x,.03,z);
      o.name='Candidate Jackson recessed sand surface';
      o.userData={estateSandPart:'recessed-original-disc',originalRadius:1,
        originalSegments:20,originalCoordinates:[x,z],
        visualAuthority:'CANDIDATE_NOT_APPROVED',sourceLandmark:'golf grounds',
        navigable:false,routeIds:[],principalCharacters:[]};
      o.rotation.x=-Math.PI/2;o.scale.set(1.3,.6,1);o.castShadow=false;
    }
    pool(g,'pond',7,.06,6,3.8,2.3,'#458f83');
    // Historical visual reference: Week 9 Country Club folios 05–08 show warm
    // autumn vegetation, waterfront masonry and a distant clubhouse. The forms
    // below are LOCAL illustrated candidate texture, not a new Atlas road,
    // navigable crossing, confirmed course layout or resolved cleanup state.
    const bridge=new THREE.Group();bridge.name='Candidate Week 9 pond-side stone arch';
    bridge.position.set(7,.10,6);
    bridge.userData={visualAuthority:'CANDIDATE_NOT_APPROVED',historicalReference:'W09-COUNTRY-CLUB-FOLIOS-05-08',routeIds:[],navigable:false,period:'HISTORICAL_REFERENCE_CANDIDATE'};
    g.add(bridge);
    const shape=new THREE.Shape();
    shape.moveTo(-2.65,0);shape.lineTo(-1.73,0);
    shape.bezierCurveTo(-1.58,1.30,1.58,1.30,1.73,0);
    shape.lineTo(2.65,0);shape.lineTo(2.65,1.48);
    shape.lineTo(-2.65,1.48);shape.closePath();
    for(const side of [-.88,.71]){
      const archGeo=new THREE.ExtrudeGeometry(shape,{depth:.17,steps:1,bevelEnabled:false,curveSegments:16});
      archGeo.rotateY(Math.PI/2);
      jacksonArchStoneRelief(archGeo,shape);
      const face=mesh(bridge,archGeo,stone,side,0,0);
      face.userData={bridgePart:'stone-arch',stoneDetail:'inward-jointed-original-facade',
        visualAuthority:'CANDIDATE_NOT_APPROVED',navigable:false,routeIds:[],
        principalCharacters:[]};
      jacksonBalustrade(bridge,side+.07,0,edge,1.48,.26,.15,5.42);
      for(const z of [-2.26,-1.13,0,1.13,2.26])jacksonBalustrade(bridge,side+.07,z,stone,1.64,.105,.13);
      jacksonBalustrade(bridge,side+.07,0,edge,2.14,.22,.14,5.30);
    }
    jacksonBridgeDeck(bridge,mat('#997856'));
    // Irregular tree crowns echo the historical folio's autumn grove, without
    // asserting permanent season, tree species, or exact tree coordinates.
    const amber=[mat('#b77d39'),mat('#d1a052'),mat('#ad5937'),mat('#934d35'),mat('#a6a04b')];
    // These five material slots are exclusive to the existing autumn crowns.
    for(const m of amber)m.vertexColors=true;
    const grove=[[-9,-3,1.1],[-9,3,1.0],[-9,9,.9],[-5,11,1.08],[1,11,1.17],[10,1,1.05],[9,-4,1.25],[3,-8,.95],[-4,-8,1.12]];
    grove.forEach(([x,z,scale],i)=>{
      const y=0,h=(2.5+.24*(i%3))*scale;
      const stem=cyl(g,x,y,z,.15*scale,.32*scale,h,trunk,8);
      stem.userData={estateTreePart:'trunk',estateTree:i};
      const lobes=4+(i%2);
      for(let k=0;k<lobes;k++){
        const a=(k/lobes)*Math.PI*2+i*.34;
        const dx=Math.cos(a)*.66*scale,dz=Math.sin(a)*.63*scale;
        const crown=sculptJacksonAutumnGroveCrown(
          rock(g,x+dx,y+h+(.46+(k%2)*.30)*scale,z+dz,
            (1.08+(k%3)*.12)*scale,(.85+(k%2)*.17)*scale,(.94+(k%2)*.14)*scale,amber[(i+k)%amber.length]),
          i,k);
        crown.userData={...crown.userData,estateTreePart:'crown',estateTree:i};
      }
      const high=sculptJacksonAutumnGroveCrown(
        rock(g,x,y+h+1.05*scale,z,1.10*scale,.85*scale,1.0*scale,amber[(i+2)%amber.length]),
        i,lobes);
      high.userData={...high.userData,estateTreePart:'crown',estateTree:i};
    });
    for(let i=0;i<3;i++){cyl(g,-4+i*4,.08,7.5+(i%2),.024,.024,1,cream,5);const f=mesh(g,new THREE.PlaneGeometry(.45,.25),mat('#b86f43'),-3.78+i*4,.95,7.5+(i%2));f.material.side=THREE.DoubleSide;}
    box(g,0,0,6,1.4,.025,.5,mat('#806f4c'));
  }
  const builders={'LOC-TDS-WATERFALL-TEMPLE':temple,'LOC-MUD-DOGS-SWAMP':swamp,'LOC-COUNTRY-CLUB-JACKSON':estate};
  for(const p of bindings){if(!builders[p.id])continue;const g=new THREE.Group();g.name=p.id;g.userData={locationId:p.id,visualAuthority:'CANDIDATE_NOT_APPROVED',stateResolution:'UNRESOLVED_NOT_CURRENT_STATE',principalCharacters:[]};g.position.set(p.anchor[0],Math.max(.65,height(p.anchor[0],p.anchor[2])),p.anchor[2]);builders[p.id](g);root.add(g);if(p.id==='LOC-TDS-WATERFALL-TEMPLE'&&templeHero&&templeChannel&&templeTerrain){const context=new THREE.Group();context.name='Temple local ground-cover context';context.position.copy(g.position);templeGroundCover(context);root.add(context);}locations.push({id:p.id,group:g,sourceStatus:p.canonStatus});}
  return {root,locations,water,worldMutationAllowed:false,principalCharacters:[],
    setAmbientLight(strength){if(!disposed)ambientLight.value=strength;},
    tick(time,{paused=false}={}){if(disposed||paused)return;if(!Number.isFinite(time))throw Error('INVALID_ANIMATION_TIME');syncFloatingContactSites(time);for(const w of water)w.material.uniforms.uTime.value=time;for(const m of ambientMotion)m.uniforms.uTime.value=time;},
    dispose(){if(disposed)return;disposed=true;for(const g of geometries)g.dispose();for(const m of materials.values())m.dispose();for(const t of textures)t.dispose();root.clear();}
  };
}
