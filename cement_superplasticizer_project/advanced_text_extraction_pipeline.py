#!/usr/bin/env python3
"""
Advanced Text Extraction Pipeline for Cement Superplasticizer Data
Extracts detailed polymer properties from PDF text content to match Excel format
"""

import os
import re
import json
import pandas as pd
import fitz
from typing import Dict, List, Any, Optional
import numpy as np
from pathlib import Path

class CementSuperplasticizerTextExtractor:
    """Extract comprehensive text data from cement superplasticizer papers"""

    def __init__(self):
        self.papers_dir = "downloaded_superplasticizer_papers"
        self.output_dir = "extracted_text_data"

        # Ensure output directory exists
        os.makedirs(self.output_dir, exist_ok=True)

        # Define the 31 target columns from Excel
        self.target_columns = [
            'Paper', 'Cement/Matrix Type', 'Co-monomer Type', 'Backbone Monomer',
            'Side Chain Type', 'Side Chain Length (P)', 'Side Chain Density',
            'a:b = acidic monomer : macromonomer (molar ratio)', 'Backbone Length (N)',
            'Charge Density (n or P/N)', 'Molecular Weight (Mw) (g/mol)',
            'Number-Average Molecular Weight (Mn) (g/mol)', 'Polydispersity Index (PDI) (Mw/Mn)',
            'Macromonomer Conversion (%)', 'Synthesis Route', 'Polymer dosage (% bwoc)',
            'Water/Cement Ratio (w/c)', 'Addition Mode', 'Yield Stress (Pa)',
            'Additional Mechanical Data', 'Slump Flow (mm)', 'Mortar Density (g/cm3)',
            'Retardation Effect', 'Cement Fineness (m²/kg)', 'Temperature (°C)',
            'Mixing Protocol', 'Machine Learning Parameters Used', 'MAE / RMSE',
            'Adsorption Behavior', 'Zeta Potential (mV)', 'Saved As'
        ]

        # Define extraction patterns for key properties
        self.extraction_patterns = {
            'molecular_weight': [
                r'molecular weight.*?(\d+[,\s]*\d+)\s*(?:g/mol|Da)',
                r'Mw.*?(\d+[,\s]*\d+)\s*(?:g/mol|Da)',
                r'MW.*?(\d+[,\s]*\d+)\s*(?:g/mol|Da)',
                r'(\d+[,\s]*\d+)\s*g/mol',
                r'(\d+[,\s]*\d+)\s*Da(?:\s|$)',
            ],
            'side_chain_length': [
                r'side chain length.*?(\d+)',
                r'P\s*=\s*(\d+)',
                r'EO.*?(\d+)',
                r'ethylene oxide.*?(\d+)',
            ],
            'water_cement_ratio': [
                r'w/c.*?(\d+\.?\d*)',
                r'water[/-]cement.*?(\d+\.?\d*)',
                r'water.*?cement.*?ratio.*?(\d+\.?\d*)',
            ],
            'dosage': [
                r'dosage.*?(\d+\.?\d*)\s*%',
                r'(\d+\.?\d*)\s*%.*?bwoc',
                r'(\d+\.?\d*)\s*%.*?cement',
                r'polymer.*?(\d+\.?\d*)\s*%',
            ],
            'slump_flow': [
                r'slump flow.*?(\d+)\s*mm',
                r'flow.*?(\d+)\s*mm',
                r'spread.*?(\d+)\s*mm',
            ],
            'temperature': [
                r'temperature.*?(\d+)\s*[°C℃]',
                r'(\d+)\s*[°C℃]',
                r'at\s*(\d+)\s*degrees',
            ],
            'cement_type': [
                r'OPC',
                r'Portland cement',
                r'Type I cement',
                r'CEM.*?I',
                r'P\.I\s*\d+\.?\d*',
            ],
            'polymer_type': [
                r'PCE',
                r'polycarboxylate',
                r'MPEG',
                r'HPEG',
                r'IPEG',
                r'PEG',
                r'acrylic acid',
                r'methacrylic acid',
            ]
        }

    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract all text content from PDF"""
        try:
            doc = fitz.open(pdf_path)
            full_text = ""

            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                text = page.get_text()
                full_text += f"\n--- PAGE {page_num + 1} ---\n{text}"

            doc.close()
            return full_text

        except Exception as e:
            print(f"Error extracting text from {pdf_path}: {e}")
            return ""

    def extract_property(self, text: str, property_name: str) -> List[str]:
        """Extract specific property using predefined patterns"""
        patterns = self.extraction_patterns.get(property_name, [])
        results = []

        # Convert text to lowercase for case-insensitive matching
        text_lower = text.lower()

        for pattern in patterns:
            matches = re.findall(pattern, text_lower, re.IGNORECASE)
            results.extend(matches)

        # Clean and deduplicate results
        cleaned_results = []
        for result in results:
            if isinstance(result, str):
                # Clean numeric values
                clean_val = re.sub(r'[,\s]+', '', result)
                if clean_val and clean_val not in cleaned_results:
                    cleaned_results.append(clean_val)

        return cleaned_results[:3]  # Return up to 3 matches

    def extract_comprehensive_data(self, pdf_path: str) -> Dict[str, Any]:
        """Extract comprehensive data from a single PDF"""

        paper_name = os.path.basename(pdf_path).replace('.pdf', '')
        print(f"\n🔍 Extracting text data from: {paper_name}")

        # Extract text content
        full_text = self.extract_text_from_pdf(pdf_path)

        if not full_text:
            return {'error': 'Could not extract text from PDF'}

        # Extract properties
        extracted_data = {
            'Paper': paper_name,
            'full_text_length': len(full_text),
            'extracted_properties': {}
        }

        # Extract each property type
        for prop_name in self.extraction_patterns.keys():
            values = self.extract_property(full_text, prop_name)
            extracted_data['extracted_properties'][prop_name] = values
            print(f"  {prop_name}: {values}")

        # Look for specific cement superplasticizer terms
        key_terms = {
            'pcr_mentioned': 'PCE' in full_text.upper() or 'polycarboxylate' in full_text.lower(),
            'molecular_weight_mentioned': any(term in full_text.lower() for term in ['molecular weight', 'mw', 'mn']),
            'side_chain_mentioned': 'side chain' in full_text.lower(),
            'slump_mentioned': 'slump' in full_text.lower(),
            'cement_mentioned': 'cement' in full_text.lower(),
        }

        extracted_data['key_terms_found'] = key_terms

        return extracted_data

    def process_all_papers(self) -> Dict[str, Any]:
        """Process all PDF papers and extract text data"""

        print(f"🚀 COMPREHENSIVE TEXT EXTRACTION PIPELINE")
        print(f"=" * 60)

        # Get all PDF files
        pdf_files = []
        for file in os.listdir(self.papers_dir):
            if file.endswith('.pdf'):
                pdf_files.append(os.path.join(self.papers_dir, file))

        print(f"📚 Found {len(pdf_files)} PDF papers to process")

        all_extracted_data = {}

        for i, pdf_path in enumerate(pdf_files, 1):
            print(f"\n{'='*50}")
            print(f"Processing {i}/{len(pdf_files)}: {os.path.basename(pdf_path)}")
            print(f"{'='*50}")

            extracted_data = self.extract_comprehensive_data(pdf_path)
            paper_name = os.path.basename(pdf_path).replace('.pdf', '')
            all_extracted_data[paper_name] = extracted_data

        return all_extracted_data

    def create_structured_dataset(self, extracted_data: Dict[str, Any]) -> pd.DataFrame:
        """Convert extracted text data to structured DataFrame matching Excel format"""

        print(f"\n📊 CREATING STRUCTURED DATASET")
        print(f"=" * 40)

        rows = []

        for paper_name, data in extracted_data.items():
            if 'error' in data:
                continue

            props = data.get('extracted_properties', {})

            # Create row with target columns
            row = {}

            # Fill basic information
            row['Paper'] = paper_name
            row['Saved As'] = paper_name

            # Fill extracted properties where available
            molecular_weights = props.get('molecular_weight', [])
            row['Molecular Weight (Mw) (g/mol)'] = molecular_weights[0] if molecular_weights else ''

            side_chains = props.get('side_chain_length', [])
            row['Side Chain Length (P)'] = side_chains[0] if side_chains else ''

            wc_ratios = props.get('water_cement_ratio', [])
            row['Water/Cement Ratio (w/c)'] = wc_ratios[0] if wc_ratios else ''

            dosages = props.get('dosage', [])
            row['Polymer dosage (% bwoc)'] = dosages[0] if dosages else ''

            slumps = props.get('slump_flow', [])
            row['Slump Flow (mm)'] = slumps[0] if slumps else ''

            temps = props.get('temperature', [])
            row['Temperature (°C)'] = temps[0] if temps else ''

            # Determine cement and polymer types
            cement_types = props.get('cement_type', [])
            row['Cement/Matrix Type'] = cement_types[0] if cement_types else 'OPC'

            polymer_types = props.get('polymer_type', [])
            if polymer_types:
                if any('carboxylate' in p.lower() for p in polymer_types):
                    row['Co-monomer Type'] = 'Polycarboxylate'
                    row['Backbone Monomer'] = 'Acrylic acid'
                elif any('peg' in p.lower() for p in polymer_types):
                    row['Side Chain Type'] = 'PEG-ether'

            # Fill remaining columns with defaults or empty strings
            for col in self.target_columns:
                if col not in row:
                    row[col] = ''

            rows.append(row)

        df = pd.DataFrame(rows)
        print(f"✅ Created dataset with {len(df)} papers and {len(df.columns)} columns")

        return df

    def save_results(self, extracted_data: Dict[str, Any], df: pd.DataFrame):
        """Save extraction results"""

        # Save raw extracted data
        with open(f"{self.output_dir}/raw_extracted_data.json", 'w', encoding='utf-8') as f:
            json.dump(extracted_data, f, indent=2, ensure_ascii=False)

        # Save structured dataset
        df.to_csv(f"{self.output_dir}/cement_superplasticizer_structured_data.csv", index=False)
        df.to_excel(f"{self.output_dir}/cement_superplasticizer_structured_data.xlsx", index=False)

        print(f"\n💾 RESULTS SAVED:")
        print(f"  Raw data: {self.output_dir}/raw_extracted_data.json")
        print(f"  CSV dataset: {self.output_dir}/cement_superplasticizer_structured_data.csv")
        print(f"  Excel dataset: {self.output_dir}/cement_superplasticizer_structured_data.xlsx")

def main():
    """Main execution function"""

    extractor = CementSuperplasticizerTextExtractor()

    # Process all papers
    extracted_data = extractor.process_all_papers()

    # Create structured dataset
    df = extractor.create_structured_dataset(extracted_data)

    # Save results
    extractor.save_results(extracted_data, df)

    # Print summary
    print(f"\n🎯 EXTRACTION SUMMARY:")
    print(f"=" * 40)
    print(f"Papers processed: {len(extracted_data)}")
    print(f"Structured rows: {len(df)}")
    print(f"Target columns: {len(extractor.target_columns)}")

    # Show sample of extracted data
    print(f"\n📋 SAMPLE OF EXTRACTED DATA:")
    print(df[['Paper', 'Molecular Weight (Mw) (g/mol)', 'Side Chain Length (P)',
              'Water/Cement Ratio (w/c)', 'Polymer dosage (% bwoc)']].head())

if __name__ == "__main__":
    main()