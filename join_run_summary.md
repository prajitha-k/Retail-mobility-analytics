# GeoPulse - Spatial Join on All Pings (Run Summary)

Run: 2026-11-24 13:32   |   Python 3.15.0 on Windows   |   Result: **PASS**

## What was done

Every ping in `data/pings.csv` was compared with all 6 store locations (haversine distance), and a ping was marked inside a store's catchment when it was at most 500 m away. The file was read in chunks of 1,000,000 pings, so only one chunk is in memory at a time.

## Performance (evidence for the spatial audit)

| Measure | Value |
|---|---|
| Pings processed | 11,520,000 |
| Chunks | 12 |
| Chunk size | 1,000,000 pings |
| Run time | 53 s (0.9 min) |
| Speed | 217,201 pings per second |
| Peak memory | 461 MB |
| Input file size | 562 MB |

## Result

| Store | Pings inside |
|---|---|
| S1 | 121,314 |
| S2 | 40,936 |
| S3 | 357,180 |
| S4 | 1,884,011 |
| S5 | 312,938 |
| S6 | 295,628 |

- Pings inside at least one catchment: **2,997,533** (26.0% of all pings)
- Pings inside no catchment: **8,522,467**
- Pings inside both S1 and S2 (the overlap): **14,474**
- Rows written to `data/ping_store.csv`: **3,012,007**

## Checks

| Check | Result | Detail |
|---|---|---|
| Every ping was processed | PASS | 11,520,000 pings processed, 11,520,000 expected |
| Rows in ping_store.csv equal the ping-store pairs found | PASS | 3,012,007 rows in the file, 3,012,007 pairs found |
| Pings in two circles are only in the S1 and S2 overlap | PASS | 14,474 extra pairs, 14,474 pings in S1 and S2 |

The run did not run out of memory, and memory use stayed near the same level in every chunk (see `join_run_log.csv`).

*All data in this project is simulated.*
