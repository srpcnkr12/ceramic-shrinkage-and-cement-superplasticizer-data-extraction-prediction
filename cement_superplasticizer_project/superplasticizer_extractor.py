#!/usr/bin/env python3
"""
Cement Superplasticizer Data Extraction System
Extracts data matching the existing Excel format from Google Drive papers.
"""

import os
import json
import re
import pandas as pd
import fitz  # PyMuPDF
from typing import List, Dict, Any, Optional
import requests
from dotenv import load_dotenv
import logging

# Google Drive integration
import io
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
        logging.FileHandler('superplasticizer_extraction.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class SuperplasticizerRegexExtractor:
    """Regex patterns for superplasticizer-specific parameters"""

    def __init__(self):
        self.patterns = {
            # Molecular structure patterns
            'backbone_monomer': [
                r'(methacrylic\s+acid|acrylic\s+acid|MAA|AA)\s*(?:backbone|monomer)?',
                r'backbone.*?(methacrylic|acrylic)\s+acid',
                r'(MAA|AA).*?backbone'
            ],
            'side_chain_type': [
                r'(MPEG|HPEG|IPEG|PEG-ether)(?:\s*PCE|\s*polymer)?',
                r'side\s+chain.*?(MPEG|HPEG|IPEG)',
                r'(methoxypolyethylene\s+glycol|polyethylene\s+glycol)'
            ],
            'side_chain_length': [
                r'P\s*=\s*(\d+)',
                r'side\s+chain\s+length.*?(\d+)',
                r'(\d+)\s*unit[s]?\s+side\s+chain'
            ],
            'molecular_weight': [
                r'Mw.*?(\d+,?\d*)\s*g/mol',
                r'molecular\s+weight.*?(\d+,?\d*)\s*(?:g/mol|Da)',
                r'(\d+,?\d*)\s*(?:g/mol|Da).*?molecular\s+weight'
            ],
            'polymer_dosage': [
                r'(\d+\.\d+|\d+)\s*%\s*(?:bwoc|by\s+weight)',
                r'dosage.*?(\d+\.\d+|\d+)\s*%',
                r'(\d+\.\d+|\d+)\s*%.*?polymer'
            ],
            'water_cement_ratio': [
                r'w/c.*?(\d+\.\d+)',
                r'water[\/\-]cement\s+ratio.*?(\d+\.\d+)',
                r'(\d+\.\d+).*?w/c'
            ],
            'slump_flow': [
                r'slump\s+flow.*?(\d+)\s*mm',
                r'flow.*?(\d+)\s*mm',
                r'(\d+)\s*mm.*?slump'
            ],
            'yield_stress': [
                r'yield\s+stress.*?(\d+(?:\.\d+)?)\s*Pa',
                r'(\d+(?:\.\d+)?)\s*Pa.*?yield',
                r'τ₀.*?(\d+(?:\.\d+)?)\s*Pa'
            ],
            'synthesis_route': [
                r'(free.?radical\s+(?:co)?polymerization)',
                r'(radical\s+polymerization)',
                r'(controlled\s+polymerization)',
                r'(emulsion\s+polymerization)'
            ]
        }

        # Polymer-specific patterns
        self.polymer_patterns = {
            'pce_types': r'(polycarboxylate|PCE|superplasticizer)',
            'peg_variants': r'(MPEG|HPEG|IPEG|PEG|polyethylene\s+glycol)',
            'acid_monomers': r'(methacrylic\s+acid|acrylic\s+acid|MAA|AA)'
        }

    def extract_polymer_data(self, text: str) -> Dict[str, Any]:
        """Extract polymer-specific parameters"""
        results = {}

        for param, patterns in self.patterns.items():
            for pattern in patterns:
                matches = re.finditer(pattern, text, re.IGNORECASE)
                for match in matches:
                    try:
                        if param in ['molecular_weight', 'polymer_dosage', 'water_cement_ratio',
                                   'slump_flow', 'yield_stress', 'side_chain_length']:
                            value = match.group(1).replace(',', '')
                            results[param] = float(value) if '.' in value else int(value)
                        else:
                            results[param] = match.group(1)
                        break
                    except (ValueError, IndexError):
                        continue
            if param in results:
                break

        return results

    def identify_polymer_type(self, text: str) -> Dict[str, str]:
        """Identify specific polymer characteristics"""
        polymer_info = {}

        # Check for PCE type
        pce_match = re.search(self.polymer_patterns['pce_types'], text, re.IGNORECASE)
        if pce_match:
            polymer_info['polymer_type'] = 'PCE'

        # Check for PEG variants
        peg_match = re.search(self.polymer_patterns['peg_variants'], text, re.IGNORECASE)
        if peg_match:
            polymer_info['side_chain_base'] = peg_match.group(1)

        # Check for acid monomers
        acid_match = re.search(self.polymer_patterns['acid_monomers'], text, re.IGNORECASE)
        if acid_match:
            polymer_info['backbone_monomer'] = acid_match.group(1)

        return polymer_info

class SuperplasticizerLLMExtractor:
    """LLM extraction for superplasticizer data"""

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent"

    def create_superplasticizer_prompt(self, text: str) -> str:
        """Create specialized prompt for superplasticizer data extraction"""
        return f"""
You are a polymer chemistry expert specializing in cement superplasticizers (PCE).
Extract experimental data from this research paper text.

Focus on these key parameters:
1. MOLECULAR STRUCTURE: Backbone monomer (AA/MAA), side chain type (MPEG/HPEG/IPEG), side chain length (P value)
2. POLYMER PROPERTIES: Molecular weight (Mw, Mn), PDI, synthesis route
3. CEMENT SYSTEM: Cement type, polymer dosage (% bwoc), w/c ratio, addition mode
4. PERFORMANCE: Slump flow (mm), yield stress (Pa), density, workability
5. ADVANCED: Charge density, adsorption behavior, zeta potential

Extract ONLY explicit numerical data and specific polymer names.
Each experiment should include polymer characterization and performance results.

Expected format - match this structure exactly:
{{
  "experiments": [
    {{
      "paper_title": "extracted title",
      "backbone_monomer": "Acrylic acid" or "Methacrylic acid",
      "side_chain_type": "MPEG-PCE" or "HPEG-PCE" etc,
      "side_chain_length": "23" or "45" etc,
      "molecular_weight_Mw": "27400" (g/mol),
      "synthesis_route": "Free-radical copolymerization",
      "cement_type": "OPC" or cement specification,
      "polymer_dosage": "0.12" (% bwoc),
      "water_cement_ratio": "0.4",
      "slump_flow": "180" (mm),
      "yield_stress": "Pa value if available",
      "additional_properties": "any other relevant data"
    }}
  ]
}}

Text to analyze:
{text[:5000]}

JSON Response:
"""

    def extract_with_llm(self, text: str) -> List[Dict[str, Any]]:
        """Extract superplasticizer data using LLM"""
        prompt = self.create_superplasticizer_prompt(text)

        payload = {
            "contents": [{
                "parts": [{"text": prompt}]
            }],
            "generationConfig": {
                "temperature": 0.1,
                "maxOutputTokens": 4096,
            }
        }

        try:
            response = requests.post(
                f"{self.base_url}?key={self.api_key}",
                headers={'Content-Type': 'application/json'},
                json=payload,
                timeout=30
            )

            if response.status_code == 200:
                result = response.json()
                if 'candidates' in result and len(result['candidates']) > 0:
                    text_response = result['candidates'][0]['content']['parts'][0]['text']

                    # Clean and parse JSON
                    text_response = text_response.replace('```json', '').replace('```', '').strip()

                    try:
                        data = json.loads(text_response)
                        return data.get('experiments', [])
                    except json.JSONDecodeError as e:
                        logger.warning(f"JSON parsing error: {e}")
                        return []

        except Exception as e:
            logger.error(f"LLM extraction error: {e}")
            return []

        return []

class SuperplasticizerGoogleDriveProcessor:
    """Main processor for superplasticizer papers from Google Drive"""

    def __init__(self, api_key: str, drive_folder_id: str):
        self.api_key = api_key
        self.drive_folder_id = drive_folder_id
        self.regex_extractor = SuperplasticizerRegexExtractor()
        self.llm_extractor = SuperplasticizerLLMExtractor(api_key)
        self.drive_service = None
        self.extracted_experiments = []

    def authenticate_drive(self):
        """Authenticate with Google Drive API"""
        SCOPES = ['https://www.googleapis.com/auth/drive.readonly']
        creds = None

        # Token file for stored credentials
        if os.path.exists('token.pickle'):
            with open('token.pickle', 'rb') as token:
                import pickle
                creds = pickle.load(token)

        # If no valid credentials, authenticate
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not os.path.exists('credentials.json'):
                    logger.error("credentials.json not found")
                    return False

                flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
                creds = flow.run_local_server(port=0)

            # Save credentials
            with open('token.pickle', 'wb') as token:
                import pickle
                pickle.dump(creds, token)

        self.drive_service = build('drive', 'v3', credentials=creds)
        logger.info("Google Drive authenticated successfully")
        return True

    def list_superplasticizer_papers(self) -> List[Dict[str, Any]]:
        """List papers from the specific Google Drive folder"""
        if not self.drive_service:
            logger.error("Drive service not authenticated")
            return []

        try:
            query = f"mimeType='application/pdf' and parents in '{self.drive_folder_id}'"

            results = self.drive_service.files().list(
                q=query,
                spaces='drive',
                fields='nextPageToken, files(id, name, size, modifiedTime)',
                pageSize=100
            ).execute()

            files = results.get('files', [])
            logger.info(f"Found {len(files)} PDF papers in superplasticizer folder")

            return files

        except Exception as e:
            logger.error(f"Error listing papers: {e}")
            return []

    def download_paper(self, file_id: str, filename: str) -> Optional[str]:
        """Download paper from Google Drive"""
        try:
            request = self.drive_service.files().get_media(fileId=file_id)

            # Create downloads directory
            downloads_dir = "downloaded_superplasticizer_papers"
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

    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract text from PDF file"""
        try:
            doc = fitz.open(pdf_path)
            text = ""
            for page in doc:
                text += page.get_text()
            doc.close()
            return text
        except Exception as e:
            logger.error(f"PDF extraction error for {pdf_path}: {e}")
            return ""

    def process_single_paper(self, pdf_path: str, paper_id: str) -> List[SuperplasticizerExperiment]:
        """Process a single superplasticizer paper"""
        logger.info(f"Processing superplasticizer paper: {paper_id}")

        text = self.extract_text_from_pdf(pdf_path)
        if not text:
            return []

        experiments = []

        # Try LLM extraction first
        llm_results = self.llm_extractor.extract_with_llm(text)
        for i, result in enumerate(llm_results):
            exp = self._convert_llm_to_experiment(result, paper_id, i)
            if exp:
                exp.extraction_method = "LLM"
                experiments.append(exp)

        # Fallback to regex if no LLM results
        if not experiments:
            regex_results = self.regex_extractor.extract_polymer_data(text)
            polymer_type = self.regex_extractor.identify_polymer_type(text)

            if regex_results or polymer_type:
                exp = self._create_experiment_from_regex(regex_results, polymer_type, paper_id)
                if exp:
                    exp.extraction_method = "Regex"
                    experiments.append(exp)

        # Validate results
        valid_experiments = []
        for exp in experiments:
            issues = validate_superplasticizer_experiment(exp)
            if len(issues) < 4:  # Allow some missing fields for superplasticizer data
                valid_experiments.append(exp)
                logger.info(f"Valid experiment: {exp.paper_title[:50]}...")
            else:
                logger.warning(f"Invalid experiment: {issues}")

        return valid_experiments

    def _convert_llm_to_experiment(self, result: Dict[str, Any], paper_id: str, exp_num: int) -> Optional[SuperplasticizerExperiment]:
        """Convert LLM result to SuperplasticizerExperiment"""
        try:
            molecular_structure = SuperplasticizerMolecularStructure(
                backbone_monomer=result.get('backbone_monomer'),
                side_chain_type=result.get('side_chain_type'),
                side_chain_length_P=result.get('side_chain_length')
            )

            properties = SuperplasticizerProperties(
                molecular_weight_Mw=result.get('molecular_weight_Mw'),
                synthesis_route=result.get('synthesis_route')
            )

            cement_system = CementSystemParameters(
                cement_matrix_type=result.get('cement_type'),
                polymer_dosage_bwoc=result.get('polymer_dosage'),
                water_cement_ratio=result.get('water_cement_ratio')
            )

            performance = PerformanceResults(
                slump_flow=result.get('slump_flow'),
                yield_stress=result.get('yield_stress')
            )

            return SuperplasticizerExperiment(
                paper_title=result.get('paper_title', f"{paper_id}_exp_{exp_num}"),
                molecular_structure=molecular_structure,
                properties=properties,
                cement_system=cement_system,
                performance=performance,
                extraction_confidence=0.8,
                saved_as=paper_id
            )

        except Exception as e:
            logger.error(f"Error converting LLM result: {e}")
            return None

    def _create_experiment_from_regex(self, regex_results: Dict[str, Any],
                                    polymer_type: Dict[str, str], paper_id: str) -> Optional[SuperplasticizerExperiment]:
        """Create experiment from regex results"""
        try:
            molecular_structure = SuperplasticizerMolecularStructure(
                backbone_monomer=polymer_type.get('backbone_monomer'),
                side_chain_type=polymer_type.get('side_chain_base'),
                side_chain_length_P=str(regex_results.get('side_chain_length', ''))
            )

            properties = SuperplasticizerProperties(
                molecular_weight_Mw=str(regex_results.get('molecular_weight', '')),
                synthesis_route=regex_results.get('synthesis_route')
            )

            cement_system = CementSystemParameters(
                polymer_dosage_bwoc=str(regex_results.get('polymer_dosage', '')),
                water_cement_ratio=str(regex_results.get('water_cement_ratio', ''))
            )

            performance = PerformanceResults(
                slump_flow=str(regex_results.get('slump_flow', '')),
                yield_stress=str(regex_results.get('yield_stress', ''))
            )

            return SuperplasticizerExperiment(
                paper_title=f"Extracted from {paper_id}",
                molecular_structure=molecular_structure,
                properties=properties,
                cement_system=cement_system,
                performance=performance,
                extraction_confidence=0.6,
                saved_as=paper_id
            )

        except Exception as e:
            logger.error(f"Error creating regex experiment: {e}")
            return None

    def process_all_papers(self, max_papers: int = 50) -> Dict[str, Any]:
        """Process all papers in the Google Drive folder"""
        if not self.authenticate_drive():
            return {"error": "Authentication failed"}

        papers = self.list_superplasticizer_papers()
        if not papers:
            return {"error": "No papers found"}

        papers = papers[:max_papers]
        logger.info(f"Processing {len(papers)} superplasticizer papers")

        stats = {
            "total_papers": len(papers),
            "successful_papers": 0,
            "failed_papers": 0,
            "total_experiments": 0
        }

        all_experiments = []

        for i, paper in enumerate(papers):
            try:
                local_path = self.download_paper(paper['id'], paper['name'])
                if not local_path:
                    stats["failed_papers"] += 1
                    continue

                experiments = self.process_single_paper(local_path, f"paper_{i+1:03d}")

                if experiments:
                    all_experiments.extend(experiments)
                    stats["total_experiments"] += len(experiments)
                    stats["successful_papers"] += 1
                else:
                    stats["failed_papers"] += 1

                # Small delay for API rate limiting
                import time
                time.sleep(1)

            except Exception as e:
                logger.error(f"Error processing {paper['name']}: {e}")
                stats["failed_papers"] += 1

        self.extracted_experiments = all_experiments
        logger.info(f"Processing complete: {stats}")
        return stats

    def save_to_excel(self, filename: str = "Extracted_Superplasticizer_Data.xlsx"):
        """Save extracted data to Excel format matching the original"""
        if not self.extracted_experiments:
            logger.warning("No experiments to save")
            return

        # Convert experiments to Excel rows
        excel_rows = []
        for exp in self.extracted_experiments:
            row = experiment_to_excel_row(exp)
            excel_rows.append(row)

        # Create DataFrame
        df = pd.DataFrame(excel_rows)

        # Save to Excel
        df.to_excel(filename, index=False)
        logger.info(f"Saved {len(excel_rows)} experiments to {filename}")

def main():
    """Main execution function"""
    # Configuration - Articles subfolder ID
    DRIVE_FOLDER_ID = "1EYZ7MA2GB533RpjUESCxqrW_17STDvRy"  # Articles subfolder with PDFs

    if not GOOGLE_API_KEY:
        logger.error("GOOGLE_API_KEY not found in environment variables")
        return

    processor = SuperplasticizerGoogleDriveProcessor(GOOGLE_API_KEY, DRIVE_FOLDER_ID)

    # Process papers
    stats = processor.process_all_papers(max_papers=5)  # Start with 5 papers for testing
    print(f"Processing stats: {stats}")

    # Save results
    processor.save_to_excel("Cement_Superplasticizer_Extracted_Data.xlsx")

if __name__ == "__main__":
    main()