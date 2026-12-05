import pytest

from alpr.evaluation import end_to_end_exact_match_accuracy, paired_group_bootstrap_delta


def test_end_to_end_counts_detector_misses_as_failures():
    assert end_to_end_exact_match_accuracy(["A1", "B2", "C3"], ["A1", "", "wrong"]) == pytest.approx(1 / 3)


def test_end_to_end_validates_lengths_and_empty_inputs():
    with pytest.raises(ValueError):
        end_to_end_exact_match_accuracy([], [])
    with pytest.raises(ValueError):
        end_to_end_exact_match_accuracy(["A"], [])


def test_group_bootstrap_returns_paired_interval():
    result = paired_group_bootstrap_delta(
        ["A1", "A1", "B2", "C3"],
        ["A1", "", "B2", "wrong"],
        ["A1", "A1", "B2", "C3"],
        ["v1", "v1", "v2", "v3"],
        n_resamples=300,
        seed=7,
    )
    assert result["candidate_accuracy"] == 1.0
    assert result["baseline_accuracy"] == 0.5
    assert result["observed_delta"] == 0.5
    assert result["n_groups"] == 3


def test_group_bootstrap_rejects_single_cluster():
    with pytest.raises(ValueError):
        paired_group_bootstrap_delta(["A"], ["A"], ["A"], ["v1"], n_resamples=100)
