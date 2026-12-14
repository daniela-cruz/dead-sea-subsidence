
import argparse
from pathlib import Path

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import linregress


BASE = Path(__file__).resolve().parent

# Independent method to perform analisys:
def analyze(df, min_coherence):

    clean = df[
        (df["coherence"] >= min_coherence)
        & np.isfinite(df["los_mm"])
    ].copy()

    records = [] # List to collect results

    fig, ax = plt.subplots()

    for site, group in clean.groupby("site"): # groupby("some_category") divides the results into groups

        group = group.sort_values("date")

        if group["date"].nunique() < 3:
            continue

        days = (
            group["date"] - group["date"].min()
        ).dt.days.to_numpy() # dt.days. converts date differences to days, to_numpy().  converts to a NumPy array

        displacement = group["los_mm"].to_numpy()

        fit = linregress(days, displacement)

        # Append a dictionary to represent a result:
        records.append({ 
            "site": site,
            "n": len(group),
            "rate_mm_day": fit.slope,
            "intercept_mm": fit.intercept,
            "r_squared": fit.rvalue**2
        })

        ax.scatter(
            group["date"],
            displacement,
            label=f"Site {site}"
        )

        ax.plot(
            group["date"],
            fit.intercept + fit.slope * days
        )

    ax.set_xlabel("Date")
    ax.set_ylabel("LOS displacement (mm)")
    ax.set_title("Deformation time series")

    if records:
        ax.legend()

    fig.autofmt_xdate()

    output = BASE / "output"
    output.mkdir(exist_ok=True)

    fig.savefig(
        output / f"timeseries_{min_coherence}.png",
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)

    return pd.DataFrame(records) # create a table out of dictionaries list


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--min-coherence",
        type=float,
        default=0.5
    )

    args = parser.parse_args()

    if not 0 <= args.min_coherence <= 1:
        parser.error("Coherence must be between 0 and 1")

    df = pd.read_csv(
        BASE / "data/timeseries.csv",
        parse_dates=["date"]
    )

    results = analyze(df, args.min_coherence)

    print(results.to_string(index=False))

    # Export results to a csv file in the /outputs folder
    results.to_csv( 
        BASE / "output" /
        f"rates_{args.min_coherence}.csv",
        index=False
    )

# Differentiate between direct run command to module import run, thus the function analyze can be used by another program without automatically running main
if __name__ == "__main__":
    main()
