#!/usr/bin/env python3
"""Read the existing ESPN Data Gateway. No roster/owner IDs or account payloads exported.
The output is an observation, not a signed evidence lock, and cannot release pages."""
import json
import math
import hashlib
from datetime import datetime, timezone
from pathlib import Path
import sys
GATEWAY=Path(__file__).resolve().parents[2]/"data-gateway"
sys.path.insert(0,str(GATEWAY))
import refresh_espn_snapshot as gateway

def require(x,msg):
    if not x: raise ValueError(msg)

def project(data):
    require(str(data.get("id"))=="1417621" and data.get("seasonId")==2026,"Wrong league or season")
    st=data["status"]; rules=data["settings"]["scheduleSettings"]
    require(rules.get("matchupPeriodCount")==14 and rules.get("playoffTeamCount")==7 and rules.get("playoffReseed") is False and rules.get("playoffMatchupPeriodLength")==1,"Playoff format drift")
    teams=data["teams"]; require({t["id"] for t in teams}==set(range(1,13)) and len(teams)==12,"Unexpected team set")
    current=st.get("currentMatchupPeriod"); latest=st.get("latestScoringPeriod")
    require(type(current) is int and type(latest) is int,"Missing source period")
    matches=[]
    for r in data["schedule"]:
        a=r.get("home") or {}; b=r.get("away") or {}
        require(type(r.get("id")) is int and type(r.get("matchupPeriodId")) is int,"Missing fixture ID/period")
        matches.append({"fixture_id":str(r["id"]),"week":r["matchupPeriodId"],"home_id":str(a["teamId"]) if a.get("teamId") is not None else None,"away_id":str(b["teamId"]) if b.get("teamId") is not None else None,"home_points":a.get("totalPoints"),"away_points":b.get("totalPoints"),"winner_code":r.get("winner")})
    require(len({r["fixture_id"] for r in matches})==len(matches),"Duplicate provider fixture")
    seeds=[{"team_id":str(t["id"]),"seed":t.get("playoffSeed")} for t in teams]
    out={"league_id":"1417621","season":2026,"current_matchup_period":current,"latest_scoring_period":latest,"final_scoring_period":st.get("finalScoringPeriod"),"schedule_rows":len(matches),"regular_weeks":14,"playoff_count":7,"reseed":False,"team_count":12,"qualification":None,"rounds":[],"holds":[]}
    # Do not expose projected seeds or future opponents in a pre-lock observation.
    if current<=14 or latest<=14:
        out["holds"].append("WEEK_14_NOT_COMPLETE")
        return out
    reg=[r for r in matches if 1<=r["week"]<=14]
    for week in range(1,15):
        rs=[r for r in reg if r["week"]==week]
        require(len(rs)==6 and {x for r in rs for x in [r["home_id"],r["away_id"]]}=={str(i) for i in range(1,13)},"Incomplete regular-season schedule")
        require(all(r["winner_code"] in {"HOME","AWAY","TIE"} for r in rs),"Regular season result unresolved")
    entrants=sorted([x for x in seeds if type(x["seed"]) is int and 1<=x["seed"]<=7],key=lambda x:x["seed"])
    require([e["seed"] for e in entrants]==list(range(1,8)),"Missing unique provider playoff seeds")
    bye=entrants[0]["team_id"]; eligible={e["team_id"] for e in entrants[1:]}
    # Filter by actual participants in the surviving championship field, not consolation fixtures.
    for week,round_name,count in [(15,"QF",3),(16,"SF",2),(17,"FINAL",1)]:
        rs=[r for r in matches if r["week"]==week and r["home_id"] in eligible and r["away_id"] in eligible]
        if len(rs)!=count or {x for r in rs for x in (r["home_id"],r["away_id"])}!=eligible:
            out["holds"].append(round_name+"_OFFICIAL_PAIRING_UNAVAILABLE")
            break
        if week==15:
            byes=[r for r in matches if r["week"]==15 and {r["home_id"],r["away_id"]}=={bye,None}]
            if len(byes)!=1:
                out["holds"].append("FIRST_SEED_BYE_NOT_CORROBORATED")
                break
            out["qualification"]={"season":2026,"league_id":"1417621","qualification_locked":True,"reseed":False,"entrants":entrants}
        result=[]
        # A winner code alone is not final while its scoring week is active.
        if latest>week and (current>week or week==17):
            for r in rs:
                if r["winner_code"] not in {"HOME","AWAY"}: continue
                hp,ap=r["home_points"],r["away_points"]
                if not all(type(x) in (int,float) and math.isfinite(x) for x in (hp,ap)): continue
                winner=r["home_id"] if r["winner_code"]=="HOME" else r["away_id"]
                if hp!=ap and winner!=(r["home_id"] if hp>ap else r["away_id"]): continue
                # Tied provider winner needs separately verified league tie-break rule.
                if hp==ap: continue
                result.append({"fixture_id":r["fixture_id"],"home_id":r["home_id"],"away_id":r["away_id"],"home_points":hp,"away_points":ap,"winner_id":winner,"certified_candidate":True,"tie_break_evidence":None})
        out["rounds"].append({"round":round_name,"week":week,"pairings":[{k:r[k] for k in ("fixture_id","home_id","away_id")} for r in rs],"result_candidates":result,"result_closed_candidate":len(result)==count})
        if len(result)!=count:
            out["holds"].append(round_name+"_RESULT_LOCK_UNAVAILABLE")
            break
        eligible={r["winner_id"] for r in result}
        if week==15: eligible.add(bye)
    return out

def capture():
    data,validation=gateway.fetch_once()
    projection=project(data)
    captured=datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00","Z")
    return {"schema":"schemin.postseason.gateway_observation.v1","source":"DIRECT_ESPN_VIA_EXISTING_DATA_GATEWAY","captured_at":captured,"observation":projection,"validation":{"team_count":validation["team_count"]},"raw_payload_sha256":hashlib.sha256(json.dumps(data,sort_keys=True,separators=(",",":")).encode()).hexdigest(),"signed_evidence":False,"release":False}
if __name__=="__main__":
    print(json.dumps(capture(),sort_keys=True))
