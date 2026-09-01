#!/usr/bin/env python3
"""
Download all 50 cement superplasticizer papers from Google Drive
Complete the paper collection for comprehensive extraction
"""

import os
import json
import requests
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from googleapiclient.http import MediaIoBaseDownload
import io
from typing import List, Dict, Any

class CompletePaperDownloader:
    """Download all remaining papers from Google Drive"""

    def __init__(self):
        self.papers_dir = "downloaded_superplasticizer_papers"
        self.api_key = os.environ.get("GOOGLE_API_KEY", "")

        # Google Drive folder ID for cement superplasticizer papers
        self.folder_id = "1EYZ7MA2GB533RpjUESCxqrW_17STDvRy"

        # Ensure output directory exists
        if not os.path.exists(self.papers_dir):
            os.makedirs(self.papers_dir)

    def get_existing_papers(self) -> List[str]:
        """Get list of already downloaded papers"""

        existing = []
        if os.path.exists(self.papers_dir):
            for file in os.listdir(self.papers_dir):
                if file.endswith('.pdf'):
                    existing.append(file)

        print(f"📚 Already downloaded: {len(existing)} papers")
        for paper in existing:
            print(f"  • {paper}")

        return existing

    def list_all_papers_in_drive(self) -> List[Dict[str, str]]:
        """List all papers in the Google Drive folder"""

        try:
            # Build the service
            service = build('drive', 'v3', developerKey=self.api_key)

            # Query files in the folder
            query = f"'{self.folder_id}' in parents and mimeType='application/pdf'"

            results = service.files().list(
                q=query,
                fields="files(id, name, size, createdTime)",
                pageSize=100  # Get up to 100 files
            ).execute()

            files = results.get('files', [])

            print(f"📊 Found {len(files)} PDF files in Google Drive folder")

            return files

        except Exception as e:
            print(f"❌ Error accessing Google Drive: {e}")
            return []

    def download_paper(self, file_info: Dict[str, str]) -> bool:
        """Download a single paper from Google Drive"""

        file_id = file_info['id']
        file_name = file_info['name']
        file_path = os.path.join(self.papers_dir, file_name)

        # Skip if already exists
        if os.path.exists(file_path):
            print(f"  ⏭️  {file_name} already exists")
            return True

        try:
            # Build the service
            service = build('drive', 'v3', developerKey=self.api_key)

            # Create a request to download the file
            request = service.files().get_media(fileId=file_id)

            # Download the file
            fh = io.FileIO(file_path, 'wb')
            downloader = MediaIoBaseDownload(fh, request)

            done = False
            print(f"  📥 Downloading: {file_name}")

            while done is False:
                status, done = downloader.next_chunk()
                if status:
                    progress = int(status.progress() * 100)
                    print(f"    Progress: {progress}%", end='\\r')

            print(f"    ✅ Downloaded: {file_name}")
            return True

        except Exception as e:
            print(f"    ❌ Error downloading {file_name}: {e}")
            return False

    def download_all_missing_papers(self) -> Dict[str, Any]:
        """Download all papers that are not yet downloaded"""

        print(f"🚀 DOWNLOADING ALL CEMENT SUPERPLASTICIZER PAPERS")
        print(f"=" * 60)

        # Get existing papers
        existing_papers = self.get_existing_papers()
        existing_names = set(existing_papers)

        # Get all papers in Drive
        all_papers = self.list_all_papers_in_drive()

        if not all_papers:
            return {
                'success': False,
                'error': 'Could not access Google Drive folder',
                'downloaded': 0,
                'total_available': 0
            }

        # Filter papers that need to be downloaded
        papers_to_download = []
        for paper in all_papers:
            if paper['name'] not in existing_names:
                papers_to_download.append(paper)

        print(f"\\n📋 Download Plan:")
        print(f"  Total papers in Drive: {len(all_papers)}")
        print(f"  Already downloaded: {len(existing_papers)}")
        print(f"  Need to download: {len(papers_to_download)}")

        if not papers_to_download:
            print(f"\\n✅ All papers already downloaded!")
            return {
                'success': True,
                'downloaded': 0,
                'total_available': len(all_papers),
                'all_papers_present': True
            }

        # Download missing papers
        print(f"\\n📥 Starting downloads...")
        downloaded_count = 0
        failed_downloads = []

        for i, paper in enumerate(papers_to_download, 1):
            print(f"\\nDownload {i}/{len(papers_to_download)}:")

            if self.download_paper(paper):
                downloaded_count += 1
            else:
                failed_downloads.append(paper['name'])

        # Summary
        print(f"\\n📊 DOWNLOAD SUMMARY:")
        print(f"=" * 40)
        print(f"Successfully downloaded: {downloaded_count}")
        print(f"Failed downloads: {len(failed_downloads)}")
        print(f"Total papers now: {len(existing_papers) + downloaded_count}")

        if failed_downloads:
            print(f"\\n❌ Failed to download:")
            for name in failed_downloads:
                print(f"  • {name}")

        return {
            'success': downloaded_count > 0 or len(papers_to_download) == 0,
            'downloaded': downloaded_count,
            'total_available': len(all_papers),
            'failed': failed_downloads,
            'final_count': len(existing_papers) + downloaded_count
        }

    def verify_paper_collection(self) -> Dict[str, Any]:
        """Verify we have a good collection of papers for extraction"""

        papers = self.get_existing_papers()

        verification = {
            'total_papers': len(papers),
            'target_papers': 50,
            'collection_complete': len(papers) >= 45,  # Allow some flexibility
            'papers_list': papers,
            'size_analysis': {}
        }

        # Analyze file sizes
        total_size = 0
        size_distribution = {'small': 0, 'medium': 0, 'large': 0}

        for paper in papers:
            paper_path = os.path.join(self.papers_dir, paper)
            if os.path.exists(paper_path):
                size_mb = os.path.getsize(paper_path) / (1024 * 1024)
                total_size += size_mb

                if size_mb < 1:
                    size_distribution['small'] += 1
                elif size_mb < 5:
                    size_distribution['medium'] += 1
                else:
                    size_distribution['large'] += 1

        verification['size_analysis'] = {
            'total_size_mb': round(total_size, 1),
            'average_size_mb': round(total_size / len(papers), 1) if papers else 0,
            'size_distribution': size_distribution
        }

        return verification

def main():
    """Download all papers and prepare for comprehensive extraction"""

    downloader = CompletePaperDownloader()

    print(f"📚 CEMENT SUPERPLASTICIZER PAPER COLLECTION")
    print(f"=" * 60)

    # Download all missing papers
    download_result = downloader.download_all_missing_papers()

    if download_result['success']:
        print(f"\\n✅ Download completed successfully!")

        # Verify collection
        verification = downloader.verify_paper_collection()

        print(f"\\n📊 COLLECTION VERIFICATION:")
        print(f"=" * 40)
        print(f"Total papers: {verification['total_papers']}")
        print(f"Target papers: {verification['target_papers']}")
        print(f"Collection complete: {verification['collection_complete']}")

        size_info = verification['size_analysis']
        print(f"\\nFile size analysis:")
        print(f"  Total size: {size_info['total_size_mb']} MB")
        print(f"  Average size: {size_info['average_size_mb']} MB")
        print(f"  Size distribution:")
        print(f"    Small (<1MB): {size_info['size_distribution']['small']}")
        print(f"    Medium (1-5MB): {size_info['size_distribution']['medium']}")
        print(f"    Large (>5MB): {size_info['size_distribution']['large']}")

        if verification['collection_complete']:
            print(f"\\n🎯 READY FOR COMPREHENSIVE EXTRACTION!")
            print(f"   We have {verification['total_papers']} papers")
            print(f"   This is sufficient for comprehensive analysis")
        else:
            print(f"\\n⚠️  Partial collection ({verification['total_papers']}/{verification['target_papers']})")
            print(f"   Can proceed with available papers")

        # Save collection info
        with open(f"{downloader.papers_dir}/collection_info.json", 'w') as f:
            json.dump({
                'download_result': download_result,
                'verification': verification,
                'ready_for_extraction': True
            }, f, indent=2)

        print(f"\\n📄 Collection info saved: {downloader.papers_dir}/collection_info.json")

    else:
        print(f"\\n❌ Download failed!")
        if 'error' in download_result:
            print(f"Error: {download_result['error']}")

if __name__ == "__main__":
    main()