"""Week 13 adapter for the existing Memo OS page commission, not a new authority.
Compiles the reviewed source proposals without rendering or manufacturing approvals.
"""
from pathlib import Path
import copy
import hashlib
import json
import re

PRE = "memo-os/week-13/preproduction/"
REGISTER = PRE + "W13_NUMBERED_FOLIO_REVIEW_REGISTER_20261208.json"
INDEX = PRE + "shot-packets/W13_MULTI_SHOT_FOLIO_ASSEMBLY_INDEX_AND_AUDIT_20261208.json"
REFS = PRE + "W13_REFERENCE_ATLAS_PREFLIGHT_V1.json"
SELECTED = PRE + "W13_RESULT_SELECTED_ISSUE_PACKET_20261208.json"
PREVIEW = PRE + "W13_P36_WEEK14_GOTW_PREVIEW_PACKET_20261208.json"
ROUTE = PRE + "W13_CANONICAL_BULLPEN_ROUTE_20261208.json"
SEEDS = PRE + "W13_ESPN_SEED_ROWS_FOR_FOLIO_20261208.json"
FACTS = PRE + "W13_FINAL_DATA_RANKINGS_AND_PLAYOFF_EVIDENCE_20261208.json"
FFHUB = PRE + "W13_FFHUB_CHROME_SCENARIO_CAPTURE_20261208.json"
STORY = "memo-os/week-13/publication-readiness/WEEK_13_STORY_AUTHORITY_REGISTER.json"
CANVAS = [1080,1920]
SUPPORT = {
  1: ("cover", "Post-result Western aftermath: victorious Red upright, defeated Chili recovering by his displaced sign and counter; distinct third-person view, not P10 ground POV", [36,212,1008,1120], [56,1348,968,402], None),
  2: ("opening", "Art-led mainland orientation; reuse verified scene motifs, no new geography", [36,200,1008,1000], None, [56,1220,968,530]),
  3: ("scoreboard", "Six exact final result rows; no narrative body or new illustration", None, [56,230,968,1510], None),
  30: ("sports", "Dominant player metric and distinct starter/bench/waiver context", None, [56,230,968,930], [56,1180,968,570]),
  31: ("rankings", "Six separate approved same-issue portrait slots paired with exact rank rows", None, [56,230,968,1200], [56,1450,968,300]),
  32: ("rankings", "Six separate approved same-issue portrait slots paired with exact rank rows", None, [56,230,968,1200], [56,1450,968,300]),
  33: ("book_ledger", "Owner-reported final ledger and bettor standings; no new odds", None, [56,230,968,1260], [56,1510,968,240]),
  34: ("book_farewell", "Restrained separate Book closure scene; no private owner quotation in public packet", [36,200,1008,1100], None, [56,1320,968,430]),
  35: ("state", "ESPN seed and record vs FFHub estimates, clearly distinct", None, [56,230,968,1152], [56,1402,968,348]),
  36: ("preview", "Existing foothill two-character preview; no Week 14 winner", [36,200,1008,735], [56,1190,968,550], [56,950,968,220]),
  37: ("closing", "Restrained closing motif; no new travel or playoff outcome", [36,200,1008,950], None, [56,1170,968,580]),
}
def canonical(o):
    return json.dumps(o,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()
def digest(o):
    return hashlib.sha256(o if isinstance(o,bytes) else canonical(o)).hexdigest()
def blob(b):
    return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def read(root,path):
    root=Path(root).resolve(); p=(root/path).resolve()
    if root not in p.parents: raise ValueError("unsafe source path")
    return p.read_bytes()
def obj(root,path):
    return json.loads(read(root,path))
def must(v,msg):
    if not v: raise ValueError(msg)
def source(root,path,expected=None):
    b=read(root,path); h=blob(b)
    must(expected is None or expected==h,"stale source "+path)
    return {"path":path,"blob":h},json.loads(b)
def rect_ok(r):
    return len(r)==4 and all(type(n) is int for n in r) and r[0]>=0 and r[1]>=0 and r[2]>0 and r[3]>0 and r[0]+r[2]<=1080 and r[1]+r[3]<=1920
def overlaps(a,b):
    return a[0]<b[0]+b[2] and a[0]+a[2]>b[0] and a[1]<b[1]+b[3] and a[1]+a[3]>b[1]
def check_regions(regions):
    must(all(rect_ok(r) for r in regions),"invalid geometry")
    must(not any(overlaps(a,b) for i,a in enumerate(regions) for b in regions[i+1:]),"overlapping geometry")
def support_layout(n, zones, p, data, preview, assemblies, book):
    """Existing folio design packet zones; explicit asset and data-slot ownership."""
    assets=[]; cells=[]; region=zones.get("data")
    def add_asset(key, rect, subject, dependencies, cast, mode):
        assets.append({"asset_id":p["folio_id"]+"-"+key,"rect":rect,"subject":subject,"source_dependencies":dependencies,"character_ids":cast,"mode":mode,"acceptance":"PENDING_ACTUAL_ASSET_QA","generator_text":"No generated lettering or factual data"})
    def rows(items, rect, fields):
        x,y,w,h=rect; step=h//len(items)
        for i,item in enumerate(items):cells.append({"row":i+1,"rect":[x,y+i*step,w,step],"fields":fields,"value":item})
    def existing_panel(pid):
        _,f,shots,_,_=assemblies[pid]
        return {"folio_id":pid,"panel_ids":[x["panel_id"] for x in f["panels"]],"rule":"Use only accepted source panels; no automatic crop or identity substitution"}
    if n==1:
        add_asset("ART",zones["art"],"Cinematic recap aftermath: Red stands in restrained victory and turns toward the road while Chili props himself up by the fallen sign and spilled lunch. Third-person low oblique street angle, strong late sun, dust and intact sheltered stable; no new encounter or conquest.",[existing_panel("W13-P08"),existing_panel("W13-P09"),existing_panel("W13-P10")],p["cast"],"NEW_COMMISSION_AFTER_AUTHORITY")
        # Source panels describe composition/continuity, not a requirement to have finished PNGs.
        assets[-1]["source_dependencies"]=[{**x,"rule":"Use source shot contracts and established aftermath continuity as visual direction; do not require already rendered later folios or copy their pixels."} for x in assets[-1]["source_dependencies"]]
        cells.extend([{"rect":r,"fields":[k],"value":data["cover_text"][k]} for k,r in (("title",[56,1348,968,96]),("deck",[56,1450,968,48]),("final",[56,1504,968,70]),("turn",[56,1580,968,48]),("issue_hook_1",[56,1634,968,52]),("issue_hook_2",[56,1692,968,52]))])
    elif n==2:add_asset("MOTIFS",zones["art"],"Mainland narrative orientation from approved Western, archive, foothill and swamp visual motifs",[existing_panel(x) for x in ("W13-P04","W13-P11","W13-P23","W13-P28")],[],"ACCEPTED_PANEL_COMPOSITE_OR_APPROVED_ART")
    elif n==3:rows(data["module_data"],region,["winner","winning_score","opponent","opponent_score"])
    elif n==30:
        d=data["module_data"]; rows([{"metric":k,"value":v} for k,v in d.items()],region,["metric","value"])
    elif n in (31,32):
        x,y,w,h=region;step=h//6
        for i,(cid,row) in enumerate(zip(p["cast"],data["module_data"])):
            # Candidate accepted-source panels, not yet-approved portrait crops.
            candidates=[]
            for pid,(_,f,shots,_,_) in assemblies.items():
                for shot in shots:
                    if cid in shot["cast"]: candidates.append({"folio_id":pid,"shot_id":shot["shot_id"],"panel_id":shot["visual_asset_spec"]["selected_panel"]})
            must(bool(candidates),"missing portrait source "+cid)
            add_asset("PORTRAIT-"+str(i+1),[x,y+i*step,176,step-10],"Approved portrait of "+cid,candidates,[cid],"REUSE_ACCEPTED_CHARACTER_PORTRAIT_ONLY")
            cells.append({"row":i+1,"rect":[x+190,y+i*step,w-190,step-10],"fields":["rank","team","record","movement","reason"],"value":row})
    elif n==33:
        d=data["module_data"]; x,y,w,h=region; gap=20; hw=(w-gap)//2; top=260
        cells.append({"row":0,"rect":[x,y,w,top],"fields":["reported_total_stakes","reported_house_week_net","reported_house_record","final_house_balance"],"value":{k:d[k] for k in ("reported_total_stakes","reported_house_week_net","reported_house_record","final_house_balance")}})
        rows(d["final_gambler_standings"],[x,y+top+12,hw,h-top-12],["name","season_net"])
        rows(d["house_ledger"],[x+hw+gap,y+top+12,hw,h-top-12],["period","house_net"])
    elif n==34:add_asset("BOOK-CLOSURE",zones["art"],"Restrained final farewell to Pittsy's Book; private owner statement excluded",[book],p["cast"],"OWNER_APPROVED_BOOK_ASSET_OR_NEW_COMMISSION_AFTER_AUTHORITY")
    elif n==35:
        odds={r["team"]:r["qualify_pct"] for r in data["module_data"]["ffhub_baseline"]}; rows([{**r,"ffhub_qualify_pct":odds[r["team"]]} for r in data["official_espn_seeds"]],region,["seed","team","wins","losses","ffhub_qualify_pct"])
    elif n==36:
        add_asset("PREVIEW",zones["art"],preview["art_direction"]["camera"],[{"path":PREVIEW,"venue":"LOC-SLOB-FOOTHILL-CAMP"}],p["cast"],"NEW_COMMISSION_AFTER_AUTHORITY")
        rows([{"visitor":a,"home":b,"highlight":i==preview["highlight_fixture_index"]} for i,(a,b) in enumerate(preview["fixtures"])],region,["visitor","home","highlight"])
    elif n==37:add_asset("CLOSING-MOTIFS",zones["art"],"Closing echoes: record, sign, tree, chair and quiet water",[existing_panel(x) for x in ("W13-P15","W13-P10","W13-P19","W13-P23","W13-P29")],[],"ACCEPTED_PANEL_COMPOSITE_OR_APPROVED_ART")
    check_regions([a["rect"] for a in assets]+[c["rect"] for c in cells]);return {"assets":assets,"data_cells":cells}

def compile_issue(root):
    rs,reg=source(root,REGISTER); ix,index=source(root,INDEX); rf,refs=source(root,REFS); se,selected=source(root,SELECTED); pv,preview=source(root,PREVIEW)
    rt,route=source(root,ROUTE); sd,seeds=source(root,SEEDS); ft,facts=source(root,FACTS); ff,ffhub=source(root,FFHUB)
    must(seeds["native_sha256"]==facts["native_normalized_payload_sha256"] and [x["seed"] for x in seeds["rows"]]==list(range(1,13)),"seed source invalid")
    must(not index["errors"],"assembly audit unresolved")
    pages=reg["pages"]; must([p["folio_id"] for p in pages]==[f"W13-P{i:02d}" for i in range(1,38)],"folio order")
    chars={c["character_id"]:c for c in refs["characters"]}; must(len(chars)==12,"character matrix count")
    assemblies={}; all_shots=set(); all_panels=set()
    for entry in index["packets"]:
        # Paths derive from the known issue scope; index is not permitted to open arbitrary files.
        path=PRE+"shot-packets/W13_"+entry["feature"]+"_MULTI_SHOT_FOLIO_ASSEMBLY_20261208.json"
        must(entry["feature"] in "GCADEB" and entry["path"]==path,"unknown assembly path")
        bind,d=source(root,path,entry["blob"]); shots={s["shot_id"]:s for s in d["shot_assets"]}
        must(len(shots)==15 and not all_shots.intersection(shots),"shot collision")
        all_shots.update(shots)
        for f in d["folios"]:
            pid=f["page_id"]; must(pid not in assemblies,"duplicate assembly")
            panels=f["panels"]; ids=[x["panel_id"] for x in panels]
            must(len(ids)==len(set(ids)) and not all_panels.intersection(ids),"panel collision")
            all_panels.update(ids)
            must([x["read_order"] for x in panels]==list(range(1,len(panels)+1)),"panel reading order")
            must(sum(x["role"]=="DOMINANT_STORY_FRAME" for x in panels)==1,"missing primary")
            for x in panels:
                shot=shots[x["shot_id"]]; spec=shot["visual_asset_spec"]
                must(shot["folio_id"]==pid and not shot["requires_explicit_folio_variation"],"invalid selected shot")
                must(spec["selected_panel"]==x["panel_id"] and spec["planned_panel_rect_xywh"]==x["panel_rect_xywh"],"shot slot mismatch")
            check_regions([f["header"]["rect"],* [x["panel_rect_xywh"] for x in panels],f["copy"]["rect"],f["footer"]["rect"],*([f["data"]["rect"]] if f["data"] else [])])
            assemblies[pid]=(bind,f,[shots[x["shot_id"]] for x in panels],[s for s in shots.values() if s["folio_id"]==pid and not s["visual_asset_spec"]["selected_panel"]],d["specialist_enforcement"])
    must(len(assemblies)==26 and len(all_shots)==90 and len(all_panels)==68,"assembly totals")
    out=[]
    for p in pages:
        pid=p["folio_id"]; n=int(pid[-2:]); copy_text=p["copy"]
        must(len(copy_text.split())==p["copy_word_count"]<=p["copy_budget"],"copy budget "+pid)
        copy_hash=digest(copy_text.encode())
        if p.get("copy_revision_sha256"):must(copy_hash==p["copy_revision_sha256"],"copy hash "+pid)
        cast=p["cast"]; must(all(c in chars for c in cast),"unknown cast "+pid)
        refs_out=[{"character_id":c,"manifest":chars[c]["reference_manifest"],"expected_sha256":chars[c]["registered_historical_primary"]["expected_sha256"],"source_filename":chars[c]["registered_historical_primary"]["filename"],"approved_presentation":chars[c]["approved_presentation"],"provider_mount":False} for c in cast]
        data={"football_strip":p.get("football_evidence_strip"),"score_overlay":p.get("score_overlay"),"module_data":p.get("deterministic_data")}
        if n==35: data["official_espn_seeds"]=seeds["rows"]
        if pid in assemblies:
            binding,f,shots,alternates,lenses=assemblies[pid]
            must(f["copy"]["text"]==copy_text and f["copy"]["sha256"]==copy_hash,"assembly copy "+pid)
            must((f["data"] or {}).get("football_strip")==data["football_strip"] and (f["data"] or {}).get("score_overlay")==data["score_overlay"],"assembly data "+pid)
            must(set(f["actual_panel_cast"])<=set(cast),"unapproved panel cast "+pid)
            editorial=copy.deepcopy(f["editorial_intent"]); plan={"canvas":CANVAS,"header":f["header"],"panels":f["panels"],"copy":f["copy"],"data":f["data"],"footer":f["footer"],"pattern":f["layout_pattern"],"type_target_px":{"body":36,"leading":44,"data":32}}
            visual=f["image_tells"]; mode="STORY_SCENE"; job=f["layout_rationale"]; venue=p["venue"]
            shots_out=shots; alternates_out=alternates; lens_tests=lenses
            bindings=[rs,ix,rf,se,ft,rt,binding]
        else:
            kind,visual,art_rect,data_rect,copy_rect=SUPPORT[n]; mode="DETERMINISTIC_ONLY" if n==3 else "EDITORIAL_COMPOSITION"
            venue=p["venue"]
            if n==1: venue="CAND-W13-CHILI-WESTERN-VILLAGE"
            if n==34: venue="LOC-PITTSYS-BOOK"
            if n==36:must(preview["fixtures"]==p["deterministic_data"]["fixtures"] and preview["highlight_fixture_index"]==3,"preview fixtures")
            if n==3:must(copy_text=="" and len(data["module_data"])==6,"scoreboard must have six rows, no narrative")
            if n in (31,32):must(len(cast)==len(data["module_data"])==6,"ranking rows")
            zones={"canvas":CANVAS,"header":[36,40,1008,144],"art":art_rect,"data":data_rect,"copy":copy_rect,"footer":[36,1800,1008,84]}
            # Cover title is inside the header, not a separate overlapping body zone.
            if n==1:
                zones["header"]=[36,40,1008,160]
                zones["copy"]=None
                results={x[0]:x for x in pages[2]["deterministic_data"]}
                red=results["Red Leopards"]; slob=results["Slob on my Dobb"]; snake=results["Three Dreaded Snake"]
                must(red==["Red Leopards",144.72,"The Chili Cheesers",125.70] and slob[1]==205.18 and snake[1]==149.21 and snake[3]==89.72,"cover result sources")
                must(pages[8]["football_evidence_strip"]=="Monday: Red 114.92, Chili 125.70. Charbonnet +29.80; Red finishes 144.72.","cover Monday source")
                must(sum(x["wins"]==6 and x["losses"]==7 for x in seeds["rows"])==3,"cover playoff stakes")
                book=pages[32]["deterministic_data"];must(book["final_house_balance"]==-78.41,"cover Book source")
                data["cover_text"]={"masthead":"SCHEMIN’ ’26","recap":"WEEK 13 RECAP","title":copy_text,"deck":"Three teams at 6–7. One Sunday left.","final":"RED LEOPARDS 144.72  |  CHILI CHEESERS 125.70","turn":"CHARBONNET 29.80 • RED TAKES SEVENTH","issue_hook_1":"SLOB 205.18 • FIFTH STRAIGHT WIN","issue_hook_2":"SNAKE WINS THE REMATCH • PITTSY’S BOOK CLOSED"}
            check_regions([v for k,v in zones.items() if k!="canvas" and v is not None])
            plan={"pattern":kind,"zones":zones,"exact_copy":copy_text,"copy_budget":p["copy_budget"],"type_target_px":{"body":36,"leading":44,"data":32},"source_rule":p.get("additional_instruction"),"rank_portrait_source":"Same-issue accepted portraits, no new identity source; approval pending" if n in (31,32) else None,"preview_source":preview if n==36 else None}
            plan["support_asset_and_data_slots"]=support_layout(n,zones,p,data,preview,assemblies,reg["book_source"])
            editorial={"manuscript":copy_text if copy_text else "Six final Week 13 results; deterministic scoreboard only.","commissioned_copy":copy_text,"producer":"Memo OS production assembly candidate","expected_beats":p["expected_beats"],"manuscript_review":None,"raster_review":None}
            shots_out=[];alternates_out=[];lens_tests=[];job=p.get("camera_and_composition") or visual;bindings=[rs,rf,se,ft,rt]+([pv] if n==36 else [])+([sd,ff] if n==35 else [])+([{"kind":"owner_submitted_book_settlement",**reg["book_source"]}] if n in (33,34) else [])
        if n==1:
            job="High-energy editorial recap: low third-person 35mm oblique from the street, both characters visible, fallen sign and spilled lunch in foreground, settling dust backlit by low sun, Red on foot upright and Chili recovering. Dark Horse remains separately sheltered; no generic pregame standoff. Large masthead, exact title and deterministic sports cover lines; no full standings table."
            plan["source_rule"]="Aftermath only; distinct from mandatory P10 defeated-Chili POV. No mounted Red, no fresh duel, no cheering crowd, no extra canon."
            plan["cover_masthead"]={"text":data["cover_text"]["masthead"],"recap":data["cover_text"]["recap"],"rect":zones["header"],"type_target_px":{"masthead":76,"recap":40}}
            plan["cover_type_target_px"]={"title":65,"deck":38,"final":34,"turn":32,"hooks":30}
            editorial["manuscript"]="Completed Week 13 recap: Red won after the Monday reversal; Chili retains his home; both remain 6–7. Slob wins a fifth straight, Snake wins rematch, Pittsy's Book closes permanently. One regular-season game remains."
            editorial["expected_beats"]={"reader_job":"Completed issue promise; aftermath and verified result, not pregame confrontation","protected_choice":"Red upright, Chili recovering; sign/lunch aftermath; no conquest; independent recap camera distinct from P10","cover_text":data["cover_text"],"whole_issue_hook":"Final regular-season Sunday and three 6–7 teams; Slob and Snake wins, Book closure"}
            bindings=bindings+[sd,{"kind":"owner_submitted_book_settlement",**reg["book_source"]},assemblies["W13-P10"][0]]
            p={**p,"expected_beats":editorial["expected_beats"],"foreground":"Fallen sign, discarded lunch wrapper, Chili recovering and Red standing on foot","midground":"Counter and dust-filled Western street; no new violence","background":"Sheltered stable, existing ridge and low sun","lighting":"Backlit late sun, strong cinematic contrast and settling dust; same established Western geography"}
        # Final editorial correction pass; preserve the earlier source commission and explicitly bind adaptations.
        if n==5:
            old=copy_text; must("Twelve games later" in old,"P05 temporal source changed")
            copy_text=old.replace("Twelve games later", "After twelve games", 1); copy_hash=digest(copy_text.encode())
            plan["copy"]={**plan["copy"],"text":copy_text,"sha256":copy_hash,"words":len(copy_text.split())}
            editorial["commissioned_copy"]=copy_text
            editorial["copy_adaptation"]={"prior_copy_sha256":digest(old.encode()),"reason":"Entering Week 13, twelve season games played, not twelve games since Week 2. Preserve dialogue and stakes.","status":"PROPOSED_REVIEW_REQUIRED"}
            plan["panels"]=[{**x,"source_copy_anchor":copy_hash} for x in plan["panels"]]
        if n in (11,15):
            old_entry={"week":2,"winner":"D0nkey K0ng","winning_score":165.78,"opponent":"Three Dreaded Snake","opponent_score":95.87}
            rows=[old_entry]
            if n==15: rows.append({"week":13,"winner":"Three Dreaded Snake","winning_score":149.21,"opponent":"D0nkey K0ng","opponent_score":89.72})
            slot=next(x for x in plan["panels"] if x["shot_id"]==("SHOT-W13-C-02" if n==11 else "SHOT-W13-C-14"))
            x,y,w,h=slot["panel_rect_xywh"]
            data["deterministic_panel_text"]={"panel_id":slot["panel_id"],"rect":[x+48,y+36,w-96,h-72],"rows":rows,"type_target_px":34,"rule":"Unlettered ledger art; typeset exact score entries separately; retain September entry; no new invented text."}
            plan["deterministic_panel_text"]=data["deterministic_panel_text"]
            editorial["expected_beats"]={**editorial["expected_beats"],"ledger_text":"Preserve verified September result"+(" beside confirmed Week 13 result" if n==15 else "")}
        if n==29:
            caption=p["result_conditioned_reader_job"].removeprefix("Separate original caption: ")
            must(caption=="Mud Dogs took the rematch as well as the helm. The Jedi demanded another run.","P29 owner caption changed")
            data["result_caption"]=caption
            plan["copy"]={**plan["copy"],"rect":[56,1302,968,188]}
            plan["data"]={**plan["data"],"rect":[56,1502,968,260],"result_caption":caption,"subregions":{"score":[56,1502,968,72],"football_strip":[56,1580,968,62],"result_caption":[56,1648,968,114]},"caption_type_px":36,"caption_leading_px":44}
            check_regions([plan["header"]["rect"],*[x["panel_rect_xywh"] for x in plan["panels"]],plan["copy"]["rect"],plan["footer"]["rect"],*plan["data"]["subregions"].values()])
            editorial["expected_beats"]={**editorial["expected_beats"],"exact_result_caption":caption}
        must(editorial["commissioned_copy"]==copy_text and editorial["manuscript_review"] is None and editorial["raster_review"] is None,"unexpected review claim "+pid)
        intent_hash=digest(editorial["expected_beats"]); editorial["content_mode"]=mode
        semantic={"page_role":p["job_id"],"visual_job":visual,"prose_job":copy_text or "No narrative copy; deterministic scoreboard","data_job":"Exact source fields; no generated league text" if any(v is not None for v in data.values()) else "No separate league data","transition_job":str(p["previous_folio"])+" → "+pid+" → "+str(p["next_folio"])}
        immutable={"page_id":pid,"page_number":n,"production_week":13,"candidate_id":p["job_id"],"page_content_mode":mode,"page_function":p["job_id"],"narrative_purpose":p["expected_beats"]["reader_job"],"story_beat":p["expected_beats"],"fact_dependencies":bindings,"character_ids":cast,"character_authority_refs":[x["manifest"] for x in refs_out],"exact_reference_assets":refs_out,"world_state_ref":p.get("continuity_in"),"venue_ref":venue,"geography_ref":venue,"composition":job,"foreground":p.get("foreground") or visual,"midground":p.get("midground") or "Source-bound panel or layout content","background":p.get("background") or "Existing venue or neutral editorial matte","text_hierarchy":plan,"headline":p["title"],"copy_fields":{"body":copy_text,"body_sha256":copy_hash},"deterministic_data_fields":data,"visual_objects":shots_out,"alternate_shot_assets":alternates_out,"specialist_enforcement":lens_tests,"negative_constraints":["No new canon or invented league data; no unauthorized reference substitution"],"drift_risks":p["blockers"],"rejection_conditions":p["required_qa"],"mobile_readability_requirements":{"width_px":390,"no_type_shrink":True,"exact_native_canvas":CANVAS,"actual_review_pending":True},"previous_page":p["previous_folio"],"next_page":p["next_folio"],"story_authority_id":pid,"story_authority_hash":digest({"semantic":semantic,"plan":plan,"data":data,"copy":copy_hash,"intent":intent_hash}),"story_authority_receipt":STORY,"story_page_role":semantic["page_role"],"visual_job":semantic["visual_job"],"prose_job":semantic["prose_job"],"data_job":semantic["data_job"],"transition_job":semantic["transition_job"],"folio_assembly":plan,"output_format":"PNG","output_width_px":1080,"output_height_px":1920,"output_aspect_ratio":"9:16","editorial_input":{"manuscript_sha256":digest(editorial["manuscript"].encode()),"copy_sha256":copy_hash,"intent_sha256":intent_hash,"data_sha256":digest(data)}}
        if "CHAR-PHILLIP-PITTS" in cast:immutable["character_continuity"]={"CHAR-PHILLIP-PITTS":{"source":"Current approved character presentation and source-bound scene locks","state":"Exactly three golden serpent heads on one imperial body; no unauthorized redesign"}}
        scene={"scene_id":pid,"beat_id":p["job_id"],"narrative_objective":p["expected_beats"]["reader_job"],"intensity":"grounded","scene_type":"environment" if not cast else "dialogue","character_intentions":[{"character_id":c,"source_role":p["expected_beats"]["reader_job"]} for c in cast],"blocking":{"positions":visual,"eyelines":"Use selected panel contracts; no invented cast","action_axis":job,"physical_contact":"Only source-selected non-graphic staging","silhouette":"Source identity locks; actual raster review required"},"camera":{"position":job,"shot_scale":"Source-selected panel camera and composition","motivated_light":p.get("lighting") or "Source-specific editorial treatment","decisive_instant":visual,"focal_hierarchy":p["expected_beats"]["reader_job"]},"costume_state":{r["character_id"]:r["approved_presentation"]["visual_assertions"] for r in refs_out},"environment":{"atlas_location":venue or "Editorial composition; no new Atlas location","foreground":immutable["foreground"],"midground":immutable["midground"],"background":immutable["background"],"visible_landmarks":"Source-bound scene or editorial layout"},"continuity":{"entering_state":p.get("continuity_in") or "Current source-bound issue","exiting_state":p.get("continuity_out") or "No new world state","forbidden_mutations":immutable["negative_constraints"]},"typography_safe":True,"reference_receipts":[],"director_route":route,"story_first":{"verified_week_event":p["expected_beats"]["reader_job"],"source_receipt":ft["path"],"causal_action":job,"visible_consequence":visual,"atlas_dependency":venue or "Editorial-only composition","character_relationship":", ".join(cast) or "No characters depicted","camera_decisive_instant":visual,"non_reusable_league_detail":copy_text or "Exact six final Week 13 score rows","independent_editorial_review":"PENDING; no approval claim","visual_grammar":"source_bound_multi_shot" if mode=="STORY_SCENE" else "editorial_composition","most_principals_acting":mode=="STORY_SCENE","atlas_necessary":mode=="STORY_SCENE","independent_editorial_verdict":"HOLD","source_fact_classification":"VERIFIED_FACT"}}
        if n in (33,34):
            scene["story_first"]["source_fact_classification"]="COMMISSIONER_SUPPLIED_FACT"
            scene["story_first"]["source_receipt"]="Owner-submitted Book settlement, Git blob "+reg["book_source"]["blob"]
        seal=digest({"immutable":immutable,"scene":scene})
        out.append({**immutable,"commission_binding_sha256":seal,"editorial_intent":editorial,"status":"PLANNED","story_authority_state":"HOLD","render_eligible":False,"page_lock":False,"remaining_blockers":p["blockers"],"scene_direction":scene})
    return {"status":"COMPILED_REVIEW_INPUTS_NOT_RENDER_AUTHORITY","source_blobs":[rs,ix,rf,se,pv,rt,sd,ft,ff],"totals":{"folios":37,"matchup_folios":26,"support_folios":11,"selected_panels":68,"shot_assets":90,"render_authorized":0},"packets":out}
def is_week13(p):
    return p.get("production_week")==13 or any(isinstance(p.get(k),str) and p[k].startswith("W13-") for k in ("page_id","candidate_id"))
def verify_binding(root,packet):
    try:
        expected=next(p for p in compile_issue(root)["packets"] if p["page_id"]==packet.get("page_id"))
        fields=set(expected)-{"editorial_intent","status","story_authority_state","render_eligible","page_lock","remaining_blockers","scene_direction"}
        # Reference mount receipts are additive; expected identity fields must still match.
        fields.remove("exact_reference_assets")
        if any(packet.get(k)!=expected[k] for k in fields):return ["commission fields differ from canonical assembly"]
        supplied=packet.get("exact_reference_assets",[])
        if len(supplied)!=len(expected["exact_reference_assets"]):return ["reference count differs"]
        for a,b in zip(supplied,expected["exact_reference_assets"]):
            if any(a.get(k)!=v for k,v in b.items() if k!="provider_mount"):return ["reference identity differs"]
        actual_scene=copy.deepcopy(packet.get("scene_direction")); expected_scene=copy.deepcopy(expected["scene_direction"])
        if not isinstance(actual_scene,dict):return ["scene direction missing"]
        for sc in (actual_scene,expected_scene):
            sc.pop("reference_receipts",None)
            sc.get("story_first",{}).pop("independent_editorial_review",None)
            sc.get("story_first",{}).pop("independent_editorial_verdict",None)
        if actual_scene!=expected_scene:return ["scene direction differs from source-bound commission"]
        e=packet.get("editorial_intent",{})
        if any(e.get(k)!=v for k,v in expected["editorial_intent"].items() if k not in ("manuscript_review","raster_review")):return ["editorial source differs"]
        return []
    except (OSError,KeyError,ValueError,TypeError,StopIteration,AttributeError) as exc:
        return ["commission unavailable or invalid: "+str(exc)]
def verify_final_asset(packet, selected_png):
    from native_png_contract import validate_png_bytes, NativePNGError
    try:
        if not isinstance(selected_png,bytes):return ["actual selected PNG bytes required"]
        validate_png_bytes(selected_png)
    except (NativePNGError,ValueError,TypeError) as exc:return [str(exc)]
    a=packet.get("asset_manifest")
    if not isinstance(a,dict):return ["renderer-addressable final asset manifest missing"]
    errors=[]
    if a.get("page_id")!=packet.get("page_id") or a.get("issue_id")!="memo.2026.week-13":errors.append("final asset identity mismatch")
    if a.get("content_hash")!=digest(selected_png):errors.append("final asset content hash mismatch")
    if a.get("dimensions")!=CANVAS or a.get("mime_type")!="image/png":errors.append("final asset geometry or MIME mismatch")
    if a.get("commission_binding_sha256")!=packet.get("commission_binding_sha256"):errors.append("final asset commission mismatch")
    for k in ("asset_id","generation_intent_id","storage_location","created_at","generator","world_packet"):
        if not isinstance(a.get(k),str) or not a[k].strip():errors.append("missing asset manifest "+k)
    if a.get("inspection_status")!="PASS" or a.get("release_eligible") is not True:errors.append("final asset inspection/release acceptance missing")
    if not isinstance(a.get("reference_assets"),list) or not isinstance(a.get("character_packets"),list):errors.append("final reference lineage missing")
    else:
        required={r["character_id"]:r["expected_sha256"] for r in packet.get("exact_reference_assets",[])}
        actual={r.get("character_id"):r.get("expected_sha256") for r in a["reference_assets"] if isinstance(r,dict)}
        character_ids={r.get("character_id") for r in a["character_packets"] if isinstance(r,dict)}
        if actual!=required or character_ids!=set(required):errors.append("final character reference lineage mismatch")
    expected=[x["panel_id"] for x in packet["folio_assembly"].get("panels",[])]
    expected += [x["asset_id"] for x in packet["folio_assembly"].get("support_asset_and_data_slots",{}).get("assets",[])]
    rows=a.get("component_assets")
    if not isinstance(rows,list) or any(not isinstance(r,dict) for r in rows):return errors+["component asset receipts missing"]
    if [r.get("slot_id") for r in rows]!=expected:errors.append("selected component order or coverage mismatch")
    for r in rows:
        if not re.fullmatch(r"[0-9a-f]{64}",str(r.get("content_hash",""))) or not r.get("storage_location") or r.get("inspection_status")!="PASS":errors.append("component asset evidence incomplete")
    return errors

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser();p.add_argument("--root",type=Path,default=Path(__file__).resolve().parents[1]);p.add_argument("--output",type=Path)
    a=p.parse_args();d=compile_issue(a.root)
    if a.output:a.output.write_text(json.dumps(d,indent=2,ensure_ascii=False)+"\n")
    print(json.dumps(d["totals"]))
