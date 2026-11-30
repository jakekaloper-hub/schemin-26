"""Check Week 12's current pre-Fact Lock composition handoff. Does not authorize rendering."""
import argparse
import hashlib
from html.parser import HTMLParser
import json
from math import prod
from pathlib import Path
import shutil
import sys
import tempfile


WEEK = Path(__file__).resolve().parents[2]
MANUSCRIPT = "W12_FOUNDER_ALIGNED_MANUSCRIPT_CONTINUITY_2026-11-28.json"
REGISTER = "W12_PROVISIONAL_PAGE_PACKET_REGISTER_2026-11-25.json"
PLAN = "W12_FOUNDER_PRODUCTION_EXECUTION_PLAN_2026-11-25.json"
MATCHUP_HTML = "W12_MOBILE_STORYBOARD_2026-11-30.html"
SUPPORT_HTML = "W12_SUPPORT_MOBILE_STORYBOARD_2026-11-30.html"


class Inconsistent(ValueError):
    pass


def require(condition, label):
    if not condition:
        raise Inconsistent(label)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def json_file(path):
    return json.loads(path.read_bytes())


def normalized(text):
    return " ".join(text.split())


class FolioBoard(HTMLParser):
    """Read the displayed branch copy, shot order and actual SVG lettering by folio."""
    def __init__(self, path):
        super().__init__()
        self.pages = {}
        self.options = {}
        self.inside_option = False
        self.page = self.branch = self.shot = None
        self.reader = self.letter = False
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "article" and "id" in attrs:
            self.page = attrs["id"]
            require(self.page not in self.pages, f"{self.page} repeated in board")
            self.pages[self.page] = {}
        elif self.page and tag == "details" and "alt-picker" in attrs.get("class", "").split():
            self.inside_option = True
            self.options[self.page] = {"open": "open" in attrs, "text": []}
        elif self.page and tag == "div" and "data-v" in attrs:
            self.branch = attrs["data-v"]
            require(self.branch not in self.pages[self.page], f"{self.page} duplicate branch")
            self.pages[self.page][self.branch] = {"reader": [], "figures": {}}
        elif self.page and self.branch:
            recorded = self.pages[self.page][self.branch]
            if tag == "figure":
                self.shot = attrs["data-shot"]
                require(self.shot not in recorded["figures"], f"{self.page} duplicate shot")
                recorded["figures"][self.shot] = []
            elif tag == "text" and self.shot:
                self.letter = True
            elif tag == "p" and attrs.get("class") == "reader":
                self.reader = True
            elif tag == "br" and self.reader:
                recorded["reader"].append(" ")

    def handle_data(self, data):
        if self.inside_option:
            self.options[self.page]["text"].append(data)
        if self.page and self.branch:
            recorded = self.pages[self.page][self.branch]
            if self.reader:
                recorded["reader"].append(data)
            if self.letter and self.shot:
                recorded["figures"][self.shot].append(data)

    def handle_endtag(self, tag):
        if tag == "details":
            self.inside_option = False
        elif tag == "article":
            self.page = self.branch = None
        elif tag == "figure":
            self.shot = None
        elif tag == "text":
            self.letter = False
        elif tag == "p":
            self.reader = False


def check_files(directory, proof, html_name, html_path):
    for name, expected in proof["files"].items():
        path = html_path if name == html_name else directory / name
        current = proof.get("reader_name_expansion")
        if name == html_name and current:
            require(current["current_html_sha256"] == digest(path),
                    f"{name} differs from reader name presentation")
            require(current["status"] == "VISUAL_RECHECK_PENDING",
                    "reader name presentation needs visual review")
        else:
            require(digest(path) == expected, f"{name} differs from active composition proof")
    require(html_name in proof["files"], f"missing {html_name} proof hash")


def check_checkpoint(week):
    register = json_file(week / REGISTER)
    stories = json_file(week / MANUSCRIPT)
    plan = json_file(week / PLAN)
    gate = plan["nov30_scene_revision"]["gate"]
    audit = register["current_full_issue_audit"]
    require(gate["steward_fact_lock"] == "PENDING" and gate["selected_results"] == 0
            and gate["formal_render_approval"] is False and gate["native_candidates_inspected"] == 0
            and audit["selected_outcomes"] == audit["render_authorized"] == 0,
            "this check applies only to the unselected pre-Fact Lock checkpoint")

    pages = register["pages"]
    page_ids = [p["page_id"] for p in pages]
    require(page_ids == [f"W12-P{n:02}" for n in range(1, 35)], "34 unique ordered folios")
    for i, page in enumerate(pages):
        pid = page_ids[i]
        previous = page_ids[i - 1] if i else None
        following = page_ids[i + 1] if i + 1 < len(pages) else None
        require(page["adjacent_pages"] == {"previous": previous, "next": following}, f"{pid} adjacency")
        require(page["render_authorized"] is False and page["fact_lock_receipts"] == [],
                f"{pid} unexpected render authority or Fact Lock")
        require((page["output_format"], page["output_width_px"], page["output_height_px"]) ==
                ("PNG", 1080, 1920), f"{pid} native target")

    match = FolioBoard(week / MATCHUP_HTML)
    support = FolioBoard(week / SUPPORT_HTML)
    mp = week / audit["six_matchup_phone_proof"]
    sp = week / audit["support_phone_proof"]
    mr, sr = json_file(mp), json_file(sp)
    shots = json_file(mp.parent / "shots.json")
    require(list(match.pages) == page_ids[8:26] == [s["page_id"] for s in shots], "matchup board coverage")
    require(list(support.pages) == page_ids[:8] + page_ids[26:] == sr["logical_pages"], "support board coverage")
    require(sr["overflow_free"] is True, "support proof overflow")
    for held in sr["held_owner_pages"]:
        page = pages[page_ids.index(held)]
        binding = page["support_composition"].get("editorial_alternative")
        require(page["manuscript"]["draft"] is None, f"{held} held owner copy")
        if binding:
            option = next(v for v in json_file(week / binding["source"])["pages"] if v["page_id"] == held)
            preview = support.options[held]
            require(binding["selected"] is option["selected"] is False and option["native_render_authorized"] is False
                    and not preview["open"], f"{held} alternative authority")
            require(option["title"] == binding["title"] and
                    all(t in preview["text"] for t in [option["title"], *option["paragraphs"]]),
                    f"{held} alternative preview")

    reviewed = json_file(week / audit.get("current_scene_readback", "production-evidence/g05-investigation/scene-readback.json"))
    owners = stories["principal_narrative_candidates"]
    require(len(owners) == len({v["pov_character_id"] for v in owners}) == 12, "12 unique owner POVs")
    reviewed_gate = reviewed["canonical_gate"]
    require(reviewed_gate["passed"] and reviewed_gate["all_twelve_registered_owners"]
            and all(not e for e in reviewed_gate["scene_errors"].values())
            and set(reviewed_gate["scene_errors"]) == {v["scene_id"] for v in owners},
            "canonical twelve-owner review coverage")
    require([s["g"] for s in stories["stories"]] == [f"G0{i}" for i in range(1, 7)], "six manuscripts")
    require([n for s in stories["stories"] for n in s["folios"]] == list(range(9, 27)), "six manuscript page assignments")

    checked_cuts = 0
    for story in stories["stories"]:
        group = story["g"]
        pov = {s["pov_character_id"]: s["manuscript_text"] for s in owners if s["g"] == group}
        require(len(pov) == 2 and dict(story["povs"]) == pov, f"{group} POV text and ownership")
        if "payoff_character_perspectives" in story:
            for branch, viewpoints in story["payoff_character_perspectives"].items():
                require(set(viewpoints) == set(pov), f"{group} {branch} payoff POV owners")
                for owner, text in viewpoints.items():
                    key = "/".join((group, branch, owner))
                    require(hashlib.sha256(text.encode()).hexdigest() ==
                            reviewed["conditional_payoff_pov_text_sha256"].get(key),
                            f"{group} {branch} reviewed payoff perspective")

        require(len(story["folios"]) == 3, f"{group} chapter length in this checkpoint")
        for position, n in enumerate(story["folios"]):
            page, shot = pages[n - 1], shots[n - 9]
            pid = page["page_id"]
            packet = page["manuscript"]
            proof = page["composition_proof"]
            require(shot["chapter"] == group and shot["folio"] == n, f"{pid} chapter binding")
            require(packet["selection"] == "UNSELECTED" and proof["selected_result"] is None,
                    f"{pid} branch selection")
            require(page["planning_binding"]["dialogue_track"] == story["dialogue_track"], f"{pid} dialogue track")
            if position < 2:
                require(packet["shared"] == story[("opening", "pressure")[position]], f"{pid} shared manuscript")
                expected = {"shared": "display_shared" if "display_shared" in packet else "shared"}
            else:
                require(all(packet[b] == story[b] for b in ("home", "away")), f"{pid} payoff manuscript")
                expected = {"home": "home", "away": "away"}
                if group == "G02":
                    require(packet["conditional_elimination_coda"] == story["elimination_coda"], f"{pid} elimination condition")
                    expected["elimination"] = "display_away_if_eliminated"
                if group == "G03":
                    require(packet["duckhook_win_below_200"] == story["score_correction_branch"], f"{pid} score correction")
                    expected["under200"] = "display_away_if_below_200"
                    if "under200" in story:
                        require(packet["display_away_if_below_200"] == story["under200"],
                                f"{pid} under200 operative manuscript")

            require(expected.keys() == proof["branches"].keys() == shot["variants"].keys() ==
                    match.pages[pid].keys(), f"{pid} conditional branch coverage")
            for branch, field in expected.items():
                composed = proof["branches"][branch]
                variant = shot["variants"][branch]
                shown = match.pages[pid][branch]
                copy = packet[field]
                require(composed["copy_field"] == f"manuscript.{field}" and copy == variant["display_copy"]
                        and normalized(copy) == normalized("".join(shown["reader"])), f"{pid} {branch} display copy")
                require(len(copy.split()) == composed["display_words"] == variant["word_count"]
                        <= page["copy_budget_words"], f"{pid} {branch} display budget")
                require(composed["panels"] == variant["panels"] and
                        [p["id"] for p in variant["panels"]] == list(shown["figures"]), f"{pid} {branch} shot binding")
                checked_cuts += 1

    p22 = pages[21]["historical_data_insert"]
    actual = next(e for e in json_file(week / p22["source_receipt"])["exhibits"] if e["id"] == p22["source_exhibit"])
    hmb = next(t for t in actual["week4"] if t["team"] == 8)
    williams = next(p for p in hmb["players"] if p["name"] == "Jameson Williams")
    row = f"HMB · JAMESON WILLIAMS {williams['points']:.2f}"
    label = " ".join(match.pages["W12-P22"]["shared"]["figures"]["strip"])
    require(williams["started"] and row == p22["lettering"] and row in normalized(label), "P22 Week 4 evidence lettering")

    away = stories["stories"][4]["away"]
    before, cut, public = away.partition("Later, facing the league,")
    require(cut and "If I draw Duckhook" in before and all(k in public for k in
            ("HOUSE VICTORY", "WEEK 4", "177.32", "138.87", "handed over both pieces")), "P23 public evidence")
    require(all(k not in public.casefold() for k in ("duckhook", "playoff", "envelope", "retainer")), "P23 private bargaining")
    require("expose" in match.pages["W12-P23"]["away"]["figures"], "P23 public field-report shot")
    require(digest(week / MANUSCRIPT) == reviewed["tested_manuscript_bytes_sha256"], "current manuscript review digest")
    browser = mr[audit.get("current_browser_recheck", "g05_week4_jameson_exhibit_revision")]["browser_recheck"]
    combinations = prod(len(match.pages[page_ids[s["folios"][-1] - 1]]) for s in stories["stories"])
    current_names = mr.get("reader_name_expansion")
    active_html_sha = current_names["current_html_sha256"] if current_names else digest(week / MATCHUP_HTML)
    require(browser["rendered_html_sha256"] == mr["files"]["storyboard.html"]
            and active_html_sha == digest(week / MATCHUP_HTML) and browser["width"] == 390
            and browser["branch_combinations"] == combinations
            and browser["verified_frames"] == combinations * len(match.pages), "active 390px matchup QA coverage")
    check_files(mp.parent, mr, "storyboard.html", week / MATCHUP_HTML)
    check_files(sp.parent, sr, "support.html", week / SUPPORT_HTML)
    return {"folios": len(pages), "matchup_folios": len(match.pages), "support_folios": len(support.pages),
            "checked_copy_and_shot_variants": checked_cuts, "owner_povs": len(owners), "selected_outcomes": 0,
            "native_pages_authorized": 0, "branch_combinations_in_browser_receipt": combinations,
            "reader_name_visual_recheck": current_names["status"] if current_names else "COMPLETE"}


def reject_mutations(week):
    """Change one input at a time in a disposable copy. Require the intended failure."""
    shots = json_file(week / REGISTER)["current_full_issue_audit"]["six_matchup_phone_proof"]
    shots = str(Path(shots).with_name("shots.json"))
    cases = [
        (REGISTER, ("pages", 22, "manuscript", "away"), "Austin folds the card and leaves.",
         "W12-P23 payoff manuscript"),
        (MATCHUP_HTML, ">HMB · JAMESON WILLIAMS</text>", ">HMB · OTHER PLAYER</text>", "P22 Week 4 evidence lettering"),
        (REGISTER, ("pages", 10, "manuscript", "selection"), "HOME", "W12-P11 branch selection"),
        (REGISTER, ("pages", 2, "render_authorized"), True, "W12-P03 unexpected render authority or Fact Lock"),
        (REGISTER, ("pages", 32, "support_composition", "editorial_alternative", "selected"), True,
         "W12-P33 alternative authority"),
        (SUPPORT_HTML, 'id="W12-P31"', 'id="old-support-page"', "support board coverage"),
        (MANUSCRIPT, ("principal_narrative_candidates", 1, "pov_character_id"),
         json_file(week / MANUSCRIPT)["principal_narrative_candidates"][0]["pov_character_id"], "12 unique owner POVs"),
        (shots, (8, "variants", "under200", "display_copy"), "The 200-burger lands.",
         "W12-P17 under200 display copy"),
        (REGISTER, ("pages", 13, "composition_proof", "branches", "elimination", "copy_field"), "manuscript.away",
         "W12-P14 elimination display copy"),
        ("production-evidence/matchup-proof-2026-11-30/P23-HMB-expose.jpg", None, b"stale image",
         "P23-HMB-expose.jpg differs from active composition proof"),
    ]
    if "working_branch_revision" in json_file(week / MANUSCRIPT):
        cases.extend([
            (MANUSCRIPT, ("stories", 0, "payoff_character_perspectives", "home", "CHAR-JAKE-KALOPER"),
             "Jake walked home.", "G01 home reviewed payoff perspective"),
            (REGISTER, ("pages", 16, "manuscript", "display_away_if_below_200"),
             "The old two-handed return.", "W12-P17 under200 operative manuscript"),
        ])
    confirmed = []
    with tempfile.TemporaryDirectory() as temp:
        fixture = Path(temp) / "week-12"
        shutil.copytree(week, fixture, ignore=shutil.ignore_patterns("environment-references", "__pycache__"))
        for file, selector, value, expected in cases:
            target = fixture / file
            original = target.read_bytes()
            if isinstance(selector, tuple):
                modified = json.loads(original)
                parent = modified
                for key in selector[:-1]:
                    parent = parent[key]
                parent[selector[-1]] = value
                target.write_text(json.dumps(modified, ensure_ascii=False), encoding="utf-8")
            elif isinstance(selector, str):
                require(selector in original.decode(), f"test fixture misses {selector}")
                target.write_text(original.decode().replace(selector, value, 1), encoding="utf-8")
            else:
                target.write_bytes(value)
            try:
                check_checkpoint(fixture)
            except Inconsistent as exc:
                require(str(exc) == expected, f"wrong rejection: {exc}, expected {expected}")
                confirmed.append(expected)
            else:
                raise Inconsistent(f"accepted mutation: {expected}")
            finally:
                target.write_bytes(original)
    return confirmed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--week-dir", type=Path, default=WEEK)
    parser.add_argument("--self-test", action="store_true", help="exercise isolated negative cases after a passing read")
    args = parser.parse_args()
    try:
        result = check_checkpoint(args.week_dir)
        if args.self_test:
            result["rejected_mutations"] = reject_mutations(args.week_dir)
        print(json.dumps(result, indent=2))
    except (ValueError, KeyError, OSError, StopIteration, TypeError, IndexError) as exc:
        sys.exit(f"Pre-Fact Lock composition check failed: {exc!s}")
