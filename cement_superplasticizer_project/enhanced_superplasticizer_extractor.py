#!/usr/bin/env python3
"""
Enhanced Cement Superplasticizer Data Extraction System
Combines text, table, and vision extraction for comprehensive data capture
"""

import os
import json
import re
import pandas as pd
import fitz  # PyMuPDF
import io
import base64
from PIL import Image
import requests
from typing import List, Dict, Any, Optional, Tuple
from dotenv import load_dotenv
import logging

# Google Drive integration
from googleapiclient.discovery import build
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.http import MediaIoBaseDownload

from cement_superplasticizer_schema import (
    SuperplasticizerExperiment, SuperplasticizerMolecularStructure,
    SuperplasticizerProperties, CementSystemParameters, PerformanceResults,
    MLAnalysisData, experiment_to_excel_row, validate_superplasticizer_experiment,
    SUPERPLASTICIZER_KEYWORDS, POLYMER_TYPES
)

# Load environment variables
load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('enhanced_superplasticizer_extraction.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class VisionDataExtractor:
    """Extract data from images, charts, and tables using Gemini Vision API"""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.vision_url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent"

    def extract_images_from_pdf(self, pdf_path: str) -> List[Tuple[bytes, int, str]]:
        """Extract all images from PDF pages"""
        images = []

        try:
            doc = fitz.open(pdf_path)

            for page_num in range(len(doc)):
                page = doc.load_page(page_num)

                # Get page as image (full page capture)
                mat = fitz.Matrix(2.0, 2.0)  # 2x zoom for better resolution
                pix = page.get_pixmap(matrix=mat)
                img_data = pix.tobytes("png")
                images.append((img_data, page_num, "full_page"))

                # Extract embedded images
                image_list = page.get_images()
                for img_index, img in enumerate(image_list):
                    try:
                        xref = img[0]
                        base_image = doc.extract_image(xref)
                        image_bytes = base_image["image"]
                        images.append((image_bytes, page_num, f"embedded_{img_index}"))
                    except Exception as e:
                        logger.warning(f"Could not extract embedded image {img_index} from page {page_num}: {e}")
                        continue

            doc.close()
            logger.info(f"Extracted {len(images)} images from PDF")
            return images

        except Exception as e:
            logger.error(f"Error extracting images from PDF: {e}")
            return []

    def create_vision_prompt(self) -> str:
        """Create specialized prompt for superplasticizer vision data extraction"""
        return """
You are analyzing scientific papers about cement superplasticizers (PCE). Extract ALL numerical data from any tables, charts, or graphs you see.

FOCUS ON THESE KEY PARAMETERS:
1. **POLYMER STRUCTURE**: Side chain length (P values like P=23, P=45), molecular weight (Mw, Mn in g/mol), PDI values
2. **CEMENT SYSTEM**: Polymer dosage (% bwoc), w/c ratio, cement type
3. **PERFORMANCE**: Slump flow (mm), yield stress (Pa), compressive strength (MPa), workability
4. **SYNTHESIS**: Synthesis conditions, conversion rates (%), reaction ratios
5. **CHARACTERIZATION**: Zeta potential (mV), adsorption, rheological data

EXTRACTION RULES:
- Extract ALL numbers with their units
- Include polymer names (MPEG, HPEG, IPEG, etc.)
- Capture table headers and experimental conditions
- Note any polymer dosage ranges or w/c ratios
- Include error bars or standard deviations if shown
- Extract axis labels and data points from graphs

EXPECTED PARAMETERS TO FIND:
- Polymer dosage: 0.05-0.3% bwoc
- Water/cement ratio: 0.3-0.6
- Side chain length: P=7, P=23, P=45, P=89, etc.
- Molecular weight: 20,000-150,000 g/mol
- Slump flow: 180-280 mm
- Yield stress: 0-50 Pa

Return structured data in JSON format:
{
  "tables": [
    {
      "type": "experimental_data",
      "headers": ["Parameter", "Value", "Unit"],
      "data": [["Polymer dosage", "0.12", "% bwoc"], ...]
    }
  ],
  "graphs": [
    {
      "type": "performance_chart",
      "x_axis": "Polymer dosage (%)",
      "y_axis": "Slump flow (mm)",
      "data_points": [[0.1, 180], [0.15, 220], ...]
    }
  ],
  "key_findings": {
    "polymer_type": "MPEG-PCE",
    "optimal_dosage": "0.12% bwoc",
    "best_performance": "slump flow 245 mm"
  }
}

Extract EVERYTHING - tables, graphs, figures, and any numerical data!
"""

    def analyze_image_with_vision(self, image_data: bytes) -> Dict[str, Any]:
        """Analyze single image using Gemini Vision API"""
        try:
            # Encode image to base64
            image_b64 = base64.b64encode(image_data).decode('utf-8')

            payload = {
                "contents": [{
                    "parts": [
                        {"text": self.create_vision_prompt()},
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
                f"{self.vision_url}?key={self.api_key}",
                headers={'Content-Type': 'application/json'},
                json=payload,
                timeout=60
            )

            if response.status_code == 200:
                result = response.json()
                if 'candidates' in result and len(result['candidates']) > 0:
                    text_response = result['candidates'][0]['content']['parts'][0]['text']

                    # Clean and parse JSON
                    text_response = text_response.replace('```json', '').replace('```', '').strip()

                    try:
                        return json.loads(text_response)
                    except json.JSONDecodeError:
                        # If JSON parsing fails, return raw text
                        return {"raw_text": text_response}

            return {"error": f"API error: {response.status_code}"}

        except Exception as e:
            logger.error(f"Vision analysis error: {e}")
            return {"error": str(e)}

    def extract_vision_data(self, pdf_path: str) -> List[Dict[str, Any]]:
        """Extract data from all images in PDF"""
        images = self.extract_images_from_pdf(pdf_path)
        if not images:
            return []

        vision_results = []

        for image_data, page_num, img_type in images:
            logger.info(f"Analyzing {img_type} from page {page_num + 1}")

            result = self.analyze_image_with_vision(image_data)
            result['page_number'] = page_num + 1
            result['image_type'] = img_type

            vision_results.append(result)

            # Rate limiting
            import time
            time.sleep(2)

        logger.info(f"Completed vision analysis for {len(vision_results)} images")
        return vision_results

class TableExtractor:
    """Extract data from tables in PDFs using pdfplumber"""

    def __init__(self):
        try:
            import pdfplumber
            self.pdfplumber = pdfplumber
            self.available = True
        except ImportError:
            logger.warning("pdfplumber not available, table extraction disabled")
            self.available = False

    def extract_tables(self, pdf_path: str) -> List[Dict[str, Any]]:
        """Extract tables from PDF using pdfplumber"""
        if not self.available:
            return []

        tables = []
        try:
            with self.pdfplumber.open(pdf_path) as pdf:
                for page_num, page in enumerate(pdf.pages):
                    page_tables = page.extract_tables()

                    for table_num, table in enumerate(page_tables):
                        if table and len(table) > 1:  # Ensure table has data
                            tables.append({
                                'page': page_num + 1,
                                'table_id': table_num,
                                'headers': table[0] if table[0] else [],
                                'data': table[1:],
                                'raw_table': table
                            })

            logger.info(f"Extracted {len(tables)} tables from PDF")
            return tables

        except Exception as e:
            logger.error(f"Table extraction error: {e}")
            return []

class EnhancedSuperplasticizerExtractor:
    """Enhanced extractor combining text, tables, and vision"""

    def __init__(self, api_key: str, drive_folder_id: str):
        self.api_key = api_key
        self.drive_folder_id = drive_folder_id
        self.vision_extractor = VisionDataExtractor(api_key)
        self.table_extractor = TableExtractor()
        self.drive_service = None
        self.extracted_experiments = []

    def authenticate_drive(self):
        """Authenticate with Google Drive API"""
        SCOPES = ['https://www.googleapis.com/auth/drive.readonly']
        creds = None

        if os.path.exists('token.pickle'):
            with open('token.pickle', 'rb') as token:
                import pickle
                creds = pickle.load(token)

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not os.path.exists('credentials.json'):
                    logger.error("credentials.json not found")
                    return False

                flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
                creds = flow.run_local_server(port=0)

            with open('token.pickle', 'wb') as token:
                import pickle
                pickle.dump(creds, token)

        self.drive_service = build('drive', 'v3', credentials=creds)
        logger.info("Google Drive authenticated successfully")
        return True

    def list_papers(self) -> List[Dict[str, Any]]:
        """List papers from Google Drive folder"""
        try:
            query = f"mimeType='application/pdf' and parents in '{self.drive_folder_id}'"
            results = self.drive_service.files().list(
                q=query,
                fields='files(id, name, size)',
                pageSize=100
            ).execute()
            return results.get('files', [])
        except Exception as e:
            logger.error(f"Error listing papers: {e}")
            return []

    def download_paper(self, file_id: str, filename: str) -> Optional[str]:
        """Download paper from Google Drive"""
        try:
            request = self.drive_service.files().get_media(fileId=file_id)

            downloads_dir = "downloaded_enhanced_papers"
            os.makedirs(downloads_dir, exist_ok=True)
            file_path = os.path.join(downloads_dir, filename)

            with open(file_path, 'wb') as local_file:
                downloader = MediaIoBaseDownload(local_file, request)
                done = False
                while not done:
                    status, done = downloader.next_chunk()

            logger.info(f"Downloaded: {filename}")
            return file_path

        except Exception as e:
            logger.error(f"Error downloading {filename}: {e}")
            return None

    def extract_comprehensive_data(self, pdf_path: str, paper_id: str) -> Dict[str, Any]:
        """Extract data using all methods: text, tables, and vision"""
        logger.info(f"Comprehensive extraction for: {paper_id}")

        comprehensive_data = {
            'paper_id': paper_id,
            'text_data': None,
            'table_data': [],
            'vision_data': [],
            'combined_experiments': []
        }

        # 1. Text extraction (existing method)
        try:
            doc = fitz.open(pdf_path)
            text = ""
            for page in doc:
                text += page.get_text()
            doc.close()
            comprehensive_data['text_data'] = text
            logger.info(f"Extracted {len(text)} characters of text")
        except Exception as e:
            logger.error(f"Text extraction error: {e}")

        # 2. Table extraction
        comprehensive_data['table_data'] = self.table_extractor.extract_tables(pdf_path)

        # 3. Vision extraction
        comprehensive_data['vision_data'] = self.vision_extractor.extract_vision_data(pdf_path)

        # 4. Combine all data sources
        experiments = self._combine_extraction_results(comprehensive_data)
        comprehensive_data['combined_experiments'] = experiments

        return comprehensive_data

    def _combine_extraction_results(self, data: Dict[str, Any]) -> List[SuperplasticizerExperiment]:
        """Combine text, table, and vision results into experiments"""
        experiments = []

        # Extract from vision data
        for vision_result in data['vision_data']:
            if 'tables' in vision_result:
                for table in vision_result['tables']:
                    exp = self._create_experiment_from_vision_table(table, data['paper_id'])
                    if exp:
                        experiments.append(exp)

            if 'key_findings' in vision_result:
                exp = self._create_experiment_from_vision_findings(vision_result['key_findings'], data['paper_id'])
                if exp:
                    experiments.append(exp)

        # Extract from structured tables
        for table in data['table_data']:
            exp = self._create_experiment_from_table(table, data['paper_id'])
            if exp:
                experiments.append(exp)

        # Fallback to text extraction if no other data
        if not experiments and data['text_data']:
            exp = self._create_experiment_from_text(data['text_data'], data['paper_id'])
            if exp:
                experiments.append(exp)

        return experiments

    def _create_experiment_from_vision_table(self, table: Dict[str, Any], paper_id: str) -> Optional[SuperplasticizerExperiment]:
        """Create experiment from vision-extracted table"""
        try:
            # Extract data from vision table
            molecular_structure = SuperplasticizerMolecularStructure()
            properties = SuperplasticizerProperties()
            cement_system = CementSystemParameters()
            performance = PerformanceResults()

            # Parse table data
            if 'data' in table:
                for row in table['data']:
                    if len(row) >= 3:
                        param, value, unit = row[0], row[1], row[2]

                        if 'dosage' in param.lower():
                            cement_system.polymer_dosage_bwoc = f"{value} {unit}"
                        elif 'w/c' in param.lower() or 'water/cement' in param.lower():
                            cement_system.water_cement_ratio = str(value)
                        elif 'slump' in param.lower():
                            performance.slump_flow = f"{value} {unit}"
                        elif 'molecular weight' in param.lower() or 'mw' in param.lower():
                            properties.molecular_weight_Mw = f"{value} {unit}"

            return SuperplasticizerExperiment(
                paper_title=f"Vision extracted from {paper_id}",
                molecular_structure=molecular_structure,
                properties=properties,
                cement_system=cement_system,
                performance=performance,
                extraction_confidence=0.9,
                extraction_method="Vision+Table",
                saved_as=paper_id
            )

        except Exception as e:
            logger.error(f"Error creating experiment from vision table: {e}")
            return None

    def _create_experiment_from_vision_findings(self, findings: Dict[str, Any], paper_id: str) -> Optional[SuperplasticizerExperiment]:
        """Create experiment from vision key findings"""
        try:
            molecular_structure = SuperplasticizerMolecularStructure(
                side_chain_type=findings.get('polymer_type')
            )

            cement_system = CementSystemParameters(
                polymer_dosage_bwoc=findings.get('optimal_dosage')
            )

            performance = PerformanceResults()
            if 'best_performance' in findings:
                perf = findings['best_performance']
                if 'slump' in perf.lower():
                    # Extract slump value from text like "slump flow 245 mm"
                    import re
                    match = re.search(r'(\d+)\s*mm', perf)
                    if match:
                        performance.slump_flow = f"{match.group(1)} mm"

            return SuperplasticizerExperiment(
                paper_title=f"Vision findings from {paper_id}",
                molecular_structure=molecular_structure,
                properties=SuperplasticizerProperties(),
                cement_system=cement_system,
                performance=performance,
                extraction_confidence=0.85,
                extraction_method="Vision+Findings",
                saved_as=paper_id
            )

        except Exception as e:
            logger.error(f"Error creating experiment from vision findings: {e}")
            return None

    def _create_experiment_from_table(self, table: Dict[str, Any], paper_id: str) -> Optional[SuperplasticizerExperiment]:
        """Create experiment from structured table"""
        # Implementation for structured table processing
        # This would parse the table headers and data systematically
        return None

    def _create_experiment_from_text(self, text: str, paper_id: str) -> Optional[SuperplasticizerExperiment]:
        """Create experiment from text (fallback method)"""
        # This would use the existing regex/LLM text extraction
        return None

    def process_papers_comprehensive(self, max_papers: int = 10) -> Dict[str, Any]:
        """Process papers with comprehensive extraction"""
        if not self.authenticate_drive():
            return {"error": "Authentication failed"}

        papers = self.list_papers()[:max_papers]
        logger.info(f"Processing {len(papers)} papers with comprehensive extraction")

        all_extraction_data = []
        all_experiments = []

        for i, paper in enumerate(papers):
            try:
                local_path = self.download_paper(paper['id'], paper['name'])
                if not local_path:
                    continue

                # Comprehensive extraction
                extraction_data = self.extract_comprehensive_data(local_path, f"paper_{i+1:03d}")
                all_extraction_data.append(extraction_data)

                experiments = extraction_data['combined_experiments']
                all_experiments.extend(experiments)

                logger.info(f"Paper {i+1}: Extracted {len(experiments)} experiments")

            except Exception as e:
                logger.error(f"Error processing {paper['name']}: {e}")

        self.extracted_experiments = all_experiments

        # Save comprehensive results
        self._save_comprehensive_results(all_extraction_data, all_experiments)

        return {
            "total_papers": len(papers),
            "total_experiments": len(all_experiments),
            "extraction_methods": ["text", "tables", "vision"]
        }

    def _save_comprehensive_results(self, extraction_data: List[Dict], experiments: List):
        """Save all extraction results"""
        import datetime
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

        # Save raw extraction data
        with open(f"comprehensive_extraction_data_{timestamp}.json", 'w') as f:
            json.dump(extraction_data, f, indent=2, default=str)

        # Save experiments to Excel
        if experiments:
            excel_rows = [experiment_to_excel_row(exp) for exp in experiments]
            df = pd.DataFrame(excel_rows)
            df.to_excel(f"Comprehensive_Superplasticizer_Data_{timestamp}.xlsx", index=False)
            logger.info(f"Saved {len(experiments)} comprehensive experiments")

def main():
    """Main execution function"""
    DRIVE_FOLDER_ID = "1EYZ7MA2GB533RpjUESCxqrW_17STDvRy"

    if not GOOGLE_API_KEY:
        logger.error("GOOGLE_API_KEY not found")
        return

    extractor = EnhancedSuperplasticizerExtractor(GOOGLE_API_KEY, DRIVE_FOLDER_ID)

    # Process papers with comprehensive extraction
    stats = extractor.process_papers_comprehensive(max_papers=3)  # Start with 3 papers
    print(f"Comprehensive extraction stats: {stats}")

if __name__ == "__main__":
    main()