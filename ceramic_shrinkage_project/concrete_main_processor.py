#!/usr/bin/env python3
"""
Concrete Processing Main Pipeline
Adapted from ceramic extraction system for concrete literature processing
with Google Drive integration and batch processing capabilities.
"""

import os
import sys
import json
import pandas as pd
from typing import List, Dict, Any
import logging
from pathlib import Path
import time
from datetime import datetime

# Google Drive integration (adapted from makale_isleme)
import io
from googleapiclient.discovery import build
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.http import MediaIoBaseDownload

from concrete_extractor import ConcreteDataProcessor
from concrete_data_schema import validate_concrete_experiment

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('concrete_main_processing.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class ConcreteGoogleDriveProcessor:
    """Main processor for concrete papers from Google Drive"""

    def __init__(self, api_key: str, drive_folder_id: str = None):
        self.api_key = api_key
        self.drive_folder_id = drive_folder_id
        self.concrete_processor = ConcreteDataProcessor(api_key)
        self.drive_service = None
        self.processed_papers = []
        self.total_experiments = []

        # Setup directories
        self.setup_directories()

    def setup_directories(self):
        """Create necessary directories for concrete processing"""
        self.output_dir = Path("output_concrete")
        self.papers_dir = Path("downloaded_concrete_papers")
        self.results_dir = Path("concrete_results")

        for directory in [self.output_dir, self.papers_dir, self.results_dir]:
            directory.mkdir(exist_ok=True)

        logger.info("Created directory structure for concrete processing")

    def authenticate_drive(self):
        """Authenticate with Google Drive API (adapted from makale_isleme)"""
        SCOPES = ['https://www.googleapis.com/auth/drive.readonly']
        creds = None

        # Token file for stored credentials
        token_file = 'token.pickle'
        if os.path.exists(token_file):
            with open(token_file, 'rb') as token:
                import pickle
                creds = pickle.load(token)

        # If no valid credentials, authenticate
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not os.path.exists('credentials.json'):
                    logger.error("credentials.json not found. Please download it from Google Cloud Console.")
                    return False

                flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
                creds = flow.run_local_server(port=0)

            # Save credentials for next run
            with open(token_file, 'wb') as token:
                import pickle
                pickle.dump(creds, token)

        self.drive_service = build('drive', 'v3', credentials=creds)
        logger.info("Successfully authenticated with Google Drive")
        return True

    def list_concrete_papers(self, folder_id: str = None) -> List[Dict[str, Any]]:
        """List PDF papers from Google Drive folder"""
        if not self.drive_service:
            logger.error("Drive service not authenticated")
            return []

        try:
            query = "mimeType='application/pdf'"
            if folder_id:
                query += f" and parents in '{folder_id}'"

            results = self.drive_service.files().list(
                q=query,
                spaces='drive',
                fields='nextPageToken, files(id, name, size, modifiedTime)',
                pageSize=1000
            ).execute()

            files = results.get('files', [])
            logger.info(f"Found {len(files)} PDF papers in Google Drive")

            # Filter for concrete-related papers (optional)
            concrete_keywords = [
                'concrete', 'cement', 'compressive', 'mix design',
                'w/c ratio', 'curing', 'strength', 'durability'
            ]

            concrete_papers = []
            for file in files:
                name_lower = file['name'].lower()
                if any(keyword in name_lower for keyword in concrete_keywords):
                    concrete_papers.append(file)

            logger.info(f"Identified {len(concrete_papers)} concrete-related papers")
            return concrete_papers

        except Exception as e:
            logger.error(f"Error listing papers: {e}")
            return []

    def download_paper(self, file_id: str, filename: str) -> str:
        """Download paper from Google Drive"""
        try:
            request = self.drive_service.files().get_media(fileId=file_id)
            file_path = self.papers_dir / filename

            with open(file_path, 'wb') as local_file:
                downloader = MediaIoBaseDownload(local_file, request)
                done = False
                while not done:
                    status, done = downloader.next_chunk()

            logger.info(f"Downloaded: {filename}")
            return str(file_path)

        except Exception as e:
            logger.error(f"Error downloading {filename}: {e}")
            return None

    def process_concrete_papers_batch(self, max_papers: int = 50) -> Dict[str, Any]:
        """Process multiple concrete papers in batch"""
        if not self.authenticate_drive():
            return {"error": "Authentication failed"}

        # Get list of papers
        papers = self.list_concrete_papers(self.drive_folder_id)
        if not papers:
            return {"error": "No papers found"}

        # Limit processing
        papers = papers[:max_papers]
        logger.info(f"Processing {len(papers)} concrete papers")

        processing_stats = {
            "total_papers": len(papers),
            "successful_papers": 0,
            "failed_papers": 0,
            "total_experiments": 0,
            "start_time": datetime.now().isoformat()
        }

        all_experiments = []

        for i, paper in enumerate(papers):
            logger.info(f"Processing paper {i+1}/{len(papers)}: {paper['name']}")

            try:
                # Download paper
                local_path = self.download_paper(paper['id'], paper['name'])
                if not local_path:
                    processing_stats["failed_papers"] += 1
                    continue

                # Process paper for concrete data
                experiments = self.concrete_processor.process_paper(
                    local_path,
                    f"concrete_paper_{i+1:03d}"
                )

                if experiments:
                    all_experiments.extend(experiments)
                    processing_stats["total_experiments"] += len(experiments)
                    processing_stats["successful_papers"] += 1
                    logger.info(f"Extracted {len(experiments)} experiments from {paper['name']}")
                else:
                    logger.warning(f"No experiments extracted from {paper['name']}")
                    processing_stats["failed_papers"] += 1

                # Save intermediate results every 10 papers
                if (i + 1) % 10 == 0:
                    self._save_intermediate_results(all_experiments, i + 1)

                # Rate limiting
                time.sleep(2)

            except Exception as e:
                logger.error(f"Error processing {paper['name']}: {e}")
                processing_stats["failed_papers"] += 1
                continue

        # Save final results
        self.total_experiments = all_experiments
        self._save_final_results(all_experiments, processing_stats)

        processing_stats["end_time"] = datetime.now().isoformat()
        return processing_stats

    def _save_intermediate_results(self, experiments: List, batch_num: int):
        """Save intermediate results during processing"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"concrete_intermediate_batch_{batch_num}_{timestamp}.json"

        data = []
        for exp in experiments:
            data.append(self._experiment_to_dict(exp))

        filepath = self.output_dir / filename
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)

        logger.info(f"Saved intermediate results: {filename}")

    def _save_final_results(self, experiments: List, stats: Dict[str, Any]):
        """Save final processing results"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Save complete JSON
        json_filename = f"concrete_experiments_complete_{timestamp}.json"
        data = []
        for exp in experiments:
            data.append(self._experiment_to_dict(exp))

        json_filepath = self.results_dir / json_filename
        with open(json_filepath, 'w') as f:
            json.dump({
                "metadata": stats,
                "experiments": data
            }, f, indent=2)

        # Save CSV for analysis
        csv_filename = f"concrete_experiments_{timestamp}.csv"
        csv_filepath = self.results_dir / csv_filename
        self._save_experiments_csv(experiments, str(csv_filepath))

        # Save processing statistics
        stats_filename = f"concrete_processing_stats_{timestamp}.json"
        stats_filepath = self.results_dir / stats_filename
        with open(stats_filepath, 'w') as f:
            json.dump(stats, f, indent=2)

        logger.info(f"Final results saved: {len(experiments)} experiments")
        logger.info(f"JSON: {json_filename}")
        logger.info(f"CSV: {csv_filename}")
        logger.info(f"Stats: {stats_filename}")

    def _experiment_to_dict(self, exp) -> Dict[str, Any]:
        """Convert experiment to dictionary (using schema function)"""
        from concrete_data_schema import experiment_to_dict
        return experiment_to_dict(exp)

    def _save_experiments_csv(self, experiments: List, filepath: str):
        """Save experiments to CSV format"""
        records = []
        for exp in experiments:
            record = {
                'exp_id': exp.exp_id,
                'source_paper': exp.source_paper,
                'extraction_method': exp.extraction_method,
                'confidence_score': exp.confidence_score,

                # Mix design components
                'cement_content_kg_m3': None,
                'water_content_kg_m3': None,
                'fine_aggregate_kg_m3': None,
                'coarse_aggregate_kg_m3': None,
                'water_cement_ratio': None,
                'slump_mm': None,
                'air_content_percent': None,

                # Curing conditions
                'curing_method': exp.curing_condition.method if exp.curing_condition else None,
                'curing_temperature_C': None,
                'curing_humidity_percent': None,
                'curing_duration_days': None,

                # Testing conditions
                'test_age_days': None,
                'specimen_size': None,
                'test_standard': None,

                # Mechanical properties
                'compressive_strength_MPa': None,
                'tensile_strength_MPa': None,
                'flexural_strength_MPa': None,
                'elastic_modulus_GPa': None,

                # Validation
                'validation_issues': 0
            }

            # Extract mix design values
            if exp.mix_design and exp.mix_design.components:
                for comp in exp.mix_design.components:
                    if comp.type == "cement" and comp.amount:
                        record['cement_content_kg_m3'] = comp.amount.get('value')
                    elif comp.type == "water" and comp.amount:
                        record['water_content_kg_m3'] = comp.amount.get('value')
                    elif comp.type == "fine_aggregate" and comp.amount:
                        record['fine_aggregate_kg_m3'] = comp.amount.get('value')
                    elif comp.type == "coarse_aggregate" and comp.amount:
                        record['coarse_aggregate_kg_m3'] = comp.amount.get('value')

                if exp.mix_design.water_cement_ratio:
                    record['water_cement_ratio'] = exp.mix_design.water_cement_ratio.get('value')
                if exp.mix_design.slump:
                    record['slump_mm'] = exp.mix_design.slump.get('value')
                if exp.mix_design.air_content:
                    record['air_content_percent'] = exp.mix_design.air_content.get('value')

            # Extract curing conditions
            if exp.curing_condition:
                if exp.curing_condition.temperature:
                    record['curing_temperature_C'] = exp.curing_condition.temperature.get('value')
                if exp.curing_condition.relative_humidity:
                    record['curing_humidity_percent'] = exp.curing_condition.relative_humidity.get('value')
                if exp.curing_condition.duration:
                    record['curing_duration_days'] = exp.curing_condition.duration.get('value')

            # Extract testing conditions
            if exp.testing_condition:
                if exp.testing_condition.age_at_test:
                    record['test_age_days'] = exp.testing_condition.age_at_test.get('value')
                record['specimen_size'] = exp.testing_condition.specimen_size
                record['test_standard'] = exp.testing_condition.test_standard

            # Extract mechanical properties
            if exp.mechanical_properties:
                if exp.mechanical_properties.compressive_strength:
                    record['compressive_strength_MPa'] = exp.mechanical_properties.compressive_strength.get('value')
                if exp.mechanical_properties.tensile_strength:
                    record['tensile_strength_MPa'] = exp.mechanical_properties.tensile_strength.get('value')
                if exp.mechanical_properties.flexural_strength:
                    record['flexural_strength_MPa'] = exp.mechanical_properties.flexural_strength.get('value')
                if exp.mechanical_properties.elastic_modulus:
                    modulus_val = exp.mechanical_properties.elastic_modulus.get('value')
                    modulus_unit = exp.mechanical_properties.elastic_modulus.get('unit', 'MPa')
                    if modulus_unit == 'MPa' and modulus_val:
                        record['elastic_modulus_GPa'] = modulus_val / 1000
                    elif modulus_unit == 'GPa':
                        record['elastic_modulus_GPa'] = modulus_val

            # Validation
            validation_issues = validate_concrete_experiment(exp)
            record['validation_issues'] = len(validation_issues)

            records.append(record)

        df = pd.DataFrame(records)
        df.to_csv(filepath, index=False)
        logger.info(f"Saved CSV with {len(records)} experiments to {filepath}")

    def generate_analysis_report(self) -> Dict[str, Any]:
        """Generate analysis report of extracted concrete data"""
        if not self.total_experiments:
            return {"error": "No experiments to analyze"}

        report = {
            "summary": {
                "total_experiments": len(self.total_experiments),
                "extraction_methods": {},
                "confidence_distribution": {}
            },
            "parameter_coverage": {},
            "data_quality": {},
            "potential_correlations": []
        }

        # Extraction method distribution
        methods = {}
        confidences = []
        for exp in self.total_experiments:
            methods[exp.extraction_method] = methods.get(exp.extraction_method, 0) + 1
            confidences.append(exp.confidence_score)

        report["summary"]["extraction_methods"] = methods
        if confidences:
            report["summary"]["confidence_distribution"] = {
                "mean": sum(confidences) / len(confidences),
                "min": min(confidences),
                "max": max(confidences)
            }

        # Parameter coverage analysis
        coverage = {
            "compressive_strength": 0,
            "water_cement_ratio": 0,
            "cement_content": 0,
            "curing_duration": 0,
            "test_age": 0
        }

        for exp in self.total_experiments:
            if exp.mechanical_properties and exp.mechanical_properties.compressive_strength:
                coverage["compressive_strength"] += 1

            if exp.mix_design and exp.mix_design.water_cement_ratio:
                coverage["water_cement_ratio"] += 1

            if exp.mix_design and exp.mix_design.components:
                for comp in exp.mix_design.components:
                    if comp.type == "cement":
                        coverage["cement_content"] += 1
                        break

            if exp.curing_condition and exp.curing_condition.duration:
                coverage["curing_duration"] += 1

            if exp.testing_condition and exp.testing_condition.age_at_test:
                coverage["test_age"] += 1

        report["parameter_coverage"] = coverage

        # Data quality assessment
        validation_issues = []
        for exp in self.total_experiments:
            issues = validate_concrete_experiment(exp)
            validation_issues.extend(issues)

        report["data_quality"] = {
            "total_validation_issues": len(validation_issues),
            "experiments_with_issues": sum(1 for exp in self.total_experiments
                                         if validate_concrete_experiment(exp)),
            "data_completeness_score": (len(self.total_experiments) - len(validation_issues)) / len(self.total_experiments)
        }

        logger.info("Generated analysis report")
        return report

def main():
    """Main execution function"""
    import argparse

    parser = argparse.ArgumentParser(description="Concrete Processing Data Extraction Pipeline")
    parser.add_argument('--max-papers', type=int, default=50, help='Maximum number of papers to process')
    parser.add_argument('--drive-folder-id', type=str, help='Google Drive folder ID containing concrete papers')
    parser.add_argument('--mode', choices=['process', 'analyze', 'test'], default='test',
                       help='Processing mode: process papers, analyze existing data, or test setup')

    args = parser.parse_args()

    # Check for API key
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        logger.error("GOOGLE_API_KEY not found in environment variables")
        sys.exit(1)

    processor = ConcreteGoogleDriveProcessor(api_key, args.drive_folder_id)

    if args.mode == 'test':
        logger.info("Testing concrete extraction setup...")
        if processor.authenticate_drive():
            logger.info("✓ Google Drive authentication successful")
        else:
            logger.error("✗ Google Drive authentication failed")
            sys.exit(1)

        logger.info("✓ Concrete extraction pipeline ready")
        logger.info("Use --mode process to start processing papers")

    elif args.mode == 'process':
        logger.info(f"Starting concrete paper processing (max {args.max_papers} papers)")
        stats = processor.process_concrete_papers_batch(args.max_papers)
        logger.info("Processing completed!")
        logger.info(f"Statistics: {json.dumps(stats, indent=2)}")

        # Generate analysis report
        report = processor.generate_analysis_report()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = f"concrete_analysis_report_{timestamp}.json"
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)
        logger.info(f"Analysis report saved: {report_file}")

    elif args.mode == 'analyze':
        # Load existing data and analyze
        logger.info("Analyzing existing concrete data...")
        # Implementation for analyzing existing results
        report = processor.generate_analysis_report()
        print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()