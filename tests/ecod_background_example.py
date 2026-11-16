"""Print a complete hand calculation and compare an independent oracle.

Run from the repository root with PYTHONPATH=src. Expected values below
come from scalar counting and math, without using detector helpers.
"""

import math

import numpy as np


EXAMPLE = [
    [0, 3], [100, -80], [-3, -2], [2, -4], [-1, 1],
    [80, -100], [4, -1], [-2, 0], [1, 2], [2, -3],
]


def hand_calculation(rows):
    """Independently evaluate the PDF formulas using scalar operations."""
    n, d = len(rows), len(rows[0])
    mean = [math.fsum(row[j] for row in rows) / n for j in range(d)]
    centered = [[row[j] - mean[j] for j in range(d)] for row in rows]
    sum_squares = [math.fsum(row[j] ** 2 for row in centered) for j in range(d)]
    sum_cubes = [math.fsum(row[j] ** 3 for row in centered) for j in range(d)]
    skew = [(sum_cubes[j] / n) / (sum_squares[j] / (n - 1)) ** 1.5
            if sum_squares[j] else 0.0 for j in range(d)]
    count_left = [[sum(other[j] <= row[j] for other in rows)
                   for j in range(d)] for row in rows]
    count_right = [[sum(other[j] >= row[j] for other in rows)
                    for j in range(d)] for row in rows]
    fl = [[(v + 1) / (n + 1) for v in row] for row in count_left]
    fr = [[(v + 1) / (n + 1) for v in row] for row in count_right]
    left = [[-math.log(v) for v in row] for row in fl]
    right = [[-math.log(v) for v in row] for row in fr]
    seed_parts = [[left[i][j] + right[i][j] if skew[j] == 0
                   else max(left[i][j], right[i][j]) for j in range(d)]
                  for i in range(n)]
    seeds = [math.fsum(row) for row in seed_parts]
    ordered = sorted(seeds)
    position = 0.9 * (n - 1)
    lo, hi = math.floor(position), math.ceil(position)
    threshold = ordered[lo] + (position - lo) * (ordered[hi] - ordered[lo])
    a = [i for i, value in enumerate(seeds) if value >= threshold]
    background = [i for i in range(n) if i not in a]
    means = {}
    for name, values in [('left', left), ('right', right)]:
        for label, indices in [('A', a), ('N', background)]:
            means[f'{name}_{label}'] = [math.fsum(values[i][j] for i in indices)
                                        / len(indices) for j in range(d)]
    epsilon = 1e-12
    alpha_l = [(means['left_A'][j] + epsilon) / (means['left_N'][j] + epsilon)
               for j in range(d)]
    alpha_r = [(means['right_A'][j] + epsilon) / (means['right_N'][j] + epsilon)
               for j in range(d)]
    weights = [alpha_l[j] / (alpha_l[j] + alpha_r[j]) for j in range(d)]
    contributions = [[weights[j] * left[i][j] + (1 - weights[j]) * right[i][j]
                      for j in range(d)] for i in range(n)]
    return dict(mean=mean, centered=centered, sum_squares=sum_squares,
                sum_cubes=sum_cubes, skewness=skew, count_left=count_left,
                count_right=count_right, fl=fl, fr=fr, left=left, right=right,
                seed_parts=seed_parts, seeds=seeds, ordered=ordered,
                position=position, threshold=threshold, A=a, N=background,
                means=means, alpha_left=alpha_l, alpha_right=alpha_r,
                weights_left=weights, contributions=contributions,
                scores=[math.fsum(row) for row in contributions])


def main():
    from ecod_lab.models import ECODBackground

    hand = hand_calculation(EXAMPLE)
    model = ECODBackground().fit(EXAMPLE)
    details = model.explain(EXAMPLE)
    checks = {
        'left_probabilities': hand['fl'], 'right_probabilities': hand['fr'],
        'left_scores': hand['left'], 'right_scores': hand['right'],
        'contributions': hand['contributions'], 'scores': hand['scores'],
    }
    for key, expected in checks.items():
        np.testing.assert_allclose(details[key], expected, rtol=0, atol=1e-12)
    for key, expected in {
        'skewness_': hand['skewness'], 'seed_scores_': hand['seeds'],
        'seed_threshold_': hand['threshold'], 'weights_left_': hand['weights_left'],
        'alpha_left_': hand['alpha_left'], 'alpha_right_': hand['alpha_right'],
        'decision_scores_': hand['scores'],
    }.items():
        np.testing.assert_allclose(getattr(model, key), expected, rtol=0, atol=1e-12)
    for name, expected in hand['means'].items():
        np.testing.assert_allclose(getattr(model, f'mean_{name}_'), expected,
                                   rtol=0, atol=1e-12)
    np.testing.assert_array_equal(np.flatnonzero(model.suspect_mask_), hand['A'])
    assert not model.weight_fallback_, 'The example must actually learn weights.'

    print('Step 1: input (row numbers start at 1)')
    for i, row in enumerate(EXAMPLE, 1):
        print(f'{i:2d}: {row}')
    print('\nStep 2: column means, centered squares/cubes and skewness')
    for j in range(2):
        print(f'feature={j + 1}, mean={hand["mean"][j]:.12f}')
        for i, row in enumerate(hand['centered'], 1):
            z = row[j]
            print(f'  row={i:2d}: delta={z:.6f}, delta^2={z*z:.6f}, delta^3={z**3:.6f}')
        print(f'  sum(delta^2)={hand["sum_squares"][j]:.12f}')
        print(f'  sum(delta^3)={hand["sum_cubes"][j]:.12f}')
        print(f'  skewness={hand["skewness"][j]:.12f}')
    print('\nStep 3: inclusive counts, smoothed probabilities and tail scores')
    for i in range(10):
        for j in range(2):
            cl, cr = hand['count_left'][i][j], hand['count_right'][i][j]
            print(f'row={i+1:2d}, feature={j+1}: counts=({cl},{cr}), '
                  f'F=({cl+1}/11,{cr+1}/11), '
                  f'L={hand["left"][i][j]:.12f}, R={hand["right"][i][j]:.12f}')
    print('\nStep 4: per-feature seed contributions and total seed score')
    for i, parts in enumerate(hand['seed_parts'], 1):
        print(f'row={i:2d}: {parts[0]:.12f} + {parts[1]:.12f} = {hand["seeds"][i-1]:.12f}')
    print('sorted seeds:', hand['ordered'])
    print('linear quantile position (0-based):', hand['position'])
    print(f'q90={hand["threshold"]:.12f}; A={[i+1 for i in hand["A"]]}; N={[i+1 for i in hand["N"]]}')
    print('\nStep 5: group means, relative tail levels and learned weights')
    for j in range(2):
        for name, means in hand['means'].items():
            group = hand['A'] if name.endswith('A') else hand['N']
            values = hand['left'] if name.startswith('left') else hand['right']
            summands = ' + '.join(f'{values[i][j]:.12f}' for i in group)
            print(f'feature={j+1}, mean_{name}=({summands})/{len(group)}={means[j]:.12f}')
        print(f'  alpha_L={hand["alpha_left"][j]:.12f}, alpha_R={hand["alpha_right"][j]:.12f}')
        print(f'  w_L={hand["weights_left"][j]:.12f}, w_R={1-hand["weights_left"][j]:.12f}')
    print('\nStep 6: weighted contributions and final score for every row')
    for i, parts in enumerate(hand['contributions'], 1):
        print(f'row={i:2d}: {parts[0]:.12f} + {parts[1]:.12f} = {hand["scores"][i-1]:.12f}')
    print('\nStep 7: new query outside train, fixed-reference protocol')
    q = model.explain([[1000, -1000]])
    expected_query = ((1-hand['weights_left'][0])+hand['weights_left'][1])*math.log(11)
    np.testing.assert_allclose(q['left_probabilities'], [[1, 1/11]], rtol=0, atol=1e-12)
    np.testing.assert_allclose(q['right_probabilities'], [[1/11, 1]], rtol=0, atol=1e-12)
    np.testing.assert_allclose(q['scores'], [expected_query], rtol=0, atol=1e-12)
    print(f'query=[1000,-1000], F_L=[1,1/11], F_R=[1/11,1], score={expected_query:.12f}')
    print('\nPASS: all intermediate values and final scores match ECODBackground (atol=1e-12).')


if __name__ == '__main__':
    main()
