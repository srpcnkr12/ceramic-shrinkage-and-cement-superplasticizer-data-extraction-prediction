#!/usr/bin/env python3
"""
Hybrid Data Combiner
Combines visual extraction data with text-extracted metadata
to create final comprehensive cement superplasticizer dataset
"""

import pandas as pd
import json
import os
from pathlib import Path

class HybridDataCombiner:
    """Combine visual and text extraction results"""

    def __init__(self):
        self.visual_data_path = "final_extracted_data/comprehensive_cement_superplasticizer_data.csv"
        self.visual_metadata_path = "final_extracted_data/dataset_metadata.json"
        self.text_data_path = "extracted_text_data/cement_superplasticizer_structured_data.csv"
        self.output_dir = "final_hybrid_dataset"

        # Ensure output directory exists
        os.makedirs(self.output_dir, exist_ok=True)

    def load_visual_data(self) -> pd.DataFrame:
        """Load visual extraction data"""
        print("📊 Loading visual extraction data...")

        if not os.path.exists(self.visual_data_path):
            print(f"❌ Visual data file not found: {self.visual_data_path}")
            return pd.DataFrame()

        df_visual = pd.read_csv(self.visual_data_path)
        print(f"  ✅ Loaded {len(df_visual)} visual data points from {len(df_visual['Source_Paper'].unique())} papers")

        return df_visual

    def load_text_data(self) -> pd.DataFrame:
        """Load text extraction data"""
        print("📄 Loading text extraction data...")

        if not os.path.exists(self.text_data_path):
            print(f"❌ Text data file not found: {self.text_data_path}")
            return pd.DataFrame()

        df_text = pd.read_csv(self.text_data_path)
        print(f"  ✅ Loaded metadata for {len(df_text)} papers with {len(df_text.columns)} properties")

        return df_text

    def match_papers(self, df_visual: pd.DataFrame, df_text: pd.DataFrame) -> pd.DataFrame:
        """Match visual data with text metadata by paper name"""
        print("🔗 Matching visual data with text metadata...")

        # Clean paper names for matching
        def clean_paper_name(name):
            # Remove common suffixes and prefixes
            cleaned = str(name).replace('.pdf', '').replace('_page', '').replace('_fig', '')
            # Take the base paper name (everything before first underscore if it exists)
            base_name = cleaned.split('_')[0] if '_' in cleaned else cleaned
            return base_name

        # Add cleaned paper names
        df_visual['paper_base'] = df_visual['Source_Paper'].apply(clean_paper_name)
        df_text['paper_base'] = df_text['Paper'].apply(clean_paper_name)

        # Merge datasets
        merged_df = pd.merge(
            df_visual,
            df_text,
            on='paper_base',
            how='left',
            suffixes=('_visual', '_text')
        )

        print(f"  ✅ Successfully matched {len(merged_df)} visual data points")
        print(f"  📋 Papers with metadata: {len(merged_df[merged_df['Paper'].notna()])}")
        print(f"  ⚠️  Papers without metadata: {len(merged_df[merged_df['Paper'].isna()])}")

        return merged_df

    def create_final_dataset(self, merged_df: pd.DataFrame) -> pd.DataFrame:
        """Create final dataset with proper column structure"""
        print("🎯 Creating final comprehensive dataset...")

        # Define final column order (prioritizing text metadata + visual data)
        final_columns = [
            # Paper identification
            'Paper', 'Source_Figure', 'Source_Paper',

            # Polymer properties (from text)
            'Cement/Matrix Type', 'Co-monomer Type', 'Backbone Monomer', 'Side Chain Type',
            'Side Chain Length (P)', 'Side Chain Density',
            'a:b = acidic monomer : macromonomer (molar ratio)', 'Backbone Length (N)',
            'Charge Density (n or P/N)', 'Molecular Weight (Mw) (g/mol)',
            'Number-Average Molecular Weight (Mn) (g/mol)', 'Polydispersity Index (PDI) (Mw/Mn)',
            'Macromonomer Conversion (%)', 'Synthesis Route',

            # Process parameters (from text)
            'Polymer dosage (% bwoc)', 'Water/Cement Ratio (w/c)', 'Addition Mode',
            'Temperature (°C)', 'Mixing Protocol', 'Cement Fineness (m²/kg)',

            # Performance data (from text)
            'Yield Stress (Pa)', 'Additional Mechanical Data', 'Slump Flow (mm)',
            'Mortar Density (g/cm3)', 'Retardation Effect',

            # Analysis data (from text)
            'Machine Learning Parameters Used', 'MAE / RMSE', 'Adsorption Behavior',
            'Zeta Potential (mV)',

            # Visual/coordinate data
            'Point_ID', 'Pixel_X', 'Pixel_Y', 'Relative_X', 'Relative_Y',
            'Extraction_Confidence', 'Data_Points_Count',

            # File reference
            'Saved As'
        ]

        # Create final dataframe with selected columns
        final_df = pd.DataFrame()

        for col in final_columns:
            if col in merged_df.columns:
                final_df[col] = merged_df[col]
            else:
                final_df[col] = ''  # Empty for missing columns

        # Clean up and ensure proper data types
        numeric_columns = [
            'Point_ID', 'Pixel_X', 'Pixel_Y', 'Relative_X', 'Relative_Y',
            'Extraction_Confidence', 'Data_Points_Count'
        ]

        for col in numeric_columns:
            if col in final_df.columns:
                final_df[col] = pd.to_numeric(final_df[col], errors='coerce')

        print(f"  ✅ Final dataset created with {len(final_df)} rows and {len(final_df.columns)} columns")

        return final_df

    def generate_summary_stats(self, final_df: pd.DataFrame) -> dict:
        """Generate summary statistics"""

        stats = {
            'total_data_points': len(final_df),
            'unique_papers': len(final_df['Paper'].dropna().unique()),
            'unique_figures': len(final_df['Source_Figure'].dropna().unique()),
            'papers_with_metadata': len(final_df[final_df['Paper'].notna()]),
            'papers_without_metadata': len(final_df[final_df['Paper'].isna()]),
            'coverage_percentage': (len(final_df[final_df['Paper'].notna()]) / len(final_df)) * 100,
        }

        # Property coverage
        key_properties = [
            'Molecular Weight (Mw) (g/mol)', 'Side Chain Length (P)',
            'Water/Cement Ratio (w/c)', 'Polymer dosage (% bwoc)', 'Temperature (°C)'
        ]

        property_coverage = {}
        for prop in key_properties:
            if prop in final_df.columns:
                non_empty = len(final_df[final_df[prop].notna() & (final_df[prop] != '')])
                property_coverage[prop] = {
                    'filled_rows': non_empty,
                    'coverage_percentage': (non_empty / len(final_df)) * 100
                }

        stats['property_coverage'] = property_coverage

        return stats

    def save_results(self, final_df: pd.DataFrame, stats: dict):
        """Save final results"""

        # Save CSV
        csv_path = f"{self.output_dir}/comprehensive_cement_superplasticizer_final.csv"
        final_df.to_csv(csv_path, index=False)

        # Save Excel
        excel_path = f"{self.output_dir}/comprehensive_cement_superplasticizer_final.xlsx"
        final_df.to_excel(excel_path, index=False)

        # Save statistics
        stats_path = f"{self.output_dir}/dataset_statistics.json"
        with open(stats_path, 'w', encoding='utf-8') as f:
            json.dump(stats, f, indent=2, ensure_ascii=False)

        print(f"\n💾 FINAL RESULTS SAVED:")
        print(f"  📊 CSV Dataset: {csv_path}")
        print(f"  📈 Excel Dataset: {excel_path}")
        print(f"  📋 Statistics: {stats_path}")

        return csv_path, excel_path, stats_path

def main():
    """Main execution function"""

    print(f"🚀 HYBRID DATA COMBINER")
    print(f"=" * 60)
    print(f"Combining visual extraction + text metadata")
    print(f"=" * 60)

    combiner = HybridDataCombiner()

    # Load data
    df_visual = combiner.load_visual_data()
    df_text = combiner.load_text_data()

    if df_visual.empty or df_text.empty:
        print(f"❌ Cannot proceed - missing required data files")
        return

    # Match and combine
    merged_df = combiner.match_papers(df_visual, df_text)
    final_df = combiner.create_final_dataset(merged_df)

    # Generate statistics
    stats = combiner.generate_summary_stats(final_df)

    # Save results
    combiner.save_results(final_df, stats)

    # Print summary
    print(f"\n🎯 FINAL DATASET SUMMARY:")
    print(f"=" * 40)
    print(f"Total data points: {stats['total_data_points']:,}")
    print(f"Unique papers: {stats['unique_papers']}")
    print(f"Unique figures: {stats['unique_figures']}")
    print(f"Metadata coverage: {stats['coverage_percentage']:.1f}%")

    print(f"\n📊 KEY PROPERTY COVERAGE:")
    for prop, coverage in stats['property_coverage'].items():
        print(f"  {prop}: {coverage['coverage_percentage']:.1f}% ({coverage['filled_rows']:,} rows)")

    print(f"\n✅ HYBRID DATASET CREATION COMPLETE!")
    print(f"🎉 Ready for analysis with {len(final_df.columns)} columns!")

if __name__ == "__main__":
    main()