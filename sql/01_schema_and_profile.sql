-- Profile the three tables built by scripts/02_build_dataset.py
-- Run: sqlite3 data/processed/grz_fixed_income.sqlite < sql/01_schema_and_profile.sql

.headers on
.mode column

-- Row counts and date coverage
SELECT 'yields_weekly' AS tbl, COUNT(*) AS n_rows, MIN(date) AS first, MAX(date) AS last FROM yields_weekly
UNION ALL
SELECT 'monthly_panel', COUNT(*), MIN(month), MAX(month) FROM monthly_panel
UNION ALL
SELECT 'bond_auctions', COUNT(*), MIN(auction_date), MAX(auction_date) FROM bond_auctions;

-- Auctions per year and the parsing quality flag
SELECT substr(auction_date, 1, 4) AS year,
       COUNT(DISTINCT auction_date) AS auctions,
       COUNT(*) AS tenor_rows,
       SUM(qc_flag = 'ok') AS ok_rows,
       SUM(qc_flag <> 'ok') AS flagged_rows
FROM bond_auctions
GROUP BY year
ORDER BY year;
