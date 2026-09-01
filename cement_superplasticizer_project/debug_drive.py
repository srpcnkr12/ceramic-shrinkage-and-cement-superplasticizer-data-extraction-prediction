#!/usr/bin/env python3
"""
Debug Google Drive folder contents
"""

import os
import pickle
from googleapiclient.discovery import build
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

def debug_drive_folder():
    """Debug the Google Drive folder"""
    FOLDER_ID = "1idYY552Zyn8KMXESqZhQCpWsE9Zwo1bY"

    # Load credentials
    with open('token.pickle', 'rb') as token:
        creds = pickle.load(token)

    service = build('drive', 'v3', credentials=creds)

    print(f"Checking folder: {FOLDER_ID}")

    # List all files in folder (not just PDFs)
    try:
        results = service.files().list(
            q=f"parents in '{FOLDER_ID}'",
            fields='nextPageToken, files(id, name, mimeType, size)',
            pageSize=50
        ).execute()

        files = results.get('files', [])
        print(f"Found {len(files)} total files:")

        for file in files:
            print(f"- {file['name']} ({file['mimeType']})")

        # Check for PDFs specifically
        pdf_files = [f for f in files if f['mimeType'] == 'application/pdf']
        print(f"\nPDF files: {len(pdf_files)}")

        # Check for folders
        folders = [f for f in files if f['mimeType'] == 'application/vnd.google-apps.folder']
        print(f"Subfolders: {len(folders)}")

        if folders:
            print("Subfolders found:")
            for folder in folders:
                print(f"- {folder['name']} (ID: {folder['id']})")

                # List contents of subfolder
                subfolder_results = service.files().list(
                    q=f"parents in '{folder['id']}'",
                    fields='files(id, name, mimeType)',
                    pageSize=20
                ).execute()

                subfolder_files = subfolder_results.get('files', [])
                print(f"  Contents: {len(subfolder_files)} files")

                pdf_in_subfolder = [f for f in subfolder_files if f['mimeType'] == 'application/pdf']
                print(f"  PDFs: {len(pdf_in_subfolder)}")

                if pdf_in_subfolder:
                    print("  PDF files in subfolder:")
                    for pdf in pdf_in_subfolder[:5]:  # Show first 5
                        print(f"    - {pdf['name']}")

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    debug_drive_folder()