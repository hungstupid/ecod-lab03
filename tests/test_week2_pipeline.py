import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from experiments.week2 import ACTORS, ROOT, approvals, config, digest, expected, factory_pins, sources
from experiments.run_validation import capture_fit_state
from ecod_lab.models.ecod_background import ECODBackground


class WeekTwoPipelineTests(unittest.TestCase):
    def test_expected_matrices_are_complete_products(self):
        self.assertEqual(len(expected(config('experiments/week2-main6.json'))), 210)
        self.assertEqual(len(expected(config('experiments/week2-extended30.json'))), 900)
        extended=config('experiments/week2-extended30.json')
        self.assertEqual(len({e['paper_name'] for e in extended['datasets']}),30)
        self.assertEqual(extended['seeds'],list(range(10)))

    def payload(self):
        payload={'code_hashes':sources()}
        payload['lock_sha256']=digest(payload)
        return payload

    def test_test_guard_requires_each_actual_actor_and_exact_lock_token(self):
        payload=self.payload();token='APPROVE TEST '+payload['lock_sha256']
        comments=[{'user':{'login':name},'body':token} for name in ACTORS]
        with patch('experiments.week2.subprocess.check_output',return_value=json.dumps([comments[:-1]])):
            with self.assertRaises(PermissionError):approvals(payload)
        comments[-1]['body']='Example: '+token
        with patch('experiments.week2.subprocess.check_output',return_value=json.dumps([comments])):
            with self.assertRaises(PermissionError):approvals(payload)
        comments[-1]['body']=token
        with patch('experiments.week2.subprocess.check_output',return_value=json.dumps([comments])):
            approvals(payload)

    def test_changed_code_is_rejected_even_with_well_formed_lock_digest(self):
        payload={'code_hashes':{}}
        payload['lock_sha256']=digest(payload)
        with self.assertRaises(ValueError):approvals(payload)

    def test_group_state_keeps_actual_train_row_ids_and_immutable_weights(self):
        model=ECODBackground().fit(np.array([[i,i*i] for i in range(20)]))
        ids=np.arange(20)+100
        with tempfile.TemporaryDirectory() as tmp:
            meta=capture_fit_state(model,Path(tmp),ids)
            with np.load(Path(tmp)/'model_state.npz',allow_pickle=False) as state:
                np.testing.assert_array_equal(state['train_row_ids'],ids)
                np.testing.assert_array_equal(state['suspect_mask'],~state['background_mask'])
                np.testing.assert_allclose(state['weights_left']+state['weights_right'],1)
            self.assertTrue(meta['state_row_ids_are_source'])

    def test_factory_source_path_is_canonical_across_symlink_aliases(self):
        spec={'name':'paper','factory':'ecod_lab.models:ECODPaper'}
        with tempfile.TemporaryDirectory() as tmp:
            alias=Path(tmp)/'paper.py'
            alias.symlink_to(ROOT/'src/ecod_lab/models/ecod_paper.py')
            with patch('experiments.week2.inspect.getfile',return_value=str(alias)):
                pin=factory_pins({'models':[spec]})['paper']
            self.assertEqual(pin['source'],'src/ecod_lab/models/ecod_paper.py')


if __name__=='__main__':unittest.main()
