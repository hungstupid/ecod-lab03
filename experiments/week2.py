"""Issue #12: explicit matrices, validation verification, lock and gated test.

Metrics are Phúc's API. Week-one validation guards are unchanged.
"""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import inspect
import json
from pathlib import Path
import statistics
import subprocess
import sys
import time
import traceback

import numpy as np
from sklearn.model_selection import train_test_split

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.run_validation import (run_one, load_callable, code_provenance,
                                         environment, fitted_model_metadata, validate_scores, capture_fit_state)
from ecod_lab.data.benchmark import load_entry, array_hash
from ecod_lab.data.datasets import sha256_file, sha256_source_file
from ecod_lab.data.preprocessing import make_preprocessor, preprocessing_state
from ecod_lab.data.splits import load_split, validate_split, split_content_sha256
from ecod_lab.evaluation import ranking_metrics

ROOT = Path(__file__).resolve().parents[1]
ACTORS = {'hungstupid', 'phuctran33', 'TTKhiem', 'nguyenkhanghy'}


def dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False) + '\n', encoding='utf-8')


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def sources():
    return {p.relative_to(ROOT).as_posix(): sha256_source_file(p) for folder in ['src', 'experiments']
            for p in sorted((ROOT / folder).rglob('*.py'))}


def config(path):
    value = json.loads(Path(path).read_text(encoding='utf-8'))
    if value['schema_version'] != 2 or value['protocol'] != 'fixed_train_validation_only':
        raise ValueError('Week-two validation protocol required')
    if 'manifest' in value:
        manifest_path = ROOT / value['manifest']
        manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
        if value['seeds'] != manifest['seeds']:
            raise ValueError('Seed manifest differs')
        value['datasets'] = manifest['datasets']
        value['data_manifest_sha256'] = sha256_file(manifest_path)
    if value['suite'] == 'main6' and value['seeds'] != list(range(5)):
        raise ValueError('Week-one split seeds must remain 0..4')
    if value['suite'] == 'extended30' and (len(value['datasets']) != 30 or value['seeds'] != list(range(10))):
        raise ValueError('Expected 30 distinct Table-I entries with ten frozen seeds')
    if len({e['id'] for e in value['datasets']}) != len(value['datasets']):
        raise ValueError('Repeated dataset entry')
    if len({m['name'] for m in value['models']}) != len(value['models']):
        raise ValueError('Repeated model entry')
    for model in value['models']:
        if model['score_direction'] != 'higher' or model.get('parameters', {}).get('reference_mode', 'train') != 'train':
            raise ValueError('Only higher-anomalous/fixed-train mode is allowed')
    suite = value['suite']
    names, dataset_count = {
        'main6': ({'ecod-paper', 'ecod-background-train', 'isolation-forest', 'lof', 'hbos-numpy'}, 6),
        'extended30': ({'ecod-paper', 'ecod-background-train'}, 30),
    }[suite]
    if {model['name'] for model in value['models']} != names or len(value['datasets']) != dataset_count:
        raise ValueError('Config must use the official suite matrix')
    value['config_sha256'] = sha256_file(path)
    return value


def expected(cfg):
    return [{'dataset': e['id'], 'seed': seed, 'model': model['name'],
             'path': f"{e['id']}/seed_{seed}/{model['name']}"}
            for e in cfg['datasets'] for seed in cfg['seeds'] for model in cfg['models']]


def fold(entry, dataset, ids, seed, data_dir):
    if entry['format'] == 'week1' and not entry['id'].startswith('odds-'):
        split, _ = load_split(dataset, Path(data_dir) / 'splits', seed)
    else:
        remaining, test = train_test_split(np.arange(len(dataset.y)), test_size=.2,
                                           stratify=dataset.y, random_state=2026)
        train, validation = train_test_split(remaining, test_size=.25,
                                             stratify=dataset.y[remaining], random_state=seed)
        split = {k: np.sort(v) for k, v in [('train', train), ('validation', validation), ('test', test)]}
    validate_split(split, len(dataset.y))
    if any(len(np.unique(dataset.y[v])) != 2 for v in split.values()):
        raise ValueError('A partition contains only one label class')
    return split


def factory_pins(cfg):
    return {m['name']: {'factory': m['factory'],
                        'source': Path(inspect.getfile(load_callable(m['factory']))).resolve().relative_to(ROOT).as_posix(),
                        'sha256': sha256_source_file(inspect.getfile(load_callable(m['factory'])))}
            for m in cfg['models']}


def summarize(output, matrix):
    rows = []
    for cell in matrix:
        path = output / cell['path'] / 'run.json'
        if not path.exists():
            continue
        meta = json.loads(path.read_text(encoding='utf-8'))
        row = {k: cell[k] for k in ['dataset', 'model', 'seed']}
        row.update(status=meta['status'], error=meta.get('error', meta.get('blocked_reason', '')))
        if meta['status'] == 'complete':
            row.update(json.loads(path.with_name('metrics.json').read_text(encoding='utf-8')))
            row.update(fit_seconds=meta['timings_seconds']['fit'],
                       score_seconds=meta['timings_seconds'].get('score_validation', meta['timings_seconds'].get('score_test')),
                       total_seconds=meta['timings_seconds']['fit_plus_score'])
        rows.append(row)
    groups = defaultdict(list)
    for row in rows:
        groups[row['dataset'], row['model']].append(row)
    summary = []
    for (dataset, model), members in sorted(groups.items()):
        good = [r for r in members if r['status'] == 'complete']
        item = dict(dataset=dataset, model=model, completed=len(good), observed=len(members))
        for metric in ['ap', 'roc_auc', 'fit_seconds', 'score_seconds', 'total_seconds']:
            values = [r[metric] for r in good]
            item[metric+'_mean'] = statistics.mean(values) if values else None
            item[metric+'_sample_sd'] = statistics.stdev(values) if len(values) > 1 else None
        summary.append(item)
    import csv
    for filename, data in [('per_run.csv', rows), ('summary.csv', summary)]:
        if data:
            with (output/filename).open('w', newline='', encoding='utf-8') as stream:
                writer = csv.DictWriter(stream, lineterminator='\n', fieldnames=list(dict.fromkeys(k for r in data for k in r)))
                writer.writeheader(); writer.writerows(data)
    macro = {}
    for model in sorted({m['model'] for m in summary}):
        members = [r for r in summary if r['model'] == model and r['ap_mean'] is not None]
        macro[model] = {'n_datasets': len(members), **{
            metric: statistics.mean(r[metric+'_mean'] for r in members) for metric in ['ap', 'roc_auc']}}
    counts = {metric: Counter() for metric in ['ap', 'roc_auc']}
    for dataset in sorted({row['dataset'] for row in summary}):
        by_model = {row['model']: row for row in summary if row['dataset'] == dataset}
        if not {'ecod-paper', 'ecod-background-train'} <= by_model.keys():
            continue
        for metric, outcomes in counts.items():
            improved = by_model['ecod-background-train'][metric + '_mean']
            original = by_model['ecod-paper'][metric + '_mean']
            if improved is not None and original is not None:
                delta = improved - original
                outcomes['tie' if abs(delta) <= 1e-12 else ('gain' if delta > 0 else 'loss')] += 1
    dump(output/'summary.json', {'expected': len(matrix), 'observed': len(rows),
                                'counts': dict(Counter(r['status'] for r in rows)),
                                'macro_average_of_dataset_means': macro,
                                'background_minus_paper_dataset_counts': {k: dict(v) for k, v in counts.items()}})
    return rows


def run(cfg_path, data_dir, output, download=False):
    cfg = config(cfg_path); matrix = expected(cfg)
    output.mkdir(parents=True, exist_ok=False)
    snapshot = dict(config=cfg, code_hashes=sources(), factories=factory_pins(cfg),
                    environment=environment(), source_hash_rule='sha256_source_lf_v1', created_utc=datetime.now(timezone.utc).isoformat())
    dump(output/'run_manifest.json', snapshot); dump(output/'expected_matrix.json', matrix)
    for entry in cfg['datasets']:
        try:
            dataset, ids = load_entry(entry, data_dir, download)
            for seed in cfg['seeds']:
                split = fold(entry, dataset, ids, seed, data_dir)
                split_path = output/'splits'/entry['id']/f'seed_{seed}.npz'
                split_path.parent.mkdir(parents=True, exist_ok=True)
                np.savez_compressed(split_path, **split, **{k+'_row_ids': ids[v] for k,v in split.items()})
                prep = make_preprocessor()
                start = time.perf_counter(); train = prep.fit_transform(dataset.X[split['train']])
                validation = prep.transform(dataset.X[split['validation']]); prep_time = time.perf_counter()-start
                common = dict(schema_version=1, dataset=entry['id'], suite=cfg['suite'],
                              protocol=cfg['protocol'], split='validation', test_scored=False,
                              source_sha256=dataset.source_sha256, data_content_sha256=array_hash(dataset.X,dataset.y,ids),
                              split_sha256=sha256_file(split_path), split_content_sha256=split_content_sha256(split),
                              row_id_mapping_sha256=array_hash(ids), split_file=str(split_path),
                              test_seed=2026, config_sha256=cfg['config_sha256'],
                              n_train=len(split['train']), n_validation=len(split['validation']),
                              preprocessing=preprocessing_state(prep), preprocessing_seconds=prep_time,
                              code=code_provenance(), environment=snapshot['environment'],
                              reference_mode='train', feature_names=list(dataset.feature_names),
                              retained_feature_names=[dataset.feature_names[j] for j in prep['nonconstant'].get_support(indices=True)])
                for model in cfg['models']:
                    run_one(model, train.copy(), validation.copy(), dataset.y[split['validation']],
                            ids[split['validation']], seed, output/entry['id']/f'seed_{seed}'/model['name'],
                            common, cfg['metrics'], train_row_ids=ids[split['train']])
                summarize(output, matrix)
            print(entry['id'], 'finished; partial artifacts available', flush=True)
        except Exception as exc:
            for cell in (c for c in matrix if c['dataset'] == entry['id']):
                path = output/cell['path']/'run.json'
                if not path.exists():
                    path.parent.mkdir(parents=True, exist_ok=True)
                    dump(path, {**cell, 'status':'error', 'test_scored':False,
                                'error':type(exc).__name__+': '+str(exc)})
            (output/(entry['id']+'-error.txt')).write_text(traceback.format_exc(), encoding='utf-8')
            print(entry['id'], type(exc).__name__, str(exc), flush=True)
    rows = summarize(output, matrix)
    return 0 if len(rows)==len(matrix) and all(r['status']=='complete' for r in rows) else 2


def verify(output, data_dir, *, persist=True):
    manifest = json.loads((output/'run_manifest.json').read_text(encoding='utf-8')); cfg = manifest['config']
    if cfg != config(ROOT / f"experiments/week2-background-{cfg['suite']}.json"):
        raise ValueError('Official config or data manifest changed')
    if manifest['code_hashes'] != sources():
        raise ValueError('Actual code content changed; reverify source/version, never rewrite old artifact hashes')
    if factory_pins(cfg) != manifest['factories']:
        raise ValueError('Actual imported factory source differs from pinned source')
    matrix = expected(cfg)
    if json.loads((output/'expected_matrix.json').read_text(encoding='utf-8')) != matrix:
        raise ValueError('Expected matrix differs')
    records, errors = [], []
    for entry in cfg['datasets']:
        dataset, ids = load_entry(entry, data_dir)
        for seed in cfg['seeds']:
            split = fold(entry,dataset,ids,seed,data_dir)
            prep = make_preprocessor(); prep.fit(dataset.X[split['train']])
            query = prep.transform(dataset.X[split['validation']])
            split_path = output/'splits'/entry['id']/f'seed_{seed}.npz'
            with np.load(split_path, allow_pickle=False) as saved:
                for partition, indices in split.items():
                    np.testing.assert_array_equal(saved[partition], indices)
                    np.testing.assert_array_equal(saved[partition + '_row_ids'], ids[indices])
            split_hash = sha256_file(split_path)
            dataset_hash = array_hash(dataset.X, dataset.y, ids)
            row_hash = array_hash(ids)
            for model in cfg['models']:
                path = output/entry['id']/f'seed_{seed}'/model['name']/'run.json'
                if not path.exists(): errors.append(str(path)+': missing'); continue
                meta = json.loads(path.read_text(encoding='utf-8'))
                if meta['status'] != 'complete':errors.append(str(path)+': '+meta['status']);continue
                if meta['model'] != model or meta['seed'] != seed or meta['factory_source_sha256'] != manifest['factories'][model['name']]['sha256']:
                    raise ValueError('Factory/model/hash/seed mismatch')
                if meta['split'] != 'validation' or meta['test_scored'] is not False or meta['reference_mode'] != 'train' or meta['protocol']!=cfg['protocol'] or meta['config_sha256']!=cfg['config_sha256']:
                    raise ValueError('Wrong reference/evaluation protocol')
                if (meta['source_sha256'] != dataset.source_sha256 or meta['data_content_sha256'] != dataset_hash
                    or meta['row_id_mapping_sha256'] != row_hash or meta['split_content_sha256'] != split_content_sha256(split)):
                    raise ValueError('Data/split content differs')
                if split_hash != meta['split_sha256']:raise ValueError('Physical split file differs')
                if meta['preprocessing'] != preprocessing_state(prep):raise ValueError('Preprocessing differs')
                npz=path.with_name('validation_scores.npz')
                if sha256_file(npz) != meta['scores_sha256']:raise ValueError('Score checksum differs')
                with np.load(npz,allow_pickle=False) as values:
                    np.testing.assert_array_equal(values['row_indices'], ids[split['validation']])
                    np.testing.assert_array_equal(values['y_true'], dataset.y[split['validation']])
                    np.testing.assert_array_equal(values['scores'], values['raw_scores'])
                    np.testing.assert_allclose(values['X_validation'], query,rtol=1e-12,atol=1e-12)
                    if not np.isfinite(values['scores']).all():raise ValueError('Nonfinite scores')
                    metrics=ranking_metrics(values['y_true'],values['scores'])
                if metrics != json.loads(path.with_name('metrics.json').read_text(encoding='utf-8')):raise ValueError('Metrics differ from raw scores')
                requested=dict(model.get('parameters',{}))
                if model.get('seed_parameter'):requested[model['seed_parameter']]=seed
                if meta['requested_parameters'] != requested:raise ValueError('Requested parameters differ')
                if meta['metrics_factory']!=cfg['metrics'] or meta['metrics_source_sha256']!=sha256_source_file(inspect.getfile(load_callable(cfg['metrics']))):raise ValueError('Metric source differs')
                expected_backend='sklearn' if model['name'] in ['isolation-forest','lof'] else 'numpy'
                if meta['model_backend'] != expected_backend:raise ValueError('Backend mismatch')
                if model['name'] == 'ecod-background-train':
                    state_path=path.with_name('model_state.npz')
                    if sha256_file(state_path)!=meta['model_state_sha256']:raise ValueError('State hash differs')
                    with np.load(state_path,allow_pickle=False) as state:
                        np.testing.assert_array_equal(state['train_row_ids'],ids[split['train']])
                        a,n=state['suspect_mask'],state['background_mask']
                        np.testing.assert_array_equal(a,~n)
                        left,right=state['weights_left'],state['weights_right']
                        np.testing.assert_allclose(left+right,1,atol=1e-12)
                        if not np.isfinite(left).all() or np.any(left<0) or np.any(left>1):raise ValueError('Invalid weights')
                        threshold = np.quantile(state['seed_scores'], .9, method='linear')
                        np.testing.assert_allclose(meta['seed_threshold'], threshold, atol=1e-12)
                        np.testing.assert_array_equal(a, state['seed_scores'] >= threshold)
                        group_counts = {'A': int(a.sum()), 'N': int(n.sum())}
                        fallback = group_counts['A'] < 2 or group_counts['N'] < 3
                        if meta['group_counts'] != group_counts or meta['weight_fallback'] != fallback:
                            raise ValueError('Wrong group counts or fallback')
                        if fallback:
                            np.testing.assert_allclose(left, .5)
                        else:
                            la = (state['mean_left_A'] + 1e-12) / (state['mean_left_N'] + 1e-12)
                            ra = (state['mean_right_A'] + 1e-12) / (state['mean_right_N'] + 1e-12)
                            np.testing.assert_allclose(left, la/(la+ra), rtol=1e-12, atol=1e-12)
                records.append({'path': path.relative_to(output).as_posix(), 'sha256': sha256_file(path)})
    proof={'expected':len(matrix),'completed':len(records),'failed_or_missing':len(errors),'errors':errors,
           'test_scored':False,'code_fingerprint':digest(manifest['code_hashes']),
           'verification_utc':datetime.now(timezone.utc).isoformat(),'records':records}
    proof_path = output/'verification.json'
    if errors:
        raise ValueError(f'{len(errors)} failed or missing runs: {errors[:5]}')
    if proof_path.exists():
        saved = json.loads(proof_path.read_text(encoding='utf-8'))
        if {k: v for k, v in saved.items() if k != 'verification_utc'} != {
                k: v for k, v in proof.items() if k != 'verification_utc'}:
            raise ValueError('Existing verification proof differs from recomputed runs')
        return saved
    if persist:
        # Proof is write-once. A locked output may always be verified read-only.
        with proof_path.open('x', encoding='utf-8') as stream:
            json.dump(proof, stream, indent=2, allow_nan=False)
            stream.write('\n')
    return proof


def lock(outputs, target, data_dir):
    if target.exists():
        raise FileExistsError(target)
    manifests = [json.loads((path/'run_manifest.json').read_text(encoding='utf-8'))
                 for path in outputs]
    if sorted(m['config']['suite'] for m in manifests) != ['extended30', 'main6']:
        raise ValueError('Lock requires the two official validation suites')
    if any(m['environment'] != environment() for m in manifests):
        raise ValueError('Lock must use the validation runtime environment')
    for path in outputs:
        verify(path, data_dir)
    payload={'schema_version':1,'locked_utc':datetime.now(timezone.utc).isoformat(),
             'required_confirmers':sorted(ACTORS),'approval_rule':'Each actor posts APPROVE TEST <lock_sha256> in issue #12; live GitHub authorship checked',
             'code_hashes':sources(),'environment':environment(),
             'fit_rule':'Refit each frozen 60% train only; reproduce stored validation predictions/weights before scoring the single fixed test; no train+validation refit',
             'test_interpretation':'Repeated trained models score the same heldout test; not independent test sets',
             'suites':[{'output':str(path),'manifest_sha256':sha256_file(path/'run_manifest.json'),
                        'expected_matrix_sha256':sha256_file(path/'expected_matrix.json'),
                        'verification_sha256':sha256_file(path/'verification.json'),
                        'summary_hashes': {name: sha256_file(path/name) for name in
                                           ['per_run.csv', 'summary.csv', 'summary.json']}} for path in outputs]}
    payload['lock_sha256']=digest(payload)
    with target.open('x',encoding='utf-8') as stream:stream.write(json.dumps(payload,indent=2)+'\n')
    return payload


def approvals(payload):
    check={k:v for k,v in payload.items() if k!='lock_sha256'}
    if digest(check)!=payload['lock_sha256'] or payload['code_hashes']!=sources():raise ValueError('Lock/code hash differs')
    comments=json.loads(subprocess.check_output(['gh','api','--paginate','--slurp','repos/hungstupid/ecod-lab03/issues/12/comments']))
    token='APPROVE TEST '+payload['lock_sha256']
    approved={c['user']['login'] for page in comments for c in page if c['body'].strip()==token}
    missing=ACTORS-approved
    if missing:raise PermissionError('Test blocked: missing lock confirmations from '+', '.join(sorted(missing)))


def confirm_refit(model, prior, query):
    """Reproduce validation and the entire learned tail state before test access."""
    with np.load(prior/'validation_scores.npz',allow_pickle=False) as previous:
        np.testing.assert_allclose(model.decision_function(query),previous['scores'],rtol=1e-12,atol=1e-12)
    if hasattr(model,'weights_left_'):
        with np.load(prior/'model_state.npz',allow_pickle=False) as state:
            for key in state.files:
                if key=='train_row_ids':continue
                actual=getattr(model,key+'_')
                if state[key].dtype.kind=='b':np.testing.assert_array_equal(actual,state[key])
                else:np.testing.assert_allclose(actual,state[key],rtol=1e-12,atol=1e-12)


def locked_validation(payload, data_dir):
    verified = []
    for suite in payload['suites']:
        validation=Path(suite['output'])
        if sha256_file(validation/'run_manifest.json')!=suite['manifest_sha256']:raise ValueError('Locked manifest changed')
        cfg=json.loads((validation/'run_manifest.json').read_text(encoding='utf-8'))['config']
        if sha256_file(validation/'verification.json')!=suite['verification_sha256']:raise ValueError('Locked verification changed')
        if sha256_file(validation/'expected_matrix.json') != suite['expected_matrix_sha256']:
            raise ValueError('Locked expected matrix changed')
        for name, checksum in suite['summary_hashes'].items():
            if sha256_file(validation/name) != checksum:
                raise ValueError(f'Locked summary changed: {name}')
        verify(validation, data_dir, persist=False)
        verified.append((suite, validation, cfg))
    return verified


def test_locked(payload, output, data_dir):
    approvals(payload)  # Before data loading or any test score computation.
    if payload['environment'] != environment():
        raise ValueError('Locked runtime environment differs')
    verified = locked_validation(payload, data_dir)
    output.mkdir(parents=True, exist_ok=False)
    for suite, validation, cfg in verified:
        suite_out=output/cfg['suite'];suite_out.mkdir()
        matrix=expected(cfg);dump(suite_out/'expected_matrix.json',matrix)
        dump(suite_out/'run_manifest.json',dict(phase='test',protocol='locked_fixed_train_test',config=cfg,lock_sha256=payload['lock_sha256'],source_validation_manifest_sha256=suite['manifest_sha256'],code_hashes=sources(),environment=environment(),created_utc=datetime.now(timezone.utc).isoformat()))
        for entry in cfg['datasets']:
            data,ids=load_entry(entry,data_dir)
            for seed in cfg['seeds']:
                split=fold(entry,data,ids,seed,data_dir);prep=make_preprocessor()
                train=prep.fit_transform(data.X[split['train']]);query=prep.transform(data.X[split['validation']])
                for spec in cfg['models']:
                    dest=suite_out/entry['id']/f'seed_{seed}'/spec['name'];dest.mkdir(parents=True)
                    params=dict(spec.get('parameters',{}))
                    if spec.get('seed_parameter'):params[spec['seed_parameter']]=seed
                    meta=json.loads((validation/entry['id']/f'seed_{seed}'/spec['name']/'run.json').read_text(encoding='utf-8'))
                    meta.update(split='test',protocol='locked_fixed_train_test',test_scored=False,status='error',lock_sha256=payload['lock_sha256'])
                    try:
                        model=load_callable(spec['factory'])(**params);start=time.perf_counter();model.fit(train);fit_time=time.perf_counter()-start
                        prior=validation/entry['id']/f'seed_{seed}'/spec['name']
                        confirm_refit(model,prior,query)
                        test_query=prep.transform(data.X[split['test']]);start=time.perf_counter()
                        scores=validate_scores(model.decision_function(test_query),len(test_query));score_time=time.perf_counter()-start
                        meta['test_scored']=True
                        np.savez_compressed(dest/'test_scores.npz',scores=scores,raw_scores=scores,y_true=data.y[split['test']],row_indices=ids[split['test']])
                        backend,actual=fitted_model_metadata(model,params)
                        if backend != meta['model_backend'] or actual != meta['effective_parameters']:
                            raise ValueError('Refit backend or effective parameters differ')
                        with np.load(dest/'test_scores.npz', allow_pickle=False) as saved:
                            np.testing.assert_array_equal(saved['row_indices'], ids[split['test']])
                            np.testing.assert_array_equal(saved['y_true'], data.y[split['test']])
                            np.testing.assert_array_equal(saved['scores'], scores)
                            metrics = ranking_metrics(saved['y_true'], saved['scores'])
                        dump(dest/'metrics.json', metrics)
                        meta.update(capture_fit_state(model,dest,ids[split['train']]))
                        meta.update(status='complete',model_backend=backend,effective_parameters=actual,
                                    code=code_provenance(),environment=environment(),n_test=len(split['test']),
                                    scores_sha256=sha256_file(dest/'test_scores.npz'),
                                    timings_seconds={'fit':fit_time,'score_test':score_time,'fit_plus_score':fit_time+score_time},
                                    source_validation_run_sha256=sha256_file(prior/'run.json'))
                    except Exception as exc:
                        meta['error']=type(exc).__name__+': '+str(exc)
                        (dest/'error.txt').write_text(traceback.format_exc(),encoding='utf-8')
                    dump(dest/'run.json',meta)
        rows=summarize(suite_out,matrix)
        if len(rows)!=len(matrix) or any(row['status']!='complete' for row in rows):
            raise ValueError('Test suite contains errors; retained in explicit test artifacts')


def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='action',required=True)
    for action in ['run','verify']:
        parser=sub.add_parser(action);parser.add_argument('--data-dir',type=Path,default=Path('data'))
        if action=='run':
            parser.add_argument('--config',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--download',action='store_true')
        else:parser.add_argument('--input',type=Path,required=True)
    parser=sub.add_parser('lock');parser.add_argument('--input',type=Path,nargs='+',required=True);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--data-dir',type=Path,default=Path('data'))
    parser=sub.add_parser('test');parser.add_argument('--lock',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--data-dir',type=Path,default=Path('data'))
    a=p.parse_args()
    try:
        if a.action=='run':return run(a.config,a.data_dir,a.output,a.download)
        if a.action=='verify':print(json.dumps({k:v for k,v in verify(a.input,a.data_dir).items() if k!='records'}));return 0
        if a.action=='lock':print(json.dumps({k:v for k,v in lock(a.input,a.output,a.data_dir).items() if k not in ['code_hashes','suites']}));return 0
        test_locked(json.loads(a.lock.read_text(encoding='utf-8')),a.output,a.data_dir);return 0
    except (ValueError,PermissionError,AssertionError,OSError) as exc:
        p.exit(2,type(exc).__name__+': '+str(exc)+'\n')

if __name__=='__main__':raise SystemExit(main())
