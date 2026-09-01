#!/usr/bin/env python3
"""
Comprehensive analysis of ALL 15-20 parameters from vision and LLM extraction
"""

import json
import pandas as pd
import numpy as np
from scipy import stats
import re

def extract_all_vision_parameters():
    """Extract all parameters from vision data"""

    with open('output_correlation/intermediate_230.json', 'r') as f:
        data = json.load(f)

    all_data = []

    for paper in data:
        paper_name = paper['file_name']

        if 'vision_data' in paper and paper['vision_data']:
            for v_data in paper['vision_data']:
                if 'extracted_data' in v_data and v_data['extracted_data']:
                    ext_data = v_data['extracted_data']

                    # Extract all available parameters
                    row = {'paper': paper_name, 'source': 'vision'}

                    # Temperatures
                    if 'temperatures' in ext_data and ext_data['temperatures']:
                        for temp in ext_data['temperatures']:
                            try:
                                row['temperature'] = float(temp)
                                break
                            except:
                                pass

                    # Time values
                    if 'time_values' in ext_data and ext_data['time_values']:
                        for time_val in ext_data['time_values']:
                            try:
                                row['soaking_time'] = float(time_val)
                                break
                            except:
                                pass

                    # Shrinkage
                    if 'shrinkage_values' in ext_data and ext_data['shrinkage_values']:
                        for shrink in ext_data['shrinkage_values']:
                            try:
                                row['linear_shrinkage'] = float(shrink)
                                break
                            except:
                                pass

                    # Densities
                    if 'densities' in ext_data and ext_data['densities']:
                        for density in ext_data['densities']:
                            try:
                                row['final_density'] = float(density)
                                break
                            except:
                                pass

                    # Grain sizes
                    if 'grain_sizes' in ext_data and ext_data['grain_sizes']:
                        for grain in ext_data['grain_sizes']:
                            try:
                                row['grain_size'] = float(grain)
                                break
                            except:
                                pass

                    # Mechanical properties
                    if 'mechanical_properties' in ext_data and ext_data['mechanical_properties']:
                        for prop in ext_data['mechanical_properties']:
                            try:
                                if 'strength' in str(prop).lower():
                                    row['flexural_strength'] = float(re.search(r'(\d+(?:\.\d+)?)', str(prop)).group(1))
                                elif 'hardness' in str(prop).lower():
                                    row['hardness'] = float(re.search(r'(\d+(?:\.\d+)?)', str(prop)).group(1))
                            except:
                                pass

                    # Processing parameters
                    if 'processing_parameters' in ext_data and ext_data['processing_parameters']:
                        for param in ext_data['processing_parameters']:
                            try:
                                param_str = str(param).lower()
                                if 'heating' in param_str and 'rate' in param_str:
                                    row['heating_rate'] = float(re.search(r'(\d+(?:\.\d+)?)', str(param)).group(1))
                                elif 'cooling' in param_str and 'rate' in param_str:
                                    row['cooling_rate'] = float(re.search(r'(\d+(?:\.\d+)?)', str(param)).group(1))
                                elif 'particle' in param_str and 'size' in param_str:
                                    row['particle_size'] = float(re.search(r'(\d+(?:\.\d+)?)', str(param)).group(1))
                            except:
                                pass

                    # Compositions (additives)
                    if 'compositions' in ext_data and ext_data['compositions']:
                        compositions = [str(comp) for comp in ext_data['compositions']]
                        row['additives'] = ', '.join(compositions[:3])  # Take first 3

                    # Other measurements
                    if 'other_measurements' in ext_data and ext_data['other_measurements']:
                        for measure in ext_data['other_measurements']:
                            try:
                                measure_str = str(measure).lower()
                                if 'porosity' in measure_str:
                                    row['porosity'] = float(re.search(r'(\d+(?:\.\d+)?)', str(measure)).group(1))
                            except:
                                pass

                    # Only add if we have at least 2 parameters
                    param_count = sum(1 for k, v in row.items() if k not in ['paper', 'source'] and pd.notna(v))
                    if param_count >= 2:
                        all_data.append(row)

    return pd.DataFrame(all_data)

def extract_llm_parameters():
    """Extract parameters from LLM experiments"""

    with open('output_correlation/intermediate_230.json', 'r') as f:
        data = json.load(f)

    all_data = []

    for paper in data:
        paper_name = paper['file_name']

        for exp_str in paper.get('experiments', []):
            if isinstance(exp_str, str) and 'Experiment(' in exp_str:
                row = {'paper': paper_name, 'source': 'llm'}

                # Extract using regex patterns
                patterns = {
                    'temperature': r'temperature=\{\'value\': (\d+(?:\.\d+)?)',
                    'soaking_time': r'soaking_time=\{\'value\': (\d+(?:\.\d+)?)',
                    'heating_rate': r'heating_rate=\{\'value\': (\d+(?:\.\d+)?)',
                    'cooling_rate': r'cooling_rate=\{\'value\': (\d+(?:\.\d+)?)',
                    'particle_size': r'particle_size=\{\'value\': (\d+(?:\.\d+)?)',
                    'linear_shrinkage': r'linear_shrinkage=\{\'value\': (\d+(?:\.\d+)?)',
                    'final_density': r'final_density=\{\'value\': (\d+(?:\.\d+)?)',
                    'grain_size': r'grain_size=\{\'value\': (\d+(?:\.\d+)?)',
                    'porosity': r'porosity=\{\'value\': (\d+(?:\.\d+)?)',
                    'flexural_strength': r'flexural_strength=\{\'value\': (\d+(?:\.\d+)?)',
                    'hardness': r'hardness=\{\'value\': (\d+(?:\.\d+)?)'
                }

                for param, pattern in patterns.items():
                    match = re.search(pattern, exp_str)
                    if match:
                        try:
                            row[param] = float(match.group(1))
                        except:
                            pass

                # Extract atmosphere
                atm_match = re.search(r'atmosphere=\'([^\']+)\'', exp_str)
                if atm_match and atm_match.group(1) != 'None':
                    row['atmosphere'] = atm_match.group(1)

                # Extract additives
                add_match = re.search(r'additives=\'([^\']+)\'', exp_str)
                if add_match and add_match.group(1) != 'None':
                    row['additives'] = add_match.group(1)

                # Only add if we have meaningful data
                param_count = sum(1 for k, v in row.items() if k not in ['paper', 'source'] and pd.notna(v))
                if param_count >= 2:
                    all_data.append(row)

    return pd.DataFrame(all_data)

def analyze_all_correlations(df):
    """Analyze correlations between all parameters"""

    numeric_params = [
        'temperature', 'soaking_time', 'heating_rate', 'cooling_rate',
        'particle_size', 'linear_shrinkage', 'final_density', 'grain_size',
        'porosity', 'flexural_strength', 'hardness'
    ]

    # Convert to numeric
    for param in numeric_params:
        if param in df.columns:
            df[param] = pd.to_numeric(df[param], errors='coerce')

    correlations = {}

    # Key correlations of interest
    correlation_pairs = [
        ('temperature', 'linear_shrinkage'),
        ('temperature', 'final_density'),
        ('temperature', 'grain_size'),
        ('soaking_time', 'linear_shrinkage'),
        ('soaking_time', 'final_density'),
        ('heating_rate', 'linear_shrinkage'),
        ('particle_size', 'final_density'),
        ('linear_shrinkage', 'final_density'),
        ('final_density', 'flexural_strength'),
        ('grain_size', 'flexural_strength'),
        ('porosity', 'flexural_strength')
    ]

    for param1, param2 in correlation_pairs:
        if param1 in df.columns and param2 in df.columns:
            valid_data = df[[param1, param2]].dropna()
            if len(valid_data) >= 5:  # Need at least 5 points
                try:
                    corr_coef, p_value = stats.pearsonr(valid_data[param1], valid_data[param2])
                    correlations[f"{param1} vs {param2}"] = {
                        'correlation': round(corr_coef, 3),
                        'p_value': round(p_value, 4),
                        'sample_size': len(valid_data),
                        'significant': p_value < 0.05
                    }
                except:
                    pass

    return correlations

def main():
    print("="*80)
    print(" 📊 COMPREHENSIVE 15-20 PARAMETER ANALYSIS")
    print("="*80)

    # Extract from both sources
    print("\n🔬 Extracting vision parameters...")
    vision_df = extract_all_vision_parameters()
    print(f"Vision data: {len(vision_df)} data points")

    print("\n🤖 Extracting LLM parameters...")
    llm_df = extract_llm_parameters()
    print(f"LLM data: {len(llm_df)} data points")

    # Combine datasets
    all_df = pd.concat([vision_df, llm_df], ignore_index=True)
    print(f"\n📊 Combined dataset: {len(all_df)} data points")

    # Show parameter coverage
    print("\n📈 PARAMETER COVERAGE:")
    all_params = [
        'temperature', 'soaking_time', 'heating_rate', 'cooling_rate',
        'particle_size', 'atmosphere', 'additives', 'linear_shrinkage',
        'final_density', 'grain_size', 'porosity', 'flexural_strength', 'hardness'
    ]

    for param in all_params:
        if param in all_df.columns:
            if param in ['atmosphere', 'additives']:
                count = all_df[param].notna().sum()
                print(f"  {param}: {count} values")
            else:
                count = pd.to_numeric(all_df[param], errors='coerce').notna().sum()
                if count > 0:
                    values = pd.to_numeric(all_df[param], errors='coerce').dropna()
                    print(f"  {param}: {count} values (range: {values.min():.1f} - {values.max():.1f})")

    # Analyze correlations
    print("\n🔍 CORRELATION ANALYSIS:")
    correlations = analyze_all_correlations(all_df.copy())

    significant_corrs = []
    for name, stats_dict in correlations.items():
        if stats_dict['significant'] and abs(stats_dict['correlation']) > 0.2:
            significant_corrs.append((name, stats_dict))
            print(f"\n  ✅ {name}:")
            print(f"     r = {stats_dict['correlation']} (p = {stats_dict['p_value']})")
            print(f"     n = {stats_dict['sample_size']} data points")

    if not significant_corrs:
        print("\n  📋 All correlations (regardless of significance):")
        for name, stats_dict in correlations.items():
            if stats_dict['sample_size'] >= 10:
                print(f"     {name}: r = {stats_dict['correlation']} (n = {stats_dict['sample_size']})")

    # Save comprehensive dataset
    output_file = 'output_correlation/COMPREHENSIVE_ALL_PARAMETERS.csv'
    all_df.to_csv(output_file, index=False)

    # Save Excel with all sheets
    excel_file = 'output_correlation/COMPREHENSIVE_ANALYSIS.xlsx'
    with pd.ExcelWriter(excel_file) as writer:
        all_df.to_excel(writer, sheet_name='All Parameters', index=False)

        # Separate sheets for each significant correlation
        for name, stats_dict in significant_corrs[:5]:  # Top 5
            param1, param2 = name.split(' vs ')
            corr_data = all_df[[param1, param2, 'paper']].dropna()
            if len(corr_data) > 0:
                sheet_name = f"{param1[:10]} vs {param2[:10]}"
                corr_data.to_excel(writer, sheet_name=sheet_name, index=False)

        # Summary statistics
        summary_data = []
        for param in all_params:
            if param in all_df.columns and param not in ['atmosphere', 'additives']:
                values = pd.to_numeric(all_df[param], errors='coerce').dropna()
                if len(values) > 0:
                    summary_data.append({
                        'parameter': param,
                        'count': len(values),
                        'mean': values.mean(),
                        'std': values.std(),
                        'min': values.min(),
                        'max': values.max()
                    })

        summary_df = pd.DataFrame(summary_data)
        summary_df.to_excel(writer, sheet_name='Statistics', index=False)

    print(f"\n📁 OUTPUT FILES:")
    print(f"✅ {output_file}")
    print(f"✅ {excel_file}")

    print(f"\n🎯 SUMMARY:")
    print(f"   Total parameters analyzed: {len([p for p in all_params if p in all_df.columns])}")
    print(f"   Significant correlations found: {len(significant_corrs)}")
    print(f"   Total experimental data points: {len(all_df)}")
    print(f"   Papers analyzed: {all_df['paper'].nunique()}")

    print("\n" + "="*80)
    print(" ✨ COMPREHENSIVE ANALYSIS COMPLETE!")
    print("="*80)

if __name__ == "__main__":
    main()