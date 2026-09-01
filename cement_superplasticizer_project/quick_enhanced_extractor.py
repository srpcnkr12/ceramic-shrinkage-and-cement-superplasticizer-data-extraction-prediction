#!/usr/bin/env python3
"""
Quick Enhanced Superplasticizer Extractor
Optimized version - focuses on tables and key images only
"""

import os
import json
import pandas as pd
import fitz
import requests
import base64
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv
import logging

# Google Drive integration
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from googleapiclient.http import MediaIoBaseDownload

from cement_superplasticizer_schema import (
    SuperplasticizerExperiment, experiment_to_excel_row
)

load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class QuickTableVisionExtractor:
    """Quick extractor focusing on tables and key visuals"""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.vision_url = f"https://generativelanguage.googleapis.com/v1/models/gemini-1.5-flash:generateContent?key={api_key}"

    def extract_tables_with_pdfplumber(self, pdf_path: str) -> List[Dict]:
        """Extract tables using pdfplumber"""
        try:
            import pdfplumber
            tables = []

            with pdfplumber.open(pdf_path) as pdf:
                for page_num, page in enumerate(pdf.pages):
                    page_tables = page.extract_tables()
                    for table in page_tables:
                        if table and len(table) > 1:
                            tables.append({
                                'page': page_num + 1,
                                'headers': table[0],
                                'data': table[1:],
                                'table': table
                            })

            logger.info(f"Found {len(tables)} tables")
            return tables

        except Exception as e:
            logger.error(f"Table extraction error: {e}")
            return []

    def get_key_pages_as_images(self, pdf_path: str, max_pages: int = 5) -> List[bytes]:
        """Extract first few pages as high-res images"""
        images = []
        try:
            doc = fitz.open(pdf_path)

            # Extract first few pages only
            for page_num in range(min(max_pages, len(doc))):
                page = doc.load_page(page_num)

                # High resolution
                mat = fitz.Matrix(3.0, 3.0)  # 3x zoom for better text/table recognition
                pix = page.get_pixmap(matrix=mat)
                img_data = pix.tobytes("png")
                images.append(img_data)

            doc.close()
            logger.info(f"Extracted {len(images)} key page images")
            return images

        except Exception as e:
            logger.error(f"Image extraction error: {e}")
            return []

    def analyze_image_for_superplasticizer_data(self, image_data: bytes) -> Dict[str, Any]:
        """Analyze image with focused superplasticizer prompt"""

        prompt = """
You are analyzing a scientific paper page about cement superplasticizers (PCE polymers).

EXTRACT ALL visible numerical data from ANY tables, charts, or graphs. Focus on:

1. **POLYMER DATA**:
   - Side chain length (P=23, P=45, P=89, etc.)
   - Molecular weight (Mw, Mn in g/mol: 20,000-150,000 range)
   - PDI values (1.5-3.0 range)

2. **EXPERIMENTAL CONDITIONS**:
   - Polymer dosage (0.05-0.5% bwoc)
   - Water/cement ratio (0.3-0.6)
   - Cement type (OPC, etc.)

3. **PERFORMANCE RESULTS**:
   - Slump flow (150-300 mm)
   - Yield stress (0-50 Pa)
   - Compressive strength (20-60 MPa)

Return JSON with ALL extracted data:
{
  "polymer_data": {
    "side_chain_length": ["P=23", "P=45"],
    "molecular_weight": ["27400 g/mol", "156000 g/mol"],
    "pdi": ["2.1", "2.8"]
  },
  "experimental_conditions": {
    "polymer_dosage": ["0.1% bwoc", "0.15% bwoc"],
    "water_cement_ratio": ["0.4", "0.5"],
    "cement_type": "OPC"
  },
  "performance_results": {
    "slump_flow": ["180 mm", "245 mm"],
    "yield_stress": ["12 Pa", "8 Pa"],
    "compressive_strength": ["35 MPa", "42 MPa"]
  },
  "tables_found": [
    {
      "headers": ["Polymer", "Dosage", "Slump"],
      "data": [["MPEG", "0.12%", "220mm"]]
    }
  ]
}

IMPORTANT: Extract EVERY number you see with its unit. Look for tables, graphs, and experimental data!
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
                    "maxOutputTokens": 4096,
                }
            }

            response = requests.post(
                self.vision_url,
                headers={'Content-Type': 'application/json'},
                json=payload,
                timeout=30
            )

            if response.status_code == 200:
                result = response.json()
                if 'candidates' in result:
                    text_response = result['candidates'][0]['content']['parts'][0]['text']

                    # Clean JSON
                    text_response = text_response.replace('```json', '').replace('```', '').strip()

                    try:
                        return json.loads(text_response)
                    except json.JSONDecodeError:
                        return {"raw_response": text_response}

            return {"error": f"API error: {response.status_code}"}

        except Exception as e:
            logger.error(f"Vision API error: {e}")
            return {"error": str(e)}

class QuickSuperplasticizerProcessor:
    """Quick processor for focused data extraction"""

    def __init__(self, api_key: str, drive_folder_id: str):
        self.api_key = api_key
        self.drive_folder_id = drive_folder_id
        self.extractor = QuickTableVisionExtractor(api_key)
        self.drive_service = None

    def authenticate_drive(self):
        """Authenticate Google Drive"""
        if os.path.exists('token.pickle'):
            with open('token.pickle', 'rb') as token:
                import pickle
                creds = pickle.load(token)

        self.drive_service = build('drive', 'v3', credentials=creds)
        return True

    def download_paper(self, file_id: str, filename: str) -> str:
        """Download single paper"""
        request = self.drive_service.files().get_media(fileId=file_id)

        os.makedirs("quick_downloads", exist_ok=True)
        file_path = os.path.join("quick_downloads", filename)

        with open(file_path, 'wb') as local_file:
            downloader = MediaIoBaseDownload(local_file, request)
            done = False
            while not done:
                status, done = downloader.next_chunk()

        return file_path

    def process_single_paper(self, file_id: str, filename: str) -> Dict[str, Any]:
        """Process single paper with quick extraction"""
        logger.info(f"Quick processing: {filename}")

        # Download
        pdf_path = self.download_paper(file_id, filename)

        results = {
            'filename': filename,
            'tables': [],
            'vision_data': [],
            'extracted_experiments': []
        }

        # 1. Extract tables
        results['tables'] = self.extractor.extract_tables_with_pdfplumber(pdf_path)

        # 2. Get key page images (first 3 pages)
        page_images = self.extractor.get_key_pages_as_images(pdf_path, max_pages=3)

        # 3. Analyze images
        for i, img_data in enumerate(page_images):
            logger.info(f"Analyzing page {i+1}")
            vision_result = self.extractor.analyze_image_for_superplasticizer_data(img_data)
            vision_result['page'] = i + 1
            results['vision_data'].append(vision_result)

            # Rate limiting
            import time
            time.sleep(1)

        # 4. Combine results
        experiments = self._combine_results(results)
        results['extracted_experiments'] = experiments

        return results

    def _combine_results(self, results: Dict) -> List[Dict]:
        """Combine table and vision results"""
        experiments = []

        # Extract from vision data
        for vision_data in results['vision_data']:
            if 'polymer_data' in vision_data or 'experimental_conditions' in vision_data:

                exp_data = {
                    'paper': results['filename'],
                    'extraction_method': 'Vision',
                    'page': vision_data.get('page', 0)
                }

                # Extract polymer data
                if 'polymer_data' in vision_data:
                    polymer = vision_data['polymer_data']
                    exp_data.update({
                        'side_chain_length': polymer.get('side_chain_length', []),
                        'molecular_weight': polymer.get('molecular_weight', []),
                        'pdi': polymer.get('pdi', [])
                    })

                # Extract experimental conditions
                if 'experimental_conditions' in vision_data:
                    conditions = vision_data['experimental_conditions']
                    exp_data.update({
                        'polymer_dosage': conditions.get('polymer_dosage', []),
                        'water_cement_ratio': conditions.get('water_cement_ratio', []),
                        'cement_type': conditions.get('cement_type', '')
                    })

                # Extract performance results
                if 'performance_results' in vision_data:
                    performance = vision_data['performance_results']
                    exp_data.update({
                        'slump_flow': performance.get('slump_flow', []),
                        'yield_stress': performance.get('yield_stress', []),
                        'compressive_strength': performance.get('compressive_strength', [])
                    })

                experiments.append(exp_data)

        # Add table data
        for table in results['tables']:
            if table['headers']:
                exp_data = {
                    'paper': results['filename'],
                    'extraction_method': 'Table',
                    'page': table['page'],
                    'table_headers': table['headers'],
                    'table_data': table['data']
                }
                experiments.append(exp_data)

        return experiments

def main():
    """Test with single paper"""
    DRIVE_FOLDER_ID = "1EYZ7MA2GB533RpjUESCxqrW_17STDvRy"

    processor = QuickSuperplasticizerProcessor(GOOGLE_API_KEY, DRIVE_FOLDER_ID)
    processor.authenticate_drive()

    # Get papers list
    query = f"mimeType='application/pdf' and parents in '{DRIVE_FOLDER_ID}'"
    results = processor.drive_service.files().list(q=query, fields='files(id, name)').execute()
    papers = results.get('files', [])

    if papers:
        # Process first paper only
        paper = papers[0]
        logger.info(f"Processing single paper: {paper['name']}")

        result = processor.process_single_paper(paper['id'], paper['name'])

        # Save results
        with open(f"quick_extraction_result.json", 'w') as f:
            json.dump(result, f, indent=2)

        # Convert to DataFrame for Excel
        experiments = result['extracted_experiments']
        if experiments:
            df = pd.DataFrame(experiments)
            df.to_excel("Quick_Superplasticizer_Results.xlsx", index=False)

        print(f"Results: Found {len(result['tables'])} tables, {len(result['vision_data'])} vision analyses")
        print(f"Extracted {len(experiments)} experiment records")

        # Show sample results
        if experiments:
            print("\nSample extracted data:")
            for i, exp in enumerate(experiments[:3]):
                print(f"Experiment {i+1}: {exp}")
    else:
        print("No papers found")

if __name__ == "__main__":
    main()