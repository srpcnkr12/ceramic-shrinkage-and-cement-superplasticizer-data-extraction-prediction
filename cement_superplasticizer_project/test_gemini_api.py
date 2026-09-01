#!/usr/bin/env python3
"""
Test current Gemini API with simple text request
"""

import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

def test_basic_gemini():
    """Test basic Gemini API call"""
    url = f"https://generativelanguage.googleapis.com/v1/models/gemini-2.5-flash:generateContent?key={GOOGLE_API_KEY}"

    payload = {
        "contents": [{
            "parts": [{
                "text": "Extract polymer data from this text: 'MPEG-PCE with P=23 side chains, dosage 0.12% bwoc, w/c=0.4, slump flow 220mm'. Return JSON format."
            }]
        }],
        "generationConfig": {
            "temperature": 0.1,
            "maxOutputTokens": 512
        }
    }

    try:
        response = requests.post(url, headers={'Content-Type': 'application/json'}, json=payload, timeout=30)

        print(f"Status: {response.status_code}")
        print(f"Response: {response.text[:500]}...")

        if response.status_code == 200:
            result = response.json()
            if 'candidates' in result:
                text_response = result['candidates'][0]['content']['parts'][0]['text']
                print(f"Generated text: {text_response}")
                return True

        return False

    except Exception as e:
        print(f"Error: {e}")
        return False

def test_vision_api():
    """Test vision API with simple image"""
    import base64

    # Create a simple test image (1x1 pixel PNG)
    test_image_data = base64.b64encode(b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\x0f\x00\x00\x01\x00\x01\x00\x18\xdd\x8d\xb4\x00\x00\x00\x00IEND\xaeB`\x82').decode()

    url = f"https://generativelanguage.googleapis.com/v1/models/gemini-2.5-flash:generateContent?key={GOOGLE_API_KEY}"

    payload = {
        "contents": [{
            "parts": [
                {"text": "What do you see in this image?"},
                {
                    "inline_data": {
                        "mime_type": "image/png",
                        "data": test_image_data
                    }
                }
            ]
        }]
    }

    try:
        response = requests.post(url, headers={'Content-Type': 'application/json'}, json=payload, timeout=30)

        print(f"\nVision API Status: {response.status_code}")
        print(f"Vision Response: {response.text[:500]}...")

        if response.status_code == 200:
            result = response.json()
            if 'candidates' in result:
                text_response = result['candidates'][0]['content']['parts'][0]['text']
                print(f"Vision result: {text_response}")
                return True

        return False

    except Exception as e:
        print(f"Vision API Error: {e}")
        return False

if __name__ == "__main__":
    print("Testing Gemini 2.5-flash API...")

    print("1. Basic text API:")
    text_success = test_basic_gemini()

    print("\n2. Vision API:")
    vision_success = test_vision_api()

    print(f"\nResults:")
    print(f"Text API: {'✅ Working' if text_success else '❌ Failed'}")
    print(f"Vision API: {'✅ Working' if vision_success else '❌ Failed'}")