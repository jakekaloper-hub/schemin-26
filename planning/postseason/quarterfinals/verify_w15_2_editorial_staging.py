#!/usr/bin/env python3
"""Build/verify additive nonphysical editorial staging overlay; can run from a checkout.
No repository writes (only --out explicit path) and no renderer/API operations.
"""
import argparse, collections, copy, hashlib, json
from pathlib import Path

Q = "planning/postseason/quarterfinals/"
HEAD = "93ac57b3ba9736e549cf9788bf895ea6c34898d8"
FILES = {
    "authority": (Q+"W15_2_MEMO_W15_209_CANDIDATE_STAGING_AND_ROUTE_INTENTS_2026-12-18.proposal.json","15b17cecb275b25abbb42b8b56ba85ae30c5ee25"),
    "dossier": (Q+"W15_2_PHASE_06_SCOPED_AUTHORITY_DOSSIER_2026-12-18.proposal.json","581390760d7147fa6003ca59254ecff6d27ed4e6"),
    "contracts": (Q+"W15_2_PHASE_06_CONTINUATION_COMPILED_PAGE_CONTRACTS.proposal.json","ad77a8f83e1ac73f76c7082240e9810c2dd9a084"),
    "intents": (Q+"W15_2_PHASE_06_CONTINUATION_COMPILED_GENERATION_INTENT_PACKETS.proposal.json","176e306debe6f598df7e779fb6124bb0084ca5ab"),
}
ROLE_USE = {
    "PUBLIC": "Detached public-only spectator/report/record/architectural framing. Never imply contestant admittance to public result court.",
    "CONTESTANT": "Protected contestant-only vignette; dry or level contained framing by venue; no continuous ingress, public shortcut, crowd or staff-route traversal.",
    "OFFICIAL": "Isolated neutral-official station or marker insert; no credential transfer, real command, operating mechanisms or contestant crossing.",
    "SERVICE": "Separate staff-only recovery/rescue or architectural insert; no contender treatment/arrival, public route, operational rescue or medical-access claim.",
    "CONTENDER": "Detached champion suite nonphysical reaction or public report, no direct sightline, technology, communication, authority or admission claim.",
    "GUEST": "Static detached guest shelter background only, no individual access, occupancy claim or estate.",
    "POST_ELIMINATION": "Hold scene inhabitants and release/reception except schematic separated setting notes; exactly three certified unique losers plus authorized escort required; no continuous route or actual arrival until then.",
}
ADD = {
 "P012-W11": ("CAND-POST-IRON-QUARRY::STONE_FLOOR","CAND-POST-IRON-QUARRY::STONE_MARSHAL_PLATFORM"),
 "P012-W12": ("CAND-POST-IRON-QUARRY::STONE_FLOOR","CAND-POST-IRON-QUARRY::STONE_MARSHAL_PLATFORM"),
 "P021-W5": ("CAND-POST-SALTWIND::LEE_COURT","CAND-POST-SALTWIND::WIND_MARKERS"),
 "P021-W6": ("CAND-POST-SALTWIND::LEE_COURT","CAND-POST-SALTWIND::WIND_MARKERS"),
}
RESULT_IDS = set(ADD)|{"P020-W5","P020-W6","P030-W2","P030-W3"}
CHECKS=0
def ck(value, reason):
    global CHECKS
    CHECKS+=1
    if not value: raise AssertionError(reason)
def blob(b): return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def read(path,sha,roots):
    data=next((r/path for r in roots if (r/path).is_file()),None)
    ck(data is not None, "missing "+path)
    b=data.read_bytes()
    ck(blob(b)==sha, "blob mismatch "+path)
    return json.loads(b)
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--repo-root",type=Path,default=Path("."))
    ap.add_argument("--supplemental-source-root",type=Path)
    ap.add_argument("--out",type=Path)
    args=ap.parse_args()
    roots=[args.repo_root]+([args.supplemental_source_root] if args.supplemental_source_root else [])
    a,d,c,i=(read(*FILES[k],roots) for k in FILES)
    ar=a["owner_editorial_decision"]
    ck(ar["status"]=="AUTHORIZED_REVERSIBLE_NONPHYSICAL_CREATIVE_STAGING_ONLY","wrong authorization")
    ck(ar["approved_scope"].startswith("Use established arena candidate features and separate entrance/reaction shots"),"scope")
    for field in ["actual_geometry_approval","actual_role_admission","actual_world_tech_ratified","travel_authorized","render_eligible","canon_promotion"]:
        ck(a[field] is False,"no actual authority: "+field)
    for field in ["active_location_id","active_route_id","actual_results"]: ck(a[field] is None,field)
    for field in ["actual_approval_receipts","world_writes","live_site_updates"]: ck(a[field]==[],field)
    ck(a["actual_renderer_jobs"]==0,"renderer jobs")
    for intent in a["proposed_ingress_intents"]+a["proposed_escorted_result_intents"]:
        for field in ["authorized","reverse_authorized"]: ck(intent[field] is False,"route hold "+field)
        for field in ["active_route_id","active_location_id","actual_alignment","measured_geometry"]: ck(intent[field] is None,"route hold "+field)
    ck(a["world_tech_boundary"]["route_042"]["authorized"] is False,"042 held")
    ck(i["active_generation_queue"]==[],"queue must be empty")
    ck(d["actual_outcomes"] is None,"no result")
    rows={x["treatment_id"]:x for x in d["per_treatment"]}
    cs={x["treatment_id"]:x for x in c["folios"]}
    intents={x["treatment_id"]:x for x in i["records"]}
    ck(set(rows)==set(cs)==set(intents) and len(rows)==38,"exact treatment universe")
    catalog={}
    for t in rows.values():
      for f in t["features"]:
        if f["handle"] in catalog: ck(catalog[f["handle"]]==f,"inconsistent duplicate feature")
        catalog[f["handle"]]=f
    ck(len(catalog)==44,"exact feature universe")
    # Verify three layers/role on exact arena source (nonarena sources validated in prior adapter).
    for s in a["source_refs"]:
        if not s["path"].endswith(".architecture.proposal.json"): continue
        arch=read(s["path"],s["git_blob_sha"],roots)
        for af in arch["features"]:
            f=catalog.get(af["handle"])
            if f:
              ck(f["role"]==af["access"],"source-specific role")
              ck(f["source_blob"]==s["git_blob_sha"],"source-specific blob")
              for layer in ["physical","civilization","memory"]: ck(f["layers"][layer]==af[layer],"source layer exact")
    def shot(feature,source_binding=True,detail=None):
        role=feature["role"]
        ck(role in ROLE_USE,"role recognized")
        ck(set(feature["layers"])=={"physical","civilization","memory"} and all(feature["layers"].values()),"all layers")
        ck(feature["active_location_id"] is None and feature["travel_authorized"] is False and feature["render_eligible"] is False and feature["approval_receipt"] is None,"feature access held")
        return {"handle":feature["handle"],"role":role,"source":feature["source"],"source_blob":feature["source_blob"],"layers":feature["layers"],"source_matrix_member_for_treatment":source_binding,"staging_permission":"AUTHORIZED_REVERSIBLE_EDITORIAL_FRAMING_ONLY","editorial_constraint":detail or ROLE_USE[role],"physical_access_authorized":False,"render_authorized":False}
    all_treatments=[]; counts=collections.Counter(); raw=0; supplements=0
    for tid,contract in cs.items():
      prior=rows[tid]; intent=intents[tid]
      encounter=contract["encounter"]
      existing=encounter["source_feature_handles"]+encounter["secondary_candidate_feature_handles"]
      raw+=len(existing)
      hs=[f["handle"] for f in prior["features"]]
      ck(list(dict.fromkeys(existing))==hs==intent["candidate_feature_handles"],"source matrix exact "+tid)
      ck(intent["world_location_id"] is None and encounter["active_location_id"] is None,"active LOC "+tid)
      ck(not intent["render_authorized"] and not intent["render_submitted"] and not intent["release_eligible"] and intent["artifact_receipt"]["asset_id"] is None and intent["artifact_receipt"]["content_hash"] is None and not intent["artifact_receipt"]["release_eligible"],"intent hold "+tid)
      ck(not contract["ready_for_render"] and contract["actual_artifact"] is None,"contract hold "+tid)
      ss=[shot(f) for f in prior["features"]]
      for f in prior["features"]: counts[f["role"]]+=1
      extra=[]
      if tid in ADD:
         for h in ADD[tid]:
            ck(h in catalog and h not in hs,"supplement must reference existing validated scope, not source-matrix mutation")
            f=catalog[h]
            detail=("Detached conditional contender recognition/gear-retrieval vignette ONLY in protected contestant court, no official hand physically entering or winner crossing to public gallery. Neutral official is a separate station inset; no depiction until final fact lock and later render authorization." if f["role"]=="CONTESTANT" else "Separate neutral official ruling/hand-gesture vignette only in existing official station; no touching contestant across role boundaries or authority claim, no route or operational equipment.")
            extra.append(shot(f,False,detail)); supplements+=1
      if tid in RESULT_IDS:
          roles={v["role"] for v in ss+extra}
          ck({"PUBLIC","CONTESTANT"}<=roles,"result stage splits roles "+tid)
          ck(any(v["role"]=="PUBLIC" and any(k in v["handle"] for k in ("RESULT_COURT","RESULT_LOGGIA")) for v in ss),"public result board "+tid)
          if tid in ADD: ck({"OFFICIAL","SERVICE"}<=roles,"corrected split "+tid)
          guidance="Use unrelated conditional editorial panels: public notice board and crowd only; protected contestant recognition in contestant venue; neutral official gesture separate (if no bound station, use locationless symbolic graphic, not a new site). Staff recovery only detached/staff-only. No competitor or official admission at public result surface, no touching across zones, no shared route, no literal on-site claim. No names/outcomes before certified result."
      elif tid=="P014":
          guidance="Detached mirrored ready rooms and isolated wind marker station; gates are exterior static visual markers only. No continuous entrance, stairs/cliff traversal, invented route, forced jumps, or actual body-fit proof."
      elif tid=="P031":
          guidance="Five fixed residents in conceptual poolside composition, public tavern/terrace/watch-room paper report or abstract non-diegetic windows. Guest cabana is background-only. No electronic screens, feed, powered facility, certified score/odds, or actual resort access."
      elif tid=="P032":
          guidance="Unpopulated release/reception conceptual framing only before all finals; no contender arrivals, route 042, escort, outcome or travel assertion before certification and independent authorization."
      elif tid in ("P001","P002"):
          guidance="Nongeographic editorial cover/opening statement; no feature access or actual LOC claim."
      else:
          guidance="Use each feature solely in its source-role framing. Separate all mixed-role and different-venue inserts; no inference of physical access, body crossing, technology, geometry, or actual admission."
      all_treatments.append({"treatment_id":tid,"venue":prior["venue"],"source_feature_handles":hs,"authorized_source_matrix_editorial_components":ss,"guarded_additive_editorial_references":extra,"direction":guidance,"result_state":"OUTCOME_UNKNOWN" if tid in RESULT_IDS or tid=="P032" else "OUTCOME_NEUTRAL","actual_active_location_id":None,"actual_route_id":None,"actual_access":False,"actual_renderer_authorized":False,"actual_artifact":None})
    ck(raw==92,"raw source placements")
    ck(sum(counts.values())==90 and len(catalog)==44,"dedup placements")
    ck(dict(counts)==d["candidate_context_validation"]["role_counts"],"role counts")
    ck(sum(v for k,v in counts.items() if k!="PUBLIC")==63,"nonpublic placements")
    ck(supplements==8,"four corrected treatments, two references each")
    ck(len(all_treatments)==38,"overlay coverage")
    overlay={"schema":"schemin.week15.2.editorial_role_staging_overlay.proposal.v1","reviewed_commit":HEAD,"scope":"Actual authorized bounded nonphysical editorial workflow, not renderer access, physical travel, site safety, actual geography or World/Tech. Role-specific staging applies only to detached conceptual planning; supplemental references for four result treatments already validated elsewhere and do not modify the immutable 90-placement matrix. A future renderer must incorporate this overlay or recompile and revalidate per-intent before rendering.","authority_sources":[{"path":p,"git_blob_sha":s} for p,s in FILES.values()],"source_matrix_unchanged":True,"coverage":{"treatments":38,"raw_source_placements":raw,"deduplicated_source_placements":90,"unique_feature_handles":44,"role_counts":dict(counts),"public":27,"restricted_or_nonpublic":63,"corrected_treatments":sorted(ADD),"guarded_additive_editorial_references":supplements},"treatments":all_treatments,"holding_conditions":{"physical_ingress_intents":2,"physical_escorted_result_intents":3,"route042":False,"actual_role_admission":False,"actual_geometry_approval":False,"world_tech_ratified":False,"actual_renderer_jobs":0,"render_authorized":False,"actual_fact_lock":False,"active_loc":None,"active_route":None,"actual_results":None,"promote_canon":False,"release":False,"world_writes":[],"live_site_updates":[]},"independent_check_count":CHECKS}
    # Test consumable overlay instead of only generating it. Reject role swaps,
    # a dropped treatment, source-matrix mutation, an unapproved supplement,
    # or any advertised physical access / renderer authorization.
    def verify_overlay(o):
        assert o["source_matrix_unchanged"] and o["coverage"]["treatments"]==38
        assert set(x["treatment_id"] for x in o["treatments"])==set(rows) and len(o["treatments"])==38
        assert all(o["holding_conditions"][k] is False for k in
                   ("actual_role_admission","actual_geometry_approval","world_tech_ratified",
                    "render_authorized","actual_fact_lock","promote_canon","release","route042"))
        for row in o["treatments"]:
            tid=row["treatment_id"]
            originals=row["authorized_source_matrix_editorial_components"]
            extra=row["guarded_additive_editorial_references"]
            assert row["source_feature_handles"]==[f["handle"] for f in rows[tid]["features"]]==[f["handle"] for f in originals]
            assert [f["handle"] for f in extra]==list(ADD.get(tid,()))
            assert all(f["source_matrix_member_for_treatment"] is True for f in originals)
            assert all(f["source_matrix_member_for_treatment"] is False for f in extra)
            for f in originals+extra:
                source=catalog[f["handle"]]
                assert f["role"]==source["role"] and f["source_blob"]==source["source_blob"] and f["layers"]==source["layers"]
                assert f["staging_permission"]=="AUTHORIZED_REVERSIBLE_EDITORIAL_FRAMING_ONLY"
                assert f["physical_access_authorized"] is False and f["render_authorized"] is False
            assert row["actual_active_location_id"] is None and row["actual_route_id"] is None
            assert row["actual_access"] is False and row["actual_renderer_authorized"] is False and row["actual_artifact"] is None
    verify_overlay(overlay); ck(True,"overlay verifies")
    def negative(label,mutate):
        tampered=copy.deepcopy(overlay); mutate(tampered)
        try: verify_overlay(tampered)
        except (AssertionError,KeyError): ck(True,"rejected "+label)
        else: ck(False,"accepted invalid "+label)
    negative("missing treatment",lambda o:o["treatments"].pop())
    negative("physical role admission",lambda o:o["holding_conditions"].update(actual_role_admission=True))
    negative("render authorization",lambda o:o["treatments"][2].update(actual_renderer_authorized=True))
    negative("role swap",lambda o:o["treatments"][2]["authorized_source_matrix_editorial_components"][0].update(role="PUBLIC"))
    negative("wrong supplement",lambda o:next(x for x in o["treatments"] if x["treatment_id"]=="P012-W11")["guarded_additive_editorial_references"][0].update(handle="BYE_HOUSE::OBSERVATION_ROOM"))
    negative("source matrix expansion",lambda o:next(x for x in o["treatments"] if x["treatment_id"]=="P012-W11")["source_feature_handles"].append("CAND-POST-IRON-QUARRY::STONE_FLOOR"))
    overlay["independent_check_count"]=CHECKS
    overlay["negative_tests_rejected"]=6
    if args.out: args.out.write_text(json.dumps(overlay,indent=2)+"\n")
    print(json.dumps({"assertions_passed":CHECKS,"assertions_total":CHECKS,**overlay["coverage"],"actual_renderer_authorizations":0},indent=2))
if __name__=="__main__": main()
