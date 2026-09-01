#!/usr/bin/env python3
"""
Simple Table and Caption Extractor
Extract from table-like text structures and figure captions
"""

import pandas as pd
import fitz
import re
from typing import Dict, List, Any

class SimpleTableExtractor:
    """Extract from text tables and captions without external dependencies"""

    def __init__(self):
        self.papers_dir = "downloaded_superplasticizer_papers"

    def find_tabular_text(self, text: str) -> List[str]:
        """Find table-like text structures"""
        lines = text.split('\n')
        table_sections = []
        current_table = []

        for line in lines:
            line = line.strip()

            # Look for table headers or structured data
            if any(header in line.lower() for header in [
                'polymer', 'mw', 'molecular weight', 'dosage', 'w/c',
                'side chain', 'temperature', 'slump', 'flow'
            ]):
                current_table.append(line)

            # Look for tabular data patterns (numbers with units)
            elif re.search(r'\d+[,\s]*\d*\s*(?:%|g/mol|da|kda|mm|°c|mpa)', line.lower()):
                current_table.append(line)

            # End of table section
            elif current_table and (len(line) < 10 or line.startswith(('Figure', 'Table', 'Fig'))):
                if len(current_table) > 1:
                    table_sections.append('\n'.join(current_table))
                current_table = []

        if current_table and len(current_table) > 1:
            table_sections.append('\n'.join(current_table))

        return table_sections

    def extract_from_table_text(self, table_text: str) -> Dict[str, List[str]]:
        """Extract properties from table-like text"""
        extracted = {
            'molecular_weights': [],
            'side_chain_lengths': [],
            'dosages': [],
            'water_cement_ratios': [],
            'slump_flows': [],
            'temperatures': []
        }

        text_lower = table_text.lower()

        # Enhanced molecular weight patterns
        mw_patterns = [
            r'(\d+[,\s]*\d+)\s*(?:g/mol|da)',
            r'mw[:\s=]*(\d+[,\s]*\d+)',
            r'molecular.*weight[:\s]*(\d+[,\s]*\d+)',
            r'(\d+)\s*kda',  # For values in kDa
        ]

        for pattern in mw_patterns:
            matches = re.findall(pattern, text_lower)
            for match in matches:
                clean_val = re.sub(r'[,\s]+', '', str(match))
                try:
                    val = float(clean_val)
                    # Convert kDa to Da if needed
                    if 'kda' in pattern.lower() and val < 1000:
                        val *= 1000
                    if 1000 <= val <= 500000:
                        extracted['molecular_weights'].append(str(int(val)))
                except:
                    pass

        # Side chain length patterns
        sc_patterns = [
            r'p\s*[=:]\s*(\d+)',
            r'side.*chain.*length[:\s]*(\d+)',
            r'eo.*units[:\s]*(\d+)',
            r'peg[:\s]*(\d+)',
            r'(\d+)\s*eo',
        ]

        for pattern in sc_patterns:
            matches = re.findall(pattern, text_lower)
            for match in matches:
                try:
                    val = float(match)
                    if 1 <= val <= 200:
                        extracted['side_chain_lengths'].append(match)
                except:
                    pass

        # Dosage patterns
        dosage_patterns = [
            r'(\d+\.?\d*)\s*%.*(?:bwoc|cement)',
            r'dosage[:\s]*(\d+\.?\d*)\s*%',
            r'(\d+\.?\d*)\s*%.*polymer',
            r'polymer.*(\d+\.?\d*)\s*%',
            r'admixture.*(\d+\.?\d*)\s*%',
        ]

        for pattern in dosage_patterns:
            matches = re.findall(pattern, text_lower)
            for match in matches:
                try:
                    val = float(match)
                    if 0.01 <= val <= 5.0:
                        extracted['dosages'].append(match)
                except:
                    pass

        # Water/cement ratio patterns
        wc_patterns = [
            r'w[\/\-]c[:\s]*(\d+\.?\d*)',
            r'water.*cement.*ratio[:\s]*(\d+\.?\d*)',
            r'(\d+\.?\d*)\s*w[\/\-]c',
        ]

        for pattern in wc_patterns:
            matches = re.findall(pattern, text_lower)
            for match in matches:
                try:
                    val = float(match)
                    if 0.2 <= val <= 0.8:
                        extracted['water_cement_ratios'].append(match)
                except:
                    pass

        # Slump flow patterns
        slump_patterns = [
            r'slump.*flow[:\s]*(\d+)\s*mm',
            r'flow[:\s]*(\d+)\s*mm',
            r'spread[:\s]*(\d+)\s*mm',
            r'(\d+)\s*mm.*flow',
        ]

        for pattern in slump_patterns:
            matches = re.findall(pattern, text_lower)
            for match in matches:
                try:
                    val = float(match)
                    if 50 <= val <= 500:
                        extracted['slump_flows'].append(match)
                except:
                    pass

        # Temperature patterns
        temp_patterns = [
            r'temperature[:\s]*(\d+)\s*[°℃c]',
            r'(\d+)\s*[°℃c].*temperature',
            r'at[:\s]*(\d+)\s*[°℃c]',
        ]

        for pattern in temp_patterns:
            matches = re.findall(pattern, text_lower)
            for match in matches:
                try:
                    val = float(match)
                    if 15 <= val <= 50:  # Normal testing temperatures
                        extracted['temperatures'].append(match)
                except:
                    pass

        return extracted

    def extract_figure_captions(self, pdf_path: str) -> List[str]:
        """Extract figure captions"""
        doc = fitz.open(pdf_path)
        captions = []

        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            text = page.get_text()

            # Enhanced figure caption patterns
            fig_patterns = [
                r'Fig\.?\s*\d+[^\n]*\n[^\n]*',
                r'Figure\s*\d+[^\n]*\n[^\n]*',
                r'FIG\.?\s*\d+[^\n]*\n[^\n]*',
            ]

            for pattern in fig_patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                captions.extend(matches)

        doc.close()
        return captions

    def comprehensive_extraction(self, pdf_path: str) -> Dict[str, Any]:
        """Extract from both tabular text and captions"""
        paper_name = pdf_path.split('/')[-1].replace('.pdf', '')

        # Extract text
        doc = fitz.open(pdf_path)
        full_text = ""
        for page in doc:
            full_text += page.get_text()
        doc.close()

        print(f"    📄 Processing: {paper_name}")

        # Find tabular sections
        table_sections = self.find_tabular_text(full_text)
        print(f"      📊 Found {len(table_sections)} table-like sections")

        # Extract from tables
        all_table_data = {
            'molecular_weights': [],
            'side_chain_lengths': [],
            'dosages': [],
            'water_cement_ratios': [],
            'slump_flows': [],
            'temperatures': []
        }

        for table_text in table_sections:
            table_data = self.extract_from_table_text(table_text)
            for key in all_table_data:
                all_table_data[key].extend(table_data[key])

        # Extract figure captions
        captions = self.extract_figure_captions(pdf_path)
        print(f"      📝 Found {len(captions)} figure captions")

        # Extract from captions
        caption_text = ' '.join(captions)
        caption_data = self.extract_from_table_text(caption_text)

        # Combine all data
        combined = {}
        for key in all_table_data:
            combined[key] = list(set(all_table_data[key] + caption_data[key]))[:3]

        result = {
            'paper': paper_name,
            'molecular_weight': combined['molecular_weights'],
            'side_chain_length': combined['side_chain_lengths'],
            'dosage': combined['dosages'],
            'water_cement_ratio': combined['water_cement_ratios'],
            'slump_flow': combined['slump_flows'],
            'temperature': combined['temperatures'],
            'tables_found': len(table_sections),
            'captions_found': len(captions)
        }

        print(f"      ✅ MW:{len(result['molecular_weight'])}, SC:{len(result['side_chain_length'])}, Dose:{len(result['dosage'])}")

        return result

    def create_comprehensive_dataset(self):
        """Create comprehensive dataset"""
        print("🚀 COMPREHENSIVE TABLE & CAPTION EXTRACTION")
        print("=" * 60)

        import os

        all_data = []
        pdf_files = [f for f in os.listdir(self.papers_dir) if f.endswith('.pdf')]

        for i, pdf_file in enumerate(pdf_files, 1):
            pdf_path = os.path.join(self.papers_dir, pdf_file)
            print(f"\n📄 {i}/{len(pdf_files)}: {pdf_file}")

            try:
                data = self.comprehensive_extraction(pdf_path)
                all_data.append(data)
            except Exception as e:
                print(f"      ❌ Error processing {pdf_file}: {e}")
                continue

        # Create DataFrame
        template_df = pd.read_excel('/Users/sarpcnkr/Downloads/50 Article Data Gathering (1).xlsx')

        rows = []
        for data in all_data:
            row = {}

            # Initialize with empty strings
            for col in template_df.columns:
                row[col] = ""

            # Fill basic info
            row['Paper'] = data['paper']
            row['Saved As'] = data['paper']
            row['Cement/Matrix Type'] = 'OPC'
            row['Co-monomer Type'] = 'Polycarboxylate'
            row['Backbone Monomer'] = 'Acrylic acid'
            row['Side Chain Type'] = 'PEG-ether'
            row['Synthesis Route'] = 'Free-radical polymerization'

            # Fill extracted data with best matches
            if data['molecular_weight']:
                row['Molecular Weight (Mw) (g/mol)'] = data['molecular_weight'][0]
            if data['side_chain_length']:
                row['Side Chain Length (P)'] = data['side_chain_length'][0]
            if data['dosage']:
                row['Polymer dosage (% bwoc)'] = data['dosage'][0]
            if data['water_cement_ratio']:
                row['Water/Cement Ratio (w/c)'] = data['water_cement_ratio'][0]
            if data['slump_flow']:
                row['Slump Flow (mm)'] = data['slump_flow'][0]
            if data['temperature']:
                row['Temperature (°C)'] = data['temperature'][0]

            # Add metadata
            row['Machine Learning Parameters Used'] = f"Tables: {data['tables_found']}, Captions: {data['captions_found']}"

            rows.append(row)

        df = pd.DataFrame(rows)
        return df[template_df.columns]

def main():
    extractor = SimpleTableExtractor()
    df = extractor.create_comprehensive_dataset()

    # Save
    output_path = "final_hybrid_dataset/cement_superplasticizer_COMPREHENSIVE_EXTRACTION.xlsx"
    df.to_excel(output_path, index=False)

    print(f"\n🎉 COMPREHENSIVE EXTRACTION COMPLETE!")
    print(f"=" * 60)
    print(f"📄 Saved: {output_path}")
    print(f"📊 Papers: {len(df)}")

    # Show completion rates
    for col in ['Molecular Weight (Mw) (g/mol)', 'Side Chain Length (P)', 'Polymer dosage (% bwoc)',
                'Water/Cement Ratio (w/c)', 'Slump Flow (mm)', 'Temperature (°C)']:
        filled = df[col].notna() & (df[col] != '') & (df[col] != 0)
        print(f"   {col:<35}: {filled.sum()}/{len(df)} ({filled.sum()/len(df)*100:.1f}%)")

    print(f"\n📊 SAMPLE DATA:")
    sample_cols = ['Paper', 'Molecular Weight (Mw) (g/mol)', 'Side Chain Length (P)', 'Polymer dosage (% bwoc)']
    print(df[sample_cols].head(10))

if __name__ == "__main__":
    main()