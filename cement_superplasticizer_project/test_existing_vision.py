#!/usr/bin/env python3
"""
Test existing vision extraction system
"""

import sys
import os
sys.path.append('./makale_isleme')

from vision_extraction import extract_images_from_pdf, analyze_image_with_gemini

def test_vision():
    """Test vision extraction on existing PDF"""
    pdf_path = "downloaded_superplasticizer_papers/25-1-s2.0-S0008884620316239-main.pdf"

    print(f"Testing vision extraction with existing system...")
    print(f"PDF: {pdf_path}")

    # Extract images
    images = extract_images_from_pdf(pdf_path)
    print(f"Found {len(images)} images")

    if images:
        # Test first image
        first_image = images[0]
        print(f"\nTesting first image from page {first_image['page_num']}")
        print(f"Image size: {first_image['width']}x{first_image['height']}")

        # Analyze with vision
        context = "Superplasticizer research paper"
        result = analyze_image_with_gemini(first_image['image_data'], context)

        print(f"\nVision analysis result:")
        print(result)

        return result
    else:
        print("No suitable images found")
        return None

if __name__ == "__main__":
    test_vision()