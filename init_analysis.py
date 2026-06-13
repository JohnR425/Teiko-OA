"""
Bob’s first question is “What is the frequency of each cell type in each sample?” 
To answer this, your program should display a summary table of the relative frequency of each cell population. 
For each sample, calculate the total number of cells by summing the counts across all five populations. 
Then, compute the relative frequency of each population as a percentage of the total cell count for that sample. 
Each row represents one population from one sample and should have the following columns:

- sample: the sample id as in column sample in cell-count.csv
- total_count: total cell count of sample
- population: name of the immune cell population (e.g. b_cell, cd8_t_cell, etc.)
- count: cell count
- percentage: relative frequency in percentage
"""

import os
import sqlite3
import pandas as pd

DB_PATH = "cell_counts.db"
CELL_POPULATIONS = ["b_cell", "cd8_t_cell", "cd4_t_cell", "nk_cell", "monocyte"]


def compute_frequencies(df: pd.DataFrame) -> pd.DataFrame:
    # Sum all cell populations per sample to get total_count
    df = df.copy()
    df["total_count"] = df[CELL_POPULATIONS].sum(axis=1)

    # Melt from wide -> long so each row is one population from one sample
    melted = df[["sample", "total_count"] + CELL_POPULATIONS].melt(
        id_vars=["sample", "total_count"],
        value_vars=CELL_POPULATIONS,
        var_name="population",
        value_name="count",
    )

    melted["percentage"] = (melted["count"] / melted["total_count"] * 100).round(2)

    # Sort by sample then population for readability
    melted = melted.sort_values(["sample", "population"]).reset_index(drop=True)

    return melted[["sample", "total_count", "population", "count", "percentage"]]


def main() -> None:
    conn = sqlite3.connect(DB_PATH)
    query = (
        "SELECT sample_id AS sample, b_cell, cd8_t_cell, cd4_t_cell, nk_cell, monocyte "
        "FROM cell_counts"
    )
    df = pd.read_sql_query(query, conn)
    conn.close()

    result = compute_frequencies(df)

    pd.set_option("display.max_rows", None)
    pd.set_option("display.float_format", "{:.2f}".format)
    pd.set_option("display.width", 120)
 
    print(result.to_string(index=False))

    CSV_OUT = os.path.join(os.path.dirname(__file__), "cell_frequencies.csv")
    result.to_csv(CSV_OUT, index=False)
    print(f"Saved to {CSV_OUT}")


if __name__ == "__main__":
    main()