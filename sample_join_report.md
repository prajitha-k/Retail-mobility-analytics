# GeoPulse - Spatial Join Test on a 100,000-Ping Sample

**Result: PASS**. The distance and inside/outside logic is correct on a random sample, so it can be scaled to all 11.5 million pings (Day 10).

## Method

1. Take a random sample of 100,000 pings (random, because the file is sorted by device).
2. Calculate the haversine distance in metres from every ping to every one of the 6 stores.
3. A ping is **inside** a store's catchment when the distance is at most 500 m.

## Result on the sample

| Store | Pings inside | % of sample |
|---|---|---|
| S1 | 1,076 | 1.1 |
| S2 | 325 | 0.3 |
| S3 | 3,139 | 3.1 |
| S4 | 16,316 | 16.3 |
| S5 | 2,695 | 2.7 |
| S6 | 2,602 | 2.6 |

- Inside no catchment: **73,974** (74.0%)
- Inside exactly two catchments: **127**, all of them in the S1 and S2 overlap
- Inside three or more: **0**

## Check 1: five pings recalculated by hand

| Case | Device | Time | Store | By hand (m) | By program (m) | Label | Match |
|---|---|---|---|---|---|---|---|
| inside S1 only | D009806 | 2026-11-03 09:43:23 | S1 | 420.30 | 420.30 | inside | yes |
| inside S1 and S2 (the overlap) | D000240 | 2026-11-04 18:42:59 | S1 | 469.15 | 469.15 | inside | yes |
| inside S1 and S2 (the overlap) | D000240 | 2026-11-04 18:42:59 | S2 | 216.72 | 216.72 | inside | yes |
| inside no store | D002761 | 2026-11-02 11:47:30 | S2 | 2017.86 | 2017.86 | outside | yes |
| inside S4 | D013408 | 2026-11-04 13:34:27 | S4 | 335.06 | 335.06 | inside | yes |
| closest to a 500 m boundary | D019356 | 2026-11-03 18:46:27 | S3 | 500.05 | 500.05 | outside | yes |

The by-hand calculation uses the haversine formula step by step with plain Python maths and no array code.

## Check 2: a second method

The flat approximation used by the generator and `check_pings.py` gives the same inside/outside label for 99.9988% of the 600,000 ping-store pairs (7 differ). All differing pings are within 0.52 m of a circle edge, which is the expected rounding difference between the two formulas.

## Speed

The distances for 100,000 pings take 0.07 s. For 11,520,000 pings that is about 9 s of computing, plus the time to read the file. The full run will use chunks so memory stays low.

*All data in this project is simulated.*
