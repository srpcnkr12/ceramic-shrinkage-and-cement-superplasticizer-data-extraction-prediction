#!/usr/bin/env python3
"""
Simple CV+OCR Test - Quick validation of the approach
"""

import cv2
import numpy as np
import os
from typing import Dict, Any

class SimpleCVTest:
    """Simple test of computer vision approach"""

    def __init__(self):
        self.debug_dir = "simple_cv_test"
        if not os.path.exists(self.debug_dir):
            os.makedirs(self.debug_dir)

    def test_image(self, image_path: str) -> Dict[str, Any]:
        """Test basic CV operations on an image"""

        print(f"Testing: {os.path.basename(image_path)}")

        # Load image
        image = cv2.imread(image_path)
        if image is None:
            return {"error": "Could not load image"}

        results = {
            'image_path': image_path,
            'image_size': image.shape,
            'tests': {}
        }

        # Test 1: Convert to grayscale and enhance
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Save original and processed
        base_name = os.path.splitext(os.path.basename(image_path))[0]
        cv2.imwrite(f"{self.debug_dir}/{base_name}_01_original.png", image)
        cv2.imwrite(f"{self.debug_dir}/{base_name}_02_grayscale.png", gray)

        # Test 2: Edge detection
        edges = cv2.Canny(gray, 50, 150, apertureSize=3)
        cv2.imwrite(f"{self.debug_dir}/{base_name}_03_edges.png", edges)

        # Count edge pixels
        edge_pixels = np.sum(edges > 0)
        results['tests']['edge_detection'] = {
            'edge_pixels': int(edge_pixels),
            'edge_percentage': float(edge_pixels / (edges.shape[0] * edges.shape[1]) * 100)
        }

        # Test 3: Line detection (Hough)
        lines = cv2.HoughLines(edges, 1, np.pi/180, threshold=50)

        if lines is not None:
            results['tests']['line_detection'] = {
                'lines_found': len(lines),
                'horizontal_lines': 0,
                'vertical_lines': 0
            }

            # Classify lines
            for line in lines:
                rho, theta = line[0]
                if abs(theta - np.pi/2) < 0.2:  # Horizontal
                    results['tests']['line_detection']['horizontal_lines'] += 1
                elif abs(theta) < 0.2 or abs(theta - np.pi) < 0.2:  # Vertical
                    results['tests']['line_detection']['vertical_lines'] += 1

            # Draw lines for visualization
            line_img = image.copy()
            for line in lines[:10]:  # Draw first 10 lines
                rho, theta = line[0]
                a = np.cos(theta)
                b = np.sin(theta)
                x0 = a * rho
                y0 = b * rho
                x1 = int(x0 + 1000 * (-b))
                y1 = int(y0 + 1000 * (a))
                x2 = int(x0 - 1000 * (-b))
                y2 = int(y0 - 1000 * (a))
                cv2.line(line_img, (x1, y1), (x2, y2), (0, 255, 0), 2)

            cv2.imwrite(f"{self.debug_dir}/{base_name}_04_lines.png", line_img)
        else:
            results['tests']['line_detection'] = {'lines_found': 0}

        # Test 4: Contour detection
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        # Filter contours by size
        significant_contours = [c for c in contours if cv2.contourArea(c) > 50]

        results['tests']['contour_detection'] = {
            'total_contours': len(contours),
            'significant_contours': len(significant_contours)
        }

        # Draw contours
        contour_img = image.copy()
        cv2.drawContours(contour_img, significant_contours, -1, (0, 255, 0), 2)
        cv2.imwrite(f"{self.debug_dir}/{base_name}_05_contours.png", contour_img)

        # Test 5: Color analysis
        # Convert to HSV for better color analysis
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

        # Simple color detection (looking for non-white/black regions)
        # Create mask for colored areas
        lower_bound = np.array([0, 30, 30])  # Exclude very dark colors
        upper_bound = np.array([180, 255, 255])
        colored_mask = cv2.inRange(hsv, lower_bound, upper_bound)

        # Also exclude very bright areas (potential background)
        gray_thresh = cv2.threshold(gray, 240, 255, cv2.THRESH_BINARY)[1]
        colored_mask = cv2.bitwise_and(colored_mask, cv2.bitwise_not(gray_thresh))

        colored_pixels = np.sum(colored_mask > 0)
        results['tests']['color_analysis'] = {
            'colored_pixels': int(colored_pixels),
            'colored_percentage': float(colored_pixels / (colored_mask.shape[0] * colored_mask.shape[1]) * 100)
        }

        cv2.imwrite(f"{self.debug_dir}/{base_name}_06_colored_areas.png", colored_mask)

        # Overall assessment
        has_lines = results['tests']['line_detection']['lines_found'] > 5
        has_structure = results['tests']['contour_detection']['significant_contours'] > 3
        has_data = results['tests']['color_analysis']['colored_percentage'] > 5

        results['assessment'] = {
            'likely_graph': has_lines and has_structure,
            'has_potential_data': has_data,
            'complexity_score': (
                min(results['tests']['line_detection']['lines_found'], 20) +
                min(results['tests']['contour_detection']['significant_contours'], 10) +
                min(results['tests']['color_analysis']['colored_percentage'], 30)
            )
        }

        return results

def main():
    """Test simple CV approach on extracted figures"""

    tester = SimpleCVTest()

    test_dir = "extracted_figures_for_graph2table"

    if not os.path.exists(test_dir):
        print(f"Test directory not found: {test_dir}")
        print("Run extract_figures_for_graph2table.py first!")
        return

    # Get test images
    image_files = [f for f in os.listdir(test_dir)
                  if f.lower().endswith(('.png', '.jpg', '.jpeg'))]

    if not image_files:
        print("No test images found!")
        return

    print(f"🔍 Testing simple CV approach on {len(image_files)} images...")

    results = []
    promising_images = []

    for i, image_file in enumerate(image_files[:8]):  # Test first 8
        image_path = os.path.join(test_dir, image_file)

        print(f"\\n{'='*50}")
        print(f"Test {i+1}: {image_file}")
        print(f"{'='*50}")

        result = tester.test_image(image_path)
        results.append(result)

        if 'assessment' in result:
            assessment = result['assessment']
            print(f"  Likely graph: {assessment['likely_graph']}")
            print(f"  Has data: {assessment['has_potential_data']}")
            print(f"  Complexity: {assessment['complexity_score']:.1f}")

            if assessment['likely_graph'] and assessment['complexity_score'] > 20:
                promising_images.append(image_file)
                print(f"  🎯 PROMISING for full extraction!")

            # Show key metrics
            tests = result['tests']
            print(f"  Lines found: {tests['line_detection']['lines_found']}")
            print(f"  Contours: {tests['contour_detection']['significant_contours']}")
            print(f"  Colored area: {tests['color_analysis']['colored_percentage']:.1f}%")
        else:
            print(f"  ❌ Processing failed")

    # Summary
    print(f"\\n{'='*60}")
    print(f"SIMPLE CV TEST SUMMARY")
    print(f"{'='*60}")
    print(f"Images tested: {len(results)}")
    print(f"Promising candidates: {len(promising_images)}")

    if promising_images:
        print(f"\\n🎯 BEST CANDIDATES FOR FULL CV+OCR:")
        for img in promising_images:
            print(f"  • {img}")

        print(f"\\n💡 NEXT STEPS:")
        print(f"  1. Focus full pipeline on these {len(promising_images)} images")
        print(f"  2. Fine-tune OCR for axis label extraction")
        print(f"  3. Implement data point extraction for each type")
    else:
        print(f"\\n⚠️  No clearly promising candidates found")
        print(f"   May need to adjust detection thresholds or try different images")

    print(f"\\n📁 Debug images saved in: {tester.debug_dir}/")
    print(f"   Check these to understand what CV is detecting")

    import json
    with open(f"{tester.debug_dir}/cv_test_results.json", 'w') as f:
        json.dump(results, f, indent=2)

if __name__ == "__main__":
    main()