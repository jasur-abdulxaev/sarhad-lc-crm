import os
import unittest
from copy import deepcopy
from unittest.mock import patch

from scripts import verify_production_gate as gate


class ProductionGateTests(unittest.TestCase):
    def setUp(self):
        self.environment = '/environments/production'
        self.branches = self.environment + '/deployment-branch-policies?per_page=100'
        self.approvals = '/actions/runs/42/approvals'
        self.responses = {
            self.environment: {'name': 'production', 'id': 50, 'protection_rules': [
                {'type': 'required_reviewers', 'reviewers': [{'type': 'User'}]},
            ], 'deployment_branch_policy': {'custom_branch_policies': True, 'protected_branches': False}},
            self.branches: {'total_count': 1, 'branch_policies': [{'name': 'main', 'type': 'branch'}]},
            self.approvals: [{'state': 'approved', 'environments': [{'name': 'production', 'id': 50}]}],
        }

    def read(self, path):
        if path not in self.responses:
            raise gate.GateError('GitHub production protection could not be verified.')
        return self.responses[path]

    def test_valid_policy_and_current_production_approval(self):
        gate.verify(self.read)
        gate.verify(self.read, run_id='42')

    def test_missing_environment_or_reviewers(self):
        self.responses[self.environment]['protection_rules'][0]['reviewers'] = []
        with self.assertRaisesRegex(gate.GateError, 'reviewer'):
            gate.verify(self.read)
        del self.responses[self.environment]
        with self.assertRaisesRegex(gate.GateError, 'could not be verified'):
            gate.verify(self.read)

    def test_branch_rule_must_be_exact_and_unique(self):
        for rules in ([{'name': 'release/*', 'type': 'branch'}], [{'name': 'main', 'type': 'tag'}],
                      [{'name': 'main'}, {'name': 'feature/*'}]):
            with self.subTest(rules=rules):
                self.responses[self.branches] = {'total_count': len(rules), 'branch_policies': rules}
                with self.assertRaisesRegex(gate.GateError, 'Only the main branch'):
                    gate.verify(self.read)

    def test_approval_must_match_current_production_environment(self):
        approved = deepcopy(self.responses[self.approvals][0])
        for reviews in ([], [{'state': 'approved', 'environments': [{'name': 'production', 'id': 70}]}],
                        [approved, {**approved, 'state': 'rejected'}]):
            with self.subTest(reviews=reviews):
                self.responses[self.approvals] = reviews
                with self.assertRaisesRegex(gate.GateError, 'approval'):
                    gate.verify(self.read, run_id='42')

    def test_wrong_ref_or_rerun_stops_before_api(self):
        for ref, attempt in (('refs/heads/feature', '1'), ('refs/heads/main', '2')):
            with self.subTest(ref=ref, attempt=attempt), patch.dict(
                os.environ, {'GITHUB_REF': ref, 'GITHUB_RUN_ATTEMPT': attempt},
            ), patch.object(gate, 'github_reader') as reader, patch('sys.argv', ['gate']), \
                    patch('sys.stderr'), self.assertRaises(SystemExit) as error:
                gate.main()
            self.assertEqual(error.exception.code, 1)
            reader.assert_not_called()
