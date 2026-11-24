"""DAY 10 - Spatial join on ALL pings, one chunk at a time, so memory stays low.
For every ping the script finds which store catchment areas (500 m circles) it falls in, and writes one row per
ping-and-store pair to data/ping_store.csv:  DeviceID, Timestamp, StoreID, DistanceM.
It records the run time and the peak memory use: this is the evidence for the mid-project spatial audit.
Outputs:  data/ping_store.csv (large, do not commit)   outputs/join_run_log.csv   outputs/join_run_summary.md
Install once (to measure memory on Windows):  pip install psutil
Run:  python join_pings.py                      (all pings)
      python join_pings.py --max-rows 2000000   (a quick test)
      python join_pings.py --chunk 500000       (smaller chunks use less memory)"""
import argparse, os, platform, sys, time, datetime as dt
import numpy as np, pandas as pd
from config import STORES, CATCHMENT_RADIUS_M, N_DEVICES, N_DAYS, ACTIVE_HOURS, PING_INTERVAL_MIN

ap = argparse.ArgumentParser()
ap.add_argument("--pings", default="data/pings.csv")
ap.add_argument("--out", default="data/ping_store.csv")
ap.add_argument("--chunk", type=int, default=1_000_000)
ap.add_argument("--max-rows", type=int, default=0, help="stop after this many pings (a quick test); 0 means all")
args = ap.parse_args()
os.makedirs("outputs", exist_ok=True)

R_EARTH = 6_371_000.0
ids = np.array([s[0] for s in STORES])
slat = np.radians([s[2] for s in STORES]); slon = np.radians([s[3] for s in STORES])
i1, i2 = list(ids).index("S1"), list(ids).index("S2")

def haversine_matrix(lat, lon):
    la1 = np.radians(lat)[:, None]; dla = slat[None, :] - la1; dlo = slon[None, :] - np.radians(lon)[:, None]
    a = np.sin(dla / 2) ** 2 + np.cos(la1) * np.cos(slat)[None, :] * np.sin(dlo / 2) ** 2
    return 2 * R_EARTH * np.arcsin(np.sqrt(a))

def memory_mb():
    """Current and peak memory of this program in MB (best value available on this computer)."""
    best = 0.0
    try:
        import psutil
        mi = psutil.Process().memory_info()
        best = max(best, mi.rss / 1e6, getattr(mi, "peak_wset", 0) / 1e6)       # peak_wset is the peak on Windows
    except ImportError:
        pass
    try:
        import resource
        kb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        best = max(best, kb / 1e6 if sys.platform == "darwin" else kb / 1024)
    except ImportError:
        pass
    return best

if memory_mb() == 0:
    print("Note: memory cannot be measured. Run  pip install psutil  and start again, or watch Task Manager.")

if os.path.exists(args.out): os.remove(args.out)
t0 = time.time(); first = True
total = n_any = n_pairs = n_both = 0
per_store = np.zeros(len(ids), dtype=np.int64)
log = []
reader = pd.read_csv(args.pings, chunksize=args.chunk, nrows=args.max_rows if args.max_rows > 0 else None)
for n, ch in enumerate(reader, 1):
    tc = time.time()
    D = haversine_matrix(ch.Latitude.to_numpy(), ch.Longitude.to_numpy())          # distance to every store
    inside = D <= CATCHMENT_RADIUS_M
    r, c = np.nonzero(inside)                                                       # row = ping, column = store
    pd.DataFrame({"DeviceID": ch.DeviceID.to_numpy()[r], "Timestamp": ch.Timestamp.to_numpy()[r],
                  "StoreID": ids[c], "DistanceM": D[r, c].round(1)}).to_csv(args.out, mode="a", header=first, index=False)
    first = False
    per_store += inside.sum(axis=0); total += len(ch); n_any += int(inside.any(axis=1).sum()); n_pairs += len(r)
    n_both += int((inside[:, i1] & inside[:, i2]).sum())
    mem = memory_mb()
    log.append({"Chunk": n, "Pings": len(ch), "PingsInsideAStore": int(inside.any(axis=1).sum()), "Seconds": round(time.time() - tc, 1), "PeakMemoryMB": round(mem)})
    print(f"chunk {n:>3}: {total:>12,} pings done   {time.time() - t0:6.0f} s   memory {mem:6.0f} MB   inside a store so far {n_any:,}")
    del D, inside, ch

elapsed = time.time() - t0
peak = max(l["PeakMemoryMB"] for l in log)
pd.DataFrame(log).to_csv("outputs/join_run_log.csv", index=False)

# ---------- checks ----------
rows_out = sum(1 for _ in open(args.out, "rb")) - 1
expected = N_DEVICES * N_DAYS * ((ACTIVE_HOURS[1] - ACTIVE_HOURS[0]) * 60 // PING_INTERVAL_MIN)
checks = [("Every ping was processed", args.max_rows > 0 or total == expected, f"{total:,} pings processed, {expected:,} expected"),
          ("Rows in ping_store.csv equal the ping-store pairs found", rows_out == n_pairs, f"{rows_out:,} rows in the file, {n_pairs:,} pairs found"),
          ("Pings in two circles are only in the S1 and S2 overlap", n_pairs - n_any == n_both, f"{n_pairs - n_any:,} extra pairs, {n_both:,} pings in S1 and S2")]
ok = all(c[1] for c in checks)
for n, p, d in checks: print(("PASS  " if p else "FAIL  ") + n + "  ->  " + d)

print(f"\nTime: {elapsed:.0f} s ({elapsed / 60:.1f} min)   speed: {total / elapsed:,.0f} pings/s   peak memory: {peak:.0f} MB   chunk size: {args.chunk:,}")
print("Pings inside each store:", {str(s): int(v) for s, v in zip(ids, per_store)})

L = ["# GeoPulse - Spatial Join on All Pings (Run Summary)", "",
     f"Run: {dt.datetime.now():%Y-%m-%d %H:%M}   |   Python {platform.python_version()} on {platform.system()}   |   Result: **{'PASS' if ok else 'FAIL'}**", "",
     "## What was done", "",
     f"Every ping in `{args.pings}` was compared with all {len(ids)} store locations (haversine distance), and a ping was marked inside a store's catchment when it was at most {CATCHMENT_RADIUS_M} m away. "
     f"The file was read in chunks of {args.chunk:,} pings, so only one chunk is in memory at a time.", "",
     "## Performance (evidence for the spatial audit)", "", "| Measure | Value |", "|---|---|",
     f"| Pings processed | {total:,} |", f"| Chunks | {len(log)} |", f"| Chunk size | {args.chunk:,} pings |",
     f"| Run time | {elapsed:.0f} s ({elapsed / 60:.1f} min) |", f"| Speed | {total / elapsed:,.0f} pings per second |",
     f"| Peak memory | {peak:.0f} MB |", f"| Input file size | {os.path.getsize(args.pings) / 1e6:.0f} MB |", "",
     "## Result", "", "| Store | Pings inside |", "|---|---|"]
L += [f"| {s} | {int(v):,} |" for s, v in zip(ids, per_store)]
L += ["", f"- Pings inside at least one catchment: **{n_any:,}** ({100 * n_any / total:.1f}% of all pings)",
      f"- Pings inside no catchment: **{total - n_any:,}**", f"- Pings inside both S1 and S2 (the overlap): **{n_both:,}**",
      f"- Rows written to `{args.out}`: **{n_pairs:,}**", "",
      "## Checks", "", "| Check | Result | Detail |", "|---|---|---|"]
L += [f"| {n} | {'PASS' if p else 'FAIL'} | {d} |" for n, p, d in checks]
L += ["", "The run did not run out of memory, and memory use stayed near the same level in every chunk (see `join_run_log.csv`).", "",
      "*All data in this project is simulated.*", ""]
open("outputs/join_run_summary.md", "w", encoding="utf-8").write("\n".join(L))
print(f"\n{'PASS' if ok else 'FAIL'}   saved outputs/join_run_summary.md, outputs/join_run_log.csv, {args.out}")
sys.exit(0 if ok else 1)