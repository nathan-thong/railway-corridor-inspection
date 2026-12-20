"""Analytic local-metre truth for directed horizontal projection.

All coordinates are synthetic. Expected values come from elementary geometry,
with no random sampling. Absolute tolerance is 1e-8 m for floating-point math.
"""

import json
from hashlib import sha256
import subprocess
import sys

import laspy
import numpy as np
import pytest

from corridorlens.geometry import TrackAlignment, evaluate_reference, project_points, summarize_coverage
from corridorlens.pointcloud import prepare_point_cloud


def assert_metres(actual, expected):
    np.testing.assert_allclose(actual, expected, rtol=0, atol=1e-8)


def test_straight_diagonal_and_grade():
    # Unit tangent (3/5, 4/5); left normal (-4/5, 3/5).
    alignment = TrackAlignment([[0, 0, 2], [6, 8, 12]])
    points = [[1.4, 5.2, 11], [4.6, 2.8, 4], [0, 0, 2], [6, 8, 12]]
    result = project_points(points, alignment, max_lateral_distance=3)
    assert_metres(alignment.length, 10)
    assert list(result.status) == ['valid'] * 4
    assert_metres(result.chainage, [5, 5, 0, 10])
    assert_metres(result.lateral, [2, -2, 0, 0])
    assert_metres(result.height, [4, -3, 0, 0])


def test_reversing_direction_changes_chainage_and_lateral_sign():
    alignment = TrackAlignment([[6, 8, 12], [0, 0, 2]])
    result = project_points([[-0.4, 2.8, 9]], alignment, max_lateral_distance=3)
    assert list(result.status) == ['valid']
    # Original chainage 2, lateral +2, reference height 4.
    assert_metres(result.chainage, [8])
    assert_metres(result.lateral, [-2])
    assert_metres(result.height, [5])


def test_piecewise_alignment_and_shared_vertex():
    alignment = TrackAlignment([[0, 0, 0], [10, 0, 2], [10, 10, 6]])
    result = project_points([[3, -1, 2.6], [12, 6, 6.4], [10, 0, 2]], alignment,
                            max_lateral_distance=3)
    assert list(result.status) == ['valid'] * 3
    assert_metres(alignment.length, 20)
    assert_metres(result.chainage, [3, 16, 10])
    assert_metres(result.lateral, [-1, -2, 0])
    assert_metres(result.height, [2, 2, 0])


def test_collinear_internal_vertex_with_lateral_offset_is_unambiguous():
    alignment = TrackAlignment([[0, 0, 0], [10, 0, 2], [20, 0, 4]])
    result = project_points([[10, 1, 3], [10, -1, 1]], alignment, max_lateral_distance=2)
    assert list(result.status) == ['valid', 'valid']
    assert_metres(result.chainage, [10, 10])
    assert_metres(result.lateral, [1, -1])
    assert_metres(result.height, [1, -1])


def test_sampled_arc_chord_truth_with_deterministic_noise_and_gap():
    # A radius-10 quarter circle approximated by two 45-degree chords.
    # At each chord midpoint, outward radial displacement is negative left offset.
    radius = 10.0
    angles = np.array([0, np.pi / 4, np.pi / 2])
    vertices = np.column_stack((radius * np.cos(angles), radius * np.sin(angles), np.zeros(3)))
    alignment = TrackAlignment(vertices)
    chord_length = 2 * radius * np.sin(np.pi / 8)
    chord_mid_radius = radius * np.cos(np.pi / 8)
    rng = np.random.default_rng(421)
    offsets = rng.uniform(-0.2, 0.2, size=4)
    heights = rng.uniform(-0.03, 0.03, size=4)
    # Two observations at the first and last quarter-chord locations leave a gap.
    fractions = np.array([0.25, 0.25, 1.75, 1.75])
    points = []
    for fraction, offset, height in zip(fractions, offsets, heights):
        segment = int(fraction)
        t = fraction - segment
        a, b = angles[segment:segment + 2]
        # Independently evaluate the chord interpolation and its outward normal.
        midpoint_angle = (a + b) / 2
        xy = radius * ((1 - t) * np.array([np.cos(a), np.sin(a)])
                       + t * np.array([np.cos(b), np.sin(b)]))
        xy += offset * np.array([np.cos(midpoint_angle), np.sin(midpoint_angle)])
        points.append([*xy, height])
    result = project_points(points, alignment, max_lateral_distance=1)
    assert list(result.status) == ['valid'] * 4
    assert_metres(alignment.length, 2 * chord_length)
    assert_metres(result.chainage, fractions * chord_length)
    assert_metres(result.lateral, -offsets)
    assert_metres(result.height, heights)
    # Circle-to-chord sagitta is known independently at the chord midpoint.
    assert_metres(radius - chord_mid_radius, radius * (1 - np.cos(np.pi / 8)))
    coverage = summarize_coverage(result, alignment, interval_length=4, minimum_points=2)
    assert [b['point_count'] for b in coverage] == [2, 0, 0, 2]
    assert [b['status'] for b in coverage] == ['observed', 'unknown', 'unknown', 'observed']


def test_ambiguous_projection_and_outside_states():
    # Parallel legs are 4 m apart, connected at x=10.
    alignment = TrackAlignment([[0, 0, 0], [10, 0, 0], [10, 4, 0], [0, 4, 0]])
    result = project_points([[3, 2, 1], [-2, 0, 0], [5, -5, 0]], alignment,
                            max_lateral_distance=3)
    assert list(result.status) == ['ambiguous_projection', 'outside_alignment', 'outside_lateral_limit']
    for values in (result.chainage, result.lateral, result.height):
        assert np.isnan(values).all()


def test_coverage_marks_sparse_and_empty_intervals_unknown():
    alignment = TrackAlignment([[0, 0, 0], [12, 0, 0]])
    result = project_points([[0, 0, 0], [2, 0, 0], [9, 0, 0], [12, 0, 0], [5, 8, 0]],
                            alignment, max_lateral_distance=2)
    bins = summarize_coverage(result, alignment, interval_length=4, minimum_points=2)
    assert [(b['start'], b['end'], b['point_count'], b['status']) for b in bins] == [
        (0, 4, 2, 'observed'), (4, 8, 0, 'unknown'), (8, 12, 2, 'observed')]


@pytest.mark.parametrize('vertices', [[], [[0, 0, 0]], [[0, 0, 0], [0, 0, 1]],
                                      [[0, 0, 0], [1, 0, float('nan')]], [[0, 0], [1, 0]]])
def test_invalid_alignment_rejected(vertices):
    with pytest.raises(ValueError):
        TrackAlignment(vertices)


@pytest.mark.parametrize('points', [[[1, 2]], [[1, 2, float('inf')]]])
def test_invalid_points_rejected(points):
    with pytest.raises(ValueError):
        project_points(points, TrackAlignment([[0, 0, 0], [10, 0, 0]]), max_lateral_distance=2)


@pytest.mark.parametrize('limit', [0, -1, float('nan'), float('inf')])
def test_invalid_lateral_limit_rejected(limit):
    with pytest.raises(ValueError):
        project_points([[1, 0, 0]], TrackAlignment([[0, 0, 0], [10, 0, 0]]),
                       max_lateral_distance=limit)


def test_partial_final_coverage_interval_and_boundary():
    alignment = TrackAlignment([[0, 0, 0], [10, 0, 0]])
    result = project_points([[4, 2, 0], [8, 0, 0], [10, 0, 0]], alignment,
                            max_lateral_distance=2)
    assert list(result.status) == ['valid'] * 3
    bins = summarize_coverage(result, alignment, interval_length=4, minimum_points=2)
    assert [(b['start'], b['end'], b['point_count'], b['status']) for b in bins] == [
        (0, 4, 0, 'unknown'), (4, 8, 1, 'unknown'), (8, 10, 2, 'observed')]


def test_coverage_avoids_zero_width_terminal_bin_from_roundoff():
    length = 0.30000000000000004
    alignment = TrackAlignment([[0, 0, 0], [length, 0, 0]])
    result = project_points([[0, 0, 0], [length, 0, 0]], alignment, max_lateral_distance=1)
    bins = summarize_coverage(result, alignment, interval_length=0.1)
    assert len(bins) == 3
    assert all(b['end'] > b['start'] for b in bins)
    assert bins[-1]['end'] == length
    assert sum(b['point_count'] for b in bins) == 2


@pytest.mark.parametrize('length, minimum', [(0, 1), (-1, 1), (float('nan'), 1), (1, 0), (1, 1.5)])
def test_invalid_coverage_settings_rejected(length, minimum):
    alignment = TrackAlignment([[0, 0, 0], [10, 0, 0]])
    result = project_points([[1, 0, 0]], alignment, max_lateral_distance=2)
    with pytest.raises(ValueError):
        summarize_coverage(result, alignment, interval_length=length, minimum_points=minimum)


def run_cli(*args):
    return subprocess.run([sys.executable, '-m', 'corridorlens', *map(str, args)],
                          capture_output=True, text=True, check=False)


def test_geometry_demo_is_chunk_invariant():
    reports = []
    for size in (1, 7, 100):
        command = run_cli('geometry-demo', '--chunk-size', size)
        assert command.returncode == 0, command.stderr
        report = json.loads(command.stdout)
        # Each invocation creates a distinct temporary source path.
        report.pop('source')
        reports.append(report)
    assert reports[0] == reports[1] == reports[2]
    report = reports[0]
    assert report['decoded_point_count'] == report['projection_counts']['valid'] == 64
    assert all(value == pytest.approx(0, abs=1e-8) for value in report['synthetic_ground_truth'].values())
    assert sum(interval['point_count'] for interval in report['coverage']) == 64


def test_supplied_reference_cli_and_streaming_evaluation(tmp_path):
    header = laspy.LasHeader(point_format=3, version='1.2')
    header.scales = np.full(3, 0.001)
    cloud = laspy.LasData(header)
    cloud.x = [100, 102, 109, 110, 105]
    cloud.y = [200, 201, 200, 200, 205]
    cloud.z = [10, 10, 10, 10, 10]
    path = tmp_path / 'synthetic.las'
    cloud.write(path)
    reference = {
        'vertices_source': [[100, 200, 10], [110, 200, 10]],
        'origin_source': [100, 200, 10], 'local_metric': True,
        'coordinate_provenance': 'Synthetic local metre coordinates',
        'reference_provenance': 'Analytic horizontal line from x=100 to x=110',
        'source_sha256': sha256(path.read_bytes()).hexdigest(),
    }
    reference_path = tmp_path / 'reference.json'
    reference_path.write_text(json.dumps(reference), encoding='utf-8')
    alignment = TrackAlignment([[0, 0, 0], [10, 0, 0]])
    evaluations = []
    for size in (1, 3, 100):
        command = run_cli('geometry', path, reference_path, '--max-lateral-distance', 2,
                          '--interval-length', 4, '--minimum-points', 2, '--chunk-size', size)
        assert command.returncode == 0, command.stderr
        report = json.loads(command.stdout)
        assert report['decoded_point_count'] == 5
        assert report['reference_provenance'] == reference['reference_provenance']
        assert report['coordinate_frame']['origin'] == [100, 200, 10]
        assert report['projection_counts'] == {'valid': 4, 'outside_alignment': 0,
                                               'outside_lateral_limit': 1, 'ambiguous_projection': 0}
        assert [(b['point_count'], b['status']) for b in report['coverage']] == [
            (2, 'observed'), (0, 'unknown'), (2, 'observed')]
        prepared = prepare_point_cloud(path, origin=reference['origin_source'], local_metric=True,
                                       provenance=reference['coordinate_provenance'], chunk_size=size)
        evaluation = evaluate_reference(prepared, alignment, max_lateral_distance=2,
                                        interval_length=4, minimum_points=2)
        assert all(report[key] == value for key, value in evaluation.items())
        evaluations.append(evaluation)
    assert evaluations[0] == evaluations[1] == evaluations[2]

    # A valid LAS container with no observations fails the geometry eligibility gate.
    empty_path = tmp_path / 'empty.las'
    laspy.LasData(header).write(empty_path)
    command = run_cli('geometry', empty_path, reference_path, '--max-lateral-distance', 2,
                      '--interval-length', 4)
    assert command.returncode == 2
    assert 'Ineligible point cloud' in command.stderr
    assert not command.stdout

    # A source-specific reference cannot be silently reused for another file.
    reference['source_sha256'] = '0' * 64
    reference_path.write_text(json.dumps(reference), encoding='utf-8')
    command = run_cli('geometry', path, reference_path, '--max-lateral-distance', 2,
                      '--interval-length', 4)
    assert command.returncode == 2
    assert 'SHA-256 does not match' in command.stderr
    assert not command.stdout
