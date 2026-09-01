#!/usr/bin/env python3
"""
Working Vision Extractor with Updated Gemini 2.5 API
"""

import os
import json
import base64
import fitz
import requests
import pandas as pd
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv
import logging

load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WorkingVisionExtractor:
    """Vision extractor with fixed Gemini 2.5 API"""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.url = f"https://generativelanguage.googleapis.com/v1/models/gemini-2.5-flash:generateContent?key={api_key}"

    def extract_pdf_pages(self, pdf_path: str, max_pages: int = 3) -> List[bytes]:
        """Extract first few pages as images"""
        images = []
        try:
            doc = fitz.open(pdf_path)

            for page_num in range(min(max_pages, len(doc))):
                page = doc.load_page(page_num)
                # High resolution for better text recognition
                mat = fitz.Matrix(2.0, 2.0)
                pix = page.get_pixmap(matrix=mat)
                img_data = pix.tobytes("png")
                images.append(img_data)

            doc.close()
            logger.info(f"Extracted {len(images)} page images from PDF")
            return images

        except Exception as e:
            logger.error(f"Error extracting pages: {e}")
            return []

    def analyze_superplasticizer_image(self, image_data: bytes, page_num: int) -> Dict[str, Any]:
        """Analyze image with updated API format"""

        prompt = """
Analyze this scientific paper page for cement superplasticizer data. Extract ALL numerical values.

Look for:
1. **POLYMER DATA**: Side chain length (P values), molecular weight (g/mol), PDI
2. **DOSAGE**: Polymer dosage (% bwoc), w/c ratio
3. **PERFORMANCE**: Slump flow (mm), yield stress (Pa), compressive strength (MPa)

Return ONLY JSON:
{
  "polymer_type": "MPEG-PCE or HPEG-PCE",
  "side_chain_length": "P=23 or P=45",
  "molecular_weight": "27400 g/mol",
  "polymer_dosage": "0.12% bwoc",
  "water_cement_ratio": "0.4",
  "slump_flow": "220 mm",
  "yield_stress": "12 Pa",
  "tables_found": true/false,
  "data_extracted": ["value1", "value2"]
}
"""

        try:
            image_b64 = base64.b64encode(image_data).decode('utf-8')

            payload = {
                "contents": [{
                    "parts": [
                        {"text": prompt},
                        {
                            "inline_data": {
                                "mime_type": "image/png",
                                "data": image_b64
                            }
                        }
                    ]
                }],
                "generationConfig": {
                    "temperature": 0.1,
                    "maxOutputTokens": 1024
                }
            }

            response = requests.post(self.url, headers={'Content-Type': 'application/json'}, json=payload, timeout=60)

            if response.status_code == 200:
                result = response.json()

                # Handle new Gemini 2.5 response format
                if 'candidates' in result and len(result['candidates']) > 0:
                    candidate = result['candidates'][0]

                    if 'content' in candidate and 'parts' in candidate['content']:
                        text_response = candidate['content']['parts'][0]['text']

                        # Clean and parse JSON
                        text_response = text_response.replace('```json', '').replace('```', '').strip()

                        try:
                            data = json.loads(text_response)
                            data['page_number'] = page_num
                            data['api_success'] = True
                            return data
                        except json.JSONDecodeError:
                            return {
                                "raw_text": text_response,
                                "page_number": page_num,
                                "parse_error": True
                            }

            return {
                "error": f"API error {response.status_code}",
                "response": response.text[:200],
                "page_number": page_num
            }

        except Exception as e:
            return {
                "error": str(e),
                "page_number": page_num
            }

    def extract_tables_with_pdfplumber(self, pdf_path: str) -> List[Dict[str, Any]]:
        """Extract tables using pdfplumber"""
        try:
            import pdfplumber
            tables = []

            with pdfplumber.open(pdf_path) as pdf:
                for page_num, page in enumerate(pdf.pages):
                    page_tables = page.extract_tables()

                    for table_idx, table in enumerate(page_tables):
                        if table and len(table) > 1:
                            # Process table data
                            headers = table[0] if table[0] else []
                            data_rows = table[1:] if len(table) > 1 else []

                            # Look for superplasticizer relevant data
                            relevant_data = self._extract_relevant_table_data(headers, data_rows)

                            if relevant_data:
                                tables.append({
                                    'page': page_num + 1,
                                    'table_id': table_idx,
                                    'headers': headers,
                                    'data': data_rows,
                                    'extracted_data': relevant_data
                                })

            logger.info(f"Found {len(tables)} relevant tables")
            return tables

        except ImportError:
            logger.warning("pdfplumber not available")
            return []
        except Exception as e:
            logger.error(f"Table extraction error: {e}")
            return []

    def _extract_relevant_table_data(self, headers: List[str], data_rows: List[List[str]]) -> Dict[str, List[str]]:
        """Extract relevant data from table rows"""
        extracted = {
            'polymer_dosage': [],
            'water_cement_ratio': [],
            'slump_flow': [],
            'compressive_strength': [],
            'molecular_weight': []
        }

        # Check headers for relevant columns
        header_mapping = {}
        for i, header in enumerate(headers):
            if header:
                header_lower = header.lower()
                if 'dosage' in header_lower or 'bwoc' in header_lower:
                    header_mapping['polymer_dosage'] = i
                elif 'w/c' in header_lower or 'water' in header_lower:
                    header_mapping['water_cement_ratio'] = i
                elif 'slump' in header_lower:
                    header_mapping['slump_flow'] = i
                elif 'strength' in header_lower or 'mpa' in header_lower:
                    header_mapping['compressive_strength'] = i
                elif 'mw' in header_lower or 'molecular' in header_lower:
                    header_mapping['molecular_weight'] = i

        # Extract data from rows
        for row in data_rows:
            for param, col_idx in header_mapping.items():
                if col_idx < len(row) and row[col_idx]:
                    value = row[col_idx].strip()
                    if value and value != '-':
                        extracted[param].append(value)

        return {k: v for k, v in extracted.items() if v}

    def process_single_paper(self, pdf_path: str, paper_name: str) -> Dict[str, Any]:
        """Process single PDF with vision + table extraction"""
        logger.info(f"Processing: {paper_name}")

        results = {
            'paper_name': paper_name,
            'vision_results': [],
            'table_results': [],
            'combined_data': {}
        }

        # 1. Table extraction
        tables = self.extract_tables_with_pdfplumber(pdf_path)
        results['table_results'] = tables

        # 2. Vision extraction (first 3 pages)
        page_images = self.extract_pdf_pages(pdf_path, max_pages=3)

        for i, img_data in enumerate(page_images):
            logger.info(f"Analyzing page {i+1} with vision API...")

            vision_result = self.analyze_superplasticizer_image(img_data, i+1)
            results['vision_results'].append(vision_result)

            # Rate limiting
            import time
            time.sleep(2)

        # 3. Combine results
        combined = self._combine_extraction_results(results)
        results['combined_data'] = combined

        return results

    def _combine_extraction_results(self, results: Dict) -> Dict[str, Any]:
        """Combine vision and table results"""
        combined = {
            'polymer_data': {},
            'experimental_data': {},
            'performance_data': {}
        }

        # Extract from vision results
        for vision in results['vision_results']:
            if vision.get('api_success'):
                if 'polymer_type' in vision:
                    combined['polymer_data']['type'] = vision['polymer_type']
                if 'side_chain_length' in vision:
                    combined['polymer_data']['side_chain'] = vision['side_chain_length']
                if 'molecular_weight' in vision:
                    combined['polymer_data']['molecular_weight'] = vision['molecular_weight']

                if 'polymer_dosage' in vision:
                    combined['experimental_data']['dosage'] = vision['polymer_dosage']
                if 'water_cement_ratio' in vision:
                    combined['experimental_data']['w_c_ratio'] = vision['water_cement_ratio']

                if 'slump_flow' in vision:
                    combined['performance_data']['slump'] = vision['slump_flow']
                if 'yield_stress' in vision:
                    combined['performance_data']['yield_stress'] = vision['yield_stress']

        # Extract from table results
        for table in results['table_results']:
            if 'extracted_data' in table:
                table_data = table['extracted_data']

                for param, values in table_data.items():
                    if values:
                        if param in ['polymer_dosage', 'water_cement_ratio']:
                            combined['experimental_data'][param] = values
                        elif param in ['slump_flow', 'compressive_strength']:
                            combined['performance_data'][param] = values
                        elif param in ['molecular_weight']:
                            combined['polymer_data'][param] = values

        return combined

    def save_results_to_excel(self, all_results: List[Dict], filename: str = "Superplasticizer_Vision_Results.xlsx"):
        """Save results to Excel format"""
        excel_data = []

        for result in all_results:
            paper_name = result['paper_name']
            combined = result['combined_data']

            row = {
                'Paper': paper_name,
                'Polymer Type': combined.get('polymer_data', {}).get('type', ''),
                'Side Chain Length': combined.get('polymer_data', {}).get('side_chain', ''),
                'Molecular Weight': combined.get('polymer_data', {}).get('molecular_weight', ''),
                'Polymer Dosage': str(combined.get('experimental_data', {}).get('polymer_dosage', '')),
                'Water/Cement Ratio': str(combined.get('experimental_data', {}).get('water_cement_ratio', '')),
                'Slump Flow': str(combined.get('performance_data', {}).get('slump_flow', '')),
                'Yield Stress': str(combined.get('performance_data', {}).get('yield_stress', '')),
                'Compressive Strength': str(combined.get('performance_data', {}).get('compressive_strength', '')),
                'Vision Pages Analyzed': len(result['vision_results']),
                'Tables Found': len(result['table_results'])
            }
            excel_data.append(row)

        df = pd.DataFrame(excel_data)
        df.to_excel(filename, index=False)
        logger.info(f"Results saved to {filename}")

def main():
    """Test with single paper"""
    pdf_path = "downloaded_superplasticizer_papers/25-1-s2.0-S0008884620316239-main.pdf"

    if not os.path.exists(pdf_path):
        print(f"PDF not found: {pdf_path}")
        return

    extractor = WorkingVisionExtractor(GOOGLE_API_KEY)

    print("Testing working vision extractor...")
    result = extractor.process_single_paper(pdf_path, "Test_Paper_001")

    # Save detailed results
    with open("working_vision_results.json", 'w') as f:
        json.dump(result, f, indent=2)

    # Save Excel summary
    extractor.save_results_to_excel([result], "Working_Vision_Test.xlsx")

    print(f"\nResults Summary:")
    print(f"Vision analyses: {len(result['vision_results'])}")
    print(f"Tables found: {len(result['table_results'])}")
    print(f"Combined data: {json.dumps(result['combined_data'], indent=2)}")

if __name__ == "__main__":
    main()