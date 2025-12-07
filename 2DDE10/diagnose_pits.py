#!/usr/bin/env python3
"""Diagnose pit stop data availability and format."""
import fastf1
import pandas as pd
import os
from fastf1.ergast import Ergast

YEAR = 2025
GP = "Bahrain"
SESSION = "R"
ROUND = 1

# Setup cache
cache_dir = os.path.join(os.getcwd(), 'fastf1-cache')
os.makedirs(cache_dir, exist_ok=True)
fastf1.Cache.enable_cache(cache_dir)

print("=" * 80)
print("LOADING SESSION VIA FastF1")
print("=" * 80)
try:
    session = fastf1.get_session(YEAR, GP, SESSION)
    session.load()
    print(f"✓ Session loaded: {session}")
except Exception as e:
    print(f"✗ Failed to load session: {e}")
    exit(1)

print("\n" + "=" * 80)
print("CHECKING session.laps")
print("=" * 80)
print(f"Laps shape: {session.laps.shape}")
print(f"Laps columns: {list(session.laps.columns)}")
print(f"Unique drivers in laps: {session.laps['Driver'].unique()}")
print("\nFirst few laps:")
print(session.laps[['Driver', 'LapNumber', 'LapTime']].head(10))

print("\n" + "=" * 80)
print("CHECKING session.pits")
print("=" * 80)
try:
    if hasattr(session, 'pits') and session.pits is not None:
        print(f"Pits shape: {session.pits.shape}")
        print(f"Pits columns: {list(session.pits.columns)}")
        print("First few pit records:")
        print(session.pits.head())
    else:
        print("session.pits is None or not available")
except Exception as e:
    print(f"Error accessing session.pits: {e}")

print("\n" + "=" * 80)
print("CHECKING Ergast.get_pit_stops()")
print("=" * 80)
try:
    ergast = Ergast()
    pit_stops = ergast.get_pit_stops(season=YEAR, round=ROUND)
    print(f"Pit stops type: {type(pit_stops)}")
    if pit_stops is not None:
        print(f"Pit stops shape: {pit_stops.shape if hasattr(pit_stops, 'shape') else 'N/A'}")
        print(f"Pit stops columns: {list(pit_stops.columns) if hasattr(pit_stops, 'columns') else 'N/A'}")
        print("First few pit records:")
        if hasattr(pit_stops, 'head'):
            print(pit_stops.head())
        else:
            print(pit_stops)
    else:
        print("pit_stops is None")
except Exception as e:
    print(f"Error fetching pit stops via Ergast: {e}")

print("\n" + "=" * 80)
print("DRIVER NAME MAPPING")
print("=" * 80)
laps_drivers = set(session.laps['Driver'].unique())
print(f"Drivers in session.laps: {sorted(laps_drivers)}")

try:
    ergast = Ergast()
    pit_stops = ergast.get_pit_stops(season=YEAR, round=ROUND)
    if pit_stops is not None and hasattr(pit_stops, 'columns'):
        if 'driver' in pit_stops.columns:
            ergast_drivers = set(pit_stops['driver'].unique())
            print(f"Drivers in Ergast pit_stops: {sorted(ergast_drivers)}")
        elif 'driverId' in pit_stops.columns:
            print(f"Drivers column name: 'driverId'")
            print(pit_stops['driverId'].unique())
except Exception as e:
    print(f"Error: {e}")

print("\n" + "=" * 80)
print("CHECKING FOR PIT MARKERS IN LAPS")
print("=" * 80)
# Check which laps have PitInTime or PitOutTime
pit_in_laps = session.laps[session.laps['PitInTime'].notna()]
pit_out_laps = session.laps[session.laps['PitOutTime'].notna()]
both_laps = session.laps[(session.laps['PitInTime'].notna()) & (session.laps['PitOutTime'].notna())]

print(f"Laps with PitInTime: {len(pit_in_laps)}")
print(f"Laps with PitOutTime: {len(pit_out_laps)}")
print(f"Laps with both PitInTime and PitOutTime: {len(both_laps)}")

if len(both_laps) > 0:
    print("\nLaps with both PitInTime and PitOutTime:")
    print(both_laps[['Driver', 'LapNumber', 'PitInTime', 'PitOutTime', 'Stint']].to_string())

if len(pit_in_laps) > 0:
    print("\nAll laps with PitInTime (first 20):")
    print(pit_in_laps[['Driver', 'LapNumber', 'PitInTime', 'PitOutTime', 'Stint']].head(20).to_string())

if len(pit_out_laps) > 0:
    print("\nAll laps with PitOutTime (first 20):")
    print(pit_out_laps[['Driver', 'LapNumber', 'PitInTime', 'PitOutTime', 'Stint']].head(20).to_string())
