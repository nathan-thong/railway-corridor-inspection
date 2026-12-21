"""Independent synthetic truth for demonstration envelope inspection."""

import json

import numpy as np
import pytest

from corridorlens.clearance import Envelope, inspect_clearance
from corridorlens.geometry import TrackAlignment
from corridorlens.pointcloud import prepare_point_cloud
import laspy


def config(**changes):
    result = {
        "version": "test-1",
        "units": "m",
        "provenance": "Synthetic rectangle defined in this test",
        "vertices": [[-2, 1], [2, 1], [2, 5], [-2, 5]],
        "boundary_tolerance_m": 0.25,
    }
    result.update(changes)
    return result


def test_rectangle_metric_boundary_and_inclusive_tolerance():
    envelope = Envelope.from_dict(config())
    status, distance = envelope.classify([
        [0, 3], [0, 1], [2, 5], [0, 1.25], [0, 0.75],
        [0, 1.251], [0, 0.749], [2.2, 5.2], [3, 6],
    ])
    assert list(status) == [
        "candidate", "boundary_uncertainty", "boundary_uncertainty",
        "boundary_uncertainty", "boundary_uncertainty", "candidate",
        "outside_envelope", "outside_envelope", "outside_envelope",
    ]
    np.testing.assert_allclose(distance, [2, 0, 0, .25, .25, .251, .251,
                                          np.sqrt(.08), np.sqrt(2)])


def test_concave_polygon_and_finite_segment_distance():
    # L-shaped polygon leaves the upper-right quadrant outside.
    envelope = Envelope.from_dict(config(vertices=[
        [0, 0], [4, 0], [4, 1], [1, 1], [1, 4], [0, 4]
    ]))
    status, distance = envelope.classify([[.5, 2], [2, 2], [4.2, 1.2], [5, 2]])
    assert list(status) == ["candidate", "outside_envelope", "outside_envelope", "outside_envelope"]
    # The nearest edge for (4.2, 1.2) is the endpoint (4, 1).
    np.testing.assert_allclose(distance, [.5, 1, np.sqrt(.08), np.sqrt(2)])


@pytest.mark.parametrize("changes", [
    {"version": ""}, {"provenance": ""}, {"units": "ft"},
    {"boundary_tolerance_m": -1}, {"boundary_tolerance_m": float("nan")},
    {"boundary_tolerance_m": float("inf")},
    {"vertices": [[0, 0], [1, 0]]},
    {"vertices": [[0, 0], [1, 0], [2, 0]]},
    {"vertices": [[0, 0], [2, 2], [0, 2], [2, 0]]},
    {"vertices": [[0, 0], [1, 0], [1, 0], [0, 1]]},
    {"vertices": [[0, 0], [1, 0], [0, float("inf")]]},
])
def test_invalid_envelope_rejected(changes):
    with pytest.raises(ValueError):
        Envelope.from_dict(config(**changes))


def make_cloud(tmp_path, xyz, chunk_size):
    path = tmp_path / "synthetic.las"
    header = laspy.LasHeader(point_format=6, version="1.4")
    header.scales = np.full(3, .001)
    cloud = laspy.LasData(header)
    cloud.x, cloud.y, cloud.z = np.asarray(xyz, dtype=float).T
    cloud.write(path)
    return prepare_point_cloud(path, origin=(0, 0, 0), local_metric=True,
                               provenance="Independent synthetic test in metres",
                               chunk_size=chunk_size)


def test_inspection_counts_coverage_and_chunk_invariance(tmp_path):
    # Straight eastward reference at zero elevation. Each position is independently labelled.
    xyz = [[1, 0, 3], [2, 0, 1], [3, 0, 0], [5, 0, 3],
           [5, 0, 5], [9, 0, 0], [12, 0, 3], [-1, 0, 3], [7, 8, 3]]
    alignment = TrackAlignment([[0, 0, 0], [12, 0, 0]])
    reports = []
    for size in (1, 3, 100):
        cloud = make_cloud(tmp_path, xyz, size)
        reports.append(inspect_clearance(
            cloud, alignment, {"version": "test-reference", "provenance": "Synthetic straight line"},
            Envelope.from_dict(config()), max_lateral_distance=3,
            interval_length=4, minimum_points=3, evidence_limit=2))
    assert reports[0] == reports[1] == reports[2]
    report = reports[0]
    json.dumps(report, allow_nan=False)
    counts = report["point_counts"]
    assert {k: counts[k] for k in (
        "candidate", "boundary_uncertainty", "outside_envelope", "outside_alignment",
        "outside_lateral_limit", "ambiguous_projection"
    )} == dict(candidate=3, boundary_uncertainty=2, outside_envelope=2,
               outside_alignment=1, outside_lateral_limit=1, ambiguous_projection=0)
    bins = report["coverage"]
    assert [b["point_count"] for b in bins] == [3, 2, 2]
    assert [b["status"] for b in bins] == [
        "candidate_observed", "candidate_observed", "candidate_observed"]
    assert [b["coverage_sufficient"] for b in bins] == [True, False, False]
    assert [e["source_record_index"] for e in report["evidence"]] == [0, 1]
    assert len({e["evidence_id"] for e in report["evidence"]}) == 2
    assert report["run_id"]


def test_boundary_only_and_empty_intervals_are_not_clear(tmp_path):
    cloud = make_cloud(tmp_path, [[1, 0, 1], [2, 0, 0]], 1)
    alignment = TrackAlignment([[0, 0, 0], [12, 0, 0]])
    report = inspect_clearance(
        cloud, alignment, {"version": "test-reference", "provenance": "Synthetic straight line"},
        Envelope.from_dict(config()), max_lateral_distance=3,
        interval_length=4, minimum_points=1)
    bins = report["coverage"]
    assert bins[0]["boundary_count"] == 1
    assert bins[0]["status"] == "insufficient_observations"
    assert [b["status"] for b in bins[1:]] == ["insufficient_observations"] * 2
    assert [b["point_count"] for b in bins] == [2, 0, 0]


def test_cutoff_must_cover_polygon_and_boundary_band(tmp_path):
    cloud = make_cloud(tmp_path, [[1, 0, 3]], 1)
    alignment = TrackAlignment([[0, 0, 0], [12, 0, 0]])
    with pytest.raises(ValueError):
        inspect_clearance(
            cloud, alignment, {"version": "test-reference", "provenance": "Synthetic straight line"},
            Envelope.from_dict(config()), max_lateral_distance=2,
            interval_length=4)

def test_graded_bent_reference_uses_relative_height(tmp_path):
    # First segment rises 2 m over 10 m. Second runs north and rises 4 m.
    # At (3, 1), reference Z is 0.6. At (9, 6), it is 4.4.
    cloud = make_cloud(tmp_path, [[3, 1, 3.6], [9, 6, 7.4]], 1)
    alignment = TrackAlignment([[0, 0, 0], [10, 0, 2], [10, 10, 6]])
    report = inspect_clearance(
        cloud, alignment, {"version": "test-reference", "provenance": "Synthetic bend"},
        Envelope.from_dict(config()), max_lateral_distance=3, interval_length=10)
    assert report["point_counts"]["candidate"] == 2
    for evidence, expected in zip(report["evidence"], [(3, 1, 3), (16, 1, 3)]):
        np.testing.assert_allclose(
            [evidence["chainage_m"], evidence["lateral_m"], evidence["height_m"]], expected,
            atol=1e-8, rtol=0)


def test_ambiguous_projection_is_counted_without_candidate(tmp_path):
    cloud = make_cloud(tmp_path, [[3, 2, 3]], 1)
    alignment = TrackAlignment([[0, 0, 0], [10, 0, 0], [10, 4, 0], [0, 4, 0]])
    report = inspect_clearance(
        cloud, alignment, {"version": "test-reference", "provenance": "Synthetic parallel legs"},
        Envelope.from_dict(config()), max_lateral_distance=3, interval_length=4)
    assert report["point_counts"]["ambiguous_projection"] == 1
    assert report["point_counts"]["candidate"] == 0
    assert report["evidence"] == []
    assert all(b["status"] == "insufficient_observations" for b in report["coverage"])


def test_no_candidate_observed_and_evidence_limit_do_not_change_run_identity(tmp_path):
    cloud = make_cloud(tmp_path, [[1, 0, 0], [2, 0, 3], [3, 0, 3], [6, 0, 0]], 2)
    alignment = TrackAlignment([[0, 0, 0], [12, 0, 0]])
    args = (cloud, alignment, {"version": "test-reference"}, Envelope.from_dict(config()))
    full = inspect_clearance(*args, max_lateral_distance=3, interval_length=4)
    limited = inspect_clearance(*args, max_lateral_distance=3, interval_length=4, evidence_limit=1)
    assert full["run_id"] == limited["run_id"]
    assert limited["evidence"] == full["evidence"][:1]
    assert limited["evidence_truncated"] is True
    assert [b["status"] for b in full["coverage"]] == [
        "candidate_observed", "no_candidate_observed", "insufficient_observations"]

def test_inspection_demo_cli(tmp_path):
    import subprocess
    import sys

    def run(*args):
        output = tmp_path / "report.json"
        result = subprocess.run(
            [sys.executable, "-m", "corridorlens", "inspect-demo", "--output", str(output), *args],
            check=True, text=True, capture_output=True)
        report = json.loads(result.stdout)
        assert json.loads(output.read_text(encoding="utf-8")) == report
        return report

    first = run("--chunk-size", "1")
    second = run("--chunk-size", "100")
    assert first == second
    counts = first["point_counts"]
    assert [counts[k] for k in ("candidate", "boundary_uncertainty", "outside_envelope",
                                "outside_alignment", "outside_lateral_limit")] == [3, 4, 4, 1, 1]
    changed = run("--boundary-tolerance", "0.10")
    counts = changed["point_counts"]
    assert [counts[k] for k in ("candidate", "boundary_uncertainty", "outside_envelope")] == [3, 5, 3]
    assert changed["run_id"] != first["run_id"]

def test_diagonal_chainage_boundary_is_chunk_invariant(tmp_path):
    alignment = TrackAlignment([[0, 0, 0], [12, 16, 0]])
    reports = []
    for size in (1, 4):
        cloud = make_cloud(tmp_path, [[-.404, 1.553, 2], [1.2, 1.6, 2], [3, 4, 2], [6, 8, 2]], size)
        reports.append(inspect_clearance(
            cloud, alignment, {"version": "test-reference"},
            Envelope.from_dict(config()), max_lateral_distance=3,
            interval_length=1))
    assert reports[0] == reports[1]
    assert reports[0]["point_counts"]["candidate"] == 4
    assert reports[0]["evidence"][0]["chainage_m"] == pytest.approx(1)
    assert [b["point_count"] for b in reports[0]["coverage"]][:3] == [0, 1, 1]


def test_direct_inspection_rejects_mismatched_source_hash(tmp_path):
    cloud = make_cloud(tmp_path, [[1, 0, 3]], 1)
    alignment = TrackAlignment([[0, 0, 0], [12, 0, 0]])
    with pytest.raises(ValueError, match="SHA-256"):
        inspect_clearance(
            cloud, alignment, {"version": "test-reference", "source_sha256": "0" * 64},
            Envelope.from_dict(config()), max_lateral_distance=3, interval_length=4)


@pytest.mark.parametrize("input_name", ["source", "reference", "envelope"])
@pytest.mark.parametrize("alias_kind", ["direct", "hardlink"])
def test_inspect_cli_rejects_output_alias_and_preserves_inputs(tmp_path, input_name, alias_kind):
    import os
    import subprocess
    import sys

    make_cloud(tmp_path, [[1, 0, 3]], 1)
    source = tmp_path / "synthetic.las"
    reference = tmp_path / "reference.json"
    envelope = tmp_path / "envelope.json"
    reference.write_text(json.dumps({
        "vertices_source": [[0, 0, 0], [12, 0, 0]],
        "origin_source": [0, 0, 0], "local_metric": True,
        "coordinate_provenance": "Synthetic metres",
        "reference_provenance": "Synthetic straight line",
    }), encoding="utf-8")
    envelope.write_text(json.dumps(config()), encoding="utf-8")
    inputs = {"source": source, "reference": reference, "envelope": envelope}
    before = {name: path.read_bytes() for name, path in inputs.items()}
    if alias_kind == "hardlink":
        alias = tmp_path / "output-alias"
        try:
            os.link(inputs[input_name], alias)
        except OSError as exc:
            pytest.skip(f"Hardlink creation unavailable in this environment: {exc}")
    else:
        alias = inputs[input_name]
    result = subprocess.run([
        sys.executable, "-m", "corridorlens", "inspect", str(source),
        str(reference), str(envelope), "--max-lateral-distance", "3",
        "--interval-length", "4", "--output", str(alias),
    ], text=True, capture_output=True)
    assert result.returncode != 0
    assert "output" in result.stderr.lower()
    assert {name: path.read_bytes() for name, path in inputs.items()} == before
    assert alias.read_bytes() == before[input_name]
