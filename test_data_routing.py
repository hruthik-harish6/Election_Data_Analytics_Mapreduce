from pathlib import Path

import pandas as pd

from data_routing import select_election_dataset
from mapreduce_engine import run_mapreduce, validate_data


ROOT = Path(__file__).parent


def test_exit_poll_csv_cannot_replace_main_results_dataset():
    bundled = pd.read_csv(ROOT / "data" / "karnataka_lok_sabha_2024.csv")
    exit_poll = pd.read_csv(ROOT / "data" / "exit_poll_demo.csv")

    selected, source, warning = select_election_dataset(exit_poll, bundled)

    assert len(selected) == 28
    assert validate_data(selected) == []
    assert source.startswith("Bundled 2024 dataset")
    assert warning is not None
    assert "Exit Poll" in warning
    result = run_mapreduce(selected, workers=4)
    seats = result.party_summary.set_index("Party")["Seats_Won"].to_dict()
    assert seats == {"BJP": 17, "INC": 9, "JD(S)": 2}


def test_valid_custom_election_csv_is_accepted():
    bundled = pd.read_csv(ROOT / "data" / "karnataka_lok_sabha_2024.csv")
    selected, source, warning = select_election_dataset(bundled.copy(), bundled)

    assert len(selected) == 28
    assert source == "Uploaded election-results CSV"
    assert warning is None


def test_election_csv_without_margin_band_gets_derived_column():
    bundled = pd.read_csv(ROOT / "data" / "karnataka_lok_sabha_2024.csv")
    uploaded = bundled.drop(columns=["Margin_Band"])

    selected, source, warning = select_election_dataset(uploaded, bundled)

    assert source == "Uploaded election-results CSV"
    assert warning is None
    assert "Margin_Band" in selected.columns
    assert selected["Margin_Band"].notna().all()
