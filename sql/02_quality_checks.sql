-- Data-quality checks on the auction table and the yield panel.
-- Each query should return zero rows or the listed exceptions, which are
-- documented in docs/DATA_SOURCES.md.

.headers on
.mode column

-- 1. Allocations larger than bids (impossible) ---------------------------------
SELECT auction_date, tenor_years, isin, bid_face_mn, alloc_face_mn
FROM bond_auctions
WHERE alloc_face_mn > bid_face_mn + 0.01;

-- 2. Cut-off yield outside the range of successful bids ----------------------
SELECT auction_date, tenor_years, cutoff_yield, succ_low, succ_high, qc_flag
FROM bond_auctions
WHERE cutoff_yield IS NOT NULL
  AND (cutoff_yield > succ_high + 0.01 OR cutoff_yield < succ_low - 0.01);

-- 3. Same ISIN sold with different coupons (would signal a parsing error) -----
SELECT isin, COUNT(DISTINCT coupon) AS n_coupons, GROUP_CONCAT(DISTINCT coupon) AS coupons
FROM bond_auctions
WHERE coupon IS NOT NULL
GROUP BY isin
HAVING COUNT(DISTINCT coupon) > 1;

-- 4. Re-openings: ISINs sold at more than one auction ------------------------
SELECT isin, tenor_years, COUNT(*) AS times_sold,
       MIN(auction_date) AS first_sold, MAX(auction_date) AS last_sold
FROM bond_auctions
GROUP BY isin, tenor_years
HAVING COUNT(*) > 1
ORDER BY times_sold DESC
LIMIT 15;

-- 5. Inverted bill/bond ordering in the monthly panel (curve kinks) ----------
--    Months where a longer tenor yields at least 2pp LESS than a shorter one
SELECT month, "364d", "2y", "5y", "10y", "15y"
FROM monthly_panel
WHERE month >= '2013-01-31'
  AND ("15y" < "10y" - 2 OR "10y" < "5y" - 2 OR "2y" < "364d" - 2);

-- 6. Months with no bond yield at all (auction-only reporting after mid-2022) -
SELECT substr(month, 1, 4) AS year, SUM("10y" IS NULL) AS months_without_10y
FROM monthly_panel
WHERE month >= '2013-01-31'
GROUP BY year
HAVING months_without_10y > 0;
