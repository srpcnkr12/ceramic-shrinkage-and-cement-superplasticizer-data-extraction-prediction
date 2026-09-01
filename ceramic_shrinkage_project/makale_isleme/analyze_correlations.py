#!/usr/bin/env python3
"""
Correlation Analysis Script
Analyzes the extracted data to find and visualize correlations
"""

import pandas as pd
import numpy as np
import json
import matplotlib.pyplot as plt
from scipy import stats
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

def load_data():
    """Load the extracted experimental data"""
    try:
        # Try CSV first (most structured)
        df = pd.read_csv('output_correlation/correlation_dataset.csv')
        print(f"✅ Loaded {len(df)} experiments from CSV")
        return df
    except:
        print("❌ Could not load correlation_dataset.csv")
        return None

def analyze_temperature_shrinkage(df):
    """Analyze correlation between temperature and shrinkage"""
    print("\n" + "="*60)
    print("TEMPERATURE vs SHRINKAGE ANALYSIS")
    print("="*60)

    # Filter for valid data
    valid_data = df[['temperature_C', 'linear_shrinkage_pct']].dropna()

    if len(valid_data) < 2:
        print("❌ Not enough data points for correlation analysis")
        print(f"   Need at least 2, have {len(valid_data)}")
        return None

    print(f"\n📊 Data Points: {len(valid_data)}")
    print("\nSample data:")
    print(valid_data.head(10).to_string())

    # Calculate correlation
    if len(valid_data) >= 2:
        correlation, p_value = stats.pearsonr(
            valid_data['temperature_C'],
            valid_data['linear_shrinkage_pct']
        )

        print(f"\n📈 Correlation Results:")
        print(f"   Pearson correlation coefficient: {correlation:.3f}")
        print(f"   P-value: {p_value:.4f}")

        # Interpret correlation
        if abs(correlation) < 0.3:
            strength = "Weak"
        elif abs(correlation) < 0.7:
            strength = "Moderate"
        else:
            strength = "Strong"

        if correlation > 0:
            direction = "positive"
            interpretation = "Higher temperature → More shrinkage"
        else:
            direction = "negative"
            interpretation = "Higher temperature → Less shrinkage"

        print(f"\n💡 Interpretation:")
        print(f"   {strength} {direction} correlation")
        print(f"   {interpretation}")

        if p_value < 0.05:
            print(f"   ✅ Statistically significant (p < 0.05)")
        else:
            print(f"   ⚠️ Not statistically significant (p >= 0.05)")

        # Linear regression
        slope, intercept, r_value, _, _ = stats.linregress(
            valid_data['temperature_C'],
            valid_data['linear_shrinkage_pct']
        )

        print(f"\n📐 Linear Regression:")
        print(f"   Equation: Shrinkage = {slope:.4f} × Temperature + {intercept:.2f}")
        print(f"   R² value: {r_value**2:.3f}")

        # Predictions
        print(f"\n🔮 Predictions based on linear model:")
        for temp in [1300, 1400, 1500, 1600, 1700]:
            predicted_shrinkage = slope * temp + intercept
            print(f"   At {temp}°C → {predicted_shrinkage:.2f}% shrinkage")

        return {
            'correlation': correlation,
            'p_value': p_value,
            'slope': slope,
            'intercept': intercept,
            'r_squared': r_value**2,
            'data': valid_data
        }

    return None

def analyze_time_density(df):
    """Analyze correlation between soaking time and density"""
    print("\n" + "="*60)
    print("SOAKING TIME vs DENSITY ANALYSIS")
    print("="*60)

    valid_data = df[['soaking_time_h', 'final_density_pct']].dropna()

    if len(valid_data) < 2:
        print("❌ Not enough data points for correlation analysis")
        return None

    print(f"\n📊 Data Points: {len(valid_data)}")

    correlation, p_value = stats.pearsonr(
        valid_data['soaking_time_h'],
        valid_data['final_density_pct']
    )

    print(f"\n📈 Correlation Results:")
    print(f"   Pearson correlation: {correlation:.3f}")
    print(f"   P-value: {p_value:.4f}")

    if correlation > 0:
        print(f"   💡 Longer soaking time → Higher density")
    else:
        print(f"   💡 Longer soaking time → Lower density")

    return correlation

def analyze_additives_effect(df):
    """Analyze effect of additives on shrinkage"""
    print("\n" + "="*60)
    print("ADDITIVES EFFECT ANALYSIS")
    print("="*60)

    # Check if additives column exists and has data
    if 'additives' not in df.columns:
        print("❌ No additives data available")
        return

    # Separate with and without additives
    with_additives = df[df['additives'].notna() & (df['additives'] != '')]
    without_additives = df[df['additives'].isna() | (df['additives'] == '')]

    print(f"\n📊 Data Distribution:")
    print(f"   With additives: {len(with_additives)} experiments")
    print(f"   Without additives: {len(without_additives)} experiments")

    if len(with_additives) > 0 and len(without_additives) > 0:
        # Compare average shrinkage
        avg_shrinkage_with = with_additives['linear_shrinkage_pct'].mean()
        avg_shrinkage_without = without_additives['linear_shrinkage_pct'].mean()

        if not pd.isna(avg_shrinkage_with) and not pd.isna(avg_shrinkage_without):
            print(f"\n📈 Shrinkage Comparison:")
            print(f"   With additives: {avg_shrinkage_with:.2f}%")
            print(f"   Without additives: {avg_shrinkage_without:.2f}%")

            reduction = avg_shrinkage_without - avg_shrinkage_with
            if reduction > 0:
                print(f"   ✅ Additives reduce shrinkage by {reduction:.2f}%")
            else:
                print(f"   ⚠️ Additives increase shrinkage by {abs(reduction):.2f}%")

def create_visualization(analysis_result):
    """Create scatter plot with regression line"""
    if not analysis_result or 'data' not in analysis_result:
        return

    try:
        plt.figure(figsize=(10, 6))

        data = analysis_result['data']

        # Scatter plot
        plt.scatter(data['temperature_C'], data['linear_shrinkage_pct'],
                   alpha=0.6, s=50, color='blue', label='Data points')

        # Regression line
        x_line = np.linspace(data['temperature_C'].min(), data['temperature_C'].max(), 100)
        y_line = analysis_result['slope'] * x_line + analysis_result['intercept']
        plt.plot(x_line, y_line, 'r--', alpha=0.8,
                label=f'y = {analysis_result["slope"]:.4f}x + {analysis_result["intercept"]:.2f}')

        plt.xlabel('Temperature (°C)', fontsize=12)
        plt.ylabel('Linear Shrinkage (%)', fontsize=12)
        plt.title('Temperature vs Shrinkage Correlation', fontsize=14, fontweight='bold')
        plt.legend()
        plt.grid(True, alpha=0.3)

        # Add correlation info
        plt.text(0.05, 0.95, f'R² = {analysis_result["r_squared"]:.3f}',
                transform=plt.gca().transAxes, fontsize=10,
                verticalalignment='top',
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

        plt.tight_layout()
        plt.savefig('output_correlation/temperature_shrinkage_correlation.png', dpi=300)
        print("\n📊 Visualization saved as: output_correlation/temperature_shrinkage_correlation.png")
        plt.show()

    except Exception as e:
        print(f"Could not create visualization: {e}")

def create_correlation_matrix(df):
    """Create correlation matrix for all numeric parameters"""
    print("\n" + "="*60)
    print("CORRELATION MATRIX")
    print("="*60)

    # Select numeric columns
    numeric_cols = ['temperature_C', 'soaking_time_h', 'heating_rate_C_min',
                   'particle_size_um', 'linear_shrinkage_pct', 'final_density_pct',
                   'grain_size_um', 'flexural_strength_MPa']

    # Filter existing columns
    available_cols = [col for col in numeric_cols if col in df.columns]

    # Get data with at least 2 values per column
    matrix_data = df[available_cols].dropna(thresh=2)

    if len(matrix_data) < 2:
        print("❌ Not enough data for correlation matrix")
        return

    # Calculate correlation matrix
    corr_matrix = matrix_data.corr()

    print("\nCorrelation Matrix:")
    print(corr_matrix.round(3).to_string())

    # Find strong correlations
    print("\n🔍 Strong Correlations (|r| > 0.5):")
    for i in range(len(corr_matrix.columns)):
        for j in range(i+1, len(corr_matrix.columns)):
            corr_value = corr_matrix.iloc[i, j]
            if abs(corr_value) > 0.5 and not pd.isna(corr_value):
                col1 = corr_matrix.columns[i]
                col2 = corr_matrix.columns[j]
                print(f"   {col1} ↔ {col2}: {corr_value:.3f}")

    # Create heatmap
    try:
        plt.figure(figsize=(10, 8))
        sns.heatmap(corr_matrix, annot=True, fmt='.2f', cmap='coolwarm',
                   center=0, square=True, vmin=-1, vmax=1)
        plt.title('Parameter Correlation Heatmap', fontsize=14, fontweight='bold')
        plt.tight_layout()
        plt.savefig('output_correlation/correlation_heatmap.png', dpi=300)
        print("\n📊 Heatmap saved as: output_correlation/correlation_heatmap.png")
        plt.show()
    except Exception as e:
        print(f"Could not create heatmap: {e}")

def find_optimal_conditions(df):
    """Find conditions that minimize shrinkage"""
    print("\n" + "="*60)
    print("OPTIMAL CONDITIONS FOR MINIMUM SHRINKAGE")
    print("="*60)

    # Find minimum shrinkage
    if 'linear_shrinkage_pct' not in df.columns:
        print("❌ No shrinkage data available")
        return

    valid_shrinkage = df[df['linear_shrinkage_pct'].notna()]

    if len(valid_shrinkage) == 0:
        print("❌ No valid shrinkage data")
        return

    # Find minimum shrinkage experiment
    min_idx = valid_shrinkage['linear_shrinkage_pct'].idxmin()
    best_experiment = valid_shrinkage.loc[min_idx]

    print(f"\n🏆 Best Result (Minimum Shrinkage):")
    print(f"   Shrinkage: {best_experiment['linear_shrinkage_pct']:.2f}%")

    if pd.notna(best_experiment.get('temperature_C')):
        print(f"   Temperature: {best_experiment['temperature_C']:.0f}°C")
    if pd.notna(best_experiment.get('soaking_time_h')):
        print(f"   Soaking time: {best_experiment['soaking_time_h']:.1f} hours")
    if pd.notna(best_experiment.get('additives')) and best_experiment['additives']:
        print(f"   Additives: {best_experiment['additives']}")
    if pd.notna(best_experiment.get('final_density_pct')):
        print(f"   Final density: {best_experiment['final_density_pct']:.1f}%")

    print(f"   Paper: {best_experiment.get('paper', 'Unknown')}")

    # Find top 5 best conditions
    print(f"\n📊 Top 5 Lowest Shrinkage Experiments:")
    top_5 = valid_shrinkage.nsmallest(5, 'linear_shrinkage_pct')

    for i, (idx, row) in enumerate(top_5.iterrows(), 1):
        print(f"\n   {i}. Shrinkage: {row['linear_shrinkage_pct']:.2f}%")
        if pd.notna(row.get('temperature_C')):
            print(f"      Temp: {row['temperature_C']:.0f}°C", end='')
        if pd.notna(row.get('soaking_time_h')):
            print(f", Time: {row['soaking_time_h']:.1f}h", end='')
        if pd.notna(row.get('additives')) and row['additives']:
            print(f", Additives: {row['additives'][:30]}", end='')
        print()

def main():
    print("="*60)
    print("CORRELATION ANALYSIS FOR CERAMIC SHRINKAGE DATA")
    print("="*60)

    # Load data
    df = load_data()

    if df is None or len(df) == 0:
        print("\n❌ No data available for analysis")
        print("   Please run: python main_correlation_processor.py")
        return

    print(f"\n📊 Dataset Overview:")
    print(f"   Total experiments: {len(df)}")
    print(f"   Papers analyzed: {df['paper'].nunique() if 'paper' in df.columns else 'Unknown'}")
    print(f"   Columns: {', '.join(df.columns[:10])}")

    # Check data completeness
    print(f"\n📈 Data Completeness:")
    for col in ['temperature_C', 'linear_shrinkage_pct', 'final_density_pct']:
        if col in df.columns:
            non_null = df[col].notna().sum()
            print(f"   {col}: {non_null}/{len(df)} ({100*non_null/len(df):.1f}%)")

    # Main correlation analysis
    temp_shrink_analysis = analyze_temperature_shrinkage(df)

    # Additional analyses
    analyze_time_density(df)
    analyze_additives_effect(df)

    # Correlation matrix
    if len(df) > 1:
        create_correlation_matrix(df)

    # Find optimal conditions
    find_optimal_conditions(df)

    # Create visualization if we have correlation data
    if temp_shrink_analysis:
        create_visualization(temp_shrink_analysis)

    print("\n" + "="*60)
    print("ANALYSIS COMPLETE")
    print("="*60)

    if temp_shrink_analysis and temp_shrink_analysis['correlation'] != 0:
        print(f"\n✅ CORRELATION FOUND!")
        print(f"   Temperature-Shrinkage correlation: {temp_shrink_analysis['correlation']:.3f}")
        print(f"   For every 100°C increase, shrinkage changes by {temp_shrink_analysis['slope']*100:.2f}%")
    else:
        print(f"\n⚠️ No clear correlations found in current dataset")
        print(f"   This could mean:")
        print(f"   1. Not enough data points (need to extract more experiments)")
        print(f"   2. Non-linear relationships (need advanced analysis)")
        print(f"   3. Other factors dominating (additives, particle size, etc.)")

if __name__ == "__main__":
    main()