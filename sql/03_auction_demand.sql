-- Demand for duration: bids relative to the amount offered, by year and tenor band.
-- Amount offered was quoted at cost before 2026 and at face value from 2026, and
-- bids at face value, so ratios for deep-discount years (2017-2023) overstate
-- cover somewhat; the pattern across tenors within a year is unaffected.
SELECT substr(auction_date, 1, 4) || '-01-01' AS year,
       CASE WHEN tenor_years <= 3 THEN 'short (2-3y)'
            WHEN tenor_years <= 7 THEN 'medium (5-7y)'
            ELSE 'long (10-20y)' END AS tenor_band,
       COUNT(*) AS tenor_auctions,
       ROUND(SUM(bid_face_mn) / SUM(offered_mn), 2) AS bid_to_offer,
       ROUND(SUM(alloc_face_mn) / SUM(offered_mn), 2) AS alloc_to_offer,
       ROUND(AVG(CASE WHEN bid_face_mn < 0.5 * offered_mn THEN 1.0 ELSE 0 END), 2) AS share_undersubscribed_by_half
FROM bond_auctions
WHERE bid_face_mn IS NOT NULL AND offered_mn > 0
GROUP BY year, tenor_band
ORDER BY year, tenor_band;
