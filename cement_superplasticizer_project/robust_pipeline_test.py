#!/usr/bin/env python3
"""
Robust Pipeline Test with Adaptive Parameter Tuning
Focus on making axis detection more reliable
"""

import cv2
import numpy as np
import os
import json
from typing import List, Dict, Any, Tuple, Optional

class RobustPipelineTest:
    """Robust pipeline with adaptive parameters"""

    def __init__(self):
        self.debug_dir = "robust_pipeline_debug"
        self.output_dir = "robust_extraction_results"

        for dir_name in [self.debug_dir, self.output_dir]:
            if not os.path.exists(dir_name):
                os.makedirs(dir_name)

    def process_image_robustly(self, image_path: str) -> Dict[str, Any]:
        """Process image with robust, adaptive approach"""

        print(f"\n🔧 ROBUST PROCESSING: {os.path.basename(image_path)}")
        print("="*60)

        # Load image
        image = cv2.imread(image_path)
        if image is None:
            return {"error": "Could not load image"}

        base_name = os.path.splitext(os.path.basename(image_path))[0]

        results = {
            'image_path': image_path,
            'base_name': base_name,
            'image_size': image.shape,
            'processing_results': {}
        }

        # Step 1: Multiple preprocessing approaches
        print("  🔍 Step 1: Testing multiple preprocessing approaches...")
        preprocessing_results = self._test_multiple_preprocessing(image, base_name)
        results['preprocessing_results'] = preprocessing_results

        # Step 2: Adaptive axis detection with multiple methods
        print("  📐 Step 2: Adaptive axis detection...")
        best_preprocessing = self._select_best_preprocessing(preprocessing_results)
        axis_results = self._adaptive_axis_detection(image, best_preprocessing, base_name)
        results['axis_detection_results'] = axis_results

        # Step 3: Simple data extraction (if axes found)
        if axis_results['best_method']['axes_detected']:
            print("  📊 Step 3: Simple data extraction...")
            data_results = self._simple_data_extraction(image, best_preprocessing, axis_results, base_name)
            results['data_extraction_results'] = data_results

            # Step 4: Generate CSV output
            print("  📄 Step 4: Generate output...")
            csv_results = self._generate_simple_csv(data_results, base_name)
            results['csv_results'] = csv_results
        else:
            print("  ⚠️  Skipping data extraction - no reliable axes found")

        return results

    def _test_multiple_preprocessing(self, image: np.ndarray, base_name: str) -> Dict[str, Any]:
        """Test different preprocessing approaches"""

        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Method 1: Basic preprocessing
        basic = cv2.GaussianBlur(gray, (3, 3), 0)
        cv2.imwrite(f"{self.debug_dir}/{base_name}_prep_basic.png", basic)

        # Method 2: Enhanced contrast
        enhanced = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8)).apply(gray)
        cv2.imwrite(f"{self.debug_dir}/{base_name}_prep_enhanced.png", enhanced)

        # Method 3: Bilateral filter (preserves edges)
        bilateral = cv2.bilateralFilter(gray, 9, 75, 75)
        cv2.imwrite(f"{self.debug_dir}/{base_name}_prep_bilateral.png", bilateral)

        # Method 4: Morphological operations
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
        morph = cv2.morphologyEx(enhanced, cv2.MORPH_CLOSE, kernel)
        cv2.imwrite(f"{self.debug_dir}/{base_name}_prep_morph.png", morph)

        return {
            'basic': basic,
            'enhanced': enhanced,
            'bilateral': bilateral,
            'morphological': morph
        }

    def _select_best_preprocessing(self, preprocessing_results: Dict) -> np.ndarray:
        """Select best preprocessing based on edge quality"""

        best_method = 'enhanced'  # Default
        best_score = 0

        for method, processed_img in preprocessing_results.items():
            # Test edge quality
            edges = cv2.Canny(processed_img, 50, 150)
            edge_density = np.sum(edges > 0) / (edges.shape[0] * edges.shape[1])

            # Score based on edge density (not too sparse, not too dense)
            if 0.02 < edge_density < 0.15:  # Good range
                score = 1.0 - abs(edge_density - 0.08)  # Target around 8%
            else:
                score = 0.1

            if score > best_score:
                best_score = score
                best_method = method

        print(f"    Selected preprocessing: {best_method} (score: {best_score:.3f})")
        return preprocessing_results[best_method]

    def _adaptive_axis_detection(self, original_img: np.ndarray,
                                processed_img: np.ndarray, base_name: str) -> Dict[str, Any]:
        """Try multiple axis detection approaches"""

        methods_tested = {}

        # Method 1: Conservative Canny + Hough
        method1_result = self._detect_axes_method1(processed_img, base_name)
        methods_tested['conservative_hough'] = method1_result

        # Method 2: Aggressive Canny + Hough
        method2_result = self._detect_axes_method2(processed_img, base_name)
        methods_tested['aggressive_hough'] = method2_result

        # Method 3: Contour-based detection
        method3_result = self._detect_axes_method3(processed_img, base_name)
        methods_tested['contour_based'] = method3_result

        # Method 4: Template matching for common axis patterns
        method4_result = self._detect_axes_method4(processed_img, base_name)
        methods_tested['template_based'] = method4_result

        # Select best method
        best_method = self._select_best_axis_method(methods_tested, base_name)

        return {
            'methods_tested': methods_tested,
            'best_method': best_method
        }

    def _detect_axes_method1(self, image: np.ndarray, base_name: str) -> Dict:
        """Conservative Canny + Hough approach"""

        edges = cv2.Canny(image, 30, 100, apertureSize=3)
        lines = cv2.HoughLines(edges, 1, np.pi/180, threshold=100)

        return self._analyze_hough_lines(lines, image.shape, 'method1_conservative')

    def _detect_axes_method2(self, image: np.ndarray, base_name: str) -> Dict:
        """Aggressive Canny + Hough approach"""

        edges = cv2.Canny(image, 20, 80, apertureSize=3)
        lines = cv2.HoughLines(edges, 1, np.pi/180, threshold=50)

        return self._analyze_hough_lines(lines, image.shape, 'method2_aggressive')

    def _detect_axes_method3(self, image: np.ndarray, base_name: str) -> Dict:
        """Contour-based axis detection"""

        # Binary threshold
        _, binary = cv2.threshold(image, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

        # Find contours
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        # Look for long, straight contours
        horizontal_lines = []
        vertical_lines = []

        height, width = image.shape

        for contour in contours:
            # Fit line to contour
            if len(contour) > 20:
                [vx, vy, x, y] = cv2.fitLine(contour, cv2.DIST_L2, 0, 0.01, 0.01)

                # Calculate line properties
                angle = np.arctan2(vy, vx) * 180 / np.pi

                # Check if it's horizontal or vertical
                if abs(angle) < 15 or abs(abs(angle) - 180) < 15:  # Horizontal
                    rect = cv2.boundingRect(contour)
                    if rect[2] > width * 0.3:  # Significant width
                        horizontal_lines.append({'y': y, 'length': rect[2], 'contour': contour})

                elif 75 < abs(angle) < 105:  # Vertical
                    rect = cv2.boundingRect(contour)
                    if rect[3] > height * 0.3:  # Significant height
                        vertical_lines.append({'x': x, 'length': rect[3], 'contour': contour})

        axes_detected = len(horizontal_lines) > 0 and len(vertical_lines) > 0

        return {
            'method': 'contour_based',
            'axes_detected': axes_detected,
            'horizontal_candidates': len(horizontal_lines),
            'vertical_candidates': len(vertical_lines),
            'confidence': 0.7 if axes_detected else 0.2
        }

    def _detect_axes_method4(self, image: np.ndarray, base_name: str) -> Dict:
        """Template-based detection for common axis patterns"""

        height, width = image.shape

        # Look for strong horizontal lines in bottom 40% of image
        bottom_region = image[int(height * 0.6):, :]
        horizontal_profile = np.mean(bottom_region, axis=1)

        # Find strong horizontal features (low pixel values = dark lines)
        horizontal_candidates = []
        threshold = np.mean(horizontal_profile) - np.std(horizontal_profile)

        for i, value in enumerate(horizontal_profile):
            if value < threshold:
                actual_y = int(height * 0.6) + i
                horizontal_candidates.append(actual_y)

        # Look for strong vertical lines in left 40% of image
        left_region = image[:, :int(width * 0.4)]
        vertical_profile = np.mean(left_region, axis=0)

        vertical_candidates = []
        threshold = np.mean(vertical_profile) - np.std(vertical_profile)

        for i, value in enumerate(vertical_profile):
            if value < threshold:
                vertical_candidates.append(i)

        # Cluster nearby candidates
        h_clusters = self._cluster_nearby_values(horizontal_candidates, 10)
        v_clusters = self._cluster_nearby_values(vertical_candidates, 10)

        axes_detected = len(h_clusters) > 0 and len(v_clusters) > 0

        return {
            'method': 'template_based',
            'axes_detected': axes_detected,
            'horizontal_candidates': len(h_clusters),
            'vertical_candidates': len(v_clusters),
            'confidence': 0.6 if axes_detected else 0.1,
            'h_positions': h_clusters[:3],  # Top 3
            'v_positions': v_clusters[:3]
        }

    def _analyze_hough_lines(self, lines: np.ndarray, image_shape: Tuple, method_name: str) -> Dict:
        """Analyze Hough lines for axis detection"""

        if lines is None:
            return {
                'method': method_name,
                'axes_detected': False,
                'horizontal_candidates': 0,
                'vertical_candidates': 0,
                'confidence': 0.0
            }

        height, width = image_shape
        horizontal_lines = []
        vertical_lines = []

        for line in lines:
            rho, theta = line[0]

            # Classify lines
            if abs(theta - np.pi/2) < 0.2:  # Horizontal (theta ≈ π/2)
                # Check if line is in reasonable position for x-axis
                y = rho / np.sin(theta) if np.sin(theta) != 0 else height
                if height * 0.5 < y < height * 0.95:
                    horizontal_lines.append({'rho': rho, 'theta': theta, 'y': y})

            elif abs(theta) < 0.2 or abs(theta - np.pi) < 0.2:  # Vertical (theta ≈ 0 or π)
                # Check if line is in reasonable position for y-axis
                x = rho / np.cos(theta) if np.cos(theta) != 0 else width
                if width * 0.05 < x < width * 0.4:
                    vertical_lines.append({'rho': rho, 'theta': theta, 'x': x})

        axes_detected = len(horizontal_lines) > 0 and len(vertical_lines) > 0
        confidence = min(1.0, (len(horizontal_lines) + len(vertical_lines)) / 10.0) if axes_detected else 0.1

        return {
            'method': method_name,
            'axes_detected': axes_detected,
            'horizontal_candidates': len(horizontal_lines),
            'vertical_candidates': len(vertical_lines),
            'confidence': confidence,
            'h_lines': horizontal_lines[:3],  # Keep top 3
            'v_lines': vertical_lines[:3]
        }

    def _cluster_nearby_values(self, values: List, threshold: int) -> List:
        """Cluster nearby values and return cluster centers"""

        if not values:
            return []

        values = sorted(values)
        clusters = []
        current_cluster = [values[0]]

        for value in values[1:]:
            if value - current_cluster[-1] <= threshold:
                current_cluster.append(value)
            else:
                clusters.append(int(np.mean(current_cluster)))
                current_cluster = [value]

        clusters.append(int(np.mean(current_cluster)))
        return clusters

    def _select_best_axis_method(self, methods_tested: Dict, base_name: str) -> Dict:
        """Select the best axis detection method"""

        best_method = None
        best_score = 0

        for method_name, result in methods_tested.items():
            # Score based on detection success and confidence
            if result['axes_detected']:
                score = result['confidence'] * (1 + 0.1 * (result['horizontal_candidates'] + result['vertical_candidates']))
            else:
                score = 0

            print(f"    {method_name}: detected={result['axes_detected']}, confidence={result.get('confidence', 0):.2f}, score={score:.3f}")

            if score > best_score:
                best_score = score
                best_method = result

        if best_method is None:
            # No method succeeded, return the most promising one
            best_method = max(methods_tested.values(), key=lambda x: x.get('confidence', 0))
            best_method['axes_detected'] = False

        print(f"    🎯 Selected method: {best_method['method']}")
        return best_method

    def _simple_data_extraction(self, original_img: np.ndarray, processed_img: np.ndarray,
                               axis_results: Dict, base_name: str) -> Dict:
        """Simple data point extraction"""

        # Get the best axis detection result
        best_result = axis_results['best_method']

        if not best_result['axes_detected']:
            return {'data_points': [], 'method': 'none'}

        # Define a simple plot region based on image dimensions
        height, width = processed_img.shape

        # Conservative plot region estimate
        plot_region = {
            'left': int(width * 0.15),
            'right': int(width * 0.9),
            'top': int(height * 0.1),
            'bottom': int(height * 0.8)
        }

        # Extract data points using contour detection in plot region
        plot_img = processed_img[plot_region['top']:plot_region['bottom'],
                                plot_region['left']:plot_region['right']]

        # Edge detection on plot region
        edges = cv2.Canny(plot_img, 30, 100)

        # Find contours
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        data_points = []
        for contour in contours:
            if cv2.contourArea(contour) > 5:  # Filter noise
                for point in contour[::2]:  # Sample every 2nd point
                    x, y = point[0]
                    # Convert to absolute coordinates
                    abs_x = plot_region['left'] + x
                    abs_y = plot_region['top'] + y
                    data_points.append({'x': abs_x, 'y': abs_y})

        # Create debug visualization
        debug_img = cv2.cvtColor(processed_img, cv2.COLOR_GRAY2BGR)
        cv2.rectangle(debug_img,
                     (plot_region['left'], plot_region['top']),
                     (plot_region['right'], plot_region['bottom']),
                     (0, 255, 0), 2)

        for point in data_points[::10]:  # Show every 10th point
            cv2.circle(debug_img, (point['x'], point['y']), 1, (0, 0, 255), -1)

        cv2.imwrite(f"{self.debug_dir}/{base_name}_data_extraction.png", debug_img)

        print(f"    📊 Extracted {len(data_points)} data points")

        return {
            'data_points': data_points,
            'method': 'contour_in_plot_region',
            'plot_region': plot_region
        }

    def _generate_simple_csv(self, data_results: Dict, base_name: str) -> Dict:
        """Generate simple CSV output"""

        if not data_results['data_points']:
            return {'csv_generated': False, 'reason': 'no_data_points'}

        import csv

        csv_filename = f"{self.output_dir}/{base_name}_simple_extracted.csv"

        with open(csv_filename, 'w', newline='') as csvfile:
            fieldnames = ['Point_ID', 'Pixel_X', 'Pixel_Y', 'Relative_X', 'Relative_Y']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

            writer.writeheader()

            plot_region = data_results['plot_region']
            plot_width = plot_region['right'] - plot_region['left']
            plot_height = plot_region['bottom'] - plot_region['top']

            for i, point in enumerate(data_results['data_points']):
                # Calculate relative coordinates (0-1 within plot region)
                rel_x = (point['x'] - plot_region['left']) / plot_width
                rel_y = (point['y'] - plot_region['top']) / plot_height

                writer.writerow({
                    'Point_ID': i,
                    'Pixel_X': point['x'],
                    'Pixel_Y': point['y'],
                    'Relative_X': round(rel_x, 4),
                    'Relative_Y': round(rel_y, 4)
                })

        print(f"    📄 CSV saved: {csv_filename}")

        return {
            'csv_generated': True,
            'csv_filename': csv_filename,
            'points_written': len(data_results['data_points'])
        }

def main():
    """Test robust pipeline"""

    tester = RobustPipelineTest()

    # Test the best candidate
    test_image = "extracted_figures_for_graph2table/23-ng2013_page1_fig2.jpeg"

    if not os.path.exists(test_image):
        print(f"Test image not found: {test_image}")

        # Find any available image
        test_dir = "extracted_figures_for_graph2table"
        if os.path.exists(test_dir):
            images = [f for f in os.listdir(test_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
            if images:
                test_image = os.path.join(test_dir, images[0])
                print(f"Using: {images[0]}")
            else:
                print("No test images found!")
                return
        else:
            print("Test directory not found!")
            return

    # Process the image
    results = tester.process_image_robustly(test_image)

    # Display summary
    print(f"\\n📊 ROBUST PIPELINE SUMMARY")
    print(f"={'='*50}")

    if 'axis_detection_results' in results:
        best_method = results['axis_detection_results']['best_method']
        print(f"Best axis detection: {best_method['method']}")
        print(f"Axes detected: {best_method['axes_detected']}")
        print(f"Confidence: {best_method.get('confidence', 0):.2f}")

    if 'data_extraction_results' in results:
        data_results = results['data_extraction_results']
        print(f"Data points extracted: {len(data_results['data_points'])}")

    if 'csv_results' in results:
        csv_results = results['csv_results']
        if csv_results['csv_generated']:
            print(f"✅ CSV file created: {csv_results['csv_filename']}")
        else:
            print(f"❌ CSV generation failed: {csv_results['reason']}")

    # Save complete results
    with open(f"{tester.output_dir}/robust_pipeline_results.json", 'w') as f:
        json.dump(results, f, indent=2, default=str)

    print(f"\\n📁 Debug images: {tester.debug_dir}/")
    print(f"📄 Results: {tester.output_dir}/")
    print(f"\\n🎯 Robust pipeline test completed!")

if __name__ == "__main__":
    main()