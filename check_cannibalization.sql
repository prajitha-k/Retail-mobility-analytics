-- WEEK 3 - Check the cannibalization tables. Expected values are in the comments.
USE geopulse;

-- 1. rows: 30 ordered pairs x 3 days                                  expect 90 rows in store_overlap and 30 in store_overlap_summary
SELECT COUNT(*) AS store_overlap_rows FROM store_overlap;
SELECT COUNT(*) AS summary_rows FROM store_overlap_summary;

-- 2. THE KEY RESULT: Store A (S1) and the proposed Store B (S2)      expect S1 -> S2 = 30.0   (30% of Store A's morning devices also pass Store B)
SELECT * FROM store_overlap_summary WHERE StoreA = 'S1' AND StoreB = 'S2';

-- 3. the other direction                                              expect S2 -> S1 = 99.9   (almost all of Store B's morning devices already pass Store A)
SELECT * FROM store_overlap_summary WHERE StoreA = 'S2' AND StoreB = 'S1';

-- 4. pairs with a high overlap                                        expect S2 -> S1 99.9, S4 -> S3 85.8, S3 -> S4 85.7, S1 -> S2 30.0, then 0.0 for the rest
SELECT StoreA, StoreB, OverlapPct FROM store_overlap_summary WHERE OverlapPct > 0 ORDER BY OverlapPct DESC;

-- 5. the planted pattern is the same on each day                      expect about 30 on each of the 3 days
SELECT FootfallDate, DevicesNearA, DevicesNearAAndB, OverlapPct FROM store_overlap WHERE StoreA = 'S1' AND StoreB = 'S2' ORDER BY FootfallDate;