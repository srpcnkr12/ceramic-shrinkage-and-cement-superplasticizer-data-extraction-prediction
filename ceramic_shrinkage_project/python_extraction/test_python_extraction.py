#!/usr/bin/env python3
"""
Test the pure Python extraction on a single paper
"""

import os
import io
import pickle
import json
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

from pure_python_extractor import PurePythonExtractor

# Google Drive settings
SCOPES = ['https://www.googleapis.com/auth/drive.readonly']
FOLDER_ID = "1kmAV4a_M6CQ3UESpuhynFTma3CEOUdrG"


def get_drive_service():
    """Connect to Google Drive"""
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


def test_single_paper():
    """Test extraction on a single paper"""

    print("=" * 60)
    print("TESTING PURE PYTHON EXTRACTION (NO LLM)")
    print("=" * 60)

    # Connect to Drive
    print("\nConnecting to Google Drive...")
    service = get_drive_service()

    # Get first PDF
    results = service.files().list(
        q=f"'{FOLDER_ID}' in parents and trashed=false",
        pageSize=1,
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
    extractor = PurePythonExtractor()

    # Extract
    print("\n🔬 Extracting experiments...")
    print("-" * 40)

    experiments = extractor.extract_from_pdf(temp_path)

    print("\n" + "=" * 60)
    print("EXTRACTION RESULTS")
    print("=" * 60)

    print(f"\n📊 Summary:")
    print(f"   File: {test_file['name']}")
    print(f"   Total experiments extracted: {len(experiments)}")

    if experiments:
        print(f"\n📈 Sample experiments (first 5):")
        for i, exp in enumerate(experiments[:5], 1):
            print(f"\n   Experiment {i}:")
            if exp.temperature:
                print(f"     Temperature: {exp.temperature}°C")
            if exp.time:
                print(f"     Time: {exp.time} {exp.time_unit}")
            if exp.linear_shrinkage:
                print(f"     Shrinkage: {exp.linear_shrinkage}%")
            if exp.density:
                print(f"     Density: {exp.density}%")
            if exp.grain_size:
                print(f"     Grain size: {exp.grain_size} {exp.grain_size_unit}")
            if exp.additives:
                print(f"     Additives: {exp.additives} ({exp.additive_amount}%)")
            print(f"     Confidence: {exp.confidence:.2f}")

        # Save to files
        extractor.save_to_csv(experiments, "test_output.csv")
        extractor.save_to_json(experiments, "test_output.json")

        print(f"\n💾 Results saved to:")
        print(f"   - test_output.csv")
        print(f"   - test_output.json")

        # Check for correlations
        temp_shrink_pairs = [(e.temperature, e.linear_shrinkage)
                           for e in experiments
                           if e.temperature and e.linear_shrinkage]

        if len(temp_shrink_pairs) >= 2:
            print(f"\n🔍 Found {len(temp_shrink_pairs)} temperature-shrinkage pairs")
            print("   Sample pairs:")
            for temp, shrink in temp_shrink_pairs[:3]:
                print(f"     {temp}°C → {shrink}%")

    else:
        print("\n❌ No experiments extracted!")
        print("   The paper may not contain clear experimental data")
        print("   or the patterns need adjustment")

    # Clean up
    if os.path.exists(temp_path):
        os.remove(temp_path)

    print("\n" + "=" * 60)
    print("TEST COMPLETE")
    print("=" * 60)

    return experiments


if __name__ == "__main__":
    test_single_paper()