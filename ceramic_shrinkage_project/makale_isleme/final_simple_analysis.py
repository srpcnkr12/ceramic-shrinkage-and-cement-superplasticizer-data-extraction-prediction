#!/usr/bin/env python3
"""
Simple, working correlation analysis - no overly strict filtering
"""

import pandas as pd
import numpy as np
from scipy import stats

def main():
    print("="*70)
    print(" 🎯 FINAL CORRELATION ANALYSIS - SIMPLE VERSION")
    print("="*70)

    # Load data
    df = pd.read_csv('output_correlation/vision_extracted_data.csv')
    print(f"\nLoaded {len(df)} vision-extracted data points")

    # Convert to numeric
    df['temperature'] = pd.to_numeric(df['temperature'], errors='coerce')
    df['shrinkage'] = pd.to_numeric(df['shrinkage'], errors='coerce')
    df['density'] = pd.to_numeric(df['density'], errors='coerce')

    # Basic cleaning - only remove obvious errors
    df_temp = df[(df['temperature'] >= 500) & (df['temperature'] <= 2500)]
    df_shrink = df[(df['shrinkage'] >= -10) & (df['shrinkage'] <= 50)]
    # Don't filter density - keep all values

    print("\n📊 DATA COVERAGE:")
    print(f"Temperature (500-2500°C): {df_temp['temperature'].notna().sum()} values")
    print(f"Shrinkage (-10 to 50%): {df_shrink['shrinkage'].notna().sum()} values")
    print(f"Density (all values): {df['density'].notna().sum()} values")

    # Temperature vs Shrinkage correlation
    temp_shrink = df_temp.merge(df_shrink, left_index=True, right_index=True, how='inner')
    temp_shrink_valid = temp_shrink[['temperature_x', 'shrinkage_y']].dropna()

    print("\n🔍 TEMPERATURE vs SHRINKAGE CORRELATION:")
    if len(temp_shrink_valid) >= 2:
        corr, p_val = stats.pearsonr(temp_shrink_valid['temperature_x'], temp_shrink_valid['shrinkage_y'])
        print(f"  📈 Data points: {len(temp_shrink_valid)}")
        print(f"  📈 Correlation coefficient: r = {corr:.3f}")
        print(f"  📈 P-value: {p_val:.4f}")
        print(f"  📈 Significance: {'Significant' if p_val < 0.05 else 'Not significant'}")

        # Temperature range
        temp_min = temp_shrink_valid['temperature_x'].min()
        temp_max = temp_shrink_valid['temperature_x'].max()
        shrink_min = temp_shrink_valid['shrinkage_y'].min()
        shrink_max = temp_shrink_valid['shrinkage_y'].max()

        print(f"  📈 Temperature range: {temp_min:.0f}°C to {temp_max:.0f}°C")
        print(f"  📈 Shrinkage range: {shrink_min:.1f}% to {shrink_max:.1f}%")

        # Save this correlation data
        temp_shrink_valid.to_csv('output_correlation/TEMPERATURE_SHRINKAGE_CORRELATION.csv', index=False)
        print(f"\n💾 Saved correlation data to: TEMPERATURE_SHRINKAGE_CORRELATION.csv")

    else:
        print("  ❌ Not enough data points for correlation")

    # Temperature vs Density correlation
    temp_density = df[(df['temperature'].notna()) & (df['density'].notna())]
    temp_density = temp_density[(temp_density['temperature'] >= 500) & (temp_density['temperature'] <= 2500)]

    print("\n🔍 TEMPERATURE vs DENSITY CORRELATION:")
    if len(temp_density) >= 2:
        corr, p_val = stats.pearsonr(temp_density['temperature'], temp_density['density'])
        print(f"  📈 Data points: {len(temp_density)}")
        print(f"  📈 Correlation coefficient: r = {corr:.3f}")
        print(f"  📈 P-value: {p_val:.4f}")
        print(f"  📈 Significance: {'Significant' if p_val < 0.05 else 'Not significant'}")

        # Save this correlation data
        temp_density[['temperature', 'density', 'paper']].to_csv('output_correlation/TEMPERATURE_DENSITY_CORRELATION.csv', index=False)

    # All available data summary
    print("\n📊 COMPLETE DATA SUMMARY:")
    all_data = []

    # Collect all valid temperature-shrinkage pairs
    for _, row in df.iterrows():
        data_row = {'paper': row['paper']}

        if pd.notna(row['temperature']) and 500 <= row['temperature'] <= 2500:
            data_row['temperature'] = row['temperature']

        if pd.notna(row['shrinkage']) and -10 <= row['shrinkage'] <= 50:
            data_row['shrinkage'] = row['shrinkage']

        if pd.notna(row['density']):
            data_row['density'] = row['density']

        # Only include if we have at least one measurement
        if any(k in data_row for k in ['temperature', 'shrinkage', 'density']):
            all_data.append(data_row)

    final_df = pd.DataFrame(all_data)

    print(f"Total usable data points: {len(final_df)}")
    for col in ['temperature', 'shrinkage', 'density']:
        if col in final_df.columns:
            count = final_df[col].notna().sum()
            print(f"  {col}: {count} measurements")

    # Save final dataset
    final_df.to_csv('output_correlation/FINAL_CLEAN_DATA.csv', index=False)

    # Create Excel summary
    with pd.ExcelWriter('output_correlation/FINAL_ANALYSIS.xlsx') as writer:
        final_df.to_excel(writer, sheet_name='All Data', index=False)

        if len(temp_shrink_valid) >= 2:
            temp_shrink_valid.to_excel(writer, sheet_name='Temp vs Shrinkage', index=False)

        if len(temp_density) >= 2:
            temp_density[['temperature', 'density', 'paper']].to_excel(writer, sheet_name='Temp vs Density', index=False)

    print("\n" + "="*70)
    print(" ✅ ANALYSIS COMPLETE!")
    print("="*70)
    print("\n📁 KEY OUTPUT FILES:")
    print("✅ FINAL_CLEAN_DATA.csv - All usable experimental data")
    print("✅ FINAL_ANALYSIS.xlsx - Complete Excel workbook")
    print("✅ TEMPERATURE_SHRINKAGE_CORRELATION.csv - Temperature-shrinkage pairs")

    if len(temp_shrink_valid) >= 2:
        print(f"\n🎯 KEY FINDING:")
        print(f"   Temperature vs Shrinkage correlation: r = {corr:.3f}")
        print(f"   Based on {len(temp_shrink_valid)} experimental data points")
        if corr > 0:
            print(f"   ➡️  Higher sintering temperatures tend to increase shrinkage")
        else:
            print(f"   ➡️  Higher sintering temperatures tend to decrease shrinkage")

    print(f"\n📊 Check the output_correlation/ folder for all results!")
    print("="*70)

if __name__ == "__main__":
    main()