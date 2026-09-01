#!/usr/bin/env python3
"""
Analyze intermediate results without re-processing
"""

import json
import pandas as pd
import os
import glob

# Find the latest intermediate file
intermediate_files = glob.glob("output_correlation/intermediate_*.json")
if not intermediate_files:
    print("No intermediate files found!")
    exit(1)

# Sort by number to get the latest
latest_file = max(intermediate_files, key=lambda x: int(x.split('_')[-1].replace('.json', '')))
print(f"Using: {latest_file}")

# Load data
with open(latest_file, 'r') as f:
    all_results = json.load(f)

print(f"Loaded {len(all_results)} papers")

# Extract experiment counts
total_experiments = 0
correlation_data = []

for paper_result in all_results:
    file_name = paper_result['file_name']

    if 'experiments' in paper_result and paper_result['experiments']:
        experiments = paper_result['experiments']
        total_experiments += len(experiments)

        # Sample extraction for correlation analysis
        for exp in experiments[:3]:  # Just first 3 from each paper
            row = {'paper': file_name}

            # Check data structure
            if isinstance(exp, dict):
                # Handle conditions
                if 'conditions' in exp:
                    cond = exp['conditions']
                    if 'temperature' in cond:
                        if isinstance(cond['temperature'], dict):
                            row['temperature'] = cond['temperature'].get('value')
                        else:
                            row['temperature'] = cond['temperature']

                    if 'soaking_time' in cond:
                        if isinstance(cond['soaking_time'], dict):
                            row['time'] = cond['soaking_time'].get('value')
                        else:
                            row['time'] = cond['soaking_time']

                # Handle results
                if 'results' in exp:
                    res = exp['results']
                    if 'linear_shrinkage' in res:
                        if isinstance(res['linear_shrinkage'], dict):
                            row['shrinkage'] = res['linear_shrinkage'].get('value')
                        else:
                            row['shrinkage'] = res['linear_shrinkage']

                    if 'final_density' in res:
                        if isinstance(res['final_density'], dict):
                            row['density'] = res['final_density'].get('value')
                        else:
                            row['density'] = res['final_density']

                correlation_data.append(row)

# Create DataFrame
df = pd.DataFrame(correlation_data)

print("\n" + "="*60)
print("ANALYSIS RESULTS")
print("="*60)

print(f"\n📊 Data Summary:")
print(f"   Papers processed: {len(all_results)}")
print(f"   Total experiments claimed: {sum(p.get('total_experiments', 0) for p in all_results)}")
print(f"   Experiments in JSON: {total_experiments}")
print(f"   Sample size for analysis: {len(df)}")

print(f"\n📈 Available Data Points:")
if 'temperature' in df.columns:
    print(f"   Temperature values: {df['temperature'].notna().sum()}")
if 'shrinkage' in df.columns:
    print(f"   Shrinkage values: {df['shrinkage'].notna().sum()}")
if 'density' in df.columns:
    print(f"   Density values: {df['density'].notna().sum()}")
if 'time' in df.columns:
    print(f"   Time values: {df['time'].notna().sum()}")

# Check for correlations
print(f"\n🔍 Correlation Analysis:")
if 'temperature' in df.columns and 'shrinkage' in df.columns:
    temp_shrink = df[['temperature', 'shrinkage']].dropna()
    if len(temp_shrink) >= 2:
        correlation = temp_shrink.corr().iloc[0, 1]
        print(f"   Temperature vs Shrinkage:")
        print(f"     Data points: {len(temp_shrink)}")
        print(f"     Correlation: {correlation:.3f}")

        # Show sample data
        if len(temp_shrink) > 0:
            print(f"\n   Sample data (first 5):")
            for idx, row in temp_shrink.head().iterrows():
                print(f"     {row['temperature']:.0f}°C → {row['shrinkage']:.1f}%")

if 'temperature' in df.columns and 'density' in df.columns:
    temp_density = df[['temperature', 'density']].dropna()
    if len(temp_density) >= 2:
        correlation = temp_density.corr().iloc[0, 1]
        print(f"\n   Temperature vs Density:")
        print(f"     Data points: {len(temp_density)}")
        print(f"     Correlation: {correlation:.3f}")

# Save clean data
output_csv = "output_correlation/analyzed_data.csv"
df.to_csv(output_csv, index=False)
print(f"\n💾 Saved clean data to: {output_csv}")

print("\n" + "="*60)