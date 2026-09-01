#!/usr/bin/env python3
"""
Main processing script for pure Python extraction from Google Drive papers
No LLM/AI - uses only pattern matching and parsing
"""

import os
import io
import json
import time
import pickle
import pandas as pd
import traceback
from typing import List, Dict, Any
from dataclasses import asdict

from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

from pure_python_extractor import PurePythonExtractor, Experiment

# Google Drive settings
SCOPES = ['https://www.googleapis.com/auth/drive.readonly']
FOLDER_ID = "1kmAV4a_M6CQ3UESpuhynFTma3CEOUdrG"

# Output settings
OUTPUT_FOLDER = "output_python"
os.makedirs(OUTPUT_FOLDER, exist_ok=True)
LOG_FILE = os.path.join(OUTPUT_FOLDER, "python_extraction.log")


def log_message(message: str):
    """Log message to both console and file"""
    print(message)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        f.write(f"[{timestamp}] {message}\n")


def get_drive_service():
    """Connect to Google Drive API"""
    creds = None

    # Look for credentials in parent directory
    cred_path = '../credentials.json'
    token_path = '../token.pickle'

    if not os.path.exists(cred_path):
        cred_path = 'credentials.json'
        token_path = 'token.pickle'

    if os.path.exists(token_path):
        with open(token_path, 'rb') as token:
            creds = pickle.load(token)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                cred_path, SCOPES)
            creds = flow.run_local_server(port=0)

        with open(token_path, 'wb') as token:
            pickle.dump(creds, token)

    return build('drive', 'v3', credentials=creds)


def get_files_from_folder(service, folder_id: str):
    """List all files in the specified folder"""
    results = service.files().list(
        q=f"'{folder_id}' in parents and trashed=false",
        pageSize=300,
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


def process_single_paper(pdf_content: io.BytesIO, file_name: str, extractor: PurePythonExtractor) -> Dict[str, Any]:
    """Process a single paper using pure Python extraction"""

    log_message(f"Processing: {file_name}")

    # Save PDF temporarily
    temp_pdf_path = f"/tmp/{file_name}"
    with open(temp_pdf_path, 'wb') as f:
        f.write(pdf_content.read())
    pdf_content.seek(0)

    # Extract experiments
    experiments = extractor.extract_from_pdf(temp_pdf_path)

    # Clean up
    if os.path.exists(temp_pdf_path):
        os.remove(temp_pdf_path)

    log_message(f"  Extracted {len(experiments)} experiments")

    # Show sample data
    if experiments:
        sample = experiments[0]
        log_message(f"  Sample: T={sample.temperature}°C, Shrinkage={sample.linear_shrinkage}%, Density={sample.density}%")

    return {
        'file_name': file_name,
        'total_experiments': len(experiments),
        'experiments': experiments
    }


def create_correlation_dataset(all_results: List[Dict[str, Any]]) -> pd.DataFrame:
    """Create unified dataset for correlation analysis"""

    correlation_data = []

    for paper_result in all_results:
        file_name = paper_result['file_name']
        experiments = paper_result['experiments']

        for exp in experiments:
            # Convert Experiment to dict row
            row = {
                'paper': file_name,
                'temperature_C': exp.temperature,
                'soaking_time_h': exp.time,
                'heating_rate_C_min': exp.heating_rate,
                'cooling_rate_C_min': exp.cooling_rate,
                'atmosphere': exp.atmosphere,
                'particle_size_um': exp.particle_size,
                'additives': exp.additives,
                'additive_amount_pct': exp.additive_amount,
                'linear_shrinkage_pct': exp.linear_shrinkage,
                'volumetric_shrinkage_pct': exp.volumetric_shrinkage,
                'final_density_pct': exp.density,
                'porosity_pct': exp.porosity,
                'grain_size_um': exp.grain_size,
                'strength_MPa': exp.strength,
                'hardness': exp.hardness,
                'confidence': exp.confidence,
                'source_context': exp.source_context[:100] if exp.source_context else None
            }

            correlation_data.append(row)

    return pd.DataFrame(correlation_data)


def analyze_correlations(df: pd.DataFrame) -> Dict[str, Any]:
    """Analyze correlations in the extracted data"""

    analysis = {
        'total_experiments': len(df),
        'papers_processed': df['paper'].nunique(),
        'correlations': {},
        'statistics': {}
    }

    # Calculate correlations for numeric columns
    numeric_cols = ['temperature_C', 'soaking_time_h', 'linear_shrinkage_pct',
                   'final_density_pct', 'grain_size_um', 'porosity_pct']

    for col in numeric_cols:
        if col in df.columns:
            non_null = df[col].notna().sum()
            if non_null > 0:
                analysis['statistics'][col] = {
                    'count': int(non_null),
                    'mean': float(df[col].mean()) if non_null > 0 else None,
                    'std': float(df[col].std()) if non_null > 1 else None,
                    'min': float(df[col].min()) if non_null > 0 else None,
                    'max': float(df[col].max()) if non_null > 0 else None
                }

    # Find correlations
    if 'temperature_C' in df.columns and 'linear_shrinkage_pct' in df.columns:
        temp_shrink = df[['temperature_C', 'linear_shrinkage_pct']].dropna()
        if len(temp_shrink) > 1:
            corr = temp_shrink.corr().iloc[0, 1]
            analysis['correlations']['temp_vs_shrinkage'] = {
                'coefficient': round(corr, 3),
                'data_points': len(temp_shrink),
                'interpretation': 'positive' if corr > 0 else 'negative'
            }

    if 'temperature_C' in df.columns and 'final_density_pct' in df.columns:
        temp_density = df[['temperature_C', 'final_density_pct']].dropna()
        if len(temp_density) > 1:
            corr = temp_density.corr().iloc[0, 1]
            analysis['correlations']['temp_vs_density'] = {
                'coefficient': round(corr, 3),
                'data_points': len(temp_density),
                'interpretation': 'positive' if corr > 0 else 'negative'
            }

    return analysis


def main():
    """Main processing function"""

    log_message("=" * 60)
    log_message("PURE PYTHON EXTRACTION SYSTEM")
    log_message("No LLM/AI - Pattern Matching Only")
    log_message("=" * 60)

    # Initialize extractor
    extractor = PurePythonExtractor()

    try:
        # Connect to Google Drive
        log_message("Connecting to Google Drive...")
        drive_service = get_drive_service()

        # Get files
        log_message(f"Fetching files from folder: {FOLDER_ID}")
        files = get_files_from_folder(drive_service, FOLDER_ID)

        pdf_files = [f for f in files if f['mimeType'] == 'application/pdf']
        log_message(f"Found {len(pdf_files)} PDF files")

        # Process each paper
        all_results = []
        success_count = 0
        error_count = 0
        total_experiments = 0

        for i, file_info in enumerate(pdf_files, 1):
            file_id = file_info['id']
            file_name = file_info['name']

            log_message(f"\n[{i}/{len(pdf_files)}] Processing: {file_name}")

            try:
                # Download PDF
                pdf_content = download_pdf(drive_service, file_id)

                # Extract data
                paper_results = process_single_paper(pdf_content, file_name, extractor)

                # Store results
                all_results.append(paper_results)
                success_count += 1
                total_experiments += paper_results['total_experiments']

                # Save intermediate results
                if success_count % 5 == 0:
                    intermediate_path = os.path.join(OUTPUT_FOLDER, f"intermediate_{success_count}.json")
                    with open(intermediate_path, 'w') as f:
                        # Convert Experiment objects to dicts for JSON
                        json_data = []
                        for result in all_results:
                            json_result = {
                                'file_name': result['file_name'],
                                'total_experiments': result['total_experiments'],
                                'experiments': [asdict(exp) for exp in result['experiments']]
                            }
                            json_data.append(json_result)
                        json.dump(json_data, f, indent=2)
                    log_message(f"  Saved intermediate results")

            except Exception as e:
                log_message(f"  ERROR: {e}")
                error_count += 1

            # Rate limiting
            time.sleep(0.5)

        # Create correlation dataset
        log_message("\n" + "=" * 60)
        log_message("Creating correlation dataset...")
        correlation_df = create_correlation_dataset(all_results)

        # Analyze correlations
        analysis = analyze_correlations(correlation_df)

        # Save results
        log_message("Saving final results...")

        # JSON results
        json_path = os.path.join(OUTPUT_FOLDER, "all_experiments.json")
        with open(json_path, 'w') as f:
            json_data = []
            for result in all_results:
                json_result = {
                    'file_name': result['file_name'],
                    'total_experiments': result['total_experiments'],
                    'experiments': [asdict(exp) for exp in result['experiments']]
                }
                json_data.append(json_result)
            json.dump(json_data, f, indent=2)
        log_message(f"  JSON: {json_path}")

        # CSV dataset
        csv_path = os.path.join(OUTPUT_FOLDER, "correlation_dataset.csv")
        correlation_df.to_csv(csv_path, index=False)
        log_message(f"  CSV: {csv_path}")

        # Excel with analysis
        excel_path = os.path.join(OUTPUT_FOLDER, "python_analysis.xlsx")
        with pd.ExcelWriter(excel_path) as writer:
            correlation_df.to_excel(writer, sheet_name='All Data', index=False)

            # Summary statistics
            summary_df = correlation_df.describe()
            summary_df.to_excel(writer, sheet_name='Statistics')

            # Papers summary
            papers_df = correlation_df.groupby('paper').agg({
                'temperature_C': 'count',
                'linear_shrinkage_pct': 'mean',
                'final_density_pct': 'mean'
            }).round(2)
            papers_df.columns = ['experiment_count', 'avg_shrinkage', 'avg_density']
            papers_df.to_excel(writer, sheet_name='Papers')

        log_message(f"  Excel: {excel_path}")

        # Analysis report
        report_path = os.path.join(OUTPUT_FOLDER, "analysis_report.json")
        with open(report_path, 'w') as f:
            json.dump(analysis, f, indent=2)
        log_message(f"  Report: {report_path}")

        # Final summary
        log_message("\n" + "=" * 60)
        log_message("EXTRACTION COMPLETE")
        log_message(f"Papers processed: {success_count}/{len(pdf_files)}")
        log_message(f"Total experiments: {total_experiments}")
        log_message(f"Errors: {error_count}")

        # Show correlations
        if analysis['correlations']:
            log_message("\nCorrelations found:")
            for name, corr in analysis['correlations'].items():
                log_message(f"  {name}: r={corr['coefficient']} ({corr['data_points']} points)")

        log_message(f"\nResults saved in: {OUTPUT_FOLDER}")
        log_message("=" * 60)

    except Exception as e:
        log_message(f"FATAL ERROR: {e}")
        log_message(traceback.format_exc())


if __name__ == "__main__":
    main()