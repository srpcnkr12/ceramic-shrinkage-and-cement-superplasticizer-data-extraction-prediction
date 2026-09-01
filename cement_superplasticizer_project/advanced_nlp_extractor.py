#!/usr/bin/env python3
"""
Advanced NLP Extractor
Improved extraction using sophisticated patterns and domain knowledge
"""

import pandas as pd
import re
import fitz
import json
from typing import Dict, List, Any, Optional

class AdvancedNLPExtractor:
    """Advanced extraction with domain-specific patterns"""

    def __init__(self):
        self.papers_dir = "downloaded_superplasticizer_papers"

        # Sophisticated extraction patterns
        self.advanced_patterns = {
            'molecular_weight': [
                r'molecular\s+weight.*?(?:Mw|MW).*?(\d+[\s,]*\d+)\s*(?:g/mol|Da|kDa)',
                r'(?:Mw|MW)\s*[=:~]\s*(\d+[\s,]*\d+)\s*(?:g/mol|Da|kDa)',
                r'(\d+[\s,]*\d+)\s*(?:g/mol|Da|kDa).*?molecular\s+weight',
                r'weight\s+average.*?(\d+[\s,]*\d+)',
                r'Mn\s*[=:~]\s*(\d+[\s,]*\d+)',
            ],
            'side_chain_length': [
                r'side\s+chain\s+length.*?P\s*[=:]\s*(\d+)',
                r'P\s*[=:]\s*(\d+).*?side\s+chain',
                r'EO\s+units.*?(\d+)',
                r'ethylene\s+oxide.*?(\d+)',
                r'PEG.*?(\d+)',
                r'ether.*?units.*?(\d+)',
            ],
            'dosage': [
                r'dosage.*?(\d+\.?\d*)\s*%.*?(?:bwoc|cement)',
                r'(\d+\.?\d*)\s*%.*?(?:bwoc|by\s+weight\s+of\s+cement)',
                r'superplasticizer.*?(\d+\.?\d*)\s*%',
                r'PCE.*?(\d+\.?\d*)\s*%',
                r'addition.*?(\d+\.?\d*)\s*%',
            ],
            'water_cement_ratio': [
                r'w[\/\-]c.*?[=:]\s*(\d+\.?\d*)',
                r'water[\/\-]cement.*?ratio.*?(\d+\.?\d*)',
                r'water.*?cement.*?(\d+\.?\d*)',
                r'(\d+\.?\d*)\s*w[\/\-]c',
            ],
            'slump_flow': [
                r'slump\s+flow.*?(\d+)\s*mm',
                r'flow\s+spread.*?(\d+)\s*mm',
                r'mini\s+cone.*?(\d+)\s*mm',
                r'spread.*?diameter.*?(\d+)\s*mm',
                r'workability.*?(\d+)\s*mm',
            ],
            'temperature': [
                r'temperature.*?(\d+)\s*[°℃C]',
                r'(\d+)\s*[°℃C].*?temperature',
                r'at\s*(\d+)\s*[°℃C]',
                r'room\s+temperature.*?(\d+)',
                r'ambient.*?(\d+)\s*[°℃C]',
            ],
            'cement_type': [
                r'(OPC|ordinary\s+portland\s+cement)',
                r'(Type\s+I\s+cement)',
                r'(Portland\s+cement\s+CEM\s+I)',
                r'(P\.I\s+\d+\.?\d*)',
                r'(CEM\s+I\s+\d+\.?\d*)',
            ],
            'synthesis_route': [
                r'(free\s+radical\s+polymerization)',
                r'(radical\s+copolymerization)',
                r'(solution\s+polymerization)',
                r'(bulk\s+polymerization)',
                r'(precipitation\s+polymerization)',
            ]
        }

    def extract_from_tables(self, text: str) -> Dict[str, Any]:
        """Extract data from table structures in text"""
        table_data = {}

        # Look for table-like structures
        lines = text.split('\n')

        for i, line in enumerate(lines):
            # Look for tabular data patterns
            if re.search(r'P\d+[\s\-]*\d+', line):  # Pattern like P89-4
                matches = re.findall(r'P(\d+)[\s\-]*(\d+)', line)
                if matches:
                    table_data['polymer_variants'] = matches

            # Look for molecular weight tables
            if 'Mw' in line and 'kDa' in line:
                mw_matches = re.findall(r'(\d+[\s,]*\d+)', line)
                if mw_matches:
                    table_data['molecular_weights'] = mw_matches

            # Look for dosage tables
            if '%' in line and any(word in line.lower() for word in ['bwoc', 'cement', 'dosage']):
                dosage_matches = re.findall(r'(\d+\.?\d*)\s*%', line)
                if dosage_matches:
                    table_data['dosages'] = dosage_matches

        return table_data

    def extract_experimental_conditions(self, text: str) -> Dict[str, Any]:
        """Extract experimental conditions"""
        conditions = {}

        # Temperature conditions
        temp_patterns = [
            r'(?:temperature|temp).*?(\d+)\s*[°℃C]',
            r'at\s*(\d+)\s*[°℃C]',
            r'(\d+)\s*[°℃C].*?(?:cured|mixed|tested)'
        ]

        for pattern in temp_patterns:
            matches = re.findall(pattern, text.lower(), re.IGNORECASE)
            if matches:
                conditions['temperature'] = matches[0]
                break

        # Mixing conditions
        mixing_patterns = [
            r'mixing.*?(\d+)\s*(?:min|minutes|s|seconds)',
            r'stirred.*?(\d+)\s*(?:min|minutes)',
            r'mixed.*?(\d+)\s*(?:min|minutes)'
        ]

        for pattern in mixing_patterns:
            matches = re.findall(pattern, text.lower(), re.IGNORECASE)
            if matches:
                conditions['mixing_time'] = matches[0]
                break

        return conditions

    def extract_with_context(self, text: str, property_name: str) -> List[str]:
        """Extract properties with surrounding context for better accuracy"""
        patterns = self.advanced_patterns.get(property_name, [])
        results = []

        # Split text into paragraphs for context
        paragraphs = text.split('\n\n')

        for paragraph in paragraphs:
            for pattern in patterns:
                matches = re.findall(pattern, paragraph.lower(), re.IGNORECASE)
                for match in matches:
                    # Clean the match
                    clean_match = re.sub(r'[,\s]+', '', str(match))
                    if clean_match and clean_match not in results:
                        # Validate the match based on expected ranges
                        if self.validate_extracted_value(property_name, clean_match):
                            results.append(clean_match)

        return results[:3]  # Return top 3 matches

    def validate_extracted_value(self, property_name: str, value: str) -> bool:
        """Validate extracted values based on domain knowledge"""
        try:
            num_value = float(value)

            # Define reasonable ranges for cement superplasticizer properties
            validation_ranges = {
                'molecular_weight': (1000, 500000),  # 1k-500k Da
                'side_chain_length': (1, 200),       # 1-200 EO units
                'dosage': (0.01, 5.0),               # 0.01-5% bwoc
                'water_cement_ratio': (0.2, 0.8),   # 0.2-0.8
                'slump_flow': (50, 500),             # 50-500mm
                'temperature': (15, 50),             # 15-50°C for normal conditions
            }

            if property_name in validation_ranges:
                min_val, max_val = validation_ranges[property_name]
                return min_val <= num_value <= max_val

        except ValueError:
            pass

        return True  # Accept non-numeric values

    def comprehensive_paper_extraction(self, pdf_path: str) -> Dict[str, Any]:
        """Comprehensive extraction from a single paper"""

        # Extract text
        doc = fitz.open(pdf_path)
        full_text = ""
        for page in doc:
            full_text += page.get_text()
        doc.close()

        paper_name = pdf_path.split('/')[-1].replace('.pdf', '')

        # Extract all properties with advanced patterns
        extracted_data = {
            'paper': paper_name,
            'text_length': len(full_text)
        }

        for prop_name in self.advanced_patterns.keys():
            values = self.extract_with_context(full_text, prop_name)
            extracted_data[prop_name] = values

        # Extract from tables
        table_data = self.extract_from_tables(full_text)
        extracted_data['table_data'] = table_data

        # Extract experimental conditions
        conditions = self.extract_experimental_conditions(full_text)
        extracted_data['conditions'] = conditions

        return extracted_data

    def create_enhanced_dataset(self) -> pd.DataFrame:
        """Create enhanced dataset with all papers"""

        print("🚀 ADVANCED NLP EXTRACTION")
        print("=" * 50)

        import os

        # Process all PDFs
        all_data = []
        pdf_files = [f for f in os.listdir(self.papers_dir) if f.endswith('.pdf')]

        for i, pdf_file in enumerate(pdf_files, 1):
            pdf_path = os.path.join(self.papers_dir, pdf_file)
            print(f"Processing {i}/{len(pdf_files)}: {pdf_file}")

            data = self.comprehensive_paper_extraction(pdf_path)
            all_data.append(data)

        # Convert to DataFrame with proper structure
        rows = []
        for data in all_data:
            row = {
                'Paper': data['paper'],
                'Cement/Matrix Type': 'OPC',  # Default
                'Co-monomer Type': 'Polycarboxylate',
                'Backbone Monomer': 'Acrylic acid',
                'Side Chain Type': 'PEG-ether',
            }

            # Fill extracted values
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
            if data['synthesis_route']:
                row['Synthesis Route'] = data['synthesis_route'][0]

            # Add experimental conditions
            if 'mixing_time' in data['conditions']:
                row['Mixing Protocol'] = f"Mixed for {data['conditions']['mixing_time']} minutes"

            row['Saved As'] = data['paper']
            rows.append(row)

        df = pd.DataFrame(rows)

        # Fill remaining columns with empty strings
        template_df = pd.read_excel('/Users/sarpcnkr/Downloads/50 Article Data Gathering (1).xlsx')
        for col in template_df.columns:
            if col not in df.columns:
                df[col] = ""

        return df[template_df.columns]

def main():
    extractor = AdvancedNLPExtractor()
    enhanced_df = extractor.create_enhanced_dataset()

    # Save results
    output_path = "final_hybrid_dataset/cement_superplasticizer_ENHANCED_NLP.xlsx"
    enhanced_df.to_excel(output_path, index=False)

    print(f"\n✅ Enhanced NLP extraction saved: {output_path}")
    print(f"📊 Papers: {len(enhanced_df)}")

    # Show improvement
    for col in ['Molecular Weight (Mw) (g/mol)', 'Side Chain Length (P)', 'Polymer dosage (% bwoc)']:
        filled = enhanced_df[col].notna() & (enhanced_df[col] != '')
        print(f"   {col}: {filled.sum()}/{len(enhanced_df)} ({filled.sum()/len(enhanced_df)*100:.1f}%)")

if __name__ == "__main__":
    main()