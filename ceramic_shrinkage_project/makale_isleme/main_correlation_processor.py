#!/usr/bin/env python3
"""
Main processing script for extracting RAW experimental data from Google Drive papers
Extracts data points only - no correlation analysis (that's for your future AI)
No RAG - processes complete documents to preserve experimental relationships
"""

import os
import io
import json
import time
import pickle
import pandas as pd
import traceback
from typing import List, Dict, Any

from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

from correlation_extractor import ExperimentalDataExtractor, Experiment
from vision_extraction import process_pdf_with_vision

# Google Drive settings
SCOPES = ['https://www.googleapis.com/auth/drive.readonly']
FOLDER_ID = "1kmAV4a_M6CQ3UESpuhynFTma3CEOUdrG"

# Output settings
OUTPUT_FOLDER = "output_correlation"
os.makedirs(OUTPUT_FOLDER, exist_ok=True)
LOG_FILE = os.path.join(OUTPUT_FOLDER, "correlation_extraction.log")


def log_message(message: str):
    """Log message to both console and file"""
    print(message)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        f.write(f"[{timestamp}] {message}\n")


def get_drive_service():
    """Connect to Google Drive API"""
    creds = None

    if os.path.exists('token.pickle'):
        with open('token.pickle', 'rb') as token:
            creds = pickle.load(token)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)

        with open('token.pickle', 'wb') as token:
            pickle.dump(creds, token)

    return build('drive', 'v3', credentials=creds)


def get_files_from_folder(service, folder_id: str):
    """List all files in the specified folder"""
    results = service.files().list(
        q=f"'{folder_id}' in parents and trashed=false",
        pageSize=300,  # Process all files
        fields="files(id, name, mimeType)"
    ).execute()

    return results.get('files', [])


def download_pdf(service, file_id: str) -> io.BytesIO:
    """Download PDF file from Google Drive"""
    request = service.files().get_media(fileId=file_id)
    file_content = io.BytesIO()
    downloader = MediaIoBaseDownload(file_content, request)

    done = False
    while not done:
        status, done = downloader.next_chunk()

    file_content.seek(0)
    return file_content


def process_single_paper(pdf_content: io.BytesIO, file_name: str, extractor: ExperimentalDataExtractor) -> Dict[str, Any]:
    """
    Process a single paper to extract raw experimental data (no analysis)
    """
    log_message(f"Processing: {file_name}")

    # Save PDF temporarily for processing
    temp_pdf_path = f"/tmp/{file_name}"
    with open(temp_pdf_path, 'wb') as f:
        f.write(pdf_content.read())
    pdf_content.seek(0)

    # Extract experiments with correlations preserved
    extraction_results = extractor.extract_from_pdf(temp_pdf_path)

    # Optional: Extract additional data from images/graphs
    try:
        # Get text for context
        with open(temp_pdf_path, 'rb') as f:
            text_content = extractor._extract_full_text(temp_pdf_path)

        vision_data = process_pdf_with_vision(pdf_content, text_content, file_name)
        extraction_results['vision_data'] = vision_data
        log_message(f"  Vision extraction: {len(vision_data)} visual elements analyzed")
    except Exception as e:
        log_message(f"  Vision extraction failed: {e}")
        extraction_results['vision_data'] = []

    # Clean up temp file
    if os.path.exists(temp_pdf_path):
        os.remove(temp_pdf_path)

    log_message(f"  Extracted {extraction_results['total_experiments']} experiments")
    log_message(f"  Methods: Pattern={extraction_results['extraction_metadata']['pattern_based']}, "
                f"Table={extraction_results['extraction_metadata']['table_based']}, "
                f"LLM={extraction_results['extraction_metadata']['llm_based']}")

    return extraction_results


def create_correlation_dataset(all_results: List[Dict[str, Any]]) -> pd.DataFrame:
    """
    Create a unified dataset for correlation analysis from all papers
    """
    correlation_data = []

    def get_value(attr):
        """Helper to extract value from either dict or direct value"""
        if attr is None:
            return None
        if isinstance(attr, dict):
            return attr.get('value')
        return attr  # Return as-is if it's already a simple value

    for paper_result in all_results:
        file_name = paper_result['file_name']
        experiments = paper_result['experiments']

        for exp in experiments:
            # Convert Experiment objects to dict rows
            row = {
                'paper': file_name,
                'exp_id': exp.exp_id,
                'temperature_C': get_value(exp.conditions.temperature),
                'soaking_time_h': get_value(exp.conditions.soaking_time),
                'heating_rate_C_min': get_value(exp.conditions.heating_rate),
                'cooling_rate_C_min': get_value(exp.conditions.cooling_rate),
                'atmosphere': exp.conditions.atmosphere,
                'particle_size_um': get_value(exp.conditions.particle_size),
                'green_density_pct': get_value(exp.conditions.green_density),
                'linear_shrinkage_pct': get_value(exp.results.linear_shrinkage),
                'volumetric_shrinkage_pct': get_value(exp.results.volumetric_shrinkage),
                'final_density_pct': get_value(exp.results.final_density),
                'grain_size_um': get_value(exp.results.grain_size),
                'porosity_pct': get_value(exp.results.porosity),
                'flexural_strength_MPa': get_value(exp.results.flexural_strength),
                'hardness': get_value(exp.results.hardness),
                'confidence': exp.confidence_score,
                'source': exp.source_location
            }

            # Add additive information
            if exp.conditions.additives:
                # Handle both string and dict formats for additives
                if isinstance(exp.conditions.additives, list):
                    additives_parts = []
                    for add in exp.conditions.additives:
                        if isinstance(add, dict):
                            name = add.get('name', '')
                            amount = add.get('amount', '')
                            unit = add.get('unit', '')
                            additives_parts.append(f"{name} {amount}{unit}")
                        elif isinstance(add, str):
                            additives_parts.append(add)
                    row['additives'] = ', '.join(additives_parts)
                elif isinstance(exp.conditions.additives, str):
                    row['additives'] = exp.conditions.additives
                else:
                    row['additives'] = str(exp.conditions.additives)

            correlation_data.append(row)

    return pd.DataFrame(correlation_data)


def generate_correlation_report(df: pd.DataFrame, output_path: str):
    """
    Generate a summary report of correlations found in the data
    """
    report = {
        'total_papers': df['paper'].nunique(),
        'total_experiments': len(df),
        'parameters_coverage': {},
        'key_correlations': []
    }

    # Check data coverage for each parameter
    for col in df.columns:
        if col not in ['paper', 'exp_id', 'source', 'confidence']:
            non_null_count = df[col].notna().sum()
            report['parameters_coverage'][col] = {
                'count': int(non_null_count),
                'percentage': round(100 * non_null_count / len(df), 1)
            }

    # Find potential correlations (simple example)
    if 'temperature_C' in df.columns and 'linear_shrinkage_pct' in df.columns:
        temp_shrink_df = df[['temperature_C', 'linear_shrinkage_pct']].dropna()
        if len(temp_shrink_df) > 1:
            correlation = temp_shrink_df.corr().iloc[0, 1]
            report['key_correlations'].append({
                'parameters': 'temperature vs linear_shrinkage',
                'correlation_coefficient': round(correlation, 3),
                'data_points': len(temp_shrink_df)
            })

    # Save report
    with open(output_path, 'w') as f:
        json.dump(report, f, indent=2)

    return report


def main():
    """Main processing function"""
    log_message("=" * 60)
    log_message("Starting Experimental Data Extraction System")
    log_message("Extracting RAW DATA only - No correlation analysis")
    log_message("No RAG - Processing complete documents")
    log_message("=" * 60)

    # Initialize extractor
    extractor = ExperimentalDataExtractor()

    try:
        # Connect to Google Drive
        log_message("Connecting to Google Drive...")
        drive_service = get_drive_service()

        # Get files from folder
        log_message(f"Fetching files from folder: {FOLDER_ID}")
        files = get_files_from_folder(drive_service, FOLDER_ID)

        pdf_files = [f for f in files if f['mimeType'] == 'application/pdf']
        log_message(f"Found {len(pdf_files)} PDF files to process")

        # Process each paper
        all_results = []
        success_count = 0
        error_count = 0

        for i, file_info in enumerate(pdf_files, 1):
            file_id = file_info['id']
            file_name = file_info['name']

            log_message(f"\n[{i}/{len(pdf_files)}] Processing: {file_name}")

            try:
                # Download PDF
                pdf_content = download_pdf(drive_service, file_id)

                # Extract correlated experiments
                paper_results = process_single_paper(pdf_content, file_name, extractor)

                # Store results
                all_results.append(paper_results)
                success_count += 1

                # Save intermediate results every 10 papers
                if success_count % 10 == 0:
                    intermediate_path = os.path.join(OUTPUT_FOLDER, f"intermediate_{success_count}.json")
                    with open(intermediate_path, 'w') as f:
                        json.dump(all_results, f, indent=2, default=str)
                    log_message(f"Intermediate results saved: {intermediate_path}")

            except Exception as e:
                log_message(f"  ERROR: {e}")
                log_message(traceback.format_exc())
                error_count += 1

            # Rate limiting
            time.sleep(1)

        # Create correlation dataset
        log_message("\n" + "=" * 60)
        log_message("Creating correlation dataset...")
        correlation_df = create_correlation_dataset(all_results)

        # Save results
        log_message("Saving results...")

        # Save complete JSON results
        json_path = os.path.join(OUTPUT_FOLDER, "all_experiments.json")
        with open(json_path, 'w') as f:
            # Convert Experiment objects to dicts for JSON serialization
            serializable_results = []
            for result in all_results:
                serializable_result = result.copy()
                serializable_result['experiments'] = [
                    {
                        'exp_id': exp.exp_id,
                        'conditions': vars(exp.conditions),
                        'results': vars(exp.results),
                        'source_location': exp.source_location,
                        'confidence_score': exp.confidence_score
                    }
                    for exp in result['experiments']
                ]
                serializable_results.append(serializable_result)
            json.dump(serializable_results, f, indent=2, default=str)
        log_message(f"  JSON results: {json_path}")

        # Save correlation CSV
        csv_path = os.path.join(OUTPUT_FOLDER, "correlation_dataset.csv")
        correlation_df.to_csv(csv_path, index=False)
        log_message(f"  Correlation CSV: {csv_path}")

        # Save Excel with multiple sheets
        excel_path = os.path.join(OUTPUT_FOLDER, "correlation_analysis.xlsx")
        with pd.ExcelWriter(excel_path) as writer:
            # Main data
            correlation_df.to_excel(writer, sheet_name='All Experiments', index=False)

            # Summary statistics
            summary_df = correlation_df.describe()
            summary_df.to_excel(writer, sheet_name='Statistics')

            # Papers summary
            papers_summary = correlation_df.groupby('paper').agg({
                'exp_id': 'count',
                'temperature_C': 'mean',
                'linear_shrinkage_pct': 'mean',
                'final_density_pct': 'mean'
            }).round(2)
            papers_summary.columns = ['experiment_count', 'avg_temperature', 'avg_shrinkage', 'avg_density']
            papers_summary.to_excel(writer, sheet_name='Papers Summary')

        log_message(f"  Excel analysis: {excel_path}")

        # Generate correlation report
        report_path = os.path.join(OUTPUT_FOLDER, "correlation_report.json")
        report = generate_correlation_report(correlation_df, report_path)
        log_message(f"  Correlation report: {report_path}")

        # Final summary
        log_message("\n" + "=" * 60)
        log_message("EXTRACTION COMPLETE")
        log_message(f"Papers processed: {success_count}/{len(pdf_files)}")
        log_message(f"Total experiments extracted: {len(correlation_df)}")
        log_message(f"Errors: {error_count}")

        # Show parameter coverage
        log_message("\nParameter Coverage:")
        for param, coverage in report['parameters_coverage'].items():
            if coverage['percentage'] > 0:
                log_message(f"  {param}: {coverage['count']} values ({coverage['percentage']}%)")

        log_message("\nOutput files saved in: " + OUTPUT_FOLDER)
        log_message("=" * 60)

    except Exception as e:
        log_message(f"FATAL ERROR: {e}")
        log_message(traceback.format_exc())


if __name__ == "__main__":
    main()