"""Tests for measure.py: cost formula, averages and grade counting."""

import pytest

import measure
from brewbuddy import config


def test_cost_uses_the_answering_models_prices():
    row = {"input_tokens": 1_000_000, "output_tokens": 1_000_000}
    big = config.PRICES_USD_PER_1M[config.BIG_MODEL]
    assert measure.cost_usd(row, config.BIG_MODEL) == pytest.approx(big["input"] + big["output"])


def test_skipped_calls_cost_zero_but_stay_in_the_average():
    rows = [{"input_tokens": 1000, "output_tokens": 100}, {"input_tokens": 0, "output_tokens": 0}]
    s = measure.summarize(rows, [config.SMALL_MODEL, None], [1.0, 0.0])
    assert s["avg_in"] == 500  # the skipped call counts as 0 in the average
    assert s["llm_calls"] == 1
    p = config.PRICES_USD_PER_1M[config.SMALL_MODEL]
    expected = (1000 / 1e6 * p["input"] + 100 / 1e6 * p["output"]) / 2 * 1000 * config.USD_TO_INR
    assert s["cost_inr_per_1000"] == pytest.approx(expected)


def test_baseline_latency_subtracts_retry_overhead():
    rows = [{"question": "q", "latency_s": 10.5}]
    assert measure.baseline_latencies(rows, {"q": 10.0}) == [pytest.approx(0.5)]
    assert measure.baseline_latencies(rows, {"q": 99.0}) == [0.0]  # never negative


def test_count_good_handles_bold_and_ok(tmp_path):
    f = tmp_path / "g.md"
    f.write_text("| Q | Baseline | Improved |\n|---|---|---|\n| 1 | Good | **Bad** |\n| 2 | OK | Good |\n",
                 encoding="utf-8")
    assert measure.count_good(str(f), "Baseline") == "1/2"
    assert measure.count_good(str(f), "Improved") == "1/2"
    assert measure.count_good(str(tmp_path / "missing.md"), "Baseline") == "not graded"
