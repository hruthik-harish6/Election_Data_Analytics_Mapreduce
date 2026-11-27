import pandas as pd

from exit_poll import (
    EXIT_POLL_PARTIES,
    make_demo_exit_poll,
    summarize_exit_poll,
    validate_exit_poll_data,
)


def test_demo_data_is_valid_and_synthetic_dataset_has_all_constituencies():
    constituencies = ["Alpha", "Beta"]
    demo = make_demo_exit_poll(constituencies)
    assert len(demo) == 20
    assert validate_exit_poll_data(demo, constituencies) == []
    assert set(demo["Constituency"]) == set(constituencies)


def test_summary_counts_and_percentages():
    data = pd.DataFrame(
        {
            "Constituency": ["Alpha", "Alpha", "Beta", "Beta"],
            "Party_Preference": ["BJP", "BJP", "INC", "Other"],
        }
    )
    summary = summarize_exit_poll(data)
    values = summary.set_index("Party")
    assert int(values.loc["BJP", "Responses"]) == 2
    assert float(values["Share_Percent"].sum()) == 100.0
    assert set(summary["Party"]) == set(EXIT_POLL_PARTIES)


def test_invalid_party_is_rejected():
    data = pd.DataFrame(
        {"Constituency": ["Alpha"], "Party_Preference": ["Unknown Party"]}
    )
    assert "Unsupported party preference(s): Unknown Party" in validate_exit_poll_data(
        data, ["Alpha"]
    )


def test_empty_summary_is_safe():
    result = summarize_exit_poll(pd.DataFrame(columns=["Constituency", "Party_Preference"]))
    assert result.empty
    assert list(result.columns) == ["Party", "Responses", "Share_Percent"]


def test_uploaded_exit_poll_dataset_uses_its_own_schema():
    # An uploaded Exit Poll CSV has its own schema and is not an election-results CSV.
    from mapreduce_engine import validate_data

    uploaded = pd.DataFrame(
        {
            "Constituency": ["Alpha", "Beta"],
            "Party_Preference": ["BJP", "INC"],
        }
    )
    assert validate_exit_poll_data(uploaded) == []
    assert validate_data(uploaded)  # It must not pass the main election-results validator.
