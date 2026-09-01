#!/usr/bin/env python3
"""
Table-Focused Superplasticizer Data Extractor
Focus on table extraction + advanced text processing for reliable data extraction
"""

import os
import re
import json
import pandas as pd
import fitz
from typing import List, Dict, Any, Optional
import logging

# Google Drive integration
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from googleapiclient.http import MediaIoBaseDownload

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TableFocusedExtractor:
    """Advanced table and text extraction for superplasticizer data"""

    def __init__(self):
        self.superplasticizer_keywords = [
            'PCE', 'polycarboxylate', 'superplasticizer', 'MPEG', 'HPEG', 'IPEG',
            'methacrylic acid', 'acrylic acid', 'side chain', 'backbone'
        ]

        # Comprehensive regex patterns
        self.patterns = {
            # Polymer structure
            'side_chain_length': [
                r'P\s*=\s*(\d+)',
                r'side\s+chain\s+length.*?(\d+)',
                r'(\d+)\s*EO\s*units?',
                r'P(\d+)'
            ],

            # Molecular weight
            'molecular_weight': [
                r'Mw.*?(\d{1,3}[,.]?\d{3,6})\s*g/mol',
                r'molecular\s+weight.*?(\d{1,3}[,.]?\d{3,6})',
                r'(\d{1,3}[,.]?\d{3,6})\s*g/mol'
            ],

            # Dosage
            'polymer_dosage': [
                r'(\d+\.\d+|\d+)\s*%\s*(?:bwoc|by\s+weight)',
                r'dosage.*?(\d+\.\d+|\d+)\s*%',
                r'(\d+\.\d+|\d+)\s*%.*?polymer',
                r'(\d+\.\d+|\d+)\s*%.*?PCE'
            ],

            # Water/cement ratio
            'water_cement_ratio': [
                r'w/c.*?(\d+\.\d+)',
                r'water[\/\-]cement\s+ratio.*?(\d+\.\d+)',
                r'(\d+\.\d+).*?w/c'
            ],

            # Performance
            'slump_flow': [
                r'slump\s+flow.*?(\d+)\s*mm',
                r'flow.*?(\d+)\s*mm',
                r'(\d+)\s*mm.*?slump'
            ],

            'yield_stress': [
                r'yield\s+stress.*?(\d+(?:\.\d+)?)\s*Pa',
                r'τ₀.*?(\d+(?:\.\d+)?)\s*Pa',
                r'(\d+(?:\.\d+)?)\s*Pa.*?yield'
            ],

            'compressive_strength': [
                r'compressive\s+strength.*?(\d+(?:\.\d+)?)\s*MPa',
                r'(\d+(?:\.\d+)?)\s*MPa.*?compressive',
                r'fc.*?(\d+(?:\.\d+)?)\s*MPa'
            ],

            # PDI and other properties
            'pdi': [
                r'PDI.*?(\d+\.\d+)',
                r'polydispersity.*?(\d+\.\d+)',
                r'Mw/Mn.*?(\d+\.\d+)'
            ]
        }

    def extract_tables_advanced(self, pdf_path: str) -> List[Dict[str, Any]]:
        """Extract tables using multiple methods"""
        tables = []

        # Method 1: pdfplumber
        try:
            import pdfplumber
            with pdfplumber.open(pdf_path) as pdf:
                for page_num, page in enumerate(pdf.pages):
                    page_tables = page.extract_tables()

                    for table_idx, table in enumerate(page_tables):
                        if table and len(table) > 1:
                            processed_table = self._process_table_for_superplasticizer_data(
                                table, page_num + 1, table_idx
                            )
                            if processed_table:
                                tables.append(processed_table)

        except ImportError:
            logger.warning("pdfplumber not available")
        except Exception as e:
            logger.error(f"pdfplumber extraction error: {e}")

        # Method 2: PyMuPDF table detection
        try:
            doc = fitz.open(pdf_path)
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)

                # Extract text with layout info
                blocks = page.get_text("dict")
                table_candidates = self._find_table_like_structures(blocks, page_num + 1)
                tables.extend(table_candidates)

            doc.close()
        except Exception as e:
            logger.error(f"PyMuPDF table extraction error: {e}")

        logger.info(f"Found {len(tables)} tables total")
        return tables

    def _process_table_for_superplasticizer_data(self, table: List[List[str]], page: int, table_id: int) -> Optional[Dict[str, Any]]:
        """Process table to extract superplasticizer-relevant data"""
        if not table or len(table) < 2:
            return None

        headers = [str(h).lower() if h else '' for h in table[0]]
        data_rows = table[1:]

        # Check if table contains superplasticizer-relevant headers
        relevant_columns = {}
        superplasticizer_relevance = 0

        for i, header in enumerate(headers):
            if 'dosage' in header or 'bwoc' in header or '%' in header:
                relevant_columns['dosage'] = i
                superplasticizer_relevance += 3

            elif 'w/c' in header or 'water' in header and 'cement' in header:
                relevant_columns['w_c_ratio'] = i
                superplasticizer_relevance += 3

            elif 'slump' in header and 'flow' in header:
                relevant_columns['slump_flow'] = i
                superplasticizer_relevance += 2

            elif 'polymer' in header or 'pce' in header:
                relevant_columns['polymer'] = i
                superplasticizer_relevance += 2

            elif 'mw' in header or 'molecular' in header:
                relevant_columns['molecular_weight'] = i
                superplasticizer_relevance += 1

            elif 'strength' in header and ('mpa' in header or 'compressive' in header):
                relevant_columns['compressive_strength'] = i
                superplasticizer_relevance += 1

            elif 'pdi' in header or 'polydispersity' in header:
                relevant_columns['pdi'] = i
                superplasticizer_relevance += 1

        # Only process if table seems relevant
        if superplasticizer_relevance < 2:
            return None

        # Extract data from relevant columns
        extracted_data = {}

        for param, col_idx in relevant_columns.items():
            values = []
            for row in data_rows:
                if col_idx < len(row) and row[col_idx]:
                    value = str(row[col_idx]).strip()
                    if value and value != '-' and value != '':
                        # Clean and validate value
                        cleaned_value = self._clean_table_value(value, param)
                        if cleaned_value:
                            values.append(cleaned_value)
            if values:
                extracted_data[param] = values

        if extracted_data:
            return {
                'page': page,
                'table_id': table_id,
                'headers': headers,
                'raw_data': data_rows,
                'extracted_data': extracted_data,
                'relevance_score': superplasticizer_relevance
            }

        return None

    def _clean_table_value(self, value: str, param_type: str) -> Optional[str]:
        """Clean and validate table values"""
        value = value.strip()

        # Remove common table artifacts
        value = re.sub(r'[^\d\.\-\+\s%]', '', value)
        value = value.strip()

        if not value:
            return None

        # Parameter-specific cleaning
        if param_type == 'dosage':
            # Extract percentage values
            match = re.search(r'(\d+\.\d+|\d+)', value)
            if match:
                num = float(match.group(1))
                if 0.01 <= num <= 1.0:  # Reasonable dosage range
                    return f"{num}%"

        elif param_type == 'w_c_ratio':
            # Extract decimal ratios
            match = re.search(r'(\d+\.\d+)', value)
            if match:
                ratio = float(match.group(1))
                if 0.2 <= ratio <= 0.8:  # Reasonable w/c range
                    return str(ratio)

        elif param_type == 'slump_flow':
            # Extract mm values
            match = re.search(r'(\d+)', value)
            if match:
                slump = int(match.group(1))
                if 100 <= slump <= 400:  # Reasonable slump range
                    return f"{slump} mm"

        elif param_type == 'molecular_weight':
            # Extract molecular weight
            match = re.search(r'(\d+)', value)
            if match:
                mw = int(match.group(1))
                if 5000 <= mw <= 200000:  # Reasonable MW range
                    return f"{mw} g/mol"

        elif param_type == 'compressive_strength':
            # Extract MPa values
            match = re.search(r'(\d+\.\d+|\d+)', value)
            if match:
                strength = float(match.group(1))
                if 10 <= strength <= 100:  # Reasonable strength range
                    return f"{strength} MPa"

        return value if value else None

    def _find_table_like_structures(self, blocks: Dict, page_num: int) -> List[Dict[str, Any]]:
        """Find table-like text structures using layout analysis"""
        tables = []

        # This is a simplified implementation
        # In a full version, we'd analyze text positioning to detect tabular data

        return tables

    def extract_text_with_patterns(self, pdf_path: str) -> Dict[str, Any]:
        """Extract data using regex patterns from full text"""
        extracted_data = {}

        try:
            doc = fitz.open(pdf_path)
            full_text = ""

            for page in doc:
                full_text += page.get_text() + "\n"

            doc.close()

            # Apply all patterns
            for param, patterns in self.patterns.items():
                matches = []

                for pattern in patterns:
                    found_matches = re.finditer(pattern, full_text, re.IGNORECASE)
                    for match in found_matches:
                        try:
                            value = match.group(1)
                            # Validate and clean value
                            cleaned = self._clean_pattern_value(value, param)
                            if cleaned and cleaned not in matches:
                                matches.append(cleaned)
                        except (ValueError, IndexError):
                            continue

                if matches:
                    extracted_data[param] = matches

        except Exception as e:
            logger.error(f"Text extraction error: {e}")

        return extracted_data

    def _clean_pattern_value(self, value: str, param_type: str) -> Optional[str]:
        """Clean values extracted by patterns"""
        try:
            if param_type == 'molecular_weight':
                # Handle comma/period separators
                value = value.replace(',', '')
                num = float(value)
                if 5000 <= num <= 200000:
                    return f"{int(num)} g/mol"

            elif param_type == 'side_chain_length':
                num = int(value)
                if 5 <= num <= 200:
                    return f"P={num}"

            elif param_type == 'polymer_dosage':
                num = float(value)
                if 0.01 <= num <= 1.0:
                    return f"{num}% bwoc"

            elif param_type == 'water_cement_ratio':
                num = float(value)
                if 0.2 <= num <= 0.8:
                    return str(num)

            elif param_type in ['slump_flow', 'yield_stress', 'compressive_strength', 'pdi']:
                num = float(value)
                if param_type == 'slump_flow' and 100 <= num <= 400:
                    return f"{int(num)} mm"
                elif param_type == 'yield_stress' and 0 <= num <= 100:
                    return f"{num} Pa"
                elif param_type == 'compressive_strength' and 10 <= num <= 100:
                    return f"{num} MPa"
                elif param_type == 'pdi' and 1.0 <= num <= 5.0:
                    return str(num)

        except (ValueError, TypeError):
            pass

        return None

    def process_single_paper(self, pdf_path: str, paper_name: str) -> Dict[str, Any]:
        """Process single paper with comprehensive extraction"""
        logger.info(f"Processing: {paper_name}")

        results = {
            'paper_name': paper_name,
            'table_extraction': [],
            'pattern_extraction': {},
            'combined_data': {}
        }

        # 1. Table extraction
        tables = self.extract_tables_advanced(pdf_path)
        results['table_extraction'] = tables

        # 2. Pattern-based text extraction
        patterns = self.extract_text_with_patterns(pdf_path)
        results['pattern_extraction'] = patterns

        # 3. Combine results
        combined = self._combine_all_extractions(tables, patterns)
        results['combined_data'] = combined

        return results

    def _combine_all_extractions(self, tables: List[Dict], patterns: Dict) -> Dict[str, Any]:
        """Combine table and pattern extractions"""
        combined = {
            'polymer_data': {},
            'experimental_data': {},
            'performance_data': {},
            'confidence_scores': {}
        }

        # From tables (higher confidence)
        for table in tables:
            if 'extracted_data' in table:
                table_data = table['extracted_data']
                confidence_boost = table['relevance_score'] / 10.0

                for param, values in table_data.items():
                    if param == 'dosage':
                        combined['experimental_data']['polymer_dosage'] = values
                        combined['confidence_scores']['polymer_dosage'] = 0.9 + confidence_boost
                    elif param == 'w_c_ratio':
                        combined['experimental_data']['water_cement_ratio'] = values
                        combined['confidence_scores']['water_cement_ratio'] = 0.9 + confidence_boost
                    elif param == 'molecular_weight':
                        combined['polymer_data']['molecular_weight'] = values
                        combined['confidence_scores']['molecular_weight'] = 0.8 + confidence_boost
                    elif param == 'slump_flow':
                        combined['performance_data']['slump_flow'] = values
                        combined['confidence_scores']['slump_flow'] = 0.8 + confidence_boost
                    elif param == 'compressive_strength':
                        combined['performance_data']['compressive_strength'] = values
                        combined['confidence_scores']['compressive_strength'] = 0.8 + confidence_boost

        # From patterns (lower confidence, fill gaps)
        for param, values in patterns.items():
            if values:
                if param == 'side_chain_length' and 'side_chain_length' not in combined['polymer_data']:
                    combined['polymer_data']['side_chain_length'] = values
                    combined['confidence_scores']['side_chain_length'] = 0.7
                elif param == 'molecular_weight' and 'molecular_weight' not in combined['polymer_data']:
                    combined['polymer_data']['molecular_weight'] = values
                    combined['confidence_scores']['molecular_weight'] = 0.6
                elif param == 'polymer_dosage' and 'polymer_dosage' not in combined['experimental_data']:
                    combined['experimental_data']['polymer_dosage'] = values
                    combined['confidence_scores']['polymer_dosage'] = 0.6

        return combined

def main():
    """Test table-focused extraction"""
    pdf_path = "downloaded_superplasticizer_papers/25-1-s2.0-S0008884620316239-main.pdf"

    if not os.path.exists(pdf_path):
        print(f"PDF not found: {pdf_path}")
        return

    extractor = TableFocusedExtractor()

    print("Testing table-focused extraction...")
    result = extractor.process_single_paper(pdf_path, "Table_Test_001")

    # Save results
    with open("table_focused_results.json", 'w') as f:
        json.dump(result, f, indent=2)

    print(f"\nResults:")
    print(f"Tables found: {len(result['table_extraction'])}")
    print(f"Pattern matches: {len(result['pattern_extraction'])}")
    print(f"Combined data: {json.dumps(result['combined_data'], indent=2)}")

if __name__ == "__main__":
    main()