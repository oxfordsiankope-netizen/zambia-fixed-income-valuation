"""Run a .sql file against data/processed/grz_fixed_income.sqlite and print each result.

The SQL files are written for the sqlite3 command-line shell. If that shell is not
installed (it is not on Windows by default), use this script instead:

    python scripts/run_sql.py sql/02_quality_checks.sql

Shell dot-commands such as `.headers on` are skipped; every other statement is run
in order and its result printed as a table.
"""
import pathlib
import sqlite3
import sys

import pandas as pd

DB = pathlib.Path("data/processed/grz_fixed_income.sqlite")


def statements(text: str):
    lines = [ln for ln in text.splitlines() if not ln.strip().startswith(".")]
    body = "\n".join(ln.split("--", 1)[0] if not ln.strip().startswith("--") else "" for ln in lines)
    return [s.strip() for s in body.split(";") if s.strip()]


def main(path: str) -> None:
    con = sqlite3.connect(DB)
    pd.set_option("display.width", 200)
    for i, stmt in enumerate(statements(pathlib.Path(path).read_text()), 1):
        df = pd.read_sql(stmt, con)
        print(f"-- query {i}: {len(df)} row(s)")
        print(df.to_string(index=False) if len(df) else "(no rows)")
        print()
    con.close()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python scripts/run_sql.py sql/<file>.sql")
    main(sys.argv[1])
