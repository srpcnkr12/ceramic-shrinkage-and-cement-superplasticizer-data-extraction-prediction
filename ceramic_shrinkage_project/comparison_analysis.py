#!/usr/bin/env python3
"""
Compare Pure Python Extraction vs LLM+Vision Extraction Results
"""

import pandas as pd
import numpy as np
import os
from scipy import stats

def load_llm_vision_data():
    """Load LLM+Vision extraction results"""

    llm_file = "makale_isleme/output_correlation/COMPREHENSIVE_ALL_PARAMETERS.csv"

    if os.path.exists(llm_file):
        df = pd.read_csv(llm_file)
        print(f"LLM+Vision: Loaded {len(df)} data points")
        return df
    else:
        print("LLM+Vision results not found!")
        return pd.DataFrame()

def load_python_data():
    """Load Pure Python extraction results"""

    python_file = "python_extraction/output_python/correlation_dataset.csv"

    if os.path.exists(python_file):
        df = pd.read_csv(python_file)
        print(f"Pure Python: Loaded {len(df)} data points")
        return df
    else:
        print("Pure Python results not found yet - still processing")
        return pd.DataFrame()

def compare_parameter_coverage(llm_df, python_df):
    """Compare parameter coverage between methods"""

    comparison = {}

    # Common parameters to compare
    common_params = [
        'temperature', 'soaking_time', 'heating_rate', 'cooling_rate',
        'particle_size', 'linear_shrinkage', 'final_density', 'grain_size',
        'porosity', 'flexural_strength'
    ]

    for param in common_params:
        llm_count = 0
        python_count = 0

        # Check LLM data
        if param in llm_df.columns:
            llm_count = pd.to_numeric(llm_df[param], errors='coerce').notna().sum()

        # Check Python data
        python_param_map = {
            'temperature': 'temperature_C',
            'soaking_time': 'soaking_time_h',
            'heating_rate': 'heating_rate_C_min',
            'cooling_rate': 'cooling_rate_C_min',
            'particle_size': 'particle_size_um',
            'linear_shrinkage': 'linear_shrinkage_pct',
            'final_density': 'final_density_pct',
            'grain_size': 'grain_size_um',
            'porosity': 'porosity_pct',
            'flexural_strength': 'strength_MPa'
        }

        python_col = python_param_map.get(param, param)
        if python_col in python_df.columns:
            python_count = pd.to_numeric(python_df[python_col], errors='coerce').notna().sum()

        comparison[param] = {
            'llm_vision_count': llm_count,
            'python_count': python_count,
            'difference': llm_count - python_count,
            'winner': 'LLM+Vision' if llm_count > python_count else 'Pure Python' if python_count > llm_count else 'Tie'
        }

    return comparison

def compare_correlations(llm_df, python_df):
    """Compare correlation findings between methods"""

    correlations = {}

    # Temperature vs Shrinkage correlation for both methods

    # LLM+Vision correlation
    if 'temperature' in llm_df.columns and 'linear_shrinkage' in llm_df.columns:
        llm_temp_shrink = llm_df[['temperature', 'linear_shrinkage']].dropna()
        llm_temp_shrink = llm_temp_shrink[(llm_temp_shrink['temperature'] >= 500) &
                                         (llm_temp_shrink['temperature'] <= 2000)]
        if len(llm_temp_shrink) >= 5:
            llm_corr, llm_p = stats.pearsonr(llm_temp_shrink['temperature'],
                                           llm_temp_shrink['linear_shrinkage'])
            correlations['llm_temp_shrinkage'] = {
                'correlation': llm_corr,
                'p_value': llm_p,
                'sample_size': len(llm_temp_shrink)
            }

    # Pure Python correlation
    if 'temperature_C' in python_df.columns and 'linear_shrinkage_pct' in python_df.columns:
        python_temp_shrink = python_df[['temperature_C', 'linear_shrinkage_pct']].dropna()
        python_temp_shrink = python_temp_shrink[(python_temp_shrink['temperature_C'] >= 500) &
                                               (python_temp_shrink['temperature_C'] <= 2000)]
        if len(python_temp_shrink) >= 5:
            python_corr, python_p = stats.pearsonr(python_temp_shrink['temperature_C'],
                                                  python_temp_shrink['linear_shrinkage_pct'])
            correlations['python_temp_shrinkage'] = {
                'correlation': python_corr,
                'p_value': python_p,
                'sample_size': len(python_temp_shrink)
            }

    return correlations

def generate_comparison_report(comparison_data, correlation_data, llm_count, python_count):
    """Generate comprehensive comparison report"""

    report = f"""
{"="*80}
 📊 EXTRACTION METHOD COMPARISON REPORT
{"="*80}

📈 OVERALL SUMMARY:
   LLM + Vision System: {llm_count} total data points
   Pure Python System:  {python_count} total data points
   Winner: {'LLM+Vision' if llm_count > python_count else 'Pure Python' if python_count > llm_count else 'Tie'}

📋 PARAMETER COVERAGE COMPARISON:
"""

    for param, data in comparison_data.items():
        report += f"\n   {param}:"
        report += f"\n      LLM+Vision: {data['llm_vision_count']} values"
        report += f"\n      Pure Python: {data['python_count']} values"
        report += f"\n      Winner: {data['winner']}"
        if data['difference'] != 0:
            report += f" (+{abs(data['difference'])} more)"

    report += f"\n\n🔍 CORRELATION COMPARISON:"

    if 'llm_temp_shrinkage' in correlation_data and 'python_temp_shrinkage' in correlation_data:
        llm_corr = correlation_data['llm_temp_shrinkage']
        python_corr = correlation_data['python_temp_shrinkage']

        report += f"\n\n   Temperature vs Shrinkage Correlation:"
        report += f"\n      LLM+Vision: r = {llm_corr['correlation']:.3f} (n = {llm_corr['sample_size']})"
        report += f"\n      Pure Python: r = {python_corr['correlation']:.3f} (n = {python_corr['sample_size']})"

        if abs(llm_corr['correlation']) > abs(python_corr['correlation']):
            report += f"\n      Stronger correlation: LLM+Vision"
        else:
            report += f"\n      Stronger correlation: Pure Python"

    # Summary scores
    llm_wins = sum(1 for data in comparison_data.values() if data['winner'] == 'LLM+Vision')
    python_wins = sum(1 for data in comparison_data.values() if data['winner'] == 'Pure Python')
    ties = sum(1 for data in comparison_data.values() if data['winner'] == 'Tie')

    report += f"\n\n📊 PARAMETER COVERAGE SCORECARD:"
    report += f"\n   LLM+Vision wins: {llm_wins} parameters"
    report += f"\n   Pure Python wins: {python_wins} parameters"
    report += f"\n   Ties: {ties} parameters"

    overall_winner = 'LLM+Vision' if llm_wins > python_wins else 'Pure Python' if python_wins > llm_wins else 'Tie'
    report += f"\n   Overall winner: {overall_winner}"

    report += f"\n\n💡 RECOMMENDATIONS:"
    if llm_wins > python_wins:
        report += f"\n   • LLM+Vision system extracts more comprehensive data"
        report += f"\n   • Use LLM+Vision for maximum parameter coverage"
        report += f"\n   • Pure Python can be used as backup/validation"
    elif python_wins > llm_wins:
        report += f"\n   • Pure Python system is more reliable for specific parameters"
        report += f"\n   • Use Pure Python for faster, deterministic extraction"
        report += f"\n   • LLM+Vision adds value for complex parameter relationships"
    else:
        report += f"\n   • Both systems have complementary strengths"
        report += f"\n   • Consider using both methods and combining results"

    report += f"\n\n{'='*80}"

    return report

def main():
    print("="*80)
    print(" 🔄 EXTRACTION METHOD COMPARISON")
    print("="*80)

    # Load data from both methods
    print("\n📁 Loading extraction results...")
    llm_df = load_llm_vision_data()
    python_df = load_python_data()

    if llm_df.empty and python_df.empty:
        print("\n❌ No data available for comparison yet")
        return

    if python_df.empty:
        print("\n⏳ Pure Python extraction still in progress...")
        print("   Run this script again after pure Python extraction completes")
        return

    # Compare parameter coverage
    print("\n🔍 Comparing parameter coverage...")
    comparison = compare_parameter_coverage(llm_df, python_df)

    # Compare correlations
    print("🔍 Comparing correlation findings...")
    correlations = compare_correlations(llm_df, python_df)

    # Generate report
    report = generate_comparison_report(comparison, correlations, len(llm_df), len(python_df))

    print(report)

    # Save report
    with open('EXTRACTION_METHOD_COMPARISON_REPORT.txt', 'w') as f:
        f.write(report)

    print(f"\n💾 Comparison report saved to: EXTRACTION_METHOD_COMPARISON_REPORT.txt")

    # Save detailed comparison data
    comparison_df = pd.DataFrame.from_dict(comparison, orient='index')
    comparison_df.to_csv('PARAMETER_COVERAGE_COMPARISON.csv')

    print(f"💾 Detailed comparison data saved to: PARAMETER_COVERAGE_COMPARISON.csv")

if __name__ == "__main__":
    main()