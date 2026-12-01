import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';

const source=readFileSync(new URL('../regional-assets.mjs',import.meta.url),'utf8');
test('Jackson broad ambient waves share physical and optical phases without exceeding inherited limits',()=>{
  const vertex=source.slice(source.indexOf('if(uPond>.5){'),source.indexOf('float bridgeA=')>0?source.indexOf('float bridgeA='):undefined);
  const start=source.indexOf('}else if(uPond>.5){');
  const frag=source.slice(start,source.indexOf('}else if(uPlunge>.5){',start));
  assert.ok(vertex.includes('float pondA=sin(length((pondP-vec2(-.19,.08))*vec2(1.,1.25))*33.-uTime*2.4);'));
  assert.ok(vertex.includes('float pondB=sin(length((pondP-vec2(.25,-.18))*vec2(1.2,1.))*25.-uTime*1.75);'));
  assert.ok(vertex.includes('float pondBroadA=sin(length((pondP-vec2(-.19,.08))*vec2(1.,1.25))*12.-uTime*2.4);'));
  assert.ok(vertex.includes('float pondBroadB=sin(length((pondP-vec2(.25,-.18))*vec2(1.2,1.))*9.-uTime*1.75);'));
  for(const [letter,n,freq,speed] of [['A',1,12,2.4],['B',2,9,1.75]]){
    assert.ok(vertex.includes('pond'+letter+'=mix(pond'+letter+',pondBroad'+letter+',.35);'));
    assert.ok(frag.includes('float pondBroadCoordinate'+letter+'=r'+n+'*'+freq+'.-uTime*'+speed+';'));
    assert.ok(frag.includes('float pondBroadGlint'+letter+'=pow(max(sin(pondBroadCoordinate'+letter+'),0.),2.)'));
    assert.ok(frag.includes('*(1.-smoothstep(.35,1.15,fwidth(pondBroadCoordinate'+letter+')));'));
    assert.ok(frag.includes('wave'+n+'=max(wave'+n+',.35*pondBroadGlint'+letter+');'));
  }
  assert.ok(vertex.includes('float pondHold=1.-smoothstep(.66,.97,pondRadius);'));
  assert.ok(vertex.includes('p.z+=(.012*pondA+.007*pondB)*pondHold;'));
  assert.ok(frag.includes('float ripple=(wave1*.6+wave2*.4)*bank;'));
  assert.doesNotMatch(vertex+frag,/uStorm|uWeather|uGlobalCalm/);
});
const smooth=(a,b,x)=>{const q=Math.max(0,Math.min(1,(x-a)/(b-a)));return q*q*(3-2*q);};
const crest=(p,n)=>Math.max(Math.sin(p),0)**n;
const gain=(f,x,y,h)=>1-smooth(.35,1.15,Math.abs(f(x+h,y)-f(x,y))+Math.abs(f(x,y+h)-f(x,y)));
test('controlled pond footprints retain moving broad highlights and cap signed physical relief',()=>{
  const dist=[(x,y)=>Math.hypot(x+.19,(y-.08)*1.25),(x,y)=>Math.hypot((x-.25)*1.2,y+.18)];
  const terms=[[33,12,2.4],[25,9,1.75]];
  let samples=0,added=0,motion=0,peakRelief=0,coarse=0;
  const optics=(x,y,t,h)=>{
    const bank=1-smooth(.68,.95,Math.hypot(x,y));
    let original=0,broad=0;
    for(let i=0;i<2;i++){
      const [f,b,k]=terms[i],radius=dist[i](x,y),w=i===0?.6:.4;
      const fine=crest(f*radius-t*k,12)*gain((a,c)=>f*dist[i](a,c),x,y,h);
      const wide=.35*crest(b*radius-t*k,2)*gain((a,c)=>b*dist[i](a,c),x,y,h);
      original+=w*fine; broad+=w*Math.max(fine,wide);
    }
    return [original*bank,broad*bank];
  };
  for(let ix=-18;ix<=18;ix++)for(let iy=-18;iy<=18;iy++)for(const t of [0,.7,1.4,2.1,3.5,5.6]){
    const x=ix/18,y=iy/18,r=Math.hypot(x,y),hold=1-smooth(.66,.97,r);
    const signed=terms.map(([f,b,k],i)=>.65*Math.sin(f*dist[i](x,y)-t*k)+.35*Math.sin(b*dist[i](x,y)-t*k));
    const relief=(.012*signed[0]+.007*signed[1])*hold;
    assert.ok(Math.abs(relief)<=.0190000001);
    peakRelief=Math.max(peakRelief,Math.abs(relief));
    for(const h of [.001,.035,.25]){
      const [before,after]=optics(x,y,t,h);
      assert.ok(after>=before-1e-12&&after<=1+1e-12);
      // Signed displacement may be IEEE-754 -0 at the fixed rim; its magnitude must be exactly zero.
      if(r>=.97){assert.equal(Math.abs(relief),0);assert.equal(after,0);}
      if(h===.035){samples++;if(after>before+.01)added++;motion=Math.max(motion,Math.abs(after-optics(x,y,t+.37,h)[1]));}
      if(h===.25&&after<1e-12)coarse++;
    }
  }
  assert.ok(added>100);
  assert.ok(motion>.08);
  assert.ok(peakRelief>.008);
  assert.ok(coarse/samples>.95);
  console.log('JACKSON_AMBIENT_WAVE_CPU',JSON.stringify({samples,added,motion,peakRelief,coarse}));
});
