#!/usr/bin/env python3
"""Fetch lap times for the 2025 Bahrain race using FastF1.

Saves a CSV `2025_Bahrain_R_laps.csv` with the session laps.

Adjust `GP` or use the round number if your FastF1 installation requires it.
"""
import fastf1
import pandas as pd
import sys
import numpy as np
import os
from fastf1.ergast import Ergast

# Enable caching to speed up repeated runs
cache_dir = os.path.join(os.getcwd(), 'fastf1-cache')
if not os.path.exists(cache_dir):
    os.makedirs(cache_dir, exist_ok=True)
    print(f"Created cache directory: {cache_dir}")
else:
    print(f"Using cache directory: {cache_dir}")
fastf1.Cache.enable_cache(cache_dir)

YEAR = 2025
GP = "Bahrain"  # try 'Bahrain' or 'Bahrain Grand Prix' or use round number like 1
SESSION = "R"   # 'R' = Race

print(f"Attempting to load session: {YEAR} {GP} {SESSION}")

try:
    session = fastf1.get_session(YEAR, GP, SESSION)
    session.load()
except Exception as exc:
    print("Failed to load session with get_session(). Error:", exc)
    print("If this fails, try using the round number for GP (e.g. '1') or check the event name.")
    sys.exit(1)

# `session.laps` is a pandas DataFrame with lap records
laps = session.laps.copy()

# --- Pit stop detection using PitInTime / PitOutTime ---
# PitInTime marks the lap when entering the pit
# PitOutTime marks the NEXT lap (after exiting the pit)
# Match them by driver: if driver has PitInTime on lap N, look for PitOutTime on lap N+1

pit_records = []
drivers = laps['Driver'].unique()

for driver in drivers:
    driver_laps = laps[laps['Driver'] == driver].sort_values('LapNumber').reset_index(drop=True)
    
    for idx, row in driver_laps.iterrows():
        if pd.notna(row['PitInTime']):
            # Found PitInTime on this lap
            pit_in_lap = int(row['LapNumber'])
            pit_out_lap = pit_in_lap + 1
            
            # Check if there's a PitOutTime on the next lap
            next_lap = driver_laps[driver_laps['LapNumber'] == pit_out_lap]
            if not next_lap.empty and pd.notna(next_lap.iloc[0]['PitOutTime']):
                # This is a valid pit stop
                pit_records.append({'Driver': driver, 'LapNumber': pit_in_lap})

pit_records = pd.DataFrame(pit_records)

if pit_records.empty:
    print("No pit stop records found.")
else:
    print(f"Found {len(pit_records)} pit stops.")



    def get_lap_time_seconds(driver, lapnum):
        try:
            sel = laps[(laps['Driver'] == driver) & (laps['LapNumber'] == lapnum)]
        except Exception:
            return None
        if sel.empty:
            return None
        lt = sel.iloc[0].get('LapTime')
        if pd.isna(lt):
            return None
        # Timedelta -> seconds
        try:
            if pd.api.types.is_timedelta64_dtype(type(lt)) or isinstance(lt, pd.Timedelta):
                return lt.total_seconds()
        except Exception:
            pass
        # If it's a pandas Series/ndarray or already numeric
        try:
            # If it's a Timestamp delta-like (e.g., numpy timedelta64)
            if hasattr(lt, 'astype') and str(getattr(lt, 'dtype', '')) .startswith('timedelta'):
                return float(lt / np.timedelta64(1, 's'))
        except Exception:
            pass
        try:
            return float(lt)
        except Exception:
            return None

    # Collect all pit-relevant lap rows (lap -2, -1, pit, +1, +2 for each pit stop)
    pit_lap_rows = []
    
    for _, r in pit_records.iterrows():
        drv = r['Driver']
        pitlap = int(r['LapNumber']) if not pd.isna(r['LapNumber']) else None
        if pitlap is None:
            continue
        
        # Collect lap numbers to fetch: -2, -1, pit, +1, +2
        for offset, label in [(-2, 'Lap-2'), (-1, 'Lap-1'), (0, 'PitLap'), (1, 'Lap+1'), (2, 'Lap+2')]:
            lap_num = pitlap + offset
            lap_data = laps[(laps['Driver'] == drv) & (laps['LapNumber'] == lap_num)]
            if not lap_data.empty:
                row = lap_data.iloc[0].to_dict()
                row['PitLapType'] = label  # Mark which lap relative to pit stop
                row['ActualPitLap'] = pitlap
                pit_lap_rows.append(row)

    if pit_lap_rows:
        pit_laps_df = pd.DataFrame(pit_lap_rows)
        
        # Select useful columns
        wanted = ["Driver", "PitLapType", "ActualPitLap", "LapNumber", "LapTime", "Compound", "Stint", "TyreLife"]
        cols = [c for c in wanted if c in pit_laps_df.columns]
        
        # Convert LapTime to seconds if present
        if "LapTime" in pit_laps_df.columns:
            try:
                pit_laps_df = pit_laps_df.assign(LapTime_s=pit_laps_df["LapTime"].dt.total_seconds())
                cols.append("LapTime_s")
            except Exception:
                pass
        
        out_pit_csv = f"{YEAR}_{GP}_{SESSION}_pit_laps.csv"
        pit_laps_df[cols].to_csv(out_pit_csv, index=False)
        print(f"Saved {len(pit_laps_df)} pit-related lap records to '{out_pit_csv}'")
        print(pit_laps_df[cols].to_string(index=False))
    else:
        print("No pit-related laps found.")

print("Done.")