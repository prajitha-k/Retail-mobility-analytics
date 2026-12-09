# GeoPulse - Audit Report (Weeks 1-2)

Generated: 2026-12-09 22:42   |   Python 3.15.0 on Windows   |   Result: **ALL CHECKS PASSED** (12 of 12)

## 1. Spatial audit: the join runs on millions of points without running out of memory

| Measure | Value |
|---|---|
| Pings joined | 11,520,000 |
| Stores (500 m catchment areas) | 6 |
| Chunks | 12 of up to 1,000,000 pings |
| Join compute time (sum of chunks) | 28 s |
| Peak memory | 461 MB |
| Memory in the first and last chunk | 431 MB and 461 MB |
| Pings inside at least one catchment | 2,997,533 |
| Ping-store rows (S1 and S2 overlap counted twice) | 3,012,007 |

The file is read one chunk at a time, so memory use is set by the chunk size and not by the size of the file.

## 2. Data integrity checks

| Check | Result | Detail |
|---|---|---|
| Every ping was joined (from the join run log) | PASS | 11,520,000 pings in 12 chunks, 11,520,000 expected |
| Memory stayed low and flat across the chunks | PASS | first chunk 431 MB, peak 461 MB |
| No missing values in ping_store.csv | PASS | 3,012,007 rows |
| Every row has a valid store | PASS | stores found: S1, S2, S3, S4, S5, S6 |
| Every distance is within 500 m | PASS | largest distance 500.0 m |
| All pings are inside the active hours and the planned number of days | PASS | hours 6 to 21, 3 days |
| A ping in two circles is always in the S1 and S2 overlap | PASS | 14,474 pings in two circles, combinations: ['S1,S2'] |
| MySQL ping_store has the same number of rows as ping_store.csv | PASS | 3,012,007 in MySQL, 3,012,007 in the file |
| hourly_footfall counts every ping-store row once | PASS | SUM(Pings) = 3,012,007, rows = 3,012,007 |
| hourly_footfall in MySQL equals the Python calculation, row by row | PASS | 277 rows in Python, 277 rows in MySQL, 277 matched |
| Morning and evening peaks at Store A (S1) | PASS | peaks at 09:00 and 18:00 |
| Midday traffic at S1 is under 10% of the peak | PASS | midday max 2, peak 5,548 devices |

## 3. Hourly footfall: morning versus evening

Average number of different devices near each store, by hour.

![Footfall by hour at each store](footfall_by_store.png)

| Store | Morning peak (07-10) | Devices | Evening peak (16-19) | Devices | Midday (12-14) max |
|---|---|---|---|---|---|
| S1 | 09:00 | 5,548 | 18:00 | 4,777 | 2 |
| S2 | 09:00 | 1,579 | 18:00 | 1,442 | 2 |
| S3 | 08:00 | 3,184 | 18:00 | 2,748 | 741 |
| S4 | 10:00 | 5,687 | 16:00 | 5,674 | 5,768 |
| S5 | 08:00 | 767 | 16:00 | 767 | 767 |
| S6 | 08:00 | 725 | 16:00 | 725 | 725 |

S1, S2 and S3 show commuter peaks in the morning and the evening. S4 (Tech Park) stays busy all day because its workers stay inside the circle. S5 and S6 are flat because only local devices are near them. This matches the simulation design.

## 4. Conclusion

The spatial join runs on all pings in chunks with low, flat memory, the join result passes every integrity check, and the SQL counts match the Python counts. The data is ready for the cannibalization analysis in Week 3.

*All data in this project is simulated.*
