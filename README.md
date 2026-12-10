# Retail-mobility-analytics
## Planned pipeline
1. Python: generate a large simulated dataset of device pings (DeviceID, latitude, longitude, timestamp) that mimics city movement.
2. SQL: load the pings into a database table.
3. Python: draw 500 m catchment areas around each store and use a spatial join (distance calculation, in chunks) to find the pings inside them.
4. SQL: aggregate unique visitors per store per hour.
5. SQL: measure cannibalization, the share of devices that visit more than one store.
6. Power BI: show footfall on a map with an hour slicer and an animated play axis.
7. Python: automate the pipeline so it runs daily.

## Tools
Python (pandas, NumPy), SQL (MySQL) and Power BI. The project brief lists Snowflake, Apache Sedona/PySpark, dbt, Kepler.gl, React and Airflow as example tools, and equivalent tools were used.

## Projet Overview
GeoPulse is a geospatial data analytics project designed to help retail businesses identify suitable locations for opening new stores by analysing people's movement patterns and foot traffic.
The project uses simulated GPS data to understand how people move between residential areas, workplaces and retail stores. By analysing this location data, businesses can identify high-footfall areas, understand customer movement and avoid overlapping customer traffic between existing and proposed stores.

## Main Objective
 -Analyse people's movement using GPS data.
 -Identify high-footfall areas around retail stores.
 -Create 500-metre catchment areas around stores.
 -Perform spatial joins to connect GPS points with store locations.
 -Identify overlapping areas between stores.
 -Calculate hourly foot traffic.
 -Support better retail location decisions.

## Weeks 1-2: Simulated mobility data and spatial join

**Goal:** show where retail foot traffic really flows, and which stores would take customers from each other, by turning GPS pings into store-level footfall.

**Data (simulated):** a Python generator creates 11.5 million GPS pings (DeviceID, Latitude, Longitude, Timestamp) for 20,000 devices over 3 days, moving between homes, workplaces and six stores. About 30% of the morning commuters who pass Store A (S1) also pass the proposed Store B (S2), by design. See `data_dictionary.md` for every column.

### Pipeline

1. `config.py` - the design: stores, home and work areas, device groups
2. `generate_pings.py` - generates the devices and pings, in chunks
3. `validation.py` - runs 12 checks on the data, writes `validation_report.md`
4. `load_pings.py` - loads the pings into MySQL in chunks (tables in `create_pings.sql`)
5. `catchments.py` - builds a 500 m catchment area around each store and checks it on a map
6. `join_sample.py` - tests the spatial join on 100,000 pings, with five pings checked by hand
7. `join_pings.py` - joins all 11.5 million pings to the catchments in chunks, and records the run time and memory
8. `load_mysql.py` and `05_hourly_footfall.sql` - hourly footfall in MySQL (in progress)

**Key result:** all 12 validation checks pass. Only S1 and S2 overlap (612 m apart). About 26% of all pings (2,997,533) fall inside a store catchment, and 14,474 pings are in the S1 and S2 overlap. The join reads the file in chunks of one million pings, so memory stays low (see `outputs/join_run_summary.md`).

**How to run:** `pip install pandas numpy matplotlib sqlalchemy pymysql psutil`, then run the scripts in the order above.

*Note: the data is simulated, so the patterns reflect the generator settings.*
