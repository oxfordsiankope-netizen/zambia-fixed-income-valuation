-- The latest auction in detail (used for the valuation section)
.headers on
.mode column
SELECT auction_date, tenor_years, isin, offered_mn, bid_face_mn, alloc_face_mn,
       ROUND(bid_to_offer, 2) AS bid_to_offer, price, coupon, cutoff_yield
FROM bond_auctions
WHERE auction_date = (SELECT MAX(auction_date) FROM bond_auctions)
ORDER BY tenor_years;
