"""DAY 8 - Build the 500 m catchment area (a circle) around every store and check it on a map.
Outputs (folder outputs/):
  catchments.geojson          the circles as polygons (for maps and Power BI)
  catchments_vertices.csv     the same circles as a table: StoreID, PointOrder, Latitude, Longitude
  store_overlaps.csv          for every pair of stores: distance, whether the circles overlap, overlap area
  catchments_map.png          a map of the circles with a sample of the pings
Run: python catchments.py   (needs pandas, numpy, matplotlib; data/pings.csv is optional and only used for the map)"""
import json, math, os
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from config import STORES, CATCHMENT_RADIUS_M

R_EARTH = 6_371_000.0
os.makedirs("outputs", exist_ok=True)

def haversine(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2
    return 2 * R_EARTH * math.asin(math.sqrt(a))

def circle(lat, lon, radius_m, n=72):
    """n points on a circle of the given radius around (lat, lon), using the destination-point formula."""
    la, lo, d = math.radians(lat), math.radians(lon), radius_m / R_EARTH
    pts = []
    for k in range(n):
        b = 2 * math.pi * k / n
        la2 = math.asin(math.sin(la) * math.cos(d) + math.cos(la) * math.sin(d) * math.cos(b))
        lo2 = lo + math.atan2(math.sin(b) * math.sin(d) * math.cos(la), math.cos(d) - math.sin(la) * math.sin(la2))
        pts.append((math.degrees(la2), math.degrees(lo2)))
    return pts

# ---------- 1. build the circles ----------
features, rows, ring = [], [], {}
for sid, name, lat, lon, status in STORES:
    pts = circle(lat, lon, CATCHMENT_RADIUS_M); ring[sid] = pts
    for k, (la, lo) in enumerate(pts):
        rows.append({"StoreID": sid, "PointOrder": k, "Latitude": round(la, 6), "Longitude": round(lo, 6)})
    coords = [[round(lo, 6), round(la, 6)] for la, lo in pts + [pts[0]]]          # GeoJSON uses [longitude, latitude] and a closed ring
    features.append({"type": "Feature", "properties": {"StoreID": sid, "StoreName": name, "Status": status, "RadiusM": CATCHMENT_RADIUS_M},
                     "geometry": {"type": "Polygon", "coordinates": [coords]}})
json.dump({"type": "FeatureCollection", "features": features}, open("outputs/catchments.geojson", "w"))
pd.DataFrame(rows).to_csv("outputs/catchments_vertices.csv", index=False)

# ---------- 2. check the circles ----------
worst = max(abs(haversine(lat, lon, la, lo) - CATCHMENT_RADIUS_M) for sid, _, lat, lon, _ in STORES for la, lo in ring[sid])
print(f"Circles built: {len(STORES)} stores x 72 points, radius {CATCHMENT_RADIUS_M} m")
print(f"Largest error of any circle point: {worst:.2f} m  ->  {'PASS' if worst < 1 else 'FAIL'}")

# ---------- 3. which circles overlap? ----------
r = CATCHMENT_RADIUS_M
def lens_area(d):
    return 0.0 if d >= 2 * r else 2 * r * r * math.acos(d / (2 * r)) - (d / 2) * math.sqrt(4 * r * r - d * d)
pairs = []
for i in range(len(STORES)):
    for j in range(i + 1, len(STORES)):
        a, b = STORES[i], STORES[j]
        d = haversine(a[2], a[3], b[2], b[3]); area = lens_area(d)
        pairs.append({"StoreA": a[0], "StoreB": b[0], "DistanceM": round(d), "Overlap": d < 2 * r,
                      "OverlapAreaM2": round(area), "ShareOfEachCirclePct": round(100 * area / (math.pi * r * r), 1)})
ov = pd.DataFrame(pairs); ov.to_csv("outputs/store_overlaps.csv", index=False)
print("\nDistances between stores (metres):")
print(ov.sort_values("DistanceM").head(6).to_string(index=False))
print(f"\nOverlapping pairs: {int(ov.Overlap.sum())}  ->  {', '.join(ov[ov.Overlap].StoreA + ' and ' + ov[ov.Overlap].StoreB)}")

# ---------- 4. map ----------
FULL = None; ZOOM = None
zoom_box = (12.9605, 12.9885, 77.5840, 77.6055)                              # lat_min, lat_max, lon_min, lon_max around S1 and S2
if os.path.exists("data/pings.csv"):
    rng = np.random.default_rng(1); full, zoom = [], []
    for ch in pd.read_csv("data/pings.csv", usecols=["Latitude", "Longitude"], chunksize=1_000_000):
        full.append(ch.sample(frac=0.002, random_state=1))
        z = ch[ch.Latitude.between(zoom_box[0], zoom_box[1]) & ch.Longitude.between(zoom_box[2], zoom_box[3])]
        zoom.append(z.sample(frac=0.03, random_state=1))
    FULL, ZOOM = pd.concat(full), pd.concat(zoom)

TEAL, RED, MUTE = "#1d6b66", "#c4372b", "#5d7471"
fig, axes = plt.subplots(1, 2, figsize=(15, 7.5), gridspec_kw={"width_ratios": [1.2, 1]})
asp = 1 / math.cos(math.radians(12.97))
for ax, data, title in ((axes[0], FULL, "All stores and a sample of pings"), (axes[1], ZOOM, "Zoom: S1 and S2 overlap")):
    if data is not None: ax.scatter(data.Longitude, data.Latitude, s=1.2, color="#9aa9a6", alpha=0.45, linewidths=0)
    for sid, name, lat, lon, status in STORES:
        col = RED if status == "proposed" else TEAL
        ax.add_patch(Polygon([(lo, la) for la, lo in ring[sid]], closed=True, fc=col, ec=col, alpha=0.18, lw=0))
        ax.add_patch(Polygon([(lo, la) for la, lo in ring[sid]], closed=True, fill=False, ec=col, lw=1.8))
        ax.plot(lon, lat, "o", color=col, ms=7)
        ax.annotate(f"{sid} {name.split(' - ')[-1].split(',')[0]}", (lon, lat), textcoords="offset points", xytext=(8, 8), fontsize=9, color=col, fontweight="bold")
    ax.set_aspect(asp); ax.set_title(title, fontsize=12); ax.set_xlabel("Longitude"); ax.set_ylabel("Latitude")
axes[1].set_xlim(zoom_box[2], zoom_box[3]); axes[1].set_ylim(zoom_box[0], zoom_box[1])
axes[1].set_xticks(np.round(np.linspace(zoom_box[2], zoom_box[3], 5), 3))
d12 = float(ov[(ov.StoreA == "S1") & (ov.StoreB == "S2")].DistanceM.iloc[0])
axes[1].text(0.02, 0.02, f"S1 and S2 are {d12:.0f} m apart: the 500 m circles overlap", transform=axes[1].transAxes, fontsize=10, color=RED)
fig.suptitle("GeoPulse: 500 m catchment area around every store (simulated data)", fontsize=14)
plt.tight_layout(); plt.savefig("outputs/catchments_map.png", dpi=130)
print("\nsaved: outputs/catchments.geojson, outputs/catchments_vertices.csv, outputs/store_overlaps.csv, outputs/catchments_map.png")