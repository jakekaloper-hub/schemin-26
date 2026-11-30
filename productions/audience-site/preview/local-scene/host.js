// Optional private build. The inspector uses the same module and scene as the observer.
{
 const inspector = document.querySelector('#inspector');
 const panel = document.createElement('details');
 panel.innerHTML = '<summary>Review local scene files</summary><p>Choose one SPZ, one GLB and one MP3 for this place. Files stay on this device.</p><label>Scene files <input type="file" multiple accept=".spz,.glb,.mp3"></label><p role="status" aria-live="polite"></p><audio controls hidden></audio><button type="button" hidden>Remove local scene</button>';
 panel.id = 'localSceneReview';
 inspector.append(panel);
 const picker = panel.querySelector('input');
 const status = panel.querySelector('[role=status]');
 const audio = panel.querySelector('audio');
 const remove = panel.querySelector('button');
 audio.style.maxWidth = '100%';
 let current, sequence = 0, library;
 function clearCandidate(){
  ++sequence;
  current?.dispose();
  current = undefined;
  audio.pause(); audio.removeAttribute('src'); audio.load(); audio.hidden = true;
  remove.hidden = true;
 }
 remove.onclick = () => { clearCandidate(); status.textContent = 'Local scene removed.'; };
 const map = document.createElement('script');
 map.type = 'importmap';
 map.textContent = JSON.stringify({imports:{three:moduleURL,'three/addons/':new URL('./local-scene/three/examples/jsm/',document.baseURI).href}});
 document.head.append(map);
 picker.onchange = async () => {
  const files = Array.from(picker.files);
  picker.value = '';
  if (!files.length) return;
  const siteId = selected?.id;
  const view = renderer?.localReviewSite?.(siteId);
  if (!view) { status.textContent = 'This scene requires the WebGL2 observer.'; return; }
  const ticket = ++sequence;
  status.textContent = 'Reading local scene…';
  try {
   library ??= import('./local-scene/review.mjs').catch(error => {library = undefined; throw error;});
   const pending = await (await library).prepareScene(files, view, innerWidth < 700);
   if (ticket !== sequence || selected?.id !== siteId) {pending.dispose(); return;}
   try { pending.attach(); } catch(error){pending.dispose(); throw error;}
   clearCandidate();
   current = pending; audio.src = pending.audioURL; audio.hidden = false; remove.hidden = false;
   status.textContent = pending.summary + ' at ' + selected.name + '.';
   panel.dataset.location = siteId;
  } catch(error) {
   if (ticket === sequence) status.textContent = 'Import failed. ' + error.message + (current ? ' The previous scene is still loaded.' : '');
  }
 };
 window.addEventListener('pagehide',e => {if(!e.persisted)clearCandidate();});
}
