# GeoPulse - Power BI model and DAX measures

## Tables (load these CSV files from `outputs/powerbi/`)
| Table | Rows | Use |
|---|---|---|
| `stores` | 6 | Store names, locations and status (existing or proposed) |
| `hourly_footfall` | 288 | Unique devices per store, day and hour (the map and the play axis) |
| `footfall_by_hour` | 96 | Average unique devices per store and hour (the line chart) |
| `store_overlap` | 120 | Cannibalization result for every pair of stores |

## Relationships (Model view)
- `stores[StoreID]` to `hourly_footfall[StoreID]` (one to many, single direction)
- `stores[StoreID]` to `footfall_by_hour[StoreID]` (one to many, single direction)
- `store_overlap` has no relationship. It is filtered by its own columns.

## Column settings
- `hourly_footfall[HourLabel]`: Column tools, Sort by column, `HourOfDay`
- `hourly_footfall[DayHour]`: Sort by column, `TimeIndex` (needed so the play axis runs in time order)
- `footfall_by_hour[HourLabel]`: Sort by column, `HourOfDay`
- `stores[Latitude]` and `stores[Longitude]`, and the same columns in `hourly_footfall`: Data category, Latitude and Longitude

## Measures (create them on the `store_overlap` table, except the first)
```
Devices in Hour = SUM(hourly_footfall[UniqueDevices])

Overlap A to B % =
CALCULATE(MAX(store_overlap[OverlapPct]), store_overlap[Pair] = "S1 to S2", store_overlap[FootfallDate] = "All days")

Overlap B to A % =
CALCULATE(MAX(store_overlap[OverlapPct]), store_overlap[Pair] = "S2 to S1", store_overlap[FootfallDate] = "All days")

Store A Peak Devices =
CALCULATE(MAX(footfall_by_hour[AvgUniqueDevices]), footfall_by_hour[StoreID] = "S1")

Store A Peak Hour =
VAR peak = [Store A Peak Devices]
RETURN CALCULATE(MAX(footfall_by_hour[HourLabel]), footfall_by_hour[StoreID] = "S1", footfall_by_hour[AvgUniqueDevices] = peak)
```
Format `Overlap A to B %` and `Overlap B to A %` as Decimal number with 1 decimal and add the text "%" in the card title, because the values are already percentages (30.0 and 99.9).

## Expected values (with no filter selected)
| Measure | Value |
|---|---|
| Overlap A to B % | 30.0 |
| Overlap B to A % | 99.9 |
| Store A Peak Devices | 5,548 |
| Store A Peak Hour | 09:00 |
| Devices in Hour, 2026-11-02 at 09:00 | S1 5,519, S2 1,565, S3 2,548, S4 4,733, S5 767, S6 725 |
| Devices in Hour, 2026-11-02 at 12:00 | S1 1, S2 0, S3 740, S4 5,768, S5 767, S6 725 |

## Dashboard Process
GeoPulse Power BI dashboard Animated footfall map with a play axis, KPI cards, footfall by hour and store overlap (S1 to S2 30.0%)
