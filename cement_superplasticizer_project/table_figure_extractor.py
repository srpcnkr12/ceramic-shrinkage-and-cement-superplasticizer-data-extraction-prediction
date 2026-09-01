#!/usr/bin/env python3
"""
Table and Figure Caption Extractor
Extract data from tables and figure captions - where most numerical data resides
"""

import pandas as pd
import fitz
import re
from typing import Dict, List, Any
import camelot  # For table extraction

class TableFigureExtractor:
    """Extract from tables and figure captions like manual extraction"""

    def __init__(self):
        self.papers_dir = "downloaded_superplasticizer_papers"

    def extract_tables_from_pdf(self, pdf_path: str) -> List[pd.DataFrame]:
        """Extract all tables from PDF"""
        try:
            # Use camelot to extract tables
            tables = camelot.read_pdf(pdf_path, pages='all', flavor='lattice')

            table_list = []
            for table in tables:
                df = table.df
                if len(df) > 1:  # Skip empty tables
                    table_list.append(df)

            print(f"    📊 Found {len(table_list)} tables")
            return table_list

        except Exception as e:
            print(f"    ⚠️  Table extraction failed: {e}")
            return []

    def extract_figure_captions(self, pdf_path: str) -> List[str]:
        """Extract figure captions and surrounding text"""
        doc = fitz.open(pdf_path)
        captions = []

        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            text = page.get_text()

            # Find figure captions
            fig_patterns = [
                r'Fig\.?\s*\d+[^\.]*\.',
                r'Figure\s*\d+[^\.]*\.',
                r'FIG\.?\s*\d+[^\.]*\.',
            ]

            for pattern in fig_patterns:
                matches = re.findall(pattern, text, re.IGNORECASE | re.DOTALL)
                captions.extend(matches)

        doc.close()
        print(f"    📝 Found {len(captions)} figure captions")
        return captions

    def extract_from_table_data(self, tables: List[pd.DataFrame]) -> Dict[str, Any]:
        """Extract polymer properties from table data"""
        extracted = {
            'molecular_weights': [],
            'side_chain_lengths': [],
            'dosages': [],
            'water_cement_ratios': [],
            'temperatures': []
        }

        for table in tables:
            # Convert to string to search
            table_text = table.to_string().lower()

            # Look for molecular weights in tables
            mw_patterns = [
                r'(\d+[,\s]*\d+)\s*(?:g/mol|da|kda)',
                r'mw[:\s]*(\d+[,\s]*\d+)',
                r'molecular.*weight[:\s]*(\d+[,\s]*\d+)'
            ]

            for pattern in mw_patterns:
                matches = re.findall(pattern, table_text)
                for match in matches:
                    clean_val = re.sub(r'[,\s]+', '', match)
                    try:
                        val = float(clean_val)
                        if 1000 <= val <= 500000:  # Reasonable MW range
                            extracted['molecular_weights'].append(clean_val)
                    except:
                        pass

            # Look for side chain lengths
            sc_patterns = [
                r'p[:\s=]*(\d+)',
                r'side.*chain.*length[:\s]*(\d+)',
                r'eo.*units[:\s]*(\d+)'
            ]

            for pattern in sc_patterns:
                matches = re.findall(pattern, table_text)
                for match in matches:
                    try:
                        val = float(match)
                        if 1 <= val <= 200:  # Reasonable side chain range
                            extracted['side_chain_lengths'].append(match)
                    except:
                        pass

            # Look for dosages
            dosage_patterns = [
                r'(\d+\.?\d*)\s*%.*(?:bwoc|cement)',
                r'dosage[:\s]*(\d+\.?\d*)\s*%',
                r'(\d+\.?\d*)\s*%.*polymer'
            ]

            for pattern in dosage_patterns:
                matches = re.findall(pattern, table_text)
                for match in matches:
                    try:
                        val = float(match)
                        if 0.01 <= val <= 5.0:  # Reasonable dosage range
                            extracted['dosages'].append(match)
                    except:
                        pass

        return extracted

    def extract_from_captions(self, captions: List[str]) -> Dict[str, Any]:
        """Extract properties from figure captions"""
        extracted = {
            'molecular_weights': [],
            'side_chain_lengths': [],
            'dosages': [],
            'temperatures': [],
            'slump_flows': []
        }

        caption_text = ' '.join(captions).lower()

        # Molecular weight from captions
        mw_patterns = [
            r'mw[:\s=]*(\d+[,\s]*\d+)',
            r'molecular.*weight[:\s]*(\d+[,\s]*\d+)',
            r'(\d+[,\s]*\d+)\s*(?:g/mol|da|kda)'
        ]

        for pattern in mw_patterns:
            matches = re.findall(pattern, caption_text)
            for match in matches:
                clean_val = re.sub(r'[,\s]+', '', match)
                try:
                    val = float(clean_val)
                    if 1000 <= val <= 500000:
                        extracted['molecular_weights'].append(clean_val)
                except:
                    pass

        # Dosage from captions
        dosage_patterns = [
            r'(\d+\.?\d*)\s*%.*(?:bwoc|cement)',
            r'at[:\s]*(\d+\.?\d*)\s*%',
            r'with[:\s]*(\d+\.?\d*)\s*%'
        ]

        for pattern in dosage_patterns:
            matches = re.findall(pattern, caption_text)
            for match in matches:
                try:
                    val = float(match)
                    if 0.01 <= val <= 5.0:
                        extracted['dosages'].append(match)
                except:
                    pass

        return extracted

    def comprehensive_extraction(self, pdf_path: str) -> Dict[str, Any]:
        """Comprehensive extraction from tables and captions"""
        paper_name = pdf_path.split('/')[-1].replace('.pdf', '')
        print(f"  🔬 Processing: {paper_name}")

        # Extract tables
        tables = self.extract_tables_from_pdf(pdf_path)
        table_data = self.extract_from_table_data(tables)

        # Extract figure captions
        captions = self.extract_figure_captions(pdf_path)
        caption_data = self.extract_from_captions(captions)

        # Combine data
        combined = {
            'paper': paper_name,
            'molecular_weight': list(set(table_data['molecular_weights'] + caption_data['molecular_weights']))[:3],
            'side_chain_length': list(set(table_data['side_chain_lengths']))[:3],
            'dosage': list(set(table_data['dosages'] + caption_data['dosages']))[:3],
            'temperature': list(set(table_data['temperatures']))[:3],
            'slump_flow': list(set(caption_data['slump_flows']))[:3],
            'tables_found': len(tables),
            'captions_found': len(captions)
        }

        print(f"    ✅ MW: {len(combined['molecular_weight'])}, SC: {len(combined['side_chain_length'])}, Dosage: {len(combined['dosage'])}")

        return combined

    def create_comprehensive_dataset(self):
        """Create dataset using table and caption extraction"""
        print("🚀 TABLE & FIGURE CAPTION EXTRACTION")
        print("=" * 60)

        import os

        all_data = []
        pdf_files = [f for f in os.listdir(self.papers_dir) if f.endswith('.pdf')]

        for i, pdf_file in enumerate(pdf_files, 1):
            pdf_path = os.path.join(self.papers_dir, pdf_file)
            print(f"\n📄 {i}/{len(pdf_files)}: {pdf_file}")

            data = self.comprehensive_extraction(pdf_path)
            all_data.append(data)

        # Convert to DataFrame
        template_df = pd.read_excel('/Users/sarpcnkr/Downloads/50 Article Data Gathering (1).xlsx')

        rows = []
        for data in all_data:
            row = {}

            # Fill template columns
            for col in template_df.columns:
                row[col] = ""

            row['Paper'] = data['paper']
            row['Saved As'] = data['paper']

            # Fill extracted data
            if data['molecular_weight']:
                row['Molecular Weight (Mw) (g/mol)'] = data['molecular_weight'][0]
            if data['side_chain_length']:
                row['Side Chain Length (P)'] = data['side_chain_length'][0]
            if data['dosage']:
                row['Polymer dosage (% bwoc)'] = data['dosage'][0]
            if data['temperature']:
                row['Temperature (°C)'] = data['temperature'][0]
            if data['slump_flow']:
                row['Slump Flow (mm)'] = data['slump_flow'][0]

            # Add metadata
            row['Machine Learning Parameters Used'] = f"Tables: {data['tables_found']}, Captions: {data['captions_found']}"

            rows.append(row)

        df = pd.DataFrame(rows)
        return df[template_df.columns]

def main():
    # Install camelot-py if needed
    try:
        import camelot
    except ImportError:
        print("Installing camelot-py for table extraction...")
        import subprocess
        subprocess.run(['pip', 'install', 'camelot-py[cv]'])
        import camelot

    extractor = TableFigureExtractor()
    df = extractor.create_comprehensive_dataset()

    # Save
    output_path = "final_hybrid_dataset/cement_superplasticizer_TABLE_CAPTION_EXTRACTION.xlsx"
    df.to_excel(output_path, index=False)

    print(f"\n✅ TABLE & CAPTION EXTRACTION COMPLETE!")
    print(f"📄 Saved: {output_path}")
    print(f"📊 Papers: {len(df)}")

    # Show completion rates
    for col in ['Molecular Weight (Mw) (g/mol)', 'Side Chain Length (P)', 'Polymer dosage (% bwoc)']:
        filled = df[col].notna() & (df[col] != '')
        print(f"   {col}: {filled.sum()}/{len(df)} ({filled.sum()/len(df)*100:.1f}%)")

if __name__ == "__main__":
    main()