import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from experiments.week2 import (ACTORS, ROOT, approvals, config, digest, expected,
                               factory_pins, sources, confirm_refit, locked_validation, test_locked)
from experiments.run_validation import capture_fit_state, sha256_source_file
from ecod_lab.models.ecod_background import ECODBackground


class WeekTwoPipelineTests(unittest.TestCase):
    def test_expected_matrices_are_complete_products(self):
        self.assertEqual(len(expected(config('experiments/week2-background-main6.json'))), 150)
        self.assertEqual(len(expected(config('experiments/week2-background-extended30.json'))), 600)
        extended=config('experiments/week2-background-extended30.json')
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

    def test_source_and_factory_hash_ignore_only_line_endings(self):
        from ecod_lab.data.datasets import sha256_file
        from experiments.verify_issue11_control import sha256_source_file as hy_hash
        spec={'name':'paper','factory':'ecod_lab.models:ECODPaper'}
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp).resolve(); path=root/'model.py'
            lf=b'class Example:\n    pass\n'
            path.write_bytes(lf); raw_lf=sha256_file(path)
            with patch('experiments.week2.ROOT',root), patch('experiments.week2.inspect.getfile',return_value=str(path)):
                original=factory_pins({'models':[spec]})
                path.write_bytes(lf.replace(b'\n',b'\r\n'))
                self.assertEqual(factory_pins({'models':[spec]}),original)
                self.assertEqual(sha256_source_file(path),hy_hash(path))
                self.assertNotEqual(raw_lf,sha256_file(path))
                path.write_bytes(path.read_bytes().replace(b'pass',b'raise RuntimeError'))
                self.assertNotEqual(factory_pins({'models':[spec]}),original)

    def test_no_approvals_blocks_before_loading_data_or_creating_test_output(self):
        payload=self.payload()
        with tempfile.TemporaryDirectory() as tmp:
            output=Path(tmp)/'test'
            with patch('experiments.week2.subprocess.check_output',return_value='[[]]'), patch('experiments.week2.load_entry') as load:
                with self.assertRaises(PermissionError):test_locked(payload,output,Path(tmp))
            load.assert_not_called()
            self.assertFalse(output.exists())

    def test_locked_validation_rejects_changed_manifest_before_verify(self):
        from ecod_lab.data.datasets import sha256_file
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            manifest = root / 'run_manifest.json'
            manifest.write_text('{}', encoding='utf-8')
            suite = {'output': str(root), 'manifest_sha256': sha256_file(manifest)}
            manifest.write_text('{"altered": true}', encoding='utf-8')
            with patch('experiments.week2.verify') as verify:
                with self.assertRaisesRegex(ValueError, 'Locked manifest changed'):
                    locked_validation({'suites': [suite]}, root)
                verify.assert_not_called()

    def test_refit_matches_validation_and_rejects_changed_right_weights_or_groups(self):
        X=np.array([[i,i*i] for i in range(20)])
        model=ECODBackground().fit(X); query=X[:3]
        scores=model.decision_function(query)
        with tempfile.TemporaryDirectory() as tmp:
            prior=Path(tmp)
            capture_fit_state(model,prior,np.arange(len(X)))
            np.savez_compressed(prior/'validation_scores.npz',scores=scores)
            confirm_refit(ECODBackground().fit(X),prior,query)
            # Hold predictions fixed to prove the state check itself catches drift.
            with patch.object(model,'decision_function',return_value=scores):
                model.weights_right_[0]+=0.01
                with self.assertRaises(AssertionError):confirm_refit(model,prior,query)
                model.weights_right_[0]-=0.01
                model.suspect_mask_[0]=~model.suspect_mask_[0]
                with self.assertRaises(AssertionError):confirm_refit(model,prior,query)

    def test_refit_rejects_changed_validation_predictions(self):
        X=np.array([[i,i*i] for i in range(20)])
        model=ECODBackground().fit(X);query=X[:3]
        with tempfile.TemporaryDirectory() as tmp:
            prior=Path(tmp)
            np.savez_compressed(prior/'validation_scores.npz',scores=model.decision_function(query)+1)
            with self.assertRaises(AssertionError):confirm_refit(model,prior,query)


if __name__=='__main__':unittest.main()
