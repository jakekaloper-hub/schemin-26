/** Hit-test a visible control before sending a real CDP touch sequence. */
export async function tapVisibleControl(cdp,evaluate,selector){
 const point=await evaluate(`(()=>{
  const n=document.querySelector(${JSON.stringify(selector)});
  if(!n||n.hidden||n.disabled)throw Error('MISSING_TOUCH_CONTROL');
  n.scrollIntoView({block:'nearest',inline:'nearest',behavior:'instant'});
  const r=n.getBoundingClientRect();
  const left=Math.max(0,r.left),right=Math.min(innerWidth,r.right);
  const top=Math.max(0,r.top),bottom=Math.min(innerHeight,r.bottom);
  if(right<=left||bottom<=top)throw Error('OFFSCREEN_TOUCH_CONTROL');
  const x=(left+right)/2,y=(top+bottom)/2,hit=document.elementFromPoint(x,y);
  if(!hit||!n.contains(hit))throw Error('OCCLUDED_TOUCH_CONTROL');
  return {x,y};
 })()`);
 if(!point||!Number.isFinite(point.x)||!Number.isFinite(point.y))throw Error('INVALID_TOUCH_POINT');
 await cdp('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[point]});
 await cdp('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
}
