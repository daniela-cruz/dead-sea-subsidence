
import argparse

import pandas as pd
import numpy as np
# import matplotlib.pyplot as plt
from matplotlib.figure import Figure # For independent graphic window

from scipy.stats import linregress

from paths import DATA_DIR, OUTPUT_DIR, ensure_directories


DEFAULT_MIN_COHERENCE = 0.5

RESULT_COLUMNS = [
    "site",
    "n",
    "rate_mm_day",
    "intercept_mm",
    "r_squared"
]


def load_data():
    """Load displacement time-series measurements."""

    return pd.read_csv(
        DATA_DIR / "timeseries.csv",
        parse_dates=["date"]
    )


def filter_data(df, min_coherence):
    """Remove invalid and low-coherence measurements."""

    if not 0 <= min_coherence <= 1:
        raise ValueError(
            "Coherence must be between 0 and 1"
        )

    return df[
        (df["coherence"] >= min_coherence)
        & np.isfinite(df["los_mm"])
    ].copy()


def calculate_rates(clean):
    """Estimate displacement rates using linear regression."""

    records = []

    for site, group in clean.groupby("site"):

        group = group.sort_values("date")

        if group["date"].nunique() < 3:
            continue

        days = (
            group["date"] - group["date"].min()
        ).dt.days.to_numpy()

        displacement = group["los_mm"].to_numpy()

        fit = linregress(days, displacement)

        records.append({
            "site": site,
            "n": len(group),
            "rate_mm_day": fit.slope,
            "intercept_mm": fit.intercept,
            "r_squared": fit.rvalue**2
        })

    return pd.DataFrame(
        records,
        columns=RESULT_COLUMNS
    )


def create_figure(clean, results, min_coherence):
    """Create a time-series figure with regression lines."""

    # fig, ax = plt.subplots(figsize=(8, 5))
    # Independent graphic window display:
    fig = Figure(figsize=(8, 5))
    ax = fig.add_subplot(111)

    for row in results.itertuples(index=False):

        group = clean[
            clean["site"] == row.site
        ].sort_values("date")

        days = (
            group["date"] - group["date"].min()
        ).dt.days.to_numpy()

        fitted = (
            row.intercept_mm
            + row.rate_mm_day * days
        )

        points = ax.scatter(
            group["date"],
            group["los_mm"],
            label=f"Site {row.site}"
        )

        ax.plot(
            group["date"],
            fitted,
            color=points.get_facecolor()[0]
        )

    ax.set_xlabel("Date")
    ax.set_ylabel("LOS displacement (mm)")

    ax.set_title(
        f"Deformation time series "
        f"(coherence >= {min_coherence:g})"
    )

    if not results.empty:
        ax.legend()
    else:
        ax.text(
            0.5, 0.5,
            "Insufficient valid measurements",
            transform=ax.transAxes,
            ha="center",
            va="center"
        )

    fig.autofmt_xdate()
    fig.tight_layout()

    return fig


def run_analysis(
    min_coherence=DEFAULT_MIN_COHERENCE,
    save=True
):
    """Execute the complete time-series analysis."""

    ensure_directories()

    df = load_data()

    clean = filter_data(df, min_coherence)

    results = calculate_rates(clean)

    fig = create_figure(
        clean,
        results,
        min_coherence
    )

    if save:

        fig.savefig(
            OUTPUT_DIR / f"timeseries_{min_coherence}.png",
            dpi=200,
            bbox_inches="tight"
        )

        results.to_csv(
            OUTPUT_DIR / f"rates_{min_coherence}.csv",
            index=False
        )

    return results, fig


def main():
    """Command-line entry point."""

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--min-coherence",
        type=float,
        default=DEFAULT_MIN_COHERENCE
    )

    args = parser.parse_args()

    if not 0 <= args.min_coherence <= 1:
        parser.error(
            "Coherence must be between 0 and 1"
        )

    results, fig = run_analysis(
        min_coherence=args.min_coherence
    )

    print(results.to_string(index=False))

    # plt.close(fig)


if __name__ == "__main__":
    main()
