import pandas as pd
import pytest

import config
import data
import run
from sample import sample_market


@pytest.fixture
def no_real_files(monkeypatch, tmp_path):
    """Use made-up prices and a temporary results folder."""
    asked_for_unseen = []

    def fake_load(include_unseen=False):
        asked_for_unseen.append(include_unseen)
        market = sample_market(days=600)
        market.index = pd.bdate_range("2021-06-01", periods=600)
        if not include_unseen:
            market = market[market.index <= pd.Timestamp(config.PRACTICE_END)]
        return market

    monkeypatch.setattr(data, "load_market", fake_load)
    monkeypatch.setattr(config, "RESULTS_FOLDER", tmp_path)
    return asked_for_unseen


def test_normal_run_never_loads_unseen_data(no_real_files, tmp_path):
    run.main([])
    assert no_real_files == [False]
    assert (tmp_path / "practice" / "report.md").exists()
    assert not (tmp_path / "final").exists()


def test_final_run_stops_without_the_typed_word(no_real_files, monkeypatch, tmp_path):
    monkeypatch.setattr("builtins.input", lambda text: "yes")
    with pytest.raises(SystemExit):
        run.main(["--final"])
    assert True not in no_real_files
    assert not (tmp_path / "final").exists()


def test_final_run_starts_fresh_after_practice_end(no_real_files, monkeypatch, tmp_path):
    monkeypatch.setattr("builtins.input", lambda text: "FROZEN")
    run.main(["--final"])
    trades = pd.read_csv(tmp_path / "final" / "unseen_trades.csv",
                         parse_dates=["entry_day"])
    assert trades["entry_day"].min() > pd.Timestamp(config.PRACTICE_END)
    text = (tmp_path / "final" / "report.md").read_text(encoding="utf-8")
    assert "| Practice | Unseen |" in text


def test_every_run_is_written_in_the_log(no_real_files, monkeypatch, tmp_path):
    monkeypatch.setattr("builtins.input", lambda text: "FROZEN")
    run.main([])
    run.main(["--final"])
    log = pd.read_csv(tmp_path / "run_log.csv")
    assert log["part"].tolist() == ["Practice", "Practice", "Unseen"]
    assert run.times_unseen_was_used() == 1


def test_sample_run_needs_no_price_files(monkeypatch, tmp_path):
    monkeypatch.setattr(config, "RESULTS_FOLDER", tmp_path / "results")
    monkeypatch.setattr(config, "DATA_FOLDER", tmp_path / "empty")
    run.main(["--sample"])
    text = (tmp_path / "results" / "sample" / "report.md").read_text(encoding="utf-8")
    assert "Sample" in text
    assert run.times_unseen_was_used() == 0


def test_a_mistyped_option_is_refused(no_real_files):
    with pytest.raises(SystemExit):
        run.main(["--finl"])
    assert no_real_files == []
