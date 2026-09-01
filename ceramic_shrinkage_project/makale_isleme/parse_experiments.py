#!/usr/bin/env python3
"""
Parse the 2698 experiments from intermediate_230.json and create usable outputs
"""

import json
import pandas as pd
import re
from ast import literal_eval

def parse_experiment_string(exp_str):
    """Parse the Experiment string representation back to dict"""
    # Extract values using regex
    exp_dict = {}

    # Extract exp_id
    exp_id_match = re.search(r"exp_id='([^']*)'", exp_str)
    if exp_id_match:
        exp_dict['exp_id'] = exp_id_match.group(1)

    # Extract temperature
    temp_match = re.search(r"temperature=(\d+(?:\.\d+)?)", exp_str)
    if temp_match:
        exp_dict['temperature'] = float(temp_match.group(1))

    # Extract soaking_time
    time_match = re.search(r"soaking_time=(\d+(?:\.\d+)?)", exp_str)
    if time_match:
        exp_dict['soaking_time'] = float(time_match.group(1))

    # Extract heating_rate
    heat_match = re.search(r"heating_rate=(\d+(?:\.\d+)?)", exp_str)
    if heat_match:
        exp_dict['heating_rate'] = float(heat_match.group(1))

    # Extract cooling_rate
    cool_match = re.search(r"cooling_rate=(\d+(?:\.\d+)?)", exp_str)
    if cool_match:
        exp_dict['cooling_rate'] = float(cool_match.group(1))

    # Extract atmosphere
    atm_match = re.search(r"atmosphere='([^']*)'", exp_str)
    if atm_match and atm_match.group(1) != 'None':
        exp_dict['atmosphere'] = atm_match.group(1)

    # Extract particle_size
    particle_match = re.search(r"particle_size=(\d+(?:\.\d+)?)", exp_str)
    if particle_match:
        exp_dict['particle_size'] = float(particle_match.group(1))

    # Extract additives
    add_match = re.search(r"additives='([^']*)'", exp_str)
    if add_match and add_match.group(1) != 'None':
        exp_dict['additives'] = add_match.group(1)

    # Extract linear_shrinkage
    shrink_match = re.search(r"linear_shrinkage=(\d+(?:\.\d+)?)", exp_str)
    if shrink_match:
        exp_dict['linear_shrinkage'] = float(shrink_match.group(1))

    # Extract volumetric_shrinkage
    vol_shrink_match = re.search(r"volumetric_shrinkage=(\d+(?:\.\d+)?)", exp_str)
    if vol_shrink_match:
        exp_dict['volumetric_shrinkage'] = float(vol_shrink_match.group(1))

    # Extract final_density
    density_match = re.search(r"final_density=(\d+(?:\.\d+)?)", exp_str)
    if density_match:
        exp_dict['final_density'] = float(density_match.group(1))

    # Extract grain_size
    grain_match = re.search(r"grain_size=(\d+(?:\.\d+)?)", exp_str)
    if grain_match:
        exp_dict['grain_size'] = float(grain_match.group(1))

    # Extract porosity
    porosity_match = re.search(r"porosity=(\d+(?:\.\d+)?)", exp_str)
    if porosity_match:
        exp_dict['porosity'] = float(porosity_match.group(1))

    # Extract flexural_strength
    strength_match = re.search(r"flexural_strength=(\d+(?:\.\d+)?)", exp_str)
    if strength_match:
        exp_dict['flexural_strength'] = float(strength_match.group(1))

    # Extract hardness
    hard_match = re.search(r"hardness=(\d+(?:\.\d+)?)", exp_str)
    if hard_match:
        exp_dict['hardness'] = float(hard_match.group(1))

    # Extract source_location
    source_match = re.search(r"source_location='([^']*)'", exp_str)
    if source_match:
        exp_dict['source_location'] = source_match.group(1)

    # Extract confidence_score
    conf_match = re.search(r"confidence_score=(\d+(?:\.\d+)?)", exp_str)
    if conf_match:
        exp_dict['confidence_score'] = float(conf_match.group(1))

    return exp_dict

def main():
    print("="*60)
    print("PARSING 2698 EXPERIMENTS FROM INTERMEDIATE DATA")
    print("="*60)

    # Load the data
    with open('output_correlation/intermediate_230.json', 'r') as f:
        all_results = json.load(f)

    print(f"\nLoaded {len(all_results)} papers")

    # Parse all experiments
    parsed_experiments = []
    total_count = 0
    experiments_with_data = 0

    for paper_result in all_results:
        file_name = paper_result['file_name']

        if 'experiments' in paper_result and paper_result['experiments']:
            for exp_str in paper_result['experiments']:
                if isinstance(exp_str, str) and exp_str.startswith('Experiment('):
                    exp_dict = parse_experiment_string(exp_str)
                    exp_dict['paper'] = file_name
                    parsed_experiments.append(exp_dict)
                    total_count += 1

                    # Count experiments with actual data
                    if any(k in exp_dict for k in ['temperature', 'linear_shrinkage', 'final_density']):
                        experiments_with_data += 1

    print(f"\nTotal experiments parsed: {total_count}")
    print(f"Experiments with data: {experiments_with_data}")

    # Create DataFrame
    df = pd.DataFrame(parsed_experiments)

    # Show data statistics
    print("\n📊 Data Coverage:")
    for col in ['temperature', 'soaking_time', 'linear_shrinkage', 'final_density',
                'grain_size', 'porosity', 'flexural_strength']:
        if col in df.columns:
            count = df[col].notna().sum()
            if count > 0:
                print(f"  {col}: {count} values ({100*count/len(df):.1f}%)")

    # Save to CSV
    csv_path = 'output_correlation/experiments_2698.csv'
    df.to_csv(csv_path, index=False)
    print(f"\n💾 Saved CSV: {csv_path}")

    # Save to Excel with multiple sheets
    excel_path = 'output_correlation/experiments_2698.xlsx'
    with pd.ExcelWriter(excel_path) as writer:
        # All data
        df.to_excel(writer, sheet_name='All Experiments', index=False)

        # Summary by paper
        paper_summary = df.groupby('paper').agg({
            'exp_id': 'count',
            'temperature': lambda x: x.notna().sum(),
            'linear_shrinkage': lambda x: x.notna().sum(),
            'final_density': lambda x: x.notna().sum()
        }).rename(columns={
            'exp_id': 'total_experiments',
            'temperature': 'with_temperature',
            'linear_shrinkage': 'with_shrinkage',
            'final_density': 'with_density'
        })
        paper_summary.to_excel(writer, sheet_name='Papers Summary')

        # Statistics
        stats_df = df.describe()
        stats_df.to_excel(writer, sheet_name='Statistics')

        # Experiments with correlations
        corr_df = df[df['temperature'].notna() &
                     (df['linear_shrinkage'].notna() | df['final_density'].notna())]
        if len(corr_df) > 0:
            corr_df.to_excel(writer, sheet_name='With Correlations', index=False)

    print(f"💾 Saved Excel: {excel_path}")

    # Correlation analysis
    print("\n🔍 Correlation Analysis:")

    if 'temperature' in df.columns and 'linear_shrinkage' in df.columns:
        temp_shrink = df[['temperature', 'linear_shrinkage']].dropna()
        if len(temp_shrink) >= 2:
            correlation = temp_shrink.corr().iloc[0, 1]
            print(f"\n  Temperature vs Linear Shrinkage:")
            print(f"    Data points: {len(temp_shrink)}")
            print(f"    Correlation coefficient: {correlation:.3f}")

            if len(temp_shrink) > 0:
                print(f"    Temperature range: {temp_shrink['temperature'].min():.0f}-{temp_shrink['temperature'].max():.0f}°C")
                print(f"    Shrinkage range: {temp_shrink['linear_shrinkage'].min():.1f}-{temp_shrink['linear_shrinkage'].max():.1f}%")

    if 'temperature' in df.columns and 'final_density' in df.columns:
        temp_density = df[['temperature', 'final_density']].dropna()
        if len(temp_density) >= 2:
            correlation = temp_density.corr().iloc[0, 1]
            print(f"\n  Temperature vs Final Density:")
            print(f"    Data points: {len(temp_density)}")
            print(f"    Correlation coefficient: {correlation:.3f}")

            if len(temp_density) > 0:
                print(f"    Temperature range: {temp_density['temperature'].min():.0f}-{temp_density['temperature'].max():.0f}°C")
                print(f"    Density range: {temp_density['final_density'].min():.1f}-{temp_density['final_density'].max():.1f}%")

    # Save summary report
    report = {
        'total_papers': len(all_results),
        'total_experiments': total_count,
        'experiments_with_data': experiments_with_data,
        'data_coverage': {},
        'correlations': {}
    }

    for col in df.columns:
        if col not in ['paper', 'exp_id', 'source_location']:
            count = df[col].notna().sum()
            if count > 0:
                report['data_coverage'][col] = {
                    'count': int(count),
                    'percentage': round(100 * count / len(df), 1)
                }

    report_path = 'output_correlation/analysis_report_2698.json'
    with open(report_path, 'w') as f:
        json.dump(report, f, indent=2)

    print(f"\n📊 Saved report: {report_path}")

    print("\n" + "="*60)
    print("✅ COMPLETE - Check output_correlation/ folder for results")
    print("="*60)

if __name__ == "__main__":
    main()