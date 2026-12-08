-- DAY 1 - Hourly footfall: the number of DIFFERENT devices near each store in each hour of each day.
-- This is the main table of the project. Run it after the ping_store table is loaded.
USE geopulse;

DROP TABLE IF EXISTS hourly_footfall;
CREATE TABLE hourly_footfall (
    StoreID       VARCHAR(5) NOT NULL,
    FootfallDate  DATE       NOT NULL,
    HourOfDay     TINYINT    NOT NULL,      -- 6 to 21
    UniqueDevices INT        NOT NULL,      -- different devices that had at least one ping inside the circle in that hour
    Pings         INT        NOT NULL,      -- all pings inside the circle in that hour (for comparison)
    PRIMARY KEY (StoreID, FootfallDate, HourOfDay)
) ENGINE=InnoDB;

INSERT INTO hourly_footfall (StoreID, FootfallDate, HourOfDay, UniqueDevices, Pings)
SELECT StoreID,
       DATE(Timestamp),
       HOUR(Timestamp),
       COUNT(DISTINCT DeviceID),
       COUNT(*)
FROM ping_store
GROUP BY StoreID, DATE(Timestamp), HOUR(Timestamp);

SELECT COUNT(*) AS rows_in_hourly_footfall FROM hourly_footfall;      -- expect 277