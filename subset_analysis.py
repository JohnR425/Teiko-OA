"""
Bob also wants to explore specific subsets of the data to understand early treatment effects. 
Your program should query the database and filter the data to allow Bob to:

- Identify all melanoma PBMC samples at baseline (time_from_treatment_start is 0) 
from patients who have been treated with miraclib. 

- Among these samples, extend the query to determine:
    How many samples from each project
    How many subjects were responders/non-responders 
    How many subjects were males/females
"""

import os
import sqlite3
import pandas as pd

DB = os.path.join(os.path.dirname(__file__), "cell_counts.db")

Q_BASELINE = """
SELECT sa.sample_id, sa.subject_id, sa.time_from_treatment_start, sa.sample_type,
       sub.project_id, sub.response, sub.sex
FROM samples sa
JOIN subjects sub USING(subject_id)
WHERE sub.condition='melanoma' AND sub.treatment='miraclib'
  AND sa.sample_type='PBMC' AND sa.time_from_treatment_start=0
ORDER BY sa.sample_id
"""

Q_SAMPLES_PER_PROJECT = """
SELECT sub.project_id, COUNT(sa.sample_id) AS sample_count
FROM samples sa JOIN subjects sub USING(subject_id)
WHERE sub.condition='melanoma' AND sub.treatment='miraclib'
  AND sa.sample_type='PBMC' AND sa.time_from_treatment_start=0
GROUP BY sub.project_id
ORDER BY sub.project_id
"""

Q_RESPONSE = """
SELECT sub.response, COUNT(DISTINCT sub.subject_id) AS subject_count
FROM samples sa JOIN subjects sub USING(subject_id)
WHERE sub.condition='melanoma' AND sub.treatment='miraclib'
  AND sa.sample_type='PBMC' AND sa.time_from_treatment_start=0
GROUP BY sub.response
ORDER BY sub.response
"""

Q_SEX = """
SELECT sub.sex, COUNT(DISTINCT sub.subject_id) AS subject_count
FROM samples sa JOIN subjects sub USING(subject_id)
WHERE sub.condition='melanoma' AND sub.treatment='miraclib'
  AND sa.sample_type='PBMC' AND sa.time_from_treatment_start=0
GROUP BY sub.sex
ORDER BY sub.sex
"""


def main():
    if not os.path.exists(DB):
        print("cell_counts.db not found — run load_data.py")
    conn = sqlite3.connect(DB)
    for label, q in (
        ("Baseline samples", Q_BASELINE),
        ("Samples per project", Q_SAMPLES_PER_PROJECT),
        ("Responders vs non-responders", Q_RESPONSE),
        ("Male vs female", Q_SEX),
    ):
        df = pd.read_sql_query(q, conn)
        print(f"\n{label}:\n", df.to_string(index=False))
    conn.close()


if __name__ == "__main__":
    main()
