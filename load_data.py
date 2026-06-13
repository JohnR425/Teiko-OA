"""
Schema:
  projects: one row per project
  subjects: one row per subject; FK -> projects
  samples: one row per sample; FK -> subjects
  cell_counts: one row per sample; cell-type counts; FK -> samples
"""

import sqlite3
import csv
import os

CSV_PATH = "cell-count.csv"
DB_PATH  = "cell_counts.db"

# ---------------------------------------------------------------------------
# Schema
# ---------------------------------------------------------------------------
SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS projects (
    project_id  TEXT PRIMARY KEY
);

CREATE TABLE IF NOT EXISTS subjects (
    subject_id  TEXT PRIMARY KEY,
    project_id  TEXT NOT NULL REFERENCES projects(project_id),
    condition   TEXT NOT NULL,
    age         INTEGER,
    sex         TEXT,
    treatment   TEXT,
    response    TEXT,
    FOREIGN KEY (project_id) REFERENCES projects(project_id)
);

CREATE TABLE IF NOT EXISTS samples (
    sample_id                  TEXT PRIMARY KEY,
    subject_id                 TEXT NOT NULL REFERENCES subjects(subject_id),
    sample_type                TEXT NOT NULL,
    time_from_treatment_start  INTEGER,
    FOREIGN KEY (subject_id) REFERENCES subjects(subject_id)
);

CREATE TABLE IF NOT EXISTS cell_counts (
    sample_id   TEXT PRIMARY KEY REFERENCES samples(sample_id),
    b_cell      INTEGER,
    cd8_t_cell  INTEGER,
    cd4_t_cell  INTEGER,
    nk_cell     INTEGER,
    monocyte    INTEGER,
    FOREIGN KEY (sample_id) REFERENCES samples(sample_id)
);
"""


def init_db(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA)
    conn.commit()
    print("Schema initialized.")


def load_csv(conn: sqlite3.Connection, csv_path: str) -> None:
    cur = conn.cursor()

    subjects_seen = set()
    samples_seen = set()
    projects_seen = set()

    project_rows = []
    subject_rows = []
    sample_rows = []
    cell_count_rows = []

    with open(csv_path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            # projects
            project_id = row["project"]
            if project_id not in projects_seen:
                projects_seen.add(project_id)
                project_rows.append((project_id,))
            
            # subjects
            subject_id = row["subject"]
            if subject_id not in subjects_seen:
                subjects_seen.add(subject_id)
                subject_rows.append((
                    subject_id,
                    project_id,
                    row["condition"],
                    int(row["age"]) if row["age"] else None,
                    row["sex"],
                    row["treatment"],
                    row["response"],
                ))

            # samples
            sample_id = row["sample"]
            if sample_id not in samples_seen:
                samples_seen.add(sample_id)
                sample_rows.append((
                    sample_id,
                    subject_id,
                    row["sample_type"],
                    int(row["time_from_treatment_start"]) if row["time_from_treatment_start"] else None,
                ))

            # cell_counts
            cell_count_rows.append((
                sample_id,
                int(row["b_cell"])      if row["b_cell"]      else None,
                int(row["cd8_t_cell"])  if row["cd8_t_cell"]  else None,
                int(row["cd4_t_cell"])  if row["cd4_t_cell"]  else None,
                int(row["nk_cell"])     if row["nk_cell"]     else None,
                int(row["monocyte"])    if row["monocyte"]     else None,
            ))

    inserts = [
        ("INSERT OR IGNORE INTO projects (project_id) VALUES (?)", project_rows),
        (
            "INSERT OR IGNORE INTO subjects "
            "(subject_id, project_id, condition, age, sex, treatment, response) "
            "VALUES (?,?,?,?,?,?,?)",
            subject_rows,
        ),
        (
            "INSERT OR IGNORE INTO samples "
            "(sample_id, subject_id, sample_type, time_from_treatment_start) "
            "VALUES (?,?,?,?)",
            sample_rows,
        ),
        (
            "INSERT INTO cell_counts "
            "(sample_id, b_cell, cd8_t_cell, cd4_t_cell, nk_cell, monocyte) "
            "VALUES (?,?,?,?,?,?)",
            cell_count_rows,
        ),
    ]

    for query, rows in inserts:
        cur.executemany(query, rows)

    conn.commit()


if __name__ == "__main__":
    if not os.path.exists(CSV_PATH):
        print(f"CSV NOT FOUND: {CSV_PATH}")

    print(f"Database: {DB_PATH}")
    print(f"CSV: {CSV_PATH}")
    print()

    conn = sqlite3.connect(DB_PATH)
    try:
        init_db(conn)
        load_csv(conn, CSV_PATH)
    finally:
        conn.close()