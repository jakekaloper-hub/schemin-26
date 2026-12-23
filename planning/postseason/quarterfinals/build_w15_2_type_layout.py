#!/usr/bin/env python3
"""Measure candidate integrated-lettering rectangles, not renderer output; no image creation."""
import json, hashlib, math, sys
from pathlib import Path
from collections import defaultdict
from PIL import ImageFont, __version__ as pillow_version, features
ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).resolve().parent
P=ROOT/'presentation-reset/staged/planning/postseason/quarterfinals'
A=P/'W15_2_ROUND_ONE_AUDIENCE_COPY_HIERARCHY_2026-12-20.proposal.json'
B=P/'W15_2_CINEMATIC_SHOT_AND_LAYOUT_REFINEMENT_2026-12-20.proposal.json'
a=json.loads(A.read_text()); b=json.loads(B.read_text()); shot={x['treatment_id']:x for x in b['treatments']}
F={
 'serif_heading':Path('/usr/share/fonts/truetype/artifacts/lora/Lora_700Bold.ttf'),
 'sans':Path('/usr/share/fonts/truetype/artifacts/ibm-plex-sans/IBMPlexSans_400Regular.ttf'),
 'sans_bold':Path('/usr/share/fonts/truetype/artifacts/ibm-plex-sans/IBMPlexSans_700Bold.ttf')}
margin=108; W=1080; H=1920; mobile=390/W
# Per-treatment planned natural clear spaces (not overlay panels). Each tuple is
# (ordered copy slots; x; y anchor; width; top/bottom; natural region; protection).
# bottom y refers to lower boundary, not baseline. No region includes an existing protected object.
S={}
def set_(ids, plans): 
 for id in ids.split(): S[id]=plans
ALL=None
set_('P001',[(ALL,108,170,864,'top','uninterrupted upper-middle bone/marine sky','keep distant civic flags, terrain silhouette and horizon wholly below copy')])
set_('P002',[(list(range(0,3)),108,155,480,'top','open sea-slate beside first detached relief','terrain relief held right of pocket'),(list(range(3,6)),492,650,480,'top','open sea-slate beside second detached relief','terrain relief held left of pocket'),(list(range(6,9)),108,1145,480,'top','open sea-slate beside third detached relief','terrain relief held right of pocket'),([9],108,1812,864,'bottom','naturally quiet base','bye only; not an additional arena or route')])
set_('P003',[([0],108,150,864,'top','clear upper-left storm-blue suite wall','keep champion silhouette and window clear'),([1],108,1812,864,'bottom','naturally shadowed floor/wall space below full silhouette and table','no lettering over champion, pawns, table or sword')])
set_('P004',[(ALL,108,1812,864,'bottom','quiet basalt/ecru wall and unoccupied lower apron beneath two balanced detached portraits','portraits same scale above; historical and voiced exchanges line-order below both')])
set_('P005',[(ALL,108,1812,864,'bottom','unoccupied central-base ecru wall/plinth shadow','hold flag, gear, bodies and hands above pocket')])
set_('P006',[(ALL,108,140,864,'top','raw stone wall above rests','resting stones and opponent silhouettes below with clear eyes and grips')])
set_('P007',[(ALL,108,160,864,'top','unoccupied dark-stone background channel','preserve both faces and separate props below, no face splitting')])
set_('P008',[(ALL,108,1812,660,'bottom','unoccupied lower-left ecru wall','keep props and panel preview right/above; no type over markers')])
set_('P009',[(ALL,108,140,864,'top','quiet upper stone background and panel-side negative space consolidated','storyboard three detached visual beats below copy, no panel damage hidden')])
set_('P010',[(ALL,108,130,864,'top','empty upper-center air/stone above both balanced bodies','keep all faces, both equal marks and flag below with no contender favored')])
set_('P011-W11 P011-W12',[(ALL,108,130,864,'top','empty upper pale stone field opposite hero silhouette','common parity reserve; both characters and all distinct props remain below')])
set_('P012-W11 P012-W12',[(ALL,108,1812,864,'bottom','open ecru lower arena floor, below portraits','same reserve across branches; certification band below voices; no graphic over character or motifs')])
set_('P013',[(ALL,108,1812,864,'bottom','open sea-slate and level stone foreground beneath equal detached full-body portraits','reserve upper visual field for both full bodies, hooves, three heads and identity motifs; use generous vertical camera framing')])
set_('P014',[(ALL,108,1812,864,'bottom','bare lower masonry beside secured equipment','gear/flag and both ready-room portraits clear above, maintain reader order')])
set_('P015',[(ALL,108,130,864,'top','quiet slate wall above level-court ring','never cover court, heads, grips or boundary')])
set_('P016',[(ALL,108,150,864,'top','unoccupied sea-stone void above heads','keep three heads, feet, shield and sheathed gem details clear below')])
set_('P017',[(ALL,108,1812,730,'bottom','quiet stone strip outside descending diagonal','avoid the cape arc, ribbon and torso silhouettes')])
set_('P018',[(ALL,108,1812,864,'bottom','shadowed limestone foreground parapet plane','ring marker line clear behind, silhouettes above not replaced by text')])
set_('P019',[(ALL,108,130,864,'top','central open sky above standoff','no type over staff silhouette, balanced bodies or feet')])
set_('P020-W5 P020-W6',[(ALL,108,1812,864,'bottom','left-to-right pale mineral wall/low slate apron beyond hero tableau','hold both characters, boundary and symbolic page/echo motifs entirely above; parity reserve')])
set_('P021-W5 P021-W6',[(ALL,108,1812,864,'bottom','pale coast-stone base','both acknowledgment portraits and safe markers remain above; matched reserve, certified strip after dialogue')])
set_('P022',[(ALL,108,1812,864,'bottom','quiet lower oyster plaster and dry forecourt under host and equally detached contenders','protection of host faces, contender shots and distant gilded door; no separate history cards')])
set_('P023',[(ALL,108,130,864,'top','empty upper salt plaster','comic feet-first facade shoes, faces, equal marker props, flag/horn below; not over entrance')])
set_('P024',[([0,1],108,145,864,'top','open upper plaster above hero kick','do not cross ball, expressions or isolated scenic door'),([2],108,1812,864,'bottom','clear foreground dry quay','flag remains identifiable and outside copy')])
set_('P025',[(ALL,108,1812,700,'bottom','unoccupied lower-left dry quay/plaster','both checkpoint marker feet and basin stay above/right')])
set_('P026',[([0,1],108,130,864,'top','open upper sea-plaster sky above rivalry frames','contender gazes and weapons clear below'),([2],508,1370,464,'top','separate still suite dark-wall pocket','separate protected suite silhouette; exact line does not imply live view'),([3],108,1812,864,'bottom','quiet lower coastal plaster, detached from suite','maintain reading order and separate environments')])
set_('P027',[(ALL,108,130,864,'top','open painted sky/washed plaster at board flank','castle, targeted board face and reaction bodies all below')])
set_('P028',[(ALL,108,130,864,'top','broad sky above last marker','clear door, marker and both figures fully below')])
set_('P029-W2 P029-W3',[(ALL,108,1812,864,'bottom','dry blank plaster beside and below comedy stage','keep target, pennant, plunger, faces, mascot and fixture clear; both branches reserve same geometry')])
set_('P030-W2 P030-W3',[(ALL,108,1812,864,'bottom','quiet plaster base beneath detached recognition, suite and departures','protected full character and prop silhouettes above; same reserve both branches')])
set_('P031',[(ALL,108,1812,864,'bottom','broad naturally quiet sandy deck/washed canvas foreground, muted winter light','frame pool LLC face and buoyancy, dog, five residents and bar/table clear above; no sky copy over faces')])
set_('P032',[(ALL,108,1812,864,'bottom','broad evening sand or unoccupied canvas foreground in orthogonal opening','reserve five resident and three conditional guest positions all clear above; actual identity/staging deferred; no unlabeled figures implying certified results')])

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def font(face, size): return ImageFont.truetype(str(F[face]),size=size)
def style(slot, treatment_id):
 r=slot['role']; 
 if r=='PUBLICATION_TITLE':return('serif_heading',108)
 if r in ['SIGNATURE_MOVE_NAME','LOCAL_CHAPTER_CUE']:return('serif_heading',78)
 if r in ['CHALLENGE_NAME']:return('sans_bold',56)
 if r=='PUBLICATION_MASTHEAD_COVER_ONLY':return('sans_bold',48)
 if r in ['PUBLIC_ROUND_LABEL_COVER_ONLY','SOURCE_HISTORICAL_SCORELINE']:return('sans',44)
 if r in ['CERTIFIABLE_VENUE_SEED_AND_TEAM_LABEL','CERTIFIABLE_TEAM_AND_SEED_LABEL','CERTIFIABLE_BYE_AND_TEAM_LABEL']:return('sans_bold',44)
 if r=='CERTIFIABLE_VENUE_NAME':return('sans_bold',48)
 return('sans',44 if treatment_id=='P032' else 48)

def wrap(s, face, size, width):
 f=font(face,size)
 # 4-px internal reserve accommodates metrics/kerning; actual glyph extents checked.
 cap=width-8
 lines=[]; row=''
 def bounds(t):
  x0,y0,x1,y1=f.getbbox(t)
  return x0,y0,x1,y1
 def fits(t):
  x0,y0,x1,y1=bounds(t)
  return max(f.getlength(t),x1)-min(x0,0)<=cap
 for word in s.split(' '):
  candidate=(row+' '+word) if row else word
  if row and not fits(candidate):
   lines.append(row); row=word
  else:row=candidate
  assert fits(row),f'{word} too long for {width}'
 if row:lines.append(row)
 assert ' '.join(lines)==s
 return dict(lines=lines,widths=[math.ceil(f.getlength(l)) for l in lines],boxes=[bounds(l) for l in lines],line_pitch=math.ceil(size*1.32),font_metrics_px=list(f.getmetrics()))
    
def dynamic_spec(t,width):
 fields=[x for x in t['deterministic_data_fields_preserved'] if x['type'] in ('W15_FINAL_SCORE_STRIP','THREE_CERTIFIED_ELIMINATED_TEAM_NAME_LABELS')]
 if not fields:return None
 field=fields[0]; typ=field['type']; size=44; face='sans'; pitch=math.ceil(size*1.32)
 if typ=='W15_FINAL_SCORE_STRIP':
  # Pure width stress test using widest digit advances; do not produce placeholder strings or select winner.
  f=font(face,size); names=['Seven Deadly Chins','Dr. Duckhook','D0nkey K0ng','Three Dreaded Snake','Red Leopards','Slob on my Dobb']
  maxname=max(f.getlength(n) for n in names)
  maxnum=max(f.getlength(str(n)) for n in range(10))*8+f.getlength('.')
  stress=math.ceil(maxname+maxnum+2*f.getlength(' '))
  # Budget both team lines with factual score, winner label and advance line; labels remain unset.
  return dict(type=typ,reserve_line_count=4,font_face=face,font_size_px=size,line_pitch_px=pitch,height_px=4*pitch+8,stress_width_px=stress,width_fit_for_budget=stress<=width-8,header_values=None,approved_dynamic_strings=None,actual_lock_status='HOLD_UNTIL_CERTIFIED_LOCK; RE-MEASURE EXACT LOCKED CONTENT; NO PLACEHOLDER PRINTING',reservation_is_not_actual_score_format_or_fact=True)
 names=['Seven Deadly Chins','Dr. Duckhook','D0nkey K0ng','Three Dreaded Snake','Red Leopards','Slob on my Dobb']; f=font(face,size); stress=math.ceil(max(f.getlength(n) for n in names))
 # one line per actual certified label, a separate natural reserve before final authored closing phrase; no selected names
 return dict(type=typ,reserve_line_count=3,font_face=face,font_size_px=size,line_pitch_px=pitch,height_px=3*pitch+8,stress_width_px=stress,width_fit_for_budget=stress<=width-8,approved_dynamic_strings=None,actual_lock_status='HOLD_UNTIL_ALL_THREE_FINAL_AND_ACTUAL_LABELS_MEASURED; NO PLACEHOLDER PRINTING',reservation_is_not_actual_identity_or_fact=True)

def measure_zone(t,params):
 ids,x,anchor,width,ag,region,protection=params; slots=t['exact_copy_slots_ordered']; ids=list(range(len(slots))) if ids is None else ids
 blocks=[]; h=0; gap=10 if t['treatment_id']=='P032' else 14
 dyn=dynamic_spec(t,width) if ids[-1]==len(slots)-1 else None
 for i in ids:
  if t['treatment_id']=='P032' and dyn and i==ids[-1]:
   # Preserve final authored closing phrase as the reading-order end; reserve nonprinting locked-name space first.
   dyn['y_offset_px']=h
   h+=dyn['height_px']+gap
  slot=slots[i]; face,size=style(slot,t['treatment_id']); m=wrap(slot['text'],face,size,width)
  height=len(m['lines'])*m['line_pitch']+8 # explicit internal geometry+glyph headroom
  blocks.append(dict(copy_slot_index=i,source_role=slot['role'],authoritative_text=slot['text'],font_face=face,font_size_px=size,font_size_390px_equivalent=round(size*mobile,2),line_pitch_px=m['line_pitch'],display_lines=m['lines'],measured_line_advances_px=m['widths'],font_metrics_px=m['font_metrics_px'],glyph_bounds_local_px=m['boxes'],block_h_px=height,y_offset_px=h))
  h+=height+gap
 h-=gap
 if dyn and 'y_offset_px' not in dyn:
  h+=gap
  dyn['y_offset_px']=h
  h+=dyn['height_px']
 return dict(copy_slot_indices=ids,x=x,width_px=width,anchor=anchor,anchor_alignment=ag,region=region,protected_staging=protection,blocks=blocks,measured_content_height_px=h,dynamic_reserve=dyn)

def finish_zone(z,padded_height=None):
 h=padded_height or z['measured_content_height_px']
 x=z.pop('x'); w=z['width_px']; y=z['anchor'] if z['anchor_alignment']=='top' else z['anchor']-h
 z['natural_clear_field_rect_xywh_px']=[x,y,w,h]
 z['measured_fit_within_native_108px_safe_area']=x>=margin and y>=margin and x+w<=W-margin and y+h<=H-margin
 z['actual_raster_occlusion_qa']='NOT_PERFORMED; ART_DIRECTOR_STAGES_PROTECTED_SILHOUETTES_OUTSIDE_FIELDS'
 for b in z['blocks']:
  b['block_rect_xywh_px']=[x,y+b['y_offset_px'],w,b['block_h_px']]
  f=font(b['font_face'],b['font_size_px'])
  b['all_line_measurements_fit']=all(v<=w-8 for v in b['measured_line_advances_px']) and all(max(x1-x0, x1)<=w-8 and y1-y0<=b['line_pitch_px'] for x0,y0,x1,y1 in b['glyph_bounds_local_px'])
 if z['dynamic_reserve']:
  d=z['dynamic_reserve']; d['reserve_rect_xywh_px']=[x,y+d['y_offset_px'],w,d['height_px']]
  assert d['width_fit_for_budget']
 return z
assert len(a['treatments'])==len(S)==38
ts=[]
for t in a['treatments']:
 id=t['treatment_id']; zones=[measure_zone(t,p) for p in S[id]]
 ts.append(dict(treatment_id=id,reader_slot=t['reader_slot_internal_only'],branch_guard=t['branch_guard'],source_density_risk=t['density_risk'],native_geometry=t['native_geometry'],hero_composition_source=shot[id]['hero_composition'],source_type_reserve=shot[id]['type_reserve'],zones=zones))
group=defaultdict(list)
for t in ts:group[t['reader_slot']].append(t)
# matched alternative branches use same pocket dimensions and placement, even when actual text shorter.
for slot,matches in group.items():
 for j in range(len(matches[0]['zones'])):
  h=max(t['zones'][j]['measured_content_height_px'] for t in matches)
  for t in matches:finish_zone(t['zones'][j],h)
for t in ts:
 id=t['treatment_id']; z=t['zones']; base=next(x for x in a['treatments'] if x['treatment_id']==id)
 assert [i for p in z for i in p['copy_slot_indices']]==list(range(len(base['exact_copy_slots_ordered'])))
 assert [b['authoritative_text'] for p in z for b in p['blocks']]==base['allowed_ordered_visible_strings_static']
 g=[p['natural_clear_field_rect_xywh_px'] for p in z]
 fit=all(p['measured_fit_within_native_108px_safe_area'] for p in z) and all(b['all_line_measurements_fit'] for p in z for b in p['blocks'])
 intersects=lambda r,s:r[0]<s[0]+s[2] and r[0]+r[2]>s[0] and r[1]<s[1]+s[3] and r[1]+r[3]>s[1]
 fit=fit and not any(intersects(r,s) for i,r in enumerate(g) for s in g[i+1:])
 top=min(r[1] for r in g); bottom=max(r[1]+r[3] for r in g)
 t['candidate_geometry_status']='MEASURED_FIT_NOT_RASTER_PASS' if fit else 'MEASURED_LAYOUT_REVIEW_REQUIRED'
 t['natural_clear_fields_area_pct_canvas']=round(sum(r[2]*r[3] for r in g)/W/H*100,1)
 t['render_authority']=False; t['actual_raster_mobile_qa']='NOT_PERFORMED'; t['actual_contrast_qa']='NOT_PERFORMED'
 t['remaining_preflight']='Hold actual composition, exact locked dynamic fields, OCR, mobile scale contrast, no occlusion, actual native artifact and specialist visual QA; no claim of approved font reproduction.'
 if not fit:print('FAIL',id,g,file=sys.stderr)
 print(id,t['candidate_geometry_status'],g,'quiet%',t['natural_clear_fields_area_pct_canvas'])
assert all(t['candidate_geometry_status']=='MEASURED_FIT_NOT_RASTER_PASS' for t in ts)
out={'schema':'schemin.w15.2.editorial.native_type_reserve.v1','status':'PROPOSED_PREPRODUCTION_MEASURED_GEOMETRY_ONLY','scope':'38 treatments and all 115 approved static strings; 32 reader slots','source_sha256':{A.name:sha(A),B.name:sha(B)},'measurement':{'method':'Pillow ImageFont.truetype FreeType getlength/getbbox/getmetrics, candidate exact wrap verified against source allowlists; actual raster not produced. No text paste or compositing authorized. Font files local measurement reference only; renderer reproduction unverified.','pillow_version':pillow_version,'raqm_supported':features.check_feature('raqm'),'font_files':{k:{'name':v.name,'sha256':sha(v)} for k,v in F.items()},'line_pitch':'ceil(1.32*font_px)','inner_wrap_allowance_px':8,'minimum_main_nominal_px':44,'mobile_preview':'390x693 approximate equal scale; displayed nominal px proportional to 390/1080; actual mobile legibility pending','contrast_requirement':'At least 4.5:1 local effective contrast for manuscript and important labels; actual art sample/contrast dependent','lettering_safe_margin_px':108,'native_dimensions_px':[1080,1920]},'render_rules':['Reserve actual naturally quiet field before generation. Rectangles are nonprinting geometric planning coordinates, never visible panels, borders, IDs, labels, folio numbers or a template pasted over artwork.','Render exactly approved strings and only their permitted verified dynamic additions. Line breaks preserve exact wording and sequence. No model-filled scores, names or unverified dynamic labels.','Match alternate branch reserve rectangles for parity. Protect original character geometry, story features, scene positions, locations, world authority, and weather/lighting progression.','For winter fog, avoid variable mist crossing letterforms or protected anatomy; choose quiet stable natural walls, sky or foreground. Adapt foreground ink to the approved material family only after actual local contrast sampling. Never fake contrast via bevel, heavy shadow, opaque plate or arbitrary gradient.','Keep actual hero silhouettes/props outside planned rectangles; on failure, recompose underlying shot, not resize or paste words. Tight 4-treatment spot-checks below remain independent art QA obligations.'],'spot_checks':{'P002':'Three internally matched scene relief/label pockets, alternating sides and vertical progression; fourth bye text only in base; preserve no invented geography or unequal portrait emphasis.','P013':'Dense 5-copy history scene requires broad quiet lower apron and full bodies upper field with four hooves and three heads legible; expand vertical camera framing if body space fails; do not remove words or poses.','P031':'Dense attributed five-voice resort sequence: upper field must clearly include both owner poses, all five canon residents, dog, LLC face and buoyancy. Large lower naturally quiet deck; no broadcast tech.','P032':'Dense conditional six-strings plus three label lines. Need all eight actual residents after certification and actual identity QA, generous upper field; hold if either measured locked labels or actual silhouettes cannot fit. No placeholder projected.'},'verification':{'candidate_geometry_all_fit':True,'treatments':len(ts),'unique_reader_slots':len(group),'static_strings':sum(len(p['blocks']) for t in ts for p in t['zones']),'paired_slot_rectangles_equal':all(all(m['zones'][j]['natural_clear_field_rect_xywh_px']==ms[0]['zones'][j]['natural_clear_field_rect_xywh_px'] for m in ms) for ms in group.values() for j in range(len(ms[0]['zones']))),'native_raster_generated':False,'actual_mobile_qa':False,'actual_render_authorized':False,'release_eligible':False},'treatments':ts}
(OUT/'W15_2_NATIVE_TYPE_RESERVES_2026-12-20.proposal.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
