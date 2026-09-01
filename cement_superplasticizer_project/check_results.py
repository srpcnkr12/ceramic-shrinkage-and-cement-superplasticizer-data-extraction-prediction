#!/usr/bin/env python3
"""
Check extracted superplasticizer data results
"""

import pandas as pd

def check_results():
    # Read the extracted data
    df = pd.read_excel('Cement_Superplasticizer_Extracted_Data.xlsx')

    print("=== EXTRACTED SUPERPLASTICIZER DATA RESULTS ===")
    print(f"Shape: {df.shape}")
    print(f"Columns: {len(df.columns)}")

    print("\nColumn names:")
    for i, col in enumerate(df.columns):
        print(f"{i+1:2d}. {col}")

    print("\n=== SAMPLE DATA ===")
    print("First experiment data:")
    for col in ['Paper', 'Cement/Matrix Type', 'Backbone Monomer', 'Side Chain Type',
                'Polymer dosage (% bwoc)', 'Water/Cement Ratio (w/c)', 'Slump Flow (mm)']:
        if col in df.columns:
            value = df[col].iloc[0] if not pd.isna(df[col].iloc[0]) else "Not extracted"
            print(f"  {col}: {value}")

    print("\n=== DATA QUALITY ===")
    print("Non-null counts for key fields:")
    key_fields = ['Paper', 'Backbone Monomer', 'Side Chain Type', 'Polymer dosage (% bwoc)',
                 'Water/Cement Ratio (w/c)', 'Slump Flow (mm)']

    for field in key_fields:
        if field in df.columns:
            non_null_count = df[field].notna().sum()
            print(f"  {field}: {non_null_count}/{len(df)} experiments")

    # Show all data for review
    print("\n=== ALL EXTRACTED DATA ===")
    with pd.option_context('display.max_columns', None, 'display.width', None):
        for i, row in df.iterrows():
            print(f"\nExperiment {i+1}:")
            for col in df.columns:
                if pd.notna(row[col]) and str(row[col]).strip():
                    print(f"  {col}: {row[col]}")

if __name__ == "__main__":
    check_results()