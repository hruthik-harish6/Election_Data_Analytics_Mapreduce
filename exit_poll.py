"""Helpers for the anonymous, educational Exit Poll Analysis module.

The bundled sample responses are synthetic demonstration data. They are not
real voter responses, official exit-poll results, or an election forecast.
"""
from __future__ import annotations

import pandas as pd

EXIT_POLL_REQUIRED = ["Constituency", "Party_Preference"]
EXIT_POLL_PARTIES = ["BJP", "INC", "JD(S)", "Other"]


def validate_exit_poll_data(
    frame: pd.DataFrame,
    valid_constituencies: list[str] | None = None,
) -> list[str]:
    """Return validation errors for anonymous exit-poll responses."""
    missing = [column for column in EXIT_POLL_REQUIRED if column not in frame.columns]
    if missing:
        return ["Missing required columns: " + ", ".join(missing)]

    errors: list[str] = []
    if frame[EXIT_POLL_REQUIRED].isnull().any().any():
        errors.append("Constituency and Party_Preference cannot be blank")

    invalid_parties = sorted(
        set(frame["Party_Preference"].dropna().astype(str).str.strip())
        - set(EXIT_POLL_PARTIES)
    )
    if invalid_parties:
        errors.append("Unsupported party preference(s): " + ", ".join(invalid_parties))

    if valid_constituencies is not None:
        known = set(map(str, valid_constituencies))
        unknown = sorted(
            set(frame["Constituency"].dropna().astype(str).str.strip()) - known
        )
        if unknown:
            errors.append("Unknown constituency name(s): " + ", ".join(unknown))

    return errors


def summarize_exit_poll(frame: pd.DataFrame) -> pd.DataFrame:
    """Count party preferences and calculate their percentage of responses."""
    if frame.empty:
        return pd.DataFrame(columns=["Party", "Responses", "Share_Percent"])

    counts = frame["Party_Preference"].value_counts().reindex(EXIT_POLL_PARTIES, fill_value=0)
    total = int(counts.sum())
    summary = pd.DataFrame({"Party": counts.index, "Responses": counts.values})
    summary["Share_Percent"] = (summary["Responses"] / total * 100).round(1)
    return summary.sort_values(
        ["Responses", "Party"], ascending=[False, True]
    ).reset_index(drop=True)


def make_demo_exit_poll(constituencies: list[str]) -> pd.DataFrame:
    """Create deterministic, explicitly synthetic responses for dashboard demos."""
    patterns = [
        {"BJP": 4, "INC": 3, "JD(S)": 1, "Other": 2},
        {"BJP": 3, "INC": 4, "JD(S)": 1, "Other": 2},
        {"BJP": 5, "INC": 2, "JD(S)": 1, "Other": 2},
        {"BJP": 4, "INC": 2, "JD(S)": 2, "Other": 2},
        {"BJP": 3, "INC": 3, "JD(S)": 2, "Other": 2},
        {"BJP": 4, "INC": 4, "JD(S)": 1, "Other": 1},
        {"BJP": 5, "INC": 3, "JD(S)": 1, "Other": 1},
    ]
    rows: list[dict[str, str]] = []
    for index, constituency in enumerate(constituencies):
        pattern = patterns[index % len(patterns)]
        for party in EXIT_POLL_PARTIES:
            rows.extend(
                {"Constituency": str(constituency), "Party_Preference": party}
                for _ in range(pattern[party])
            )
    return pd.DataFrame(rows, columns=EXIT_POLL_REQUIRED)
