import pandas as pd
import pytest

import data

SPY_TEXT = """Date,Close/Last,Volume,Open,High,Low
01/04/2023,$385.00,"85,934,100",$383.00,$386.00,$380.00
01/03/2023,381.00,74850730,384.00,386.50,377.80
12/30/2022,382.00,84022170,380.00,382.60,378.40
12/29/2022,383.00,70970530,379.00,384.30,379.00
"""
VIX_TEXT = """DATE,OPEN,HIGH,LOW,CLOSE
12/29/2022,22.00,22.10,21.00,21.44
12/30/2022,21.80,22.60,21.50,21.67
01/03/2023,23.00,23.70,22.70,22.90
01/04/2023,22.90,23.20,21.90,22.01
"""
NEWS_TEXT = "date,event\n2022-12-14,FED\n2022-12-30,CPI\n2023-01-04,JOBS\n"


@pytest.fixture
def folder(tmp_path):
    (tmp_path / "spy.csv").write_text(SPY_TEXT)
    (tmp_path / "VIX_History.csv").write_text(VIX_TEXT)
    (tmp_path / "news_dates.csv").write_text(NEWS_TEXT)
    return tmp_path


def test_unseen_rows_are_hidden_by_default(folder):
    market = data.load_market(folder)
    assert market.index.max() == pd.Timestamp("2022-12-30")


def test_final_test_gets_all_rows(folder):
    market = data.load_market(folder, include_unseen=True)
    assert market.index.max() == pd.Timestamp("2023-01-04")


def test_rows_are_sorted_and_dollar_signs_removed(folder):
    market = data.load_market(folder, include_unseen=True)
    assert market.index.is_monotonic_increasing
    assert market["close"].tolist() == [383, 382, 381, 385]
    assert market["volume"].iloc[-1] == 85_934_100
    assert market["vix"].iloc[0] == 21.44


def test_missing_file_gives_a_clear_message(folder):
    (folder / "spy.csv").unlink()
    with pytest.raises(SystemExit, match="spy.csv"):
        data.load_market(folder)


def test_row_with_a_missing_number_is_removed(folder, capsys):
    broken = SPY_TEXT.replace("70970530", "N/A")
    (folder / "spy.csv").write_text(broken)
    market = data.load_market(folder)
    assert pd.Timestamp("2022-12-29") not in market.index
    assert "2022-12-29" in capsys.readouterr().out


def test_row_with_high_below_low_is_removed(folder):
    broken = SPY_TEXT.replace("384.30,379.00", "370.00,379.00")
    (folder / "spy.csv").write_text(broken)
    assert pd.Timestamp("2022-12-29") not in data.load_market(folder).index


def test_news_is_counted_up_to_each_day(folder):
    market = data.load_market(folder, include_unseen=True)
    assert market["news_count"].tolist() == [1, 2, 2, 3]
    
    
def test_missing_vix_uses_the_day_before(folder):
    broken = VIX_TEXT.replace("12/30/2022,21.80,22.60,21.50,21.67\n", "")
    (folder / "VIX_History.csv").write_text(broken)
    market = data.load_market(folder)
    assert market["vix"].iloc[-1] == 21.44