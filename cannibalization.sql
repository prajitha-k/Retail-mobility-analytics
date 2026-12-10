-- WEEK 3 - Cannibalization: of the devices that are near Store A in the morning, what share are also near Store B on the same day?
-- Morning window = 07:00 to 10:59. Run after ping_store, hourly_footfall and stores exist.
USE geopulse;

-- 1. who was near which store in the morning (one row per store, day and device)
DROP TABLE IF EXISTS morning_visitors;
CREATE TABLE morning_visitors AS
SELECT DISTINCT StoreID, DATE(Timestamp) AS FootfallDate, DeviceID
FROM ping_store
WHERE HOUR(Timestamp) BETWEEN 7 AND 10;
CREATE INDEX idx_mv ON morning_visitors (FootfallDate, DeviceID, StoreID);

-- 2. for every ordered pair of stores (A, B) and every day
DROP TABLE IF EXISTS store_overlap;
CREATE TABLE store_overlap AS
SELECT p.StoreA,
       p.StoreB,
       a.FootfallDate,
       COUNT(*)           AS DevicesNearA,        -- devices near A in the morning
       COUNT(b.DeviceID)  AS DevicesNearAAndB,    -- of those, devices that were also near B the same day
       ROUND(100.0 * COUNT(b.DeviceID) / COUNT(*), 1) AS OverlapPct
FROM (SELECT x.StoreID AS StoreA, y.StoreID AS StoreB
      FROM stores x JOIN stores y ON x.StoreID <> y.StoreID) p
JOIN morning_visitors a ON a.StoreID = p.StoreA
LEFT JOIN morning_visitors b ON b.StoreID = p.StoreB AND b.FootfallDate = a.FootfallDate AND b.DeviceID = a.DeviceID
GROUP BY p.StoreA, p.StoreB, a.FootfallDate;

-- 3. one row per pair, over all days
DROP TABLE IF EXISTS store_overlap_summary;
CREATE TABLE store_overlap_summary AS
SELECT StoreA,
       StoreB,
       ROUND(AVG(DevicesNearA))        AS AvgDevicesNearA,
       ROUND(AVG(DevicesNearAAndB))    AS AvgDevicesNearAAndB,
       ROUND(100.0 * SUM(DevicesNearAAndB) / SUM(DevicesNearA), 1) AS OverlapPct
FROM store_overlap
GROUP BY StoreA, StoreB;

SELECT * FROM store_overlap_summary ORDER BY OverlapPct DESC, StoreA, StoreB LIMIT 10;