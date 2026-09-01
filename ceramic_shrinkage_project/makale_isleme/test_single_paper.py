#!/usr/bin/env python3
"""
Test extraction on a single paper to debug the LLM response issue
"""

import os
import io
import pickle
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

from correlation_extractor import ExperimentalDataExtractor

# Google Drive settings
SCOPES = ['https://www.googleapis.com/auth/drive.readonly']
FOLDER_ID = "1kmAV4a_M6CQ3UESpuhynFTma3CEOUdrG"

def get_drive_service():
    """Connect to Google Drive"""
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

def test_single_paper():
    """Test extraction on a single paper with detailed logging"""

    print("="*60)
    print("TESTING SINGLE PAPER EXTRACTION WITH DETAILED LOGGING")
    print("="*60)

    # Connect to Drive
    print("\nConnecting to Google Drive...")
    service = get_drive_service()

    # Get list of files
    results = service.files().list(
        q=f"'{FOLDER_ID}' in parents and trashed=false",
        pageSize=5,  # Just get first 5
        fields="files(id, name, mimeType)"
    ).execute()

    pdf_files = [f for f in results.get('files', []) if f['mimeType'] == 'application/pdf']

    if not pdf_files:
        print("No PDF files found!")
        return

    # Test with first PDF
    test_file = pdf_files[0]
    print(f"\n📄 Testing with: {test_file['name']}")
    print("-" * 40)

    # Download the file
    request = service.files().get_media(fileId=test_file['id'])
    file_content = io.BytesIO()
    downloader = MediaIoBaseDownload(file_content, request)

    done = False
    while not done:
        status, done = downloader.next_chunk()

    # Save temporarily
    temp_path = f"/tmp/test_{test_file['name']}"
    file_content.seek(0)
    with open(temp_path, 'wb') as f:
        f.write(file_content.read())

    # Initialize extractor
    extractor = ExperimentalDataExtractor()

    # Extract with detailed logging
    print("\n🔬 Starting extraction...")
    print("-" * 40)

    results = extractor.extract_from_pdf(temp_path)

    print("\n" + "="*60)
    print("EXTRACTION RESULTS")
    print("="*60)

    print(f"\n📊 Summary:")
    print(f"   File: {results['file_name']}")
    print(f"   Total experiments extracted: {results['total_experiments']}")
    print(f"   Extraction methods:")
    print(f"     - Pattern-based: {results['extraction_metadata']['pattern_based']}")
    print(f"     - Table-based: {results['extraction_metadata']['table_based']}")
    print(f"     - LLM-based: {results['extraction_metadata']['llm_based']}")

    if results['experiments']:
        print(f"\n📈 Experiments found:")
        for i, exp in enumerate(results['experiments'][:5], 1):  # Show first 5
            print(f"\n   Experiment {i}:")
            if exp.conditions.temperature:
                print(f"     Temperature: {exp.conditions.temperature}")
            if exp.conditions.soaking_time:
                print(f"     Time: {exp.conditions.soaking_time}")
            if exp.results.linear_shrinkage:
                print(f"     Shrinkage: {exp.results.linear_shrinkage}")
            if exp.results.final_density:
                print(f"     Density: {exp.results.final_density}")
            print(f"     Source: {exp.source_location}")
            print(f"     Confidence: {exp.confidence_score}")
    else:
        print("\n❌ No experiments extracted!")
        print("   Check the logs above to see what went wrong")

    # Clean up
    if os.path.exists(temp_path):
        os.remove(temp_path)

    print("\n" + "="*60)
    print("TEST COMPLETE")
    print("="*60)

    return results

if __name__ == "__main__":
    test_single_paper()