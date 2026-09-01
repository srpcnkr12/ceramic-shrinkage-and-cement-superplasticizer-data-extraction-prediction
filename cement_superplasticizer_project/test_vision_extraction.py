#!/usr/bin/env python3
"""
Test vision extraction on existing downloaded paper
"""

import os
import json
import pandas as pd
import fitz
import requests
import base64
from dotenv import load_dotenv
import logging

load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def extract_page_as_image(pdf_path: str, page_num: int = 0) -> bytes:
    """Extract single page as high-res image"""
    doc = fitz.open(pdf_path)
    page = doc.load_page(page_num)

    # High resolution for better text recognition
    mat = fitz.Matrix(2.5, 2.5)
    pix = page.get_pixmap(matrix=mat)
    img_data = pix.tobytes("png")

    doc.close()
    return img_data

def analyze_superplasticizer_page(image_data: bytes) -> dict:
    """Analyze page with Gemini Vision API"""

    prompt = """
You are analyzing a scientific paper page about cement superplasticizers (PCE polymers).

EXTRACT ALL visible data from tables, charts, or text. Focus on these specific parameters:

1. **POLYMER STRUCTURE**:
   - Side chain length (P values like P=23, P=45)
   - Molecular weight (Mw, Mn in g/mol)
   - PDI values
   - Polymer type (MPEG, HPEG, IPEG, etc.)

2. **CEMENT SYSTEM**:
   - Polymer dosage (% bwoc - by weight of cement)
   - Water/cement ratio (w/c)
   - Cement type

3. **PERFORMANCE**:
   - Slump flow (mm)
   - Yield stress (Pa)
   - Compressive strength (MPa)
   - Workability data

Return structured JSON:
{
  "extracted_data": {
    "polymer_dosage": ["0.12% bwoc"],
    "water_cement_ratio": ["0.4"],
    "slump_flow": ["220 mm"],
    "polymer_type": "MPEG-PCE",
    "molecular_weight": ["27400 g/mol"]
  },
  "tables_detected": true/false,
  "data_quality": "high/medium/low"
}

Extract EVERY numerical value with units!
"""

    try:
        image_b64 = base64.b64encode(image_data).decode('utf-8')

        url = f"https://generativelanguage.googleapis.com/v1/models/gemini-2.5-flash:generateContent?key={GOOGLE_API_KEY}"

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
                "maxOutputTokens": 2048,
            }
        }

        response = requests.post(url, headers={'Content-Type': 'application/json'}, json=payload, timeout=30)

        if response.status_code == 200:
            result = response.json()
            if 'candidates' in result:
                text_response = result['candidates'][0]['content']['parts'][0]['text']

                # Clean and parse JSON
                text_response = text_response.replace('```json', '').replace('```', '').strip()

                try:
                    return json.loads(text_response)
                except json.JSONDecodeError:
                    return {"raw_response": text_response, "parse_error": True}

        return {"error": f"API error: {response.status_code}", "response": response.text}

    except Exception as e:
        return {"error": str(e)}

def main():
    """Test with existing PDF"""
    pdf_path = "downloaded_superplasticizer_papers/25-1-s2.0-S0008884620316239-main.pdf"

    if not os.path.exists(pdf_path):
        print(f"PDF not found: {pdf_path}")
        return

    print(f"Testing vision extraction on: {pdf_path}")

    # Test first 3 pages
    results = {}

    for page_num in range(3):
        print(f"\nAnalyzing page {page_num + 1}...")

        try:
            # Extract page image
            img_data = extract_page_as_image(pdf_path, page_num)
            print(f"Extracted page {page_num + 1} as image ({len(img_data)} bytes)")

            # Analyze with vision API
            analysis = analyze_superplasticizer_page(img_data)
            results[f"page_{page_num + 1}"] = analysis

            print(f"Analysis result: {analysis.get('data_quality', 'unknown')} quality")

            # Show extracted data if successful
            if 'extracted_data' in analysis:
                extracted = analysis['extracted_data']
                print("Extracted parameters:")
                for key, value in extracted.items():
                    if value:
                        print(f"  {key}: {value}")

        except Exception as e:
            print(f"Error analyzing page {page_num + 1}: {e}")
            results[f"page_{page_num + 1}"] = {"error": str(e)}

    # Save results
    with open("vision_test_results.json", 'w') as f:
        json.dump(results, f, indent=2)

    print(f"\nResults saved to vision_test_results.json")

    # Summary
    successful_pages = sum(1 for r in results.values() if 'extracted_data' in r)
    print(f"\nSummary: {successful_pages}/3 pages successfully analyzed")

if __name__ == "__main__":
    main()