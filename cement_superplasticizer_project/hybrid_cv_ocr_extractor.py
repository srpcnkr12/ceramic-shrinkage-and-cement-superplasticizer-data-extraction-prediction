#!/usr/bin/env python3
"""
Hybrid CV+OCR Pipeline for Visual Data Extraction
Based on PDF recommendations - completely free and autonomous
"""

import cv2
import numpy as np
import pytesseract
import json
import os
from typing import List, Dict, Any, Tuple, Optional
from PIL import Image, ImageEnhance
import matplotlib.pyplot as plt
import pandas as pd
import re
from scipy import stats
from sklearn.cluster import KMeans

class HybridCVOCRExtractor:
    """Complete CV+OCR pipeline for extracting data from scientific graphs"""

    def __init__(self):
        self.debug_mode = True  # Save intermediate images for debugging
        self.debug_dir = "cv_ocr_debug"

        # OCR configurations
        self.ocr_config = {
            'default': '--oem 3 --psm 6 -c tessedit_char_whitelist=0123456789.-',
            'numbers_only': '--oem 3 --psm 8 -c tessedit_char_whitelist=0123456789.-',
            'text': '--oem 3 --psm 6'
        }

        if self.debug_mode and not os.path.exists(self.debug_dir):
            os.makedirs(self.debug_dir)

    def process_image(self, image_path: str) -> Dict[str, Any]:
        """Main pipeline: process single graph image"""

        print(f"\n🔍 Processing: {os.path.basename(image_path)}")

        # Load image
        image = cv2.imread(image_path)
        if image is None:
            return {"error": "Could not load image"}

        results = {
            'image_path': image_path,
            'image_size': image.shape,
            'processing_steps': []
        }

        # Step 1: Preprocess image
        processed_img = self._preprocess_image(image)
        results['processing_steps'].append('preprocessing')

        # Step 2: Detect graph boundaries and axes
        axes_info = self._detect_axes(processed_img, image)
        results['axes_detection'] = axes_info
        results['processing_steps'].append('axes_detection')

        if not axes_info.get('axes_found', False):
            print("  ❌ No axes detected - might not be a graph")
            return results

        # Step 3: Extract axis labels and scales using OCR
        axis_labels = self._extract_axis_labels(image, axes_info)
        results['axis_labels'] = axis_labels
        results['processing_steps'].append('ocr_axis_labels')

        # Step 4: Detect and extract data points/curves
        data_extraction = self._extract_data_points(processed_img, image, axes_info)
        results['data_extraction'] = data_extraction
        results['processing_steps'].append('data_extraction')

        # Step 5: Convert pixel coordinates to real values
        if axis_labels.get('calibration_successful', False):
            real_data = self._convert_to_real_coordinates(
                data_extraction, axes_info, axis_labels
            )
            results['real_coordinates'] = real_data
            results['processing_steps'].append('coordinate_conversion')

        # Step 6: Generate CSV output
        if 'real_coordinates' in results:
            csv_data = self._generate_csv_output(results['real_coordinates'], image_path)
            results['csv_output'] = csv_data
            results['processing_steps'].append('csv_generation')

        return results

    def _preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """Enhance image for better CV and OCR performance"""

        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Apply contrast enhancement
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        enhanced = clahe.apply(gray)

        # Denoise
        denoised = cv2.fastNlMeansDenoising(enhanced)

        # Sharpen
        kernel = np.array([[-1,-1,-1], [-1,9,-1], [-1,-1,-1]])
        sharpened = cv2.filter2D(denoised, -1, kernel)

        if self.debug_mode:
            cv2.imwrite(f"{self.debug_dir}/01_preprocessed.png", sharpened)

        return sharpened

    def _detect_axes(self, processed_img: np.ndarray, original_img: np.ndarray) -> Dict[str, Any]:
        """Detect graph axes using computer vision"""

        print("  🔍 Detecting axes...")

        # Edge detection
        edges = cv2.Canny(processed_img, 50, 150, apertureSize=3)

        if self.debug_mode:
            cv2.imwrite(f"{self.debug_dir}/02_edges.png", edges)

        # Hough line detection
        lines = cv2.HoughLines(edges, 1, np.pi/180, threshold=100)

        if lines is None:
            return {'axes_found': False}

        # Classify lines as horizontal or vertical
        horizontal_lines = []
        vertical_lines = []

        for line in lines:
            rho, theta = line[0]

            # Vertical lines (theta ≈ 0 or π)
            if abs(theta) < 0.1 or abs(theta - np.pi) < 0.1:
                vertical_lines.append((rho, theta))

            # Horizontal lines (theta ≈ π/2)
            elif abs(theta - np.pi/2) < 0.1:
                horizontal_lines.append((rho, theta))

        # Find the main axes (typically the longest/strongest lines)
        axes_info = {
            'axes_found': len(horizontal_lines) > 0 and len(vertical_lines) > 0,
            'horizontal_lines': horizontal_lines[:5],  # Top 5 candidates
            'vertical_lines': vertical_lines[:5],
            'image_height': processed_img.shape[0],
            'image_width': processed_img.shape[1]
        }

        if axes_info['axes_found']:
            # Determine main axis positions
            main_horizontal = self._find_main_axis_position(horizontal_lines, 'horizontal', processed_img.shape)
            main_vertical = self._find_main_axis_position(vertical_lines, 'vertical', processed_img.shape)

            axes_info['main_horizontal_y'] = main_horizontal
            axes_info['main_vertical_x'] = main_vertical

            print(f"    ✅ Axes found - X-axis: {main_vertical}, Y-axis: {main_horizontal}")
        else:
            print(f"    ❌ No clear axes detected")

        # Draw detected axes for debugging
        if self.debug_mode and axes_info['axes_found']:
            debug_img = original_img.copy()

            # Draw main axes
            if main_horizontal is not None:
                cv2.line(debug_img, (0, main_horizontal), (debug_img.shape[1], main_horizontal), (0, 255, 0), 2)
            if main_vertical is not None:
                cv2.line(debug_img, (main_vertical, 0), (main_vertical, debug_img.shape[0]), (255, 0, 0), 2)

            cv2.imwrite(f"{self.debug_dir}/03_detected_axes.png", debug_img)

        return axes_info

    def _find_main_axis_position(self, lines: List[Tuple], axis_type: str, image_shape: Tuple) -> Optional[int]:
        """Find the most likely main axis position"""

        if not lines:
            return None

        height, width = image_shape

        if axis_type == 'horizontal':
            # For horizontal axis (x-axis), look for line near bottom
            positions = []
            for rho, theta in lines:
                # Convert to y position
                y = int(rho / np.sin(theta)) if np.sin(theta) != 0 else None
                if y is not None and height * 0.6 < y < height * 0.95:
                    positions.append(y)

            return int(np.median(positions)) if positions else None

        else:  # vertical
            # For vertical axis (y-axis), look for line near left
            positions = []
            for rho, theta in lines:
                # Convert to x position
                x = int(rho / np.cos(theta)) if np.cos(theta) != 0 else None
                if x is not None and width * 0.05 < x < width * 0.4:
                    positions.append(x)

            return int(np.median(positions)) if positions else None

    def _extract_axis_labels(self, image: np.ndarray, axes_info: Dict) -> Dict[str, Any]:
        """Extract axis labels and scale information using OCR"""

        print("  🔤 Extracting axis labels with OCR...")

        if not axes_info.get('axes_found', False):
            return {'calibration_successful': False}

        height, width = image.shape[:2]
        main_x_axis_y = axes_info.get('main_horizontal_y')
        main_y_axis_x = axes_info.get('main_vertical_x')

        labels_info = {
            'x_axis_values': [],
            'y_axis_values': [],
            'calibration_successful': False
        }

        # Extract X-axis labels (bottom region)
        if main_x_axis_y is not None:
            x_region = image[main_x_axis_y:height, 0:width]
            x_labels = self._ocr_extract_numbers(x_region, 'x_axis')
            labels_info['x_axis_values'] = x_labels

        # Extract Y-axis labels (left region)
        if main_y_axis_x is not None:
            y_region = image[0:height, 0:main_y_axis_x]
            y_labels = self._ocr_extract_numbers(y_region, 'y_axis')
            labels_info['y_axis_values'] = y_labels

        # Attempt to create calibration
        if labels_info['x_axis_values'] and labels_info['y_axis_values']:
            calibration = self._create_calibration_mapping(
                labels_info, axes_info
            )
            labels_info.update(calibration)
            labels_info['calibration_successful'] = True
            print(f"    ✅ Calibration successful")
        else:
            print(f"    ❌ Calibration failed - insufficient axis labels")

        if self.debug_mode:
            # Save OCR regions
            if main_x_axis_y is not None:
                cv2.imwrite(f"{self.debug_dir}/04_x_axis_region.png",
                           image[main_x_axis_y:height, 0:width])
            if main_y_axis_x is not None:
                cv2.imwrite(f"{self.debug_dir}/04_y_axis_region.png",
                           image[0:height, 0:main_y_axis_x])

        return labels_info

    def _ocr_extract_numbers(self, region: np.ndarray, axis_type: str) -> List[Dict[str, Any]]:
        """Extract numbers from axis region using OCR"""

        # Enhance for OCR
        if len(region.shape) == 3:
            region_gray = cv2.cvtColor(region, cv2.COLOR_BGR2GRAY)
        else:
            region_gray = region

        # Apply binary threshold
        _, binary = cv2.threshold(region_gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

        # Morphological operations to clean up
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
        cleaned = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)

        try:
            # OCR extraction
            ocr_data = pytesseract.image_to_data(
                cleaned,
                config=self.ocr_config['numbers_only'],
                output_type=pytesseract.Output.DICT
            )

            numbers = []
            for i, text in enumerate(ocr_data['text']):
                if text.strip():
                    # Try to parse as number
                    try:
                        value = float(text.strip())
                        x, y, w, h = (ocr_data['left'][i], ocr_data['top'][i],
                                    ocr_data['width'][i], ocr_data['height'][i])

                        numbers.append({
                            'value': value,
                            'text': text.strip(),
                            'position': {'x': x + w//2, 'y': y + h//2},  # Center point
                            'bbox': {'x': x, 'y': y, 'w': w, 'h': h},
                            'confidence': ocr_data['conf'][i]
                        })
                    except ValueError:
                        continue

            # Filter low confidence results
            numbers = [n for n in numbers if n['confidence'] > 30]

            print(f"    Found {len(numbers)} numbers on {axis_type}")
            return numbers

        except Exception as e:
            print(f"    OCR error on {axis_type}: {e}")
            return []

    def _create_calibration_mapping(self, labels_info: Dict, axes_info: Dict) -> Dict[str, Any]:
        """Create pixel-to-value calibration mapping"""

        x_labels = labels_info['x_axis_values']
        y_labels = labels_info['y_axis_values']

        calibration = {}

        # X-axis calibration
        if len(x_labels) >= 2:
            # Sort by pixel position
            x_sorted = sorted(x_labels, key=lambda x: x['position']['x'])

            x_pixels = [label['position']['x'] for label in x_sorted]
            x_values = [label['value'] for label in x_sorted]

            # Linear regression to find pixel-to-value mapping
            if len(x_pixels) >= 2:
                slope, intercept, r_value, _, _ = stats.linregress(x_pixels, x_values)
                calibration['x_axis'] = {
                    'slope': slope,
                    'intercept': intercept,
                    'r_squared': r_value**2,
                    'labels_used': x_sorted
                }

        # Y-axis calibration
        if len(y_labels) >= 2:
            y_sorted = sorted(y_labels, key=lambda y: y['position']['y'], reverse=True)  # Reverse for image coords

            y_pixels = [label['position']['y'] for label in y_sorted]
            y_values = [label['value'] for label in y_sorted]

            if len(y_pixels) >= 2:
                slope, intercept, r_value, _, _ = stats.linregress(y_pixels, y_values)
                calibration['y_axis'] = {
                    'slope': slope,
                    'intercept': intercept,
                    'r_squared': r_value**2,
                    'labels_used': y_sorted
                }

        return calibration

    def _extract_data_points(self, processed_img: np.ndarray, original_img: np.ndarray,
                           axes_info: Dict) -> Dict[str, Any]:
        """Extract data points and curves from the graph"""

        print("  📊 Extracting data points...")

        # Create mask to focus on plot area
        plot_mask = self._create_plot_area_mask(processed_img, axes_info)

        # Apply mask
        masked_img = cv2.bitwise_and(processed_img, plot_mask)

        if self.debug_mode:
            cv2.imwrite(f"{self.debug_dir}/05_plot_mask.png", plot_mask)
            cv2.imwrite(f"{self.debug_dir}/06_masked_plot.png", masked_img)

        # Method 1: Color-based segmentation for different data series
        color_segments = self._segment_by_color(original_img, plot_mask)

        # Method 2: Edge-based curve detection
        curve_points = self._detect_curves(masked_img)

        # Method 3: Marker detection (for scatter plots)
        markers = self._detect_markers(masked_img)

        extraction_results = {
            'color_segments': color_segments,
            'curve_points': curve_points,
            'markers': markers,
            'extraction_methods_used': ['color_segmentation', 'curve_detection', 'marker_detection']
        }

        print(f"    Found {len(curve_points)} curve points, {len(markers)} markers")

        return extraction_results

    def _create_plot_area_mask(self, image: np.ndarray, axes_info: Dict) -> np.ndarray:
        """Create mask to focus on the actual plot data area"""

        height, width = image.shape
        mask = np.zeros((height, width), dtype=np.uint8)

        # Define plot area based on detected axes
        x_axis_y = axes_info.get('main_horizontal_y', height - 50)
        y_axis_x = axes_info.get('main_vertical_x', 50)

        # Plot area: above x-axis, right of y-axis
        plot_area = (
            max(0, y_axis_x + 10),  # left
            max(0, x_axis_y - 10),  # bottom
            width,                   # right
            0                       # top
        )

        mask[plot_area[3]:plot_area[1], plot_area[0]:plot_area[2]] = 255

        return mask

    def _segment_by_color(self, image: np.ndarray, mask: np.ndarray) -> List[Dict[str, Any]]:
        """Segment different data series by color"""

        # Apply mask to focus on plot area
        masked_rgb = cv2.bitwise_and(image, cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR))

        # Convert to RGB for color analysis
        rgb_image = cv2.cvtColor(masked_rgb, cv2.COLOR_BGR2RGB)

        # Reshape for clustering
        pixels = rgb_image.reshape(-1, 3)
        non_zero_pixels = pixels[np.any(pixels != [0, 0, 0], axis=1)]

        if len(non_zero_pixels) < 50:
            return []

        # K-means clustering to find dominant colors
        try:
            kmeans = KMeans(n_clusters=min(5, len(non_zero_pixels)//10), random_state=42)
            kmeans.fit(non_zero_pixels)

            colors = kmeans.cluster_centers_.astype(int)

            segments = []
            for i, color in enumerate(colors):
                # Create mask for this color
                color_mask = cv2.inRange(rgb_image, color-20, color+20)

                # Find points of this color
                points = np.column_stack(np.where(color_mask > 0))

                if len(points) > 10:  # Minimum points for a valid series
                    segments.append({
                        'color': color.tolist(),
                        'points': points.tolist(),
                        'point_count': len(points)
                    })

            return segments

        except Exception as e:
            print(f"    Color segmentation error: {e}")
            return []

    def _detect_curves(self, image: np.ndarray) -> List[Dict[str, Any]]:
        """Detect curve points using edge detection and contour analysis"""

        # Edge detection
        edges = cv2.Canny(image, 30, 100)

        # Find contours
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        curves = []
        for i, contour in enumerate(contours):
            # Filter small contours
            if cv2.contourArea(contour) < 20:
                continue

            # Approximate contour to smooth curve
            epsilon = 0.01 * cv2.arcLength(contour, True)
            approx = cv2.approxPolyDP(contour, epsilon, True)

            # Convert to point list
            points = [(int(pt[0][0]), int(pt[0][1])) for pt in approx]

            curves.append({
                'curve_id': i,
                'points': points,
                'point_count': len(points),
                'area': cv2.contourArea(contour)
            })

        if self.debug_mode and curves:
            debug_img = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
            for curve in curves:
                points = np.array(curve['points'], dtype=np.int32)
                cv2.polylines(debug_img, [points], False, (0, 255, 0), 2)

            cv2.imwrite(f"{self.debug_dir}/07_detected_curves.png", debug_img)

        return curves

    def _detect_markers(self, image: np.ndarray) -> List[Dict[str, Any]]:
        """Detect scatter plot markers"""

        # Use blob detection for circular markers
        params = cv2.SimpleBlobDetector_Params()

        # Configure blob detector
        params.filterByArea = True
        params.minArea = 5
        params.maxArea = 200

        params.filterByCircularity = True
        params.minCircularity = 0.3

        params.filterByConvexity = True
        params.minConvexity = 0.5

        detector = cv2.SimpleBlobDetector_create(params)
        keypoints = detector.detect(image)

        markers = []
        for i, kp in enumerate(keypoints):
            markers.append({
                'marker_id': i,
                'x': int(kp.pt[0]),
                'y': int(kp.pt[1]),
                'size': kp.size
            })

        if self.debug_mode and markers:
            debug_img = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
            for marker in markers:
                cv2.circle(debug_img, (marker['x'], marker['y']), 3, (0, 0, 255), -1)

            cv2.imwrite(f"{self.debug_dir}/08_detected_markers.png", debug_img)

        return markers

    def _convert_to_real_coordinates(self, data_extraction: Dict, axes_info: Dict,
                                   axis_labels: Dict) -> Dict[str, Any]:
        """Convert pixel coordinates to real graph values"""

        print("  🔄 Converting to real coordinates...")

        x_calibration = axis_labels.get('x_axis', {})
        y_calibration = axis_labels.get('y_axis', {})

        if not x_calibration or not y_calibration:
            print("    ❌ Missing calibration data")
            return {}

        real_data = {
            'calibration_quality': {
                'x_r_squared': x_calibration.get('r_squared', 0),
                'y_r_squared': y_calibration.get('r_squared', 0)
            },
            'data_series': []
        }

        # Convert curve points
        for curve in data_extraction.get('curve_points', []):
            real_points = []
            for x_pixel, y_pixel in curve['points']:
                x_real = x_calibration['slope'] * x_pixel + x_calibration['intercept']
                y_real = y_calibration['slope'] * y_pixel + y_calibration['intercept']
                real_points.append({'x': round(x_real, 3), 'y': round(y_real, 3)})

            if real_points:
                real_data['data_series'].append({
                    'type': 'curve',
                    'curve_id': curve['curve_id'],
                    'points': real_points,
                    'point_count': len(real_points)
                })

        # Convert markers
        for marker in data_extraction.get('markers', []):
            x_real = x_calibration['slope'] * marker['x'] + x_calibration['intercept']
            y_real = y_calibration['slope'] * marker['y'] + y_calibration['intercept']

            real_data['data_series'].append({
                'type': 'marker',
                'marker_id': marker['marker_id'],
                'x': round(x_real, 3),
                'y': round(y_real, 3)
            })

        # Convert color segments
        for segment in data_extraction.get('color_segments', []):
            real_points = []
            for y_pixel, x_pixel in segment['points'][:100]:  # Limit for performance
                x_real = x_calibration['slope'] * x_pixel + x_calibration['intercept']
                y_real = y_calibration['slope'] * y_pixel + y_calibration['intercept']
                real_points.append({'x': round(x_real, 3), 'y': round(y_real, 3)})

            if real_points:
                real_data['data_series'].append({
                    'type': 'color_segment',
                    'color': segment['color'],
                    'points': real_points,
                    'point_count': len(real_points)
                })

        total_points = sum(series['point_count'] for series in real_data['data_series']
                          if 'point_count' in series)
        total_points += sum(1 for series in real_data['data_series']
                           if series['type'] == 'marker')

        print(f"    ✅ Converted {total_points} data points to real coordinates")

        return real_data

    def _generate_csv_output(self, real_coordinates: Dict, image_path: str) -> Dict[str, Any]:
        """Generate CSV output from extracted data"""

        csv_data = []
        series_summary = []

        for i, series in enumerate(real_coordinates.get('data_series', [])):
            series_name = f"Series_{i+1}_{series['type']}"

            if series['type'] == 'marker':
                csv_data.append({
                    'Series': series_name,
                    'X': series['x'],
                    'Y': series['y'],
                    'Type': 'marker'
                })
                series_summary.append({'name': series_name, 'points': 1, 'type': 'marker'})

            else:  # curve or color_segment
                for j, point in enumerate(series['points']):
                    csv_data.append({
                        'Series': series_name,
                        'X': point['x'],
                        'Y': point['y'],
                        'Point_Index': j,
                        'Type': series['type']
                    })

                series_summary.append({
                    'name': series_name,
                    'points': len(series['points']),
                    'type': series['type']
                })

        # Save CSV
        if csv_data:
            df = pd.DataFrame(csv_data)
            base_name = os.path.splitext(os.path.basename(image_path))[0]
            csv_filename = f"{self.debug_dir}/{base_name}_extracted_data.csv"
            df.to_csv(csv_filename, index=False)

            print(f"    📄 CSV saved: {csv_filename}")

            return {
                'csv_filename': csv_filename,
                'total_points': len(csv_data),
                'series_count': len(series_summary),
                'series_summary': series_summary,
                'calibration_quality': real_coordinates.get('calibration_quality', {})
            }

        return {'error': 'No data to save'}

def main():
    """Test the hybrid CV+OCR pipeline"""

    extractor = HybridCVOCRExtractor()

    # Test with extracted figures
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

    print(f"🎯 Testing CV+OCR pipeline on {len(image_files)} images...")

    results = []
    successful_extractions = 0

    for i, image_file in enumerate(image_files[:5]):  # Test first 5
        image_path = os.path.join(test_dir, image_file)

        print(f"\\n{'='*60}")
        print(f"Test {i+1}/{min(5, len(image_files))}: {image_file}")
        print(f"{'='*60}")

        result = extractor.process_image(image_path)
        results.append(result)

        if 'csv_output' in result:
            successful_extractions += 1
            csv_info = result['csv_output']
            print(f"  ✅ Success: {csv_info['total_points']} points, {csv_info['series_count']} series")
        else:
            print(f"  ❌ Failed to extract data")

    # Summary
    print(f"\\n{'='*60}")
    print(f"CV+OCR PIPELINE RESULTS")
    print(f"{'='*60}")
    print(f"Total images tested: {len(results)}")
    print(f"Successful extractions: {successful_extractions}")
    print(f"Success rate: {successful_extractions/len(results)*100:.1f}%")

    # Save comprehensive results
    with open(f"{extractor.debug_dir}/pipeline_results.json", 'w') as f:
        json.dump(results, f, indent=2)

    print(f"\\n📁 Debug images and results saved in: {extractor.debug_dir}/")
    print(f"📊 Full results saved: {extractor.debug_dir}/pipeline_results.json")

if __name__ == "__main__":
    main()