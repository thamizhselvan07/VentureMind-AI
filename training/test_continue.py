"""Offline checks: incomplete preflight must never reach paid operations."""
import importlib.util
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
import unittest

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

if __name__ == '__main__':
    unittest.main()
