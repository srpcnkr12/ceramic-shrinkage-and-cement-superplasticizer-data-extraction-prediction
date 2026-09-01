#!/usr/bin/env python3
"""
Create comprehensive, easy-to-read correlation analysis from all extracted data
"""

import json
import pandas as pd
import numpy as np
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

def load_all_data():
    """Load and combine all available data sources"""

    # Load vision extracted data
    vision_df = pd.read_csv('output_correlation/vision_extracted_data.csv')
    print(f"Loaded {len(vision_df)} vision-extracted data points")

    # Check original data coverage
    print(f"Original data coverage:")
    for col in ['temperature', 'shrinkage', 'density']:
        if col in vision_df.columns:
            count = vision_df[col].notna().sum()
            print(f"  {col}: {count} values")

    # Standardize column names
    vision_df = vision_df.rename(columns={
        'temperature': 'Temperature (°C)',
        'shrinkage': 'Linear Shrinkage (%)',
        'density': 'Density (%)'
    })

    return vision_df

def clean_data(df):
    """Clean and filter data for analysis"""

    print(f"Before cleaning: {len(df)} rows")

    # First, remove rows where all measurement columns are null
    measurement_cols = ['Temperature (°C)', 'Linear Shrinkage (%)', 'Density (%)']
    existing_cols = [col for col in measurement_cols if col in df.columns]
    if existing_cols:
        df = df.dropna(subset=existing_cols, how='all')
        print(f"After removing all-null rows: {len(df)} rows")

    # Convert to numeric and remove non-numeric values
    for col in existing_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce')

    # Remove obvious outliers with more reasonable ranges
    for col in existing_cols:
        if col == 'Temperature (°C)':
            before = len(df)
            # Ceramic sintering typically 600-2000°C
            df = df[(df[col] >= 600) & (df[col] <= 2500)]
            print(f"Temperature filter: {before} -> {len(df)} rows")
        elif col == 'Linear Shrinkage (%)':
            before = len(df)
            # Shrinkage typically 0-40%
            df = df[(df[col] >= -10) & (df[col] <= 40)]
            print(f"Shrinkage filter: {before} -> {len(df)} rows")
        elif col == 'Density (%)':
            before = len(df)
            # Keep very broad range
            df = df[(df[col] >= 0) & (df[col] <= 200)]
            print(f"Density filter: {before} -> {len(df)} rows")

    print(f"Final cleaned data: {len(df)} rows")
    return df

def calculate_correlations(df):
    """Calculate all possible correlations"""

    correlations = {}

    # Main correlations of interest
    pairs = [
        ('Temperature (°C)', 'Linear Shrinkage (%)'),
        ('Temperature (°C)', 'Density (%)'),
        ('Linear Shrinkage (%)', 'Density (%)'),
    ]

    for col1, col2 in pairs:
        if col1 in df.columns and col2 in df.columns:
            valid_data = df[[col1, col2]].dropna()
            if len(valid_data) >= 2:
                corr_coef, p_value = stats.pearsonr(valid_data[col1], valid_data[col2])

                correlations[f"{col1} vs {col2}"] = {
                    'correlation_coefficient': round(corr_coef, 3),
                    'p_value': round(p_value, 4),
                    'sample_size': len(valid_data),
                    'significance': 'Significant' if p_value < 0.05 else 'Not significant',
                    'strength': interpret_correlation(corr_coef),
                    'min_x': round(valid_data[col1].min(), 1),
                    'max_x': round(valid_data[col1].max(), 1),
                    'min_y': round(valid_data[col2].min(), 1),
                    'max_y': round(valid_data[col2].max(), 1),
                    'mean_x': round(valid_data[col1].mean(), 1),
                    'mean_y': round(valid_data[col2].mean(), 1),
                    'std_x': round(valid_data[col1].std(), 1),
                    'std_y': round(valid_data[col2].std(), 1)
                }

    return correlations

def interpret_correlation(r):
    """Interpret correlation strength"""
    r_abs = abs(r)
    if r_abs < 0.1:
        return "Negligible"
    elif r_abs < 0.3:
        return "Weak"
    elif r_abs < 0.5:
        return "Moderate"
    elif r_abs < 0.7:
        return "Strong"
    else:
        return "Very Strong"

def create_temperature_bins(df):
    """Create temperature bins for analysis"""

    if 'Temperature (°C)' not in df.columns or 'Linear Shrinkage (%)' not in df.columns:
        return None

    # Create temperature bins
    temp_shrink = df[['Temperature (°C)', 'Linear Shrinkage (%)']].dropna()

    if len(temp_shrink) == 0:
        return None

    # Create bins
    bins = [800, 1000, 1200, 1400, 1600, 1800, 2000]
    labels = ['800-1000°C', '1000-1200°C', '1200-1400°C', '1400-1600°C', '1600-1800°C', '1800-2000°C']

    temp_shrink['Temperature Range'] = pd.cut(temp_shrink['Temperature (°C)'], bins=bins, labels=labels, include_lowest=True)

    # Calculate statistics for each bin
    binned_stats = temp_shrink.groupby('Temperature Range')['Linear Shrinkage (%)'].agg([
        'count', 'mean', 'std', 'min', 'max'
    ]).round(2)

    return binned_stats

def main():
    print("="*70)
    print(" COMPREHENSIVE CORRELATION ANALYSIS REPORT")
    print("="*70)

    # Load all data
    df = load_all_data()

    # Clean data
    df_clean = clean_data(df.copy())
    print(f"\nAfter cleaning: {len(df_clean)} data points")

    # Calculate correlations
    correlations = calculate_correlations(df_clean)

    # Create report
    print("\n" + "="*70)
    print(" 📊 DATA SUMMARY")
    print("="*70)

    print(f"\n📈 Total Data Points: {len(df_clean)}")
    print(f"📄 Number of Papers: {df_clean['paper'].nunique() if 'paper' in df_clean.columns else 'Unknown'}")

    print("\n📊 Parameter Coverage:")
    for col in ['Temperature (°C)', 'Linear Shrinkage (%)', 'Density (%)']:
        if col in df_clean.columns:
            count = df_clean[col].notna().sum()
            print(f"  • {col}: {count} measurements")
            if count > 0:
                print(f"    Range: {df_clean[col].min():.1f} - {df_clean[col].max():.1f}")
                print(f"    Average: {df_clean[col].mean():.1f} ± {df_clean[col].std():.1f}")

    # Correlation results
    print("\n" + "="*70)
    print(" 🔍 CORRELATION ANALYSIS RESULTS")
    print("="*70)

    for name, stats in correlations.items():
        print(f"\n📊 {name}")
        print(f"  • Correlation: r = {stats['correlation_coefficient']} ({stats['strength']})")
        print(f"  • Statistical Significance: p = {stats['p_value']} ({stats['significance']})")
        print(f"  • Sample Size: n = {stats['sample_size']} data points")
        print(f"  • X-axis range: {stats['min_x']} to {stats['max_x']}")
        print(f"  • Y-axis range: {stats['min_y']} to {stats['max_y']}")

        # Interpretation
        if 'Temperature' in name and 'Shrinkage' in name:
            if stats['correlation_coefficient'] > 0:
                print(f"  📈 Higher temperatures correlate with MORE shrinkage")
            else:
                print(f"  📉 Higher temperatures correlate with LESS shrinkage")

    # Temperature bins analysis
    binned_stats = create_temperature_bins(df_clean)
    if binned_stats is not None and len(binned_stats) > 0:
        print("\n" + "="*70)
        print(" 🌡️ SHRINKAGE BY TEMPERATURE RANGE")
        print("="*70)
        print("\nAverage shrinkage at different temperature ranges:")
        for idx, row in binned_stats.iterrows():
            if row['count'] > 0:
                print(f"  • {idx}: {row['mean']:.1f}% (n={int(row['count'])})")

    # Save comprehensive dataset
    output_file = 'output_correlation/FINAL_CORRELATION_DATA.csv'
    df_clean.to_csv(output_file, index=False)

    # Save Excel with multiple analyses
    excel_file = 'output_correlation/FINAL_CORRELATION_ANALYSIS.xlsx'
    with pd.ExcelWriter(excel_file) as writer:
        # Main data
        df_clean.to_excel(writer, sheet_name='All Data', index=False)

        # Correlation pairs
        for col1, col2 in [('Temperature (°C)', 'Linear Shrinkage (%)'),
                           ('Temperature (°C)', 'Density (%)'),
                           ('Linear Shrinkage (%)', 'Density (%)')]:
            if col1 in df_clean.columns and col2 in df_clean.columns:
                pair_data = df_clean[[col1, col2]].dropna()
                if len(pair_data) > 0:
                    sheet_name = f"{col1.split('(')[0].strip()} vs {col2.split('(')[0].strip()}"[:31]
                    pair_data.to_excel(writer, sheet_name=sheet_name, index=False)

        # Statistics
        stats_df = df_clean.describe()
        stats_df.to_excel(writer, sheet_name='Statistics')

        # Binned analysis
        if binned_stats is not None:
            binned_stats.to_excel(writer, sheet_name='Temperature Bins')

    # Save correlation summary as JSON
    summary = {
        'total_data_points': len(df_clean),
        'papers_analyzed': df_clean['paper'].nunique() if 'paper' in df_clean.columns else None,
        'correlations': correlations,
        'parameter_stats': {}
    }

    for col in ['Temperature (°C)', 'Linear Shrinkage (%)', 'Density (%)']:
        if col in df_clean.columns:
            valid_data = df_clean[col].dropna()
            if len(valid_data) > 0:
                summary['parameter_stats'][col] = {
                    'count': int(valid_data.count()),
                    'mean': round(valid_data.mean(), 2),
                    'std': round(valid_data.std(), 2),
                    'min': round(valid_data.min(), 2),
                    'max': round(valid_data.max(), 2),
                    'q25': round(valid_data.quantile(0.25), 2),
                    'median': round(valid_data.median(), 2),
                    'q75': round(valid_data.quantile(0.75), 2)
                }

    with open('output_correlation/FINAL_CORRELATION_SUMMARY.json', 'w') as f:
        json.dump(summary, f, indent=2)

    # Key findings
    print("\n" + "="*70)
    print(" 💡 KEY FINDINGS")
    print("="*70)

    # Find strongest correlation
    if correlations:
        strongest = max(correlations.items(), key=lambda x: abs(x[1]['correlation_coefficient']))
        print(f"\n🏆 Strongest Correlation: {strongest[0]}")
        print(f"   r = {strongest[1]['correlation_coefficient']} ({strongest[1]['strength']})")
        print(f"   Based on {strongest[1]['sample_size']} measurements")

    # Temperature effect on shrinkage
    if 'Temperature (°C) vs Linear Shrinkage (%)' in correlations:
        temp_shrink_corr = correlations['Temperature (°C) vs Linear Shrinkage (%)']
        print(f"\n🌡️ Temperature Effect on Shrinkage:")
        print(f"   • Correlation: r = {temp_shrink_corr['correlation_coefficient']}")
        print(f"   • This means: For every 100°C increase in temperature,")

        # Calculate approximate slope
        if temp_shrink_corr['std_x'] > 0:
            slope_estimate = temp_shrink_corr['correlation_coefficient'] * (temp_shrink_corr['std_y'] / temp_shrink_corr['std_x'])
            shrinkage_per_100C = slope_estimate * 100
            print(f"     shrinkage changes by approximately {shrinkage_per_100C:.1f}%")

    print("\n" + "="*70)
    print(" 📁 OUTPUT FILES CREATED")
    print("="*70)

    print(f"\n✅ FINAL_CORRELATION_DATA.csv - Clean dataset for analysis")
    print(f"✅ FINAL_CORRELATION_ANALYSIS.xlsx - Comprehensive Excel workbook")
    print(f"✅ FINAL_CORRELATION_SUMMARY.json - Statistical summary")

    print(f"\n📊 All files saved in: output_correlation/")
    print("\n" + "="*70)
    print(" ✨ ANALYSIS COMPLETE - Ready for your thesis!")
    print("="*70)

if __name__ == "__main__":
    main()