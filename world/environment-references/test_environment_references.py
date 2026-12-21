#!/usr/bin/env python3
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"world"/"location-control-plane"/"compiler"))
from location_control_plane import compile_world_packet, resolve_environment_reference

GEN=ROOT/"world"/"environment-references"/"render_structural_plates.py"
spec=importlib.util.spec_from_file_location("render_structural_plates",GEN)
renderer=importlib.util.module_from_spec(spec)
assert spec.loader
spec.loader.exec_module(renderer)

class EnvironmentReferencePhase3Tests(unittest.TestCase):
    def load(self,path):
        return json.loads((ROOT/path).read_text())

    def test_all_23_have_structural_reference(self):
        reg=self.load("world/location-control-plane/registries/LOCATION_REFERENCE_REGISTRY.json")
        self.assertEqual(len(reg["locations"]),23)
        self.assertTrue(all(x.get("structural_reference_status")=="APPROVED_STRUCTURAL_REFERENCE" for x in reg["locations"]))
        self.assertTrue(all(len(x.get("approved_structural_reference_uris",[]))==1 for x in reg["locations"]))

    def test_all_structural_reference_files_exist(self):
        reg=self.load("world/location-control-plane/registries/LOCATION_REFERENCE_REGISTRY.json")
        for row in reg["locations"]:
            for uri in row["approved_structural_reference_uris"]:
                self.assertTrue((ROOT/uri).is_file(),uri)

    def test_no_false_cinematic_approval(self):
        reg=self.load("world/location-control-plane/registries/LOCATION_REFERENCE_REGISTRY.json")
        self.assertTrue(all(x.get("cinematic_reference_status")=="MISSING_APPROVED_CINEMATIC_REFERENCE" for x in reg["locations"]))
        self.assertTrue(all(x.get("approved_cinematic_reference_uris",[])==[] for x in reg["locations"]))

    def test_structural_packet_ready(self):
        p=compile_world_packet("LOC-COUNTRY-CLUB-JACKSON",["CHAR-ZACH-WILSON"],"VISUAL",reference_requirement="STRUCTURAL")
        self.assertEqual(p["status"],"READY_FOR_RENDER")
        self.assertEqual(p["reference_tier_satisfied"],"STRUCTURAL")

    def test_cinematic_packet_blocks(self):
        p=compile_world_packet("LOC-COUNTRY-CLUB-JACKSON",["CHAR-ZACH-WILSON"],"VISUAL",reference_requirement="CINEMATIC")
        self.assertEqual(p["status"],"HUMAN_REVIEW_REQUIRED")
        self.assertIn("MISSING_APPROVED_CINEMATIC_REFERENCE",p["review_blockers"])

    def test_backward_visual_required_means_cinematic(self):
        p=compile_world_packet("LOC-COUNTRY-CLUB-JACKSON",["CHAR-ZACH-WILSON"],"VISUAL",require_visual_reference=True)
        self.assertEqual(p["status"],"HUMAN_REVIEW_REQUIRED")
        self.assertIn("MISSING_APPROVED_CINEMATIC_REFERENCE",p["review_blockers"])

    def test_reference_resolver(self):
        r=resolve_environment_reference("LOC-MUD-DOGS-SWAMP")
        self.assertEqual(r["status"],"CURRENT_ENVIRONMENT_REFERENCE_RESOLVED")
        self.assertEqual(r["reference"]["structural_reference_status"],"APPROVED_STRUCTURAL_REFERENCE")

    def test_structural_plates_are_deterministic(self):
        locs=self.load("world/data/locations.json")["locations"]
        zones={x["id"]:x for x in self.load("world/data/physical_zones.json")["regions"]}
        state=self.load("world/data/current_world_state.json")
        for loc in locs:
            expected=renderer.render(loc,zones[loc["physical_zone_id"]],state)
            actual=(ROOT/f"world/environment-references/plates/{loc['id']}/STRUCTURAL_PLATE.svg").read_text()
            self.assertEqual(actual,expected,loc["id"])

    def test_candidate_store_unchanged(self):
        path=ROOT/"world/data/atlas_location_candidates.json"
        before=path.read_bytes()
        candidates=json.loads(before)["candidates"]
        ids=[row["id"] for row in candidates]
        self.assertEqual(len(ids),len(set(ids)))
        rhino="CAND-W13-TDS-RHINOS-HOLD"
        self.assertEqual(len([cid for cid in ids if cid != rhino]),48)
        if rhino in ids:
            row=next(row for row in candidates if row["id"]==rhino)
            self.assertEqual(row["lifecycle_status"],"FUTURE_UNLOCK_CANDIDATE")
            self.assertIn("memo-os/week-13/preproduction/W13_C_SCENE_REVISION_RHINOS_HOLD_20261205.md",row["source_provenance"])
        for loc in self.load("world/data/locations.json")["locations"]:
            self.assertEqual(resolve_environment_reference(loc["id"])["status"],"CURRENT_ENVIRONMENT_REFERENCE_RESOLVED")
        self.assertEqual(path.read_bytes(),before)

if __name__=="__main__":
    unittest.main(verbosity=2)
