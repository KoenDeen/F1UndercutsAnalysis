#!/usr/bin/env python3
"""Analyze pit lap differences from the pit_laps CSV."""
import pandas as pd
import numpy as np
from scipy import stats

# Read the pit laps CSV
csv_file = "2025_Bahrain_R_pit_laps.csv"
pit_laps = pd.read_csv(csv_file)

print("=" * 80)
print("PIT LAP ANALYSIS")
print("=" * 80)

# Pivot to get lap times by type for each pit stop
pivot = pit_laps.pivot_table(
    index=['Driver', 'ActualPitLap'],
    columns='PitLapType',
    values='LapTime_s',
    aggfunc='first'
)

print(f"\nTotal pit stops analyzed: {len(pivot)}")
print("\nLap times around pit stops (in seconds):")
print(pivot.head(10).to_string())

# Calculate difference: Lap-2 minus Lap-1 as the difference between a normal lap and a push lap
if 'Lap-2' in pivot.columns and 'Lap-1' in pivot.columns:
    pivot['Diff_L-2_minus_L-1'] = pivot['Lap-2'] - pivot['Lap-1']
    
    # Remove rows where either lap is missing
    valid_diffs = pivot['Diff_L-2_minus_L-1'].dropna()
    
    print(f"\n" + "=" * 80)
    print("LAP -2 vs LAP -1 DIFFERENCES")
    print("=" * 80)
    print(f"Pit stops with both lap -2 and lap -1: {len(valid_diffs)}")
    print(f"\n10% Trimmed Mean (Lap-2 - Lap-1): {stats.trim_mean(valid_diffs, 0.1):.3f} seconds")
    print(f"Median difference (Lap-2 - Lap-1): {valid_diffs.median():.3f} seconds")
    print(f"Std Dev: {valid_diffs.std():.3f} seconds")
    print(f"Min: {valid_diffs.min():.3f} seconds")
    print(f"Max: {valid_diffs.max():.3f} seconds")
    
    print(f"\nBreakdown:")
    print(f"  Lap-2 faster than Lap-1: {(valid_diffs < 0).sum()} stops (avg {valid_diffs[valid_diffs < 0].mean():.3f}s faster)")
    print(f"  Lap-2 slower than Lap-1: {(valid_diffs > 0).sum()} stops (avg {valid_diffs[valid_diffs > 0].mean():.3f}s slower)")
    
    print("\nAll differences:")
    for (driver, pit_lap), diff in valid_diffs.items():
        lap_2_time = pivot.loc[(driver, pit_lap), 'Lap-2']
        lap_1_time = pivot.loc[(driver, pit_lap), 'Lap-1']
        print(f"  {driver} (pit lap {int(pit_lap):2d}): L-2={lap_2_time:7.3f}s, L-1={lap_1_time:7.3f}s, Δ={diff:+6.3f}s")

else:
    print("Missing Lap-2 or Lap-1 columns in pivot table.")

# Calculate difference: Lap+2 minus Lap-2 as the difference between two normal laps surrounding the pit stop
if 'Lap-2' in pivot.columns and 'Lap+2' in pivot.columns:
    pivot['Diff_L+2_minus_L-2'] = pivot['Lap+2'] - pivot['Lap-2']
    
    # Remove rows where either lap is missing
    valid_diffs_span = pivot['Diff_L+2_minus_L-2'].dropna()
    
    print(f"\n" + "=" * 80)
    print("LAP +2 vs LAP -2 DIFFERENCES (SPAN)")
    print("=" * 80)
    print(f"Pit stops with both lap -2 and lap +2: {len(valid_diffs_span)}")
    print(f"\n10% Trimmed Mean (Lap+2 - Lap-2): {stats.trim_mean(valid_diffs_span, 0.1):.3f} seconds")
    print(f"Median difference (Lap+2 - Lap-2): {valid_diffs_span.median():.3f} seconds")
    print(f"Std Dev: {valid_diffs_span.std():.3f} seconds")
    print(f"Min: {valid_diffs_span.min():.3f} seconds")
    print(f"Max: {valid_diffs_span.max():.3f} seconds")
    
    print(f"\nBreakdown:")
    print(f"  Lap+2 faster than Lap-2: {(valid_diffs_span < 0).sum()} stops (avg {valid_diffs_span[valid_diffs_span < 0].mean():.3f}s faster)")
    print(f"  Lap+2 slower than Lap-2: {(valid_diffs_span > 0).sum()} stops (avg {valid_diffs_span[valid_diffs_span > 0].mean():.3f}s slower)")
    
    print("\nAll differences:")
    for (driver, pit_lap), diff in valid_diffs_span.items():
        lap_m2_time = pivot.loc[(driver, pit_lap), 'Lap-2']
        lap_p2_time = pivot.loc[(driver, pit_lap), 'Lap+2']
        print(f"  {driver} (pit lap {int(pit_lap):2d}): L-2={lap_m2_time:7.3f}s, L+2={lap_p2_time:7.3f}s, Δ={diff:+6.3f}s")

else:
    print("Missing Lap-2 or Lap+2 columns in pivot table.")

print("\nDone.")
