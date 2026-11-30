"""P30 regression controls. All invented scores stay inside isolated fixtures."""
import copy
from decimal import Decimal
import unittest

from scoring_form import TEAM_IDS, after_acceptance, by_team, calculate


class FormChecks(unittest.TestCase):
    def setUp(self):
        self.prior = [{'team_id': t, 'team': str(t), 'season_points_for': '1100.00', 'form_rank': t}
                      for t in sorted(TEAM_IDS)]
        self.slate = [{'home_id': t, 'away_id': t + 1, 'home_points': 100 + t,
                       'away_points': 101 + t, 'winner': 'AWAY'} for t in range(1, 12, 2)]
        self.bindings = {'tables': {'scoreboard': self.slate}}
        self.packet = {'league_id': 1417621, 'season': 2026, 'week': 12, 'slate': self.slate,
                       'standings': [{'team_id': t, 'pf': 1200 + t, 'games': 12} for t in sorted(TEAM_IDS)],
                       'steward': {'to': 'DATA_RELEASE_STEWARD', 'ack_state': 'VALIDATED',
                                   'receiver_identity': 'fixture', 'receiver_signature': 'fixture',
                                   'receiver_validated_at': 'fixture', 'source_snapshot': 'fixture',
                                   'authenticated_fact_lock': True}, 'method_approval_ref': 'fixture'}

    def test_eligible_data_and_optional_movement(self):
        rows = after_acceptance(self.packet, self.bindings, self.prior)
        self.assertEqual([x['team_id'] for x in rows], sorted(TEAM_IDS, reverse=True))
        self.assertTrue(all(x['week12_change'] is None for x in rows))
        self.packet['prior_form_comparator_approved'] = True
        self.assertEqual(after_acceptance(self.packet, self.bindings, self.prior)[0]['week12_change'], 11)

    def test_open_or_malformed_inputs_fail_closed(self):
        for key, value in [('method_approval_ref', None), ('standings', self.packet['standings'][:-1]),
                           ('slate', self.slate[:-1]), ('season', 2025), ('steward', {})]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                after_acceptance({**self.packet, key: value}, self.bindings, self.prior)
        for path, value in [(('slate', 0, 'home_points'), None), (('slate', 0, 'winner'), 'UNDECIDED'),
                            (('slate', 1, 'home_points'), float('inf')), (('standings', 0, 'games'), 11),
                            (('standings', 0, 'team_id'), 2), (('standings', 0, 'pf'), 1199),
                            (('steward', 'authenticated_fact_lock'), False), (('slate', 0, 'home_points'), False)]:
            trial = copy.deepcopy(self.packet)
            node = trial
            for key in path[:-1]:
                node = node[key]
            node[path[-1]] = value
            with self.subTest(path=path), self.assertRaises(ValueError):
                after_acceptance(trial, self.bindings, self.prior)

    def test_true_ties_persist_and_display_rounding_does_not_create_ties(self):
        names = {t: str(t) for t in TEAM_IDS}
        totals = {t: Decimal(t) for t in TEAM_IDS}
        latest = {t: 0 for t in TEAM_IDS}
        totals[11] = totals[12]
        with self.assertRaises(ValueError):
            calculate(totals, latest, names, 12)
        rows = calculate(totals, latest, names, 12, shared_ties=True)
        self.assertEqual([r['form_rank'] for r in rows[:3]], [1, 1, 3])
        totals[11] -= Decimal('0.00001')
        ordered = by_team(calculate(totals, latest, names, 12))
        self.assertEqual(ordered[11]['index_70_30'], ordered[12]['index_70_30'])
        self.assertEqual((ordered[12]['form_rank'], ordered[11]['form_rank']), (1, 2))


if __name__ == '__main__':
    unittest.main()
