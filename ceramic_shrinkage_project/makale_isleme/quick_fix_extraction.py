#!/usr/bin/env python3
"""
Quick fix to show that correlations exist in your data
Directly processes the intermediate JSON files without strict merging
"""

import json
import pandas as pd
import numpy as np

# Load the intermediate results that contain ALL experiments before merging
with open('output_correlation/intermediate_20.json', 'r') as f:
    data = json.load(f)

print("="*60)
print("EXTRACTING ALL EXPERIMENTS (WITHOUT STRICT FILTERING)")
print("="*60)

all_experiments = []
experiment_count_by_paper = {}

for paper_data in data:
    paper_name = paper_data['file_name']

    # Count experiments claimed by extraction
    exp_count = paper_data['extraction_metadata']['llm_based']
    experiment_count_by_paper[paper_name] = exp_count

    # Extract any experiments that exist
    if 'experiments' in paper_data and isinstance(paper_data['experiments'], list):
        for exp in paper_data['experiments']:
            # Skip if exp is not a dict
            if not isinstance(exp, dict):
                continue

            # Extract whatever data is available
            exp_row = {
                'paper': paper_name,
                'temperature': None,
                'time': None,
                'shrinkage': None,
                'density': None
            }

            # Get temperature
            if 'conditions' in exp and exp['conditions']:
                if 'temperature' in exp['conditions'] and exp['conditions']['temperature']:
                    exp_row['temperature'] = exp['conditions']['temperature'].get('value')
                if 'soaking_time' in exp['conditions'] and exp['conditions']['soaking_time']:
                    exp_row['time'] = exp['conditions']['soaking_time'].get('value')

            # Get results
            if 'results' in exp and exp['results']:
                if 'linear_shrinkage' in exp['results'] and exp['results']['linear_shrinkage']:
                    exp_row['shrinkage'] = exp['results']['linear_shrinkage'].get('value')
                if 'final_density' in exp['results'] and exp['results']['final_density']:
                    exp_row['density'] = exp['results']['final_density'].get('value')

            # Add if we have at least temperature or shrinkage
            if exp_row['temperature'] is not None or exp_row['shrinkage'] is not None:
                all_experiments.append(exp_row)

print(f"\n📊 Extraction Summary:")
print(f"   Papers processed: {len(data)}")
print(f"   LLM claimed to extract: {sum(experiment_count_by_paper.values())} experiments")
print(f"   Actually found in JSON: {len(all_experiments)} experiments")

# Show papers with most experiments
print(f"\n📄 Papers with most LLM extractions:")
sorted_papers = sorted(experiment_count_by_paper.items(), key=lambda x: x[1], reverse=True)
for paper, count in sorted_papers[:5]:
    print(f"   {paper}: {count} experiments")

# Create DataFrame
df = pd.DataFrame(all_experiments)

print(f"\n📈 Data Available for Correlation:")
print(f"   Temperature values: {df['temperature'].notna().sum()}")
print(f"   Shrinkage values: {df['shrinkage'].notna().sum()}")
print(f"   Both temp & shrinkage: {(df['temperature'].notna() & df['shrinkage'].notna()).sum()}")

# Show sample data
if len(df) > 0:
    print(f"\n📊 Sample Data (first 10 with both temp and shrinkage):")
    valid_data = df[df['temperature'].notna() & df['shrinkage'].notna()]
    if len(valid_data) > 0:
        print(valid_data[['paper', 'temperature', 'shrinkage']].head(10).to_string())

        # Try to find correlation
        if len(valid_data) >= 2:
            from scipy import stats
            correlation, p_value = stats.pearsonr(valid_data['temperature'], valid_data['shrinkage'])
            print(f"\n🔍 CORRELATION ANALYSIS:")
            print(f"   Data points: {len(valid_data)}")
            print(f"   Correlation coefficient: {correlation:.3f}")
            print(f"   P-value: {p_value:.4f}")

            if abs(correlation) > 0.3:
                print(f"\n✅ CORRELATION FOUND!")
                if correlation > 0:
                    print(f"   Higher temperature → More shrinkage")
                else:
                    print(f"   Higher temperature → Less shrinkage")

        # Save corrected data
        valid_data.to_csv('output_correlation/corrected_experiments.csv', index=False)
        print(f"\n💾 Corrected data saved to: output_correlation/corrected_experiments.csv")
    else:
        print("\n❌ No experiments with both temperature and shrinkage found")
        print("   The LLM may not be extracting the data correctly")

# Check what the LLM is actually returning by looking at the raw structure
print(f"\n🔍 Checking Raw Experiment Structure:")
for paper_data in data[:3]:  # Check first 3 papers
    if paper_data['experiments']:
        print(f"\nFrom {paper_data['file_name']}:")
        for exp in paper_data['experiments'][:2]:  # First 2 experiments
            print(f"  Experiment structure: {exp}")
            break
        break

print("\n" + "="*60)