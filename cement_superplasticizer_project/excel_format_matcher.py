#!/usr/bin/env python3
"""
Excel Format Matcher
Creates exact replica of the Excel format from our comprehensive dataset
"""

import pandas as pd
import numpy as np

class ExcelFormatMatcher:
    """Match our dataset exactly to Excel template format"""

    def __init__(self):
        self.template_path = "/Users/sarpcnkr/Downloads/50 Article Data Gathering (1).xlsx"
        self.our_data_path = "final_hybrid_dataset/comprehensive_cement_superplasticizer_final.csv"
        self.output_path = "final_hybrid_dataset/cement_superplasticizer_EXACT_EXCEL_FORMAT.xlsx"

    def load_template(self) -> pd.DataFrame:
        """Load Excel template to get exact column structure"""
        print("📋 Loading Excel template for format reference...")
        template_df = pd.read_excel(self.template_path)

        print(f"✅ Template columns ({len(template_df.columns)}):")
        for i, col in enumerate(template_df.columns, 1):
            print(f"  {i:2d}. {col}")

        return template_df

    def load_our_data(self) -> pd.DataFrame:
        """Load our comprehensive dataset"""
        print("\n📊 Loading our comprehensive dataset...")

        # Sample from our large dataset for Excel compatibility
        df = pd.read_csv(self.our_data_path)
        print(f"  Total data points: {len(df):,}")

        # Create representative sample (100 points per paper)
        sample_dfs = []
        for paper in df['Paper'].unique():
            paper_data = df[df['Paper'] == paper]
            if len(paper_data) > 100:
                sample = paper_data.sample(100, random_state=42)
            else:
                sample = paper_data
            sample_dfs.append(sample)

        df_sample = pd.concat(sample_dfs, ignore_index=True)
        print(f"  Sampled for Excel: {len(df_sample):,} points from {len(df_sample['Paper'].unique())} papers")

        return df_sample

    def map_our_columns_to_template(self, our_df: pd.DataFrame, template_df: pd.DataFrame) -> pd.DataFrame:
        """Map our data to exact template column structure"""
        print("\n🔄 Mapping our data to exact Excel template format...")

        # Get exact template columns
        template_columns = template_df.columns.tolist()

        # Create new dataframe with template structure
        result_df = pd.DataFrame(columns=template_columns)

        # Map our data to template columns
        column_mapping = {
            'Paper': 'Paper',
            'Cement/Matrix Type': 'Cement/Matrix Type',
            'Co-monomer Type': 'Co-monomer Type',
            'Backbone Monomer': 'Backbone Monomer',
            'Side Chain Type': 'Side Chain Type',
            'Side Chain Length (P)': 'Side Chain Length (P)',
            'Side Chain Density': 'Side Chain Density',
            'a:b = acidic monomer : macromonomer (molar ratio)': 'a:b = acidic monomer : macromonomer (molar ratio)',
            'Backbone Length (N)': 'Backbone Length (N)',
            'Charge Density (n or P/N)': 'Charge Density (n or P/N)',
            'Molecular Weight (Mw) (g/mol)': 'Molecular Weight (Mw) (g/mol)',
            'Number-Average Molecular Weight (Mn) (g/mol)': 'Number-Average Molecular Weight (Mn) (g/mol)',
            'Polydispersity Index (PDI) (Mw/Mn)': 'Polydispersity Index (PDI) (Mw/Mn)',
            'Macromonomer Conversion (%)': 'Macromonomer Conversion (%)',
            'Synthesis Route': 'Synthesis Route',
            'Polymer dosage (% bwoc)': 'Polymer dosage (% bwoc)',
            'Water/Cement Ratio (w/c)': 'Water/Cement Ratio (w/c)',
            'Addition Mode': 'Addition Mode',
            'Yield Stress (Pa)': 'Yield Stress (Pa)',
            'Additional Mechanical Data': 'Additional Mechanical Data',
            'Slump Flow (mm)': 'Slump Flow (mm)',
            'Mortar Density (g/cm3)': 'Mortar Density (g/cm3)',
            'Retardation Effect': 'Retardation Effect',
            'Cement Fineness (m²/kg)': 'Cement Fineness (m²/kg)',
            'Temperature (°C)': 'Temperature (°C)',
            'Mixing Protocol': 'Mixing Protocol',
            'Machine Learning Parameters Used': 'Machine Learning Parameters Used',
            'MAE / RMSE': 'MAE / RMSE',
            'Adsorption Behavior': 'Adsorption Behavior',
            'Zeta Potential (mV)': 'Zeta Potential (mV)',
            'Saved As': 'Saved As'
        }

        # Group our data by paper to create one row per paper
        print("  📝 Aggregating data points per paper...")

        paper_rows = []
        for paper_name, paper_group in our_df.groupby('Paper'):
            if pd.isna(paper_name):
                continue

            # Create one row for this paper
            row_data = {}

            # Fill mapped columns
            for our_col, template_col in column_mapping.items():
                if template_col in template_columns:
                    if our_col in paper_group.columns:
                        # Get the first non-null value for this paper
                        values = paper_group[our_col].dropna()
                        if len(values) > 0:
                            row_data[template_col] = values.iloc[0]
                        else:
                            row_data[template_col] = ""
                    else:
                        row_data[template_col] = ""

            paper_rows.append(row_data)

        # Create dataframe with exact template structure
        for col in template_columns:
            if col not in result_df.columns:
                result_df[col] = ""

        # Add our paper data
        for row_data in paper_rows:
            # Fill missing columns with empty strings
            for col in template_columns:
                if col not in row_data:
                    row_data[col] = ""

            result_df = pd.concat([result_df, pd.DataFrame([row_data])], ignore_index=True)

        print(f"  ✅ Created {len(result_df)} paper entries with {len(result_df.columns)} columns")

        return result_df

    def clean_and_format_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean and format data to match Excel appearance"""
        print("\n🧹 Cleaning and formatting data...")

        # Replace NaN with empty strings for cleaner appearance
        df = df.fillna("")

        # Clean numeric columns
        numeric_cols = [
            'Side Chain Length (P)', 'Molecular Weight (Mw) (g/mol)',
            'Polymer dosage (% bwoc)', 'Water/Cement Ratio (w/c)',
            'Temperature (°C)', 'Slump Flow (mm)'
        ]

        for col in numeric_cols:
            if col in df.columns:
                # Convert to numeric, replace errors with empty string
                df[col] = pd.to_numeric(df[col], errors='coerce')
                df[col] = df[col].fillna("")

        # Standardize common values
        if 'Cement/Matrix Type' in df.columns:
            df['Cement/Matrix Type'] = df['Cement/Matrix Type'].replace({
                'opc': 'OPC',
                'portlandcement': 'OPC',
                'cementi': 'OPC'
            })

        print(f"  ✅ Cleaned {len(df)} rows")
        return df

    def save_exact_format_excel(self, df: pd.DataFrame):
        """Save in exact Excel format"""
        print(f"\n💾 Saving Excel file in exact template format...")

        # Save with proper formatting
        with pd.ExcelWriter(self.output_path, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Sheet1', index=False)

            # Get workbook and worksheet
            workbook = writer.book
            worksheet = writer.sheets['Sheet1']

            # Auto-adjust column widths
            for column in worksheet.columns:
                max_length = 0
                column = [cell for cell in column]
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)  # Cap at 50 chars
                worksheet.column_dimensions[column[0].column_letter].width = adjusted_width

        print(f"  ✅ Saved: {self.output_path}")
        return self.output_path

def main():
    """Main execution"""

    print("🎯 EXCEL FORMAT MATCHER")
    print("=" * 60)
    print("Creating exact replica of Excel template format")
    print("=" * 60)

    matcher = ExcelFormatMatcher()

    # Load template and our data
    template_df = matcher.load_template()
    our_df = matcher.load_our_data()

    # Map to exact template format
    formatted_df = matcher.map_our_columns_to_template(our_df, template_df)

    # Clean and format
    final_df = matcher.clean_and_format_data(formatted_df)

    # Save Excel file
    output_path = matcher.save_exact_format_excel(final_df)

    # Summary
    print(f"\n🎉 EXACT EXCEL FORMAT CREATED!")
    print(f"=" * 40)
    print(f"Papers included: {len(final_df)}")
    print(f"Columns (exact match): {len(final_df.columns)}")
    print(f"Output file: {output_path}")
    print(f"\n📋 Sample entries:")
    print(final_df[['Paper', 'Cement/Matrix Type', 'Molecular Weight (Mw) (g/mol)',
                   'Side Chain Length (P)', 'Polymer dosage (% bwoc)']].head())

if __name__ == "__main__":
    main()