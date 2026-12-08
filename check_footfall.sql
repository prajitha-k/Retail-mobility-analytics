-- DAY 1 - Check the ping_store load and the hourly_footfall table. Expected values are in the comments.
USE geopulse;

-- 1. rows loaded from the join                                   expect 3,012,007 rows (one per ping and store; pings in the S1 and S2 overlap appear twice)
SELECT COUNT(*) AS ping_store_rows, COUNT(DISTINCT DeviceID) AS devices FROM ping_store;

-- 2. stores found, with the number of ping-store rows            expect S1 121,314  S2 40,936  S3 357,180  S4 1,884,011  S5 312,938  S6 295,628
SELECT StoreID, COUNT(*) AS rows_for_store FROM ping_store GROUP BY StoreID ORDER BY StoreID;

-- 3. the hourly table must hold every ping-store row once        expect 277 rows and SUM(Pings) = 3,012,007
SELECT COUNT(*) AS hourly_rows, SUM(Pings) AS total_pings FROM hourly_footfall;

-- 4. morning and evening peaks at Store A (S1), averaged over the 3 days
--    expect 06:40  07:890  08:4,534  09:5,548  10:1,564  11:94  12:1  14:2  15:64  16:687  17:2,862  18:4,777  19:3,251  20:917  21:87
SELECT HourOfDay, ROUND(AVG(UniqueDevices)) AS avg_unique_devices
FROM hourly_footfall WHERE StoreID = 'S1' GROUP BY HourOfDay ORDER BY HourOfDay;

-- 5. the five busiest store-hours                                expect S4 with 5,768 devices (the Tech Park workers stay there all day)
SELECT StoreID, FootfallDate, HourOfDay, UniqueDevices
FROM hourly_footfall ORDER BY UniqueDevices DESC, StoreID, FootfallDate, HourOfDay LIMIT 5;

-- 6. cross-check one value directly from ping_store              expect 5,519 devices for S1 on 2026-11-02 at 09:00
SELECT COUNT(DISTINCT DeviceID) AS direct_count
FROM ping_store
WHERE StoreID = 'S1' AND Timestamp >= '2026-11-02 09:00:00' AND Timestamp < '2026-11-02 10:00:00';
SELECT UniqueDevices AS table_value FROM hourly_footfall
WHERE StoreID = 'S1' AND FootfallDate = '2026-11-02' AND HourOfDay = 9;

-- 7. a device counted once per hour, however many pings it has   expect Pings > UniqueDevices in busy hours (8,795 pings and 5,519 devices)
SELECT StoreID, FootfallDate, HourOfDay, UniqueDevices, Pings FROM hourly_footfall
WHERE StoreID = 'S1' AND FootfallDate = '2026-11-02' AND HourOfDay = 9;