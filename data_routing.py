"""Keep official election-result CSV uploads separate from exit-poll responses."""
from __future__ import annotations

import pandas as pd

from mapreduce_engine import margin_band, validate_data


def select_election_dataset(
    uploaded_frame: pd.DataFrame | None,
    bundled_frame: pd.DataFrame,
) -> tuple[pd.DataFrame, str, str | None]:
    """Return a valid election dataset, falling back safely when upload is wrong.

    Exit-poll response files have a different schema and must never replace the
    constituency-level official-results dataset. When such a file is selected
    in the election uploader, keep the dashboard working with bundled results
    and return a clear instruction to use the Exit Poll uploader instead.
    """
    if uploaded_frame is None:
        return bundled_frame.copy(), "Bundled 2024 dataset", None

    errors = validate_data(uploaded_frame)
    if errors:
        warning = (
            "The uploaded file is not a valid election-results CSV. "
            "The dashboard is continuing with the bundled 2024 Karnataka "
            "results. Upload voter-response data in the separate Exit Poll "
            "CSV uploader below. " + "; ".join(errors)
        )
        return (
            bundled_frame.copy(),
            "Bundled 2024 dataset (fallback after upload validation)",
            warning,
        )

    accepted_frame = uploaded_frame.copy()
    # Normalize numeric fields for sorting/display. Margin_Band is derived by
    # this project, so allow a valid CSV to omit it and calculate it locally.
    accepted_frame["Winner_Votes"] = pd.to_numeric(accepted_frame["Winner_Votes"])
    accepted_frame["Margin_Votes"] = pd.to_numeric(accepted_frame["Margin_Votes"])
    calculated_bands = accepted_frame["Margin_Votes"].map(lambda value: margin_band(int(value)))
    if "Margin_Band" not in accepted_frame.columns:
        accepted_frame["Margin_Band"] = calculated_bands
    else:
        accepted_frame["Margin_Band"] = accepted_frame["Margin_Band"].fillna(calculated_bands)

    return accepted_frame, "Uploaded election-results CSV", None
