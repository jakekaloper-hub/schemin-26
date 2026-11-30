"""Prepare Week 12 P30 lettering. Never writes a gate, score or page packet.

Default mode replays the completed Week 11 data. With --accepted-input, pass an
editorial projection of the existing week-12 accepted records:
  {league_id, season, week, slate, standings, steward, method_approval_ref,
   prior_form_comparator_approved, tie_policy}
slate has the six scoreboard team-ID pairs, numeric home_points/away_points and
final HOME/AWAY/TIE flags. standings has team_id, pf and games for all 12 teams.
steward carries the actual accepted handoff (to, ack_state, receiver_identity,
receiver_signature, receiver_validated_at, authenticated_fact_lock, source_snapshot).
method_approval_ref identifies the actual 70/30 method approval. Authenticated
source custody and editorial signoff belong to the existing OS. This tool checks
its input for completeness; its output alone confers neither approval.
Movement is optional. For equal unrounded values, explicit shared competition
ranking is supported; any other tie decision returns to the desk.
"""

import argparse
from hashlib import sha1
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
import subprocess

WEEK = Path(__file__).resolve().parents[2]
BINDINGS = WEEK / 'production-evidence/pre-png-audit-2026-11-30/data_bindings.json'
HISTORY = WEEK / 'W12_TWELVE_OWNER_W1_W11_SPORTS_CHRONOLOGY_2026-11-25.json'
PRIOR_PATH = 'memo-os/week-11/preproduction/W11_FINAL_SCORING_FORM_70_30_2026-11-24.json'
PRIOR_BLOB = 'd7f8f3c359bdad0d9c7d072d5eed02cfcdb1409e'
TEAM_IDS = set(range(1, 13))


def load(text):
    return json.loads(text, parse_float=Decimal, parse_constant=lambda value: Decimal(value))


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def points(value):
    require(type(value) in (int, float, Decimal), 'missing or nonnumeric points')
    result = Decimal(str(value))
    require(result.is_finite(), 'nonfinite points')
    return result


def by_team(rows, key='team_id'):
    ids = [row[key] for row in rows]
    require(len(ids) == 12 and all(type(i) is int for i in ids) and set(ids) == TEAM_IDS,
            'expected twelve distinct league teams')
    return {r[key]: r for r in rows}


def calculate(totals, latest, names, period, shared_ties=False):
    # All teams share a denominator. Compare the exact numerators before rounding.
    weighted = {t: 7 * points(totals[t]) + 3 * period * points(latest[t]) for t in TEAM_IDS}
    groups = {}
    for team_id in sorted(TEAM_IDS):
        groups.setdefault(weighted[team_id], []).append(team_id)
    result = []
    for numerator, tied in sorted(groups.items(), reverse=True):
        require(shared_ties or len(tied) == 1, 'equal full-precision indices need an accepted tie decision')
        rank = len(result) + 1
        for t in tied:
            result.append({'team_id': t, 'team': names[t], 'form_rank': rank,
                           'season_points_for': f'{totals[t]:.2f}', 'week_score': f'{latest[t]:.2f}',
                           'season_ppg': f'{totals[t] / period:.4f}',
                           'index_70_30': f'{numerator / (10 * period):.4f}'})
    return result


def replay(bindings, history, previous):
    owners = by_team(history['owners'], 'id')
    standings = by_team(bindings['tables']['standings_through_week11'])
    original = by_team(previous['rows'])
    baseline = by_team(bindings['tables']['form_baseline'])
    totals, latest, names = {}, {}, {}
    for t, owner in owners.items():
        weeks = owner['chronology']
        require(sorted(w['week'] for w in weeks) == list(range(1, 12)), 'incomplete Week 1–11 history')
        totals[t] = sum(points(w['points']) for w in weeks)
        latest[t] = next(points(w['points']) for w in weeks if w['week'] == 11)
        names[t] = owner['name']
        require(totals[t] == standings[t]['pf'] == original[t]['season_points_for']
                and latest[t] == original[t]['week11_score'], f'W11 score source discrepancy for {t}')
    rows = calculate(totals, latest, names, period=11)
    for r in rows:
        t = r['team_id']
        require(r['form_rank'] == original[t]['rank'] == baseline[t]['week11_form_rank']
                and Decimal(r['index_70_30']) == original[t]['index_70_30'] == baseline[t]['week11_index']
                and Decimal(r['season_ppg']) == original[t]['season_points_per_game'] == baseline[t]['week11_ppg'],
                f'W11 scoring form discrepancy for {t}')
    return rows


def after_acceptance(packet, bindings, prior_rows):
    require((packet['league_id'], packet['season'], packet['week']) == (1417621, 2026, 12), 'wrong issue')
    steward = packet.get('steward', {})
    require(steward.get('authenticated_fact_lock') is True and steward.get('ack_state') == 'VALIDATED'
            and steward.get('to') == 'DATA_RELEASE_STEWARD'
            and all(str(steward.get(k) or '').strip() for k in (
                'receiver_identity', 'receiver_signature', 'receiver_validated_at', 'source_snapshot')),
            'independent accepted week-12 snapshot and Fact Lock required')
    require(isinstance(packet.get('method_approval_ref'), str) and packet['method_approval_ref'].strip(),
            'approved Week 12 carry-forward of 70/30 required')
    games = packet['slate']
    expected = {(g['home_id'], g['away_id']) for g in bindings['tables']['scoreboard']}
    require(len(games) == 6 and {(g['home_id'], g['away_id']) for g in games} == expected,
            'six actual home/away fixture pairs required')
    latest = {}
    for g in games:
        require(type(g['home_id']) is int and type(g['away_id']) is int, 'invalid fixture team ID')
        h, a = points(g['home_points']), points(g['away_points'])
        require(g['winner'] == ('HOME' if h > a else 'AWAY' if h < a else 'TIE'),
                'unsettled or conflicting winner')
        latest[g['home_id']], latest[g['away_id']] = h, a
    official = by_team(packet['standings'])
    prior = by_team(prior_rows)
    totals, names = {}, {}
    for t, r in official.items():
        require(r['games'] == 12, 'postweek standings must cover twelve completed games')
        totals[t], names[t] = points(r['pf']), prior[t]['team']
        require(totals[t] == Decimal(prior[t]['season_points_for']) + latest[t],
                f'corrected prior totals or inconsistent finals for team {t}; rebind historical sources')
    rows = calculate(totals, latest, names, 12, packet.get('tie_policy') == 'shared_competition')
    for r in rows:
        r['week12_change'] = (prior[r['team_id']]['form_rank'] - r['form_rank']
                              if packet.get('prior_form_comparator_approved') is True else None)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--accepted-input', type=Path)
    opts = parser.parse_args()
    original = WEEK.parents[1] / PRIOR_PATH
    prior = original.read_bytes() if original.is_file() else subprocess.check_output(
        ['git', '-C', str(WEEK), 'cat-file', 'blob', PRIOR_BLOB])
    require(sha1(b'blob ' + str(len(prior)).encode() + b'\0' + prior).hexdigest() == PRIOR_BLOB,
            'previous form source changed; review and rebind the comparator')
    bindings = load(BINDINGS.read_bytes())
    rows = replay(bindings, load(HISTORY.read_bytes()), load(prior))
    if opts.accepted_input:
        rows = after_acceptance(load(opts.accepted_input.read_bytes()), bindings, rows)
    print(json.dumps({'through_week': 12 if opts.accepted_input else 11, 'rows': rows,
                      'page_authorized': False}, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    try:
        main()
    except (OSError, KeyError, ValueError, TypeError, InvalidOperation, subprocess.CalledProcessError) as error:
        raise SystemExit(f'P30 held: {error}')
