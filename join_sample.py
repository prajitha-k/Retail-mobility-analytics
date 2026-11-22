"""DAY 9 - Test the spatial join on a sample of 100,000 pings before running it on all 11.5 million.
For every sampled ping the script works out the distance to every store (haversine, in metres) and marks the ping
inside or outside each 500 m catchment area. Then it checks the result in two ways:
  1. by hand: five pings are recalculated step by step with plain maths
  2. by a second method: the flat approximation used by the generator must give the same labels
Outputs:  data/join_sample.csv (all 100,000 rows, large: do not commit)
          outputs/join_sample_head.csv (200 rows for GitHub)   outputs/sample_join_report.md
Run: python spatial_join_sample.py   (needs pandas, numpy)"""
import math, time
import numpy as np, pandas as pd
from config import STORES, CATCHMENT_RADIUS_M

N = 100_000
R_EARTH = 6_371_000.0
ids = [s[0] for s in STORES]
slat = np.array([s[2] for s in STORES]); slon = np.array([s[3] for s in STORES])

# ---------- 1. take a random sample of 100,000 pings (a random sample, because the file is sorted by device) ----------
t0 = time.time()
parts = [ch.sample(frac=0.012, random_state=7) for ch in pd.read_csv("data/pings.csv", parse_dates=["Timestamp"], chunksize=1_000_000)]
sample = pd.concat(parts).sample(n=N, random_state=7).sort_values(["DeviceID", "Timestamp"]).reset_index(drop=True)
t_read = time.time() - t0
print(f"Sample taken: {len(sample):,} pings from {sample.DeviceID.nunique():,} devices ({t_read:.0f} s)")

# ---------- 2. distance from every ping to every store (haversine, vectorised) ----------
def haversine_matrix(lat, lon):
    la1 = np.radians(lat)[:, None]; la2 = np.radians(slat)[None, :]
    dla = la2 - la1; dlo = np.radians(slon)[None, :] - np.radians(lon)[:, None]
    a = np.sin(dla / 2) ** 2 + np.cos(la1) * np.cos(la2) * np.sin(dlo / 2) ** 2
    return 2 * R_EARTH * np.arcsin(np.sqrt(a))

t1 = time.time()
D = haversine_matrix(sample.Latitude.to_numpy(), sample.Longitude.to_numpy())      # shape (100000, 6)
inside = D <= CATCHMENT_RADIUS_M
t_join = time.time() - t1
for k, sid in enumerate(ids):
    sample[f"Dist_{sid}"] = D[:, k].round(1)
sample["InsideCount"] = inside.sum(axis=1)
sample["InsideStores"] = [",".join(np.array(ids)[row]) for row in inside]
sample["NearestStore"] = np.array(ids)[D.argmin(axis=1)]
sample.to_csv("data/join_sample.csv", index=False)

# ---------- 3. summary ----------
print(f"Distances and labels for {len(sample):,} pings x {len(ids)} stores in {t_join:.2f} s")
summary = pd.DataFrame({"Store": ids, "PingsInside": inside.sum(axis=0)})
summary["PctOfSample"] = (100 * summary.PingsInside / N).round(1)
none = int((sample.InsideCount == 0).sum()); two = int((sample.InsideCount == 2).sum()); more = int((sample.InsideCount > 2).sum())
print("\n" + summary.to_string(index=False))
print(f"\nInside no catchment: {none:,} ({100 * none / N:.1f}%)   inside exactly two: {two:,} ({sample.InsideStores[sample.InsideCount == 2].value_counts().to_dict()})   inside three or more: {more}")

# ---------- 4. check 1: five pings recalculated by hand ----------
def hand_distance(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2); dp = p2 - p1; dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return R_EARTH * 2 * math.asin(math.sqrt(a)), dp, dl, a

rng = np.random.default_rng(3)
def pick(mask): return int(rng.choice(np.flatnonzero(mask)))
cands = [("inside S1 only", pick((sample.InsideStores == "S1").to_numpy())),
         ("inside S1 and S2 (the overlap)", pick((sample.InsideStores == "S1,S2").to_numpy())),
         ("inside no store", pick((sample.InsideCount == 0).to_numpy())),
         ("inside S4", pick(sample.InsideStores.str.contains("S4").to_numpy())),
         ("closest to a 500 m boundary", int(np.abs(D - CATCHMENT_RADIUS_M).min(axis=1).argmin()))]
hand_rows, hand_ok = [], True
print("\nHand check:")
for label, i in cands:
    r = sample.iloc[i]
    sids = [ids[k] for k in np.argsort(np.abs(D[i] - CATCHMENT_RADIUS_M))[:1]] if "boundary" in label else (r.InsideStores.split(",") if r.InsideStores else [ids[int(D[i].argmin())]])
    for sid in sids:
        k = ids.index(sid); d, dp, dl, a = hand_distance(slat[k], slon[k], r.Latitude, r.Longitude)
        ok = abs(d - D[i, k]) < 0.01 and ((d <= CATCHMENT_RADIUS_M) == bool(inside[i, k]))
        hand_ok &= ok
        hand_rows.append((label, r.DeviceID, str(r.Timestamp), r.Latitude, r.Longitude, sid, d, D[i, k], "inside" if d <= CATCHMENT_RADIUS_M else "outside", ok))
        print(f"  {label:32s} {r.DeviceID} {r.Timestamp}  {sid}: by hand {d:8.2f} m, by program {D[i, k]:8.2f} m -> {'inside' if d <= CATCHMENT_RADIUS_M else 'outside'}  {'MATCH' if ok else 'MISMATCH'}")

# ---------- 5. check 2: the flat approximation used elsewhere in the project must give the same labels ----------
LAT0 = 12.9716; M_LAT = 111_320.0; M_LON = 111_320.0 * math.cos(math.radians(LAT0))
dx = (sample.Longitude.to_numpy()[:, None] - slon[None, :]) * M_LON; dy = (sample.Latitude.to_numpy()[:, None] - slat[None, :]) * M_LAT
inside_flat = np.hypot(dx, dy) <= CATCHMENT_RADIUS_M
differ = int((inside != inside_flat).sum()); agree = 100 * (1 - differ / inside.size)
print(f"\nSecond method (flat approximation): {differ} of {inside.size:,} labels differ -> {agree:.4f}% agreement")
if differ:
    gap = np.abs(D - CATCHMENT_RADIUS_M)[inside != inside_flat]
    print(f"  all differing pings are within {gap.max():.2f} m of a circle edge")

# ---------- 6. estimate for the full data ----------
full_rows = 11_520_000
est = t_join * full_rows / N
print(f"\nCompute time for the distances: {t_join:.2f} s for {N:,} pings -> about {est:.0f} s for {full_rows:,} pings (reading the file takes extra time)")

# ---------- 7. save head + report ----------
pd.concat([sample[sample.InsideCount > 0].head(100), sample[sample.InsideCount == 0].head(100)]).to_csv("outputs/join_sample_head.csv", index=False)
all_pass = hand_ok and (differ == 0 or gap.max() < 1.0)
L = ["# GeoPulse - Spatial Join Test on a 100,000-Ping Sample", "",
     f"**Result: {'PASS' if all_pass else 'FAIL'}**. The distance and inside/outside logic is correct on a random sample, so it can be scaled to all 11.5 million pings (Day 10).", "",
     "## Method", "",
     "1. Take a random sample of 100,000 pings (random, because the file is sorted by device).",
     f"2. Calculate the haversine distance in metres from every ping to every one of the {len(ids)} stores.",
     f"3. A ping is **inside** a store's catchment when the distance is at most {CATCHMENT_RADIUS_M} m.", "",
     "## Result on the sample", "", "| Store | Pings inside | % of sample |", "|---|---|---|"]
L += [f"| {r.Store} | {r.PingsInside:,} | {r.PctOfSample} |" for r in summary.itertuples()]
L += ["", f"- Inside no catchment: **{none:,}** ({100 * none / N:.1f}%)",
      f"- Inside exactly two catchments: **{two:,}**, all of them in the S1 and S2 overlap" if sample.InsideStores[sample.InsideCount == 2].nunique() == 1 and sample.InsideStores[sample.InsideCount == 2].iloc[0] == "S1,S2" else f"- Inside exactly two catchments: **{two:,}** ({sample.InsideStores[sample.InsideCount == 2].value_counts().to_dict()})",
      f"- Inside three or more: **{more}**", "",
      "## Check 1: five pings recalculated by hand", "",
      "| Case | Device | Time | Store | By hand (m) | By program (m) | Label | Match |", "|---|---|---|---|---|---|---|---|"]
L += [f"| {h[0]} | {h[1]} | {h[2]} | {h[5]} | {h[6]:.2f} | {h[7]:.2f} | {h[8]} | {'yes' if h[9] else 'NO'} |" for h in hand_rows]
L += ["", "The by-hand calculation uses the haversine formula step by step with plain Python maths and no array code.", "",
      "## Check 2: a second method", "",
      f"The flat approximation used by the generator and `check_pings.py` gives the same inside/outside label for {agree:.4f}% of the {inside.size:,} ping-store pairs ({differ} differ)."
      + (f" All differing pings are within {gap.max():.2f} m of a circle edge, which is the expected rounding difference between the two formulas." if differ else ""), "",
      "## Speed", "",
      f"The distances for {N:,} pings take {t_join:.2f} s. For {full_rows:,} pings that is about {est:.0f} s of computing, plus the time to read the file. The full run will use chunks so memory stays low.", "",
      "*All data in this project is simulated.*", ""]
open("outputs/sample_join_report.md", "w", encoding="utf-8").write("\n".join(L))
print(f"\n{'PASS' if all_pass else 'FAIL'}   saved data/join_sample.csv, outputs/join_sample_head.csv, outputs/sample_join_report.md")