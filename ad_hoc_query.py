"""
avg_bcell_melanoma_male_responders.py
--------------------------------------
"Considering Melanoma males, what is the average number of B cells for responders at time=0? Use two decimals (XXX.XX)."
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "cell_counts.db")

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

cur.execute("""
    SELECT ROUND(AVG(cc.b_cell), 2)
    FROM cell_counts cc
    JOIN samples  sa  ON cc.sample_id  = sa.sample_id
    JOIN subjects sub ON sa.subject_id = sub.subject_id
    WHERE
        sub.condition                    = 'melanoma'
        AND sub.sex                      = 'M'
        AND sub.response                 = 'yes'
        AND sa.time_from_treatment_start = 0
""")

avg = cur.fetchone()[0]
conn.close()

print(f"Average B cells (melanoma, male, responders, PBMC, t=0): {avg}")