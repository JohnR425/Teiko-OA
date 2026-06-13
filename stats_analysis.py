"""
As the trial progresses, Bob wants to identify patterns that might predict treatment response and 
share those findings with his colleague, Yah D’yada. 
Using the data reported in the summary table, your program should provide functionality to:

- Compare the differences in cell population relative frequencies of melanoma patients receiving miraclib 
who respond (responders) versus those who do not (non-responders), 
with the overarching aim of predicting response to the treatment miraclib. 
Response information can be found in column "response", with value "yes" for responding and value "no" for non-responding. Please only include PBMC samples.

- Visualize the population relative frequencies comparing responders versus non-responders 
using a boxplot of for each immune cell population.

- Report which cell populations have a significant difference in relative frequencies 
between responders and non-responders. Statistics are needed to support any conclusion to convince Yah of Bob’s findings. 
"""

import sqlite3
import pandas as pd
from scipy.stats import mannwhitneyu
from statsmodels.stats.multitest import multipletests
import plotly.graph_objects as go
from plotly.subplots import make_subplots

DB_PATH = "cell_counts.db"
HTML_OUT = "cell_population_boxplots.html"
STATS_OUT = "stats_results.csv"
POPS = ["b_cell", "cd8_t_cell", "cd4_t_cell", "nk_cell", "monocyte"]


def load_filtered(db_path: str) -> pd.DataFrame:
    q = (
        "SELECT cc.sample_id as sample, sub.response, cc.b_cell, cc.cd8_t_cell, cc.cd4_t_cell, cc.nk_cell, cc.monocyte "
        "FROM cell_counts cc "
        "JOIN samples sa ON cc.sample_id = sa.sample_id "
        "JOIN subjects sub ON sa.subject_id = sub.subject_id "
        "WHERE sub.condition='melanoma' AND sub.treatment='miraclib' AND sa.sample_type='PBMC'"
    )
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(q, conn)


def compute_frequencies(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["total_count"] = df[POPS].sum(axis=1)
    m = df[["sample", "response", "total_count"] + POPS].melt(
        id_vars=["sample", "response", "total_count"], var_name="population", value_name="count",
    )
    m["percentage"] = (m["count"] / m["total_count"] * 100).round(4)
    return m


def run_statistics(freq: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for pop in POPS:
        data = freq[freq["population"] == pop]
        r = data[data["response"] == "yes"]["percentage"]
        n = data[data["response"] == "no"]["percentage"]
        stat, p = mannwhitneyu(r, n, alternative="two-sided")
        rows.append({
            "population": pop,
            "p_value": p,
            "median_r": r.median(),
            "median_n": n.median(),
        })
    df = pd.DataFrame(rows)
    rej, p_adj, _, _ = multipletests(df["p_value"], method="fdr_bh")
    df["p_adj"] = p_adj
    df["significant"] = rej
    return df


def plot_boxplots(freq: pd.DataFrame) -> None:
    fig = make_subplots(rows=1, cols=len(POPS), subplot_titles=POPS, shared_yaxes=True)
    colors = {"yes": "#2196F3", "no": "#F44336"}
    for i, pop in enumerate(POPS, start=1):
        d = freq[freq["population"] == pop]
        for resp in ("yes", "no"):
            fig.add_trace(go.Box(y=d[d["response"] == resp]["percentage"], name=resp, marker_color=colors[resp]), row=1, col=i)
    fig.update_layout(boxmode="group", height=500)
    fig.write_html(HTML_OUT)


def main() -> None:
    freq = compute_frequencies(load_filtered(DB_PATH))
    stats = run_statistics(freq)
    stats.to_csv(STATS_OUT, index=False)
    plot_boxplots(freq)


if __name__ == "__main__":
    main()
