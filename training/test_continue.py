"""Offline checks: incomplete preflight must never reach paid operations."""
import importlib.util
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch
import unittest
import tempfile
from datetime import datetime, timedelta, timezone

spec = importlib.util.spec_from_file_location('continuation', Path(__file__).with_name('continue.py'))
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class LaunchSafety(unittest.TestCase):
    def setUp(self):
        clock = patch.object(module, 'current_time', return_value=datetime(2026, 12, 10, tzinfo=timezone.utc))
        self.clock = clock.start()
        self.addCleanup(clock.stop)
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


    def test_missing_quote_reason_does_not_authorize_launch(self):
        p = self.complete_preflight()
        p['credits'].pop('quoted_cost')
        p['credits']['quote_unavailable_reason'] = 'Service could not quote'
        with self.assertRaisesRegex(ValueError, 'cost quote required'):
            module.advance(self.client, self.state)
        self.client.autoscientist.create.assert_not_called()
        self.client.autoscientist.recommend_hyperparams.assert_not_called()

    def test_paid_cutoff_boundary_and_timezone(self):
        self.complete_preflight()
        module.require_preflight(self.state, now=module.PAID_CUTOFF - timedelta(microseconds=1))
        for now in (module.PAID_CUTOFF, module.PAID_CUTOFF.astimezone(timezone.utc),
                    module.PAID_CUTOFF + timedelta(days=1)):
            with self.subTest(now=now), self.assertRaisesRegex(ValueError, 'cutoff'):
                module.advance(self.client, self.state, now=now)
        self.client.autoscientist.create.assert_not_called()
        self.client.autoscientist.recommend_hyperparams.assert_not_called()

    def test_naive_time_fails_closed(self):
        self.complete_preflight()
        with self.assertRaisesRegex(ValueError, 'Timezone-aware'):
            module.advance(self.client, self.state, now=datetime(2026, 12, 10))
        self.client.autoscientist.create.assert_not_called()

    def test_existing_runs_can_be_monitored_after_cutoff(self):
        after = module.PAID_CUTOFF + timedelta(days=1)
        self.state['training_run_id'] = 'existing'
        module.advance(self.client, self.state, now=after)
        self.client.autoscientist.get.assert_called_once_with('existing')
        self.state['training_run_id'] = None
        run = SimpleNamespace(id='remote')
        self.client.autoscientist.list.return_value = [run]
        self.assertIs(module.advance(self.client, self.state, now=after), run)
        self.client.autoscientist.create.assert_not_called()
        self.client.autoscientist.recommend_hyperparams.assert_not_called()

    def test_recommendation_crossing_cutoff_cannot_spend(self):
        self.complete_preflight()
        self.clock.side_effect = [module.PAID_CUTOFF - timedelta(seconds=1), module.PAID_CUTOFF]
        self.client.autoscientist.recommend_hyperparams.return_value.model_dump_json.return_value = '{}'
        with patch.object(module.Path, 'write_text'), self.assertRaisesRegex(ValueError, 'cutoff'):
            module.advance(self.client, self.state)
        self.client.autoscientist.recommend_hyperparams.assert_called_once()
        self.client.autoscientist.create.assert_not_called()

if __name__ == '__main__':
    unittest.main()
