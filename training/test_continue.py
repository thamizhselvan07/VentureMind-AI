"""Offline checks: incomplete preflight must never reach paid operations."""
import importlib.util
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
import unittest
import tempfile

spec = importlib.util.spec_from_file_location('continuation', Path(__file__).with_name('continue.py'))
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class LaunchSafety(unittest.TestCase):
    def setUp(self):
        self.client = SimpleNamespace(autoscientist=Mock())
        self.client.autoscientist.list.return_value = []
        self.state = {'training_run_id': None, 'dataset_id': 'b4514dcf-d90e-496b-9703-3b1a5482f631', 'dataset_status': 'succeeded'}

    def test_ready_alone_cannot_launch(self):
        with self.assertRaises(ValueError):
            module.advance(self.client, self.state)
        self.client.autoscientist.create.assert_not_called()
        self.client.autoscientist.recommend_hyperparams.assert_not_called()

    def test_recorded_run_resumes_without_launch_checks(self):
        self.state['training_run_id'] = 'existing'
        module.advance(self.client, self.state)
        self.client.autoscientist.get.assert_called_once_with('existing')
        self.client.autoscientist.create.assert_not_called()

    def test_remote_run_recovers_without_duplicate(self):
        run = SimpleNamespace(id='remote')
        self.client.autoscientist.list.return_value = [run]
        self.assertIs(module.advance(self.client, self.state), run)
        self.client.autoscientist.create.assert_not_called()

    def complete_preflight(self):
        evidence = tempfile.NamedTemporaryFile()
        self.addCleanup(evidence.close)
        self.state.update(verified_row_count=1000,
                          candidate_model='Qwen/Qwen3.5-4B', max_iterations=1,
                          idempotency_key='venturemind-b4514dcf-first-lora')
        p = dict(dataset_id=self.state['dataset_id'], content_sha256='a' * 64,
                 export_row_count=1000,
                 credits=dict(remaining=200, quoted_cost=75, checked_at='2026-12-04T06:45:00Z'))
        for key in ('row_inspection', 'quality_review', 'leakage_review',
                    'adaptive_data_review', 'visualize_review'):
            p[key] = dict(status='passed', report_path=evidence.name)
        self.state['preflight'] = p
        return p

    def test_nonfinite_credit_evidence_cannot_launch(self):
        p = self.complete_preflight()
        for key in ('remaining', 'quoted_cost'):
            original = p['credits'][key]
            for value in (float('nan'), float('inf'), float('-inf')):
                with self.subTest(field=key, value=value):
                    p['credits'][key] = value
                    with self.assertRaises(ValueError):
                        module.advance(self.client, self.state)
                    self.client.autoscientist.create.assert_not_called()
                    self.client.autoscientist.recommend_hyperparams.assert_not_called()
            p['credits'][key] = original

    def test_reserve_boundary(self):
        p = self.complete_preflight()
        module.require_preflight(self.state)  # exactly 125 credits retained
        p['credits']['quoted_cost'] = 75.01
        with self.assertRaises(ValueError):
            module.advance(self.client, self.state)
        self.client.autoscientist.create.assert_not_called()
        self.client.autoscientist.recommend_hyperparams.assert_not_called()

if __name__ == '__main__':
    unittest.main()
