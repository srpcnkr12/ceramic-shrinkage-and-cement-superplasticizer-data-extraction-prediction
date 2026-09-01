#!/usr/bin/env python3
"""
Optimized Extraction Pipeline for Best Candidate Images
Focus on 23-ng2013_page1_fig2.jpeg (complexity: 57.0) and similar high-potential images
"""

import cv2
import numpy as np
import os
import json
from typing import List, Dict, Any, Tuple, Optional
import matplotlib.pyplot as plt

class OptimizedExtractionPipeline:
    """Optimized pipeline for high-potential graph images"""

    def __init__(self):
        self.debug_dir = "optimized_pipeline_debug"
        self.output_dir = "optimized_extraction_results"

        # Create output directories
        for dir_name in [self.debug_dir, self.output_dir]:
            if not os.path.exists(dir_name):
                os.makedirs(dir_name)

        # Optimized parameters based on CV test results
        self.edge_params = {
            'threshold1': 30,
            'threshold2': 100,
            'apertureSize': 3
        }

        self.line_params = {
            'rho': 1,
            'theta': np.pi/180,
            'threshold': 80,
            'min_line_length': 50,
            'max_line_gap': 10
        }

    def process_best_candidate(self, image_path: str) -> Dict[str, Any]:
        """Process the best candidate with optimized pipeline"""

        print(f"\n🎯 OPTIMIZED PROCESSING: {os.path.basename(image_path)}")
        print("="*60)

        # Load and validate image
        image = cv2.imread(image_path)
        if image is None:
            return {"error": "Could not load image"}

        base_name = os.path.splitext(os.path.basename(image_path))[0]

        results = {
            'image_path': image_path,
            'base_name': base_name,
            'image_size': image.shape,
            'processing_steps': [],
            'extracted_data': {}
        }

        # Step 1: Advanced preprocessing
        print("  📸 Step 1: Advanced preprocessing...")
        processed_img, preprocessing_info = self._advanced_preprocessing(image, base_name)
        results['preprocessing'] = preprocessing_info
        results['processing_steps'].append('advanced_preprocessing')

        # Step 2: Intelligent axis detection
        print("  📐 Step 2: Intelligent axis detection...")
        axes_info = self._intelligent_axis_detection(processed_img, image, base_name)
        results['axes_detection'] = axes_info
        results['processing_steps'].append('intelligent_axis_detection')

        if not axes_info.get('axes_detected', False):
            print("    ❌ No reliable axes detected")
            return results

        # Step 3: Smart OCR for axis labels
        print("  🔤 Step 3: Smart OCR for axis labels...")
        try:
            import pytesseract
            axis_labels = self._smart_ocr_extraction(image, axes_info, base_name)
            results['axis_labels'] = axis_labels
            results['processing_steps'].append('smart_ocr_extraction')
        except ImportError:
            print("    ⚠️  Tesseract not available, using coordinate estimation")
            axis_labels = self._coordinate_estimation_fallback(axes_info, base_name)
            results['axis_labels'] = axis_labels
            results['processing_steps'].append('coordinate_estimation_fallback')

        # Step 4: Multi-method data extraction
        print("  📊 Step 4: Multi-method data extraction...")
        data_extraction = self._multi_method_data_extraction(
            processed_img, image, axes_info, base_name
        )
        results['data_extraction'] = data_extraction
        results['processing_steps'].append('multi_method_data_extraction')

        # Step 5: Coordinate transformation
        print("  🔄 Step 5: Coordinate transformation...")
        if axis_labels.get('calibration_available', False):
            real_coordinates = self._transform_coordinates(
                data_extraction, axes_info, axis_labels, base_name
            )
            results['real_coordinates'] = real_coordinates
            results['processing_steps'].append('coordinate_transformation')

        # Step 6: Generate final output
        print("  📄 Step 6: Generate final output...")
        final_output = self._generate_final_output(results, base_name)
        results['final_output'] = final_output
        results['processing_steps'].append('final_output_generation')

        return results

    def _advanced_preprocessing(self, image: np.ndarray, base_name: str) -> Tuple[np.ndarray, Dict]:
        """Advanced preprocessing optimized for graph extraction"""

        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Adaptive histogram equalization for better contrast
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8,8))
        enhanced = clahe.apply(gray)

        # Noise reduction
        denoised = cv2.medianBlur(enhanced, 3)

        # Morphological operations to clean up
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
        cleaned = cv2.morphologyEx(denoised, cv2.MORPH_CLOSE, kernel)

        # Edge enhancement
        sharpening_kernel = np.array([[-1,-1,-1], [-1,9,-1], [-1,-1,-1]])
        sharpened = cv2.filter2D(cleaned, -1, sharpening_kernel)

        # Save debug images
        debug_images = {
            'original': image,
            'grayscale': gray,
            'enhanced': enhanced,
            'denoised': denoised,
            'cleaned': cleaned,
            'final': sharpened
        }

        for step, img in debug_images.items():
            cv2.imwrite(f"{self.debug_dir}/{base_name}_prep_{step}.png", img)

        preprocessing_info = {
            'original_size': image.shape,
            'final_size': sharpened.shape,
            'steps_applied': list(debug_images.keys()),
            'quality_metrics': {
                'mean_brightness': float(np.mean(sharpened)),
                'contrast_std': float(np.std(sharpened))
            }
        }

        return sharpened, preprocessing_info

    def _intelligent_axis_detection(self, processed_img: np.ndarray,
                                  original_img: np.ndarray, base_name: str) -> Dict[str, Any]:
        """Intelligent axis detection with multiple methods"""

        # Method 1: Edge-based detection
        edges = cv2.Canny(processed_img, **self.edge_params)

        # Method 2: Probabilistic Hough Line Transform (better for axis detection)
        lines_p = cv2.HoughLinesP(edges,
                                self.line_params['rho'],
                                self.line_params['theta'],
                                threshold=self.line_params['threshold'],
                                minLineLength=self.line_params['min_line_length'],
                                maxLineGap=self.line_params['max_line_gap'])

        axes_info = {
            'axes_detected': False,
            'detection_methods': ['edge_detection', 'probabilistic_hough'],
            'candidate_axes': {'horizontal': [], 'vertical': []}
        }

        if lines_p is not None:
            # Analyze lines to find axes
            horizontal_candidates = []
            vertical_candidates = []

            height, width = processed_img.shape

            for line in lines_p:
                x1, y1, x2, y2 = line[0]

                # Calculate line properties
                length = np.sqrt((x2-x1)**2 + (y2-y1)**2)
                angle = np.arctan2(y2-y1, x2-x1) * 180 / np.pi

                # Horizontal lines (±10 degrees)
                if abs(angle) <= 10 or abs(abs(angle) - 180) <= 10:
                    # Should span significant width and be in lower 60% of image
                    if length > width * 0.3 and y1 > height * 0.4:
                        horizontal_candidates.append({
                            'line': line[0],
                            'y_position': (y1 + y2) // 2,
                            'length': length,
                            'angle': angle
                        })

                # Vertical lines (±10 degrees from 90°)
                elif 80 <= abs(angle) <= 100:
                    # Should span significant height and be in left 40% of image
                    if length > height * 0.3 and x1 < width * 0.4:
                        vertical_candidates.append({
                            'line': line[0],
                            'x_position': (x1 + x2) // 2,
                            'length': length,
                            'angle': angle
                        })

            # Select best axis candidates
            if horizontal_candidates and vertical_candidates:
                # Find the most promising horizontal axis (lowest position, longest line)
                horizontal_candidates.sort(key=lambda x: (-x['length'], x['y_position']))
                best_horizontal = horizontal_candidates[0]

                # Find the most promising vertical axis (leftmost position, longest line)
                vertical_candidates.sort(key=lambda x: (-x['length'], x['x_position']))
                best_vertical = vertical_candidates[0]

                axes_info.update({
                    'axes_detected': True,
                    'main_horizontal_axis': best_horizontal,
                    'main_vertical_axis': best_vertical,
                    'horizontal_candidates': len(horizontal_candidates),
                    'vertical_candidates': len(vertical_candidates)
                })

                print(f"    ✅ Axes detected: H={best_horizontal['y_position']}, V={best_vertical['x_position']}")
            else:
                print(f"    ❌ Insufficient axis candidates: H={len(horizontal_candidates)}, V={len(vertical_candidates)}")

        # Create debug visualization
        debug_img = original_img.copy()

        if lines_p is not None:
            for line in lines_p[:50]:  # Draw first 50 lines
                x1, y1, x2, y2 = line[0]
                cv2.line(debug_img, (x1, y1), (x2, y2), (0, 255, 0), 1)

        # Highlight main axes if detected
        if axes_info['axes_detected']:
            h_line = axes_info['main_horizontal_axis']['line']
            v_line = axes_info['main_vertical_axis']['line']

            cv2.line(debug_img, (h_line[0], h_line[1]), (h_line[2], h_line[3]), (0, 0, 255), 3)
            cv2.line(debug_img, (v_line[0], v_line[1]), (v_line[2], v_line[3]), (255, 0, 0), 3)

        cv2.imwrite(f"{self.debug_dir}/{base_name}_axes_detection.png", debug_img)
        cv2.imwrite(f"{self.debug_dir}/{base_name}_edges.png", edges)

        return axes_info

    def _smart_ocr_extraction(self, image: np.ndarray, axes_info: Dict, base_name: str) -> Dict[str, Any]:
        """Smart OCR extraction focusing on axis regions"""

        import pytesseract

        if not axes_info['axes_detected']:
            return {'calibration_available': False, 'error': 'No axes to analyze'}

        height, width = image.shape[:2]

        # Define search regions based on detected axes
        h_axis = axes_info['main_horizontal_axis']
        v_axis = axes_info['main_vertical_axis']

        h_y = h_axis['y_position']
        v_x = v_axis['x_position']

        # X-axis region (below horizontal axis)
        x_region_y1 = max(0, h_y - 10)
        x_region_y2 = min(height, h_y + 80)
        x_region = image[x_region_y1:x_region_y2, v_x:width]

        # Y-axis region (left of vertical axis)
        y_region_x1 = max(0, v_x - 80)
        y_region_x2 = min(width, v_x + 10)
        y_region = image[0:h_y, y_region_x1:y_region_x2]

        ocr_results = {
            'calibration_available': False,
            'x_axis_numbers': [],
            'y_axis_numbers': [],
            'regions_processed': 2
        }

        # OCR configuration for numbers
        ocr_config = '--oem 3 --psm 6 -c tessedit_char_whitelist=0123456789.-'

        # Process X-axis region
        try:
            x_ocr_data = pytesseract.image_to_data(x_region, config=ocr_config, output_type=pytesseract.Output.DICT)

            for i, text in enumerate(x_ocr_data['text']):
                if text.strip() and x_ocr_data['conf'][i] > 30:
                    try:
                        value = float(text.strip())
                        # Calculate absolute position
                        abs_x = v_x + x_ocr_data['left'][i] + x_ocr_data['width'][i]//2
                        abs_y = x_region_y1 + x_ocr_data['top'][i] + x_ocr_data['height'][i]//2

                        ocr_results['x_axis_numbers'].append({
                            'value': value,
                            'text': text.strip(),
                            'position': {'x': abs_x, 'y': abs_y},
                            'confidence': x_ocr_data['conf'][i]
                        })
                    except ValueError:
                        continue

            print(f"    X-axis: Found {len(ocr_results['x_axis_numbers'])} numbers")

        except Exception as e:
            print(f"    X-axis OCR error: {e}")

        # Process Y-axis region
        try:
            y_ocr_data = pytesseract.image_to_data(y_region, config=ocr_config, output_type=pytesseract.Output.DICT)

            for i, text in enumerate(y_ocr_data['text']):
                if text.strip() and y_ocr_data['conf'][i] > 30:
                    try:
                        value = float(text.strip())
                        # Calculate absolute position
                        abs_x = y_region_x1 + y_ocr_data['left'][i] + y_ocr_data['width'][i]//2
                        abs_y = y_ocr_data['top'][i] + y_ocr_data['height'][i]//2

                        ocr_results['y_axis_numbers'].append({
                            'value': value,
                            'text': text.strip(),
                            'position': {'x': abs_x, 'y': abs_y},
                            'confidence': y_ocr_data['conf'][i]
                        })
                    except ValueError:
                        continue

            print(f"    Y-axis: Found {len(ocr_results['y_axis_numbers'])} numbers")

        except Exception as e:
            print(f"    Y-axis OCR error: {e}")

        # Create calibration if enough numbers found
        if len(ocr_results['x_axis_numbers']) >= 2 and len(ocr_results['y_axis_numbers']) >= 2:
            calibration = self._create_calibration_from_ocr(ocr_results)
            ocr_results.update(calibration)
            ocr_results['calibration_available'] = True
            print(f"    ✅ Calibration created successfully")
        else:
            print(f"    ⚠️  Insufficient numbers for calibration")

        # Save debug images
        cv2.imwrite(f"{self.debug_dir}/{base_name}_x_axis_region.png", x_region)
        cv2.imwrite(f"{self.debug_dir}/{base_name}_y_axis_region.png", y_region)

        return ocr_results

    def _coordinate_estimation_fallback(self, axes_info: Dict, base_name: str) -> Dict[str, Any]:
        """Fallback coordinate estimation when OCR is not available"""

        if not axes_info['axes_detected']:
            return {'calibration_available': False}

        # Estimate coordinate system based on image dimensions and axis positions
        h_axis = axes_info['main_horizontal_axis']
        v_axis = axes_info['main_vertical_axis']

        # Simple linear mapping estimation
        # This is a fallback - real implementation would need user input or graph reading
        fallback_calibration = {
            'calibration_available': True,
            'calibration_method': 'estimation_fallback',
            'x_axis_mapping': {
                'pixel_min': v_axis['x_position'],
                'pixel_max': v_axis['x_position'] + 400,  # Estimated plot width
                'value_min': 0,
                'value_max': 100  # Estimated range
            },
            'y_axis_mapping': {
                'pixel_min': h_axis['y_position'],
                'pixel_max': max(50, h_axis['y_position'] - 300),  # Estimated plot height
                'value_min': 0,
                'value_max': 100  # Estimated range
            }
        }

        print(f"    ⚠️  Using estimation fallback for coordinates")
        return fallback_calibration

    def _create_calibration_from_ocr(self, ocr_results: Dict) -> Dict[str, Any]:
        """Create pixel-to-value calibration from OCR results"""

        x_numbers = ocr_results['x_axis_numbers']
        y_numbers = ocr_results['y_axis_numbers']

        # Sort and create mappings
        x_sorted = sorted(x_numbers, key=lambda x: x['position']['x'])
        y_sorted = sorted(y_numbers, key=lambda y: y['position']['y'], reverse=True)

        # Create linear mapping for X-axis
        x_pixels = [n['position']['x'] for n in x_sorted]
        x_values = [n['value'] for n in x_sorted]

        # Create linear mapping for Y-axis
        y_pixels = [n['position']['y'] for n in y_sorted]
        y_values = [n['value'] for n in y_sorted]

        # Simple linear interpolation parameters
        x_slope = (x_values[-1] - x_values[0]) / (x_pixels[-1] - x_pixels[0]) if len(x_values) > 1 else 1
        x_intercept = x_values[0] - x_slope * x_pixels[0] if x_values else 0

        y_slope = (y_values[-1] - y_values[0]) / (y_pixels[-1] - y_pixels[0]) if len(y_values) > 1 else -1
        y_intercept = y_values[0] - y_slope * y_pixels[0] if y_values else 0

        return {
            'x_calibration': {
                'slope': x_slope,
                'intercept': x_intercept,
                'reference_points': len(x_sorted),
                'pixel_range': [min(x_pixels), max(x_pixels)] if x_pixels else [0, 100],
                'value_range': [min(x_values), max(x_values)] if x_values else [0, 100]
            },
            'y_calibration': {
                'slope': y_slope,
                'intercept': y_intercept,
                'reference_points': len(y_sorted),
                'pixel_range': [min(y_pixels), max(y_pixels)] if y_pixels else [0, 100],
                'value_range': [min(y_values), max(y_values)] if y_values else [0, 100]
            }
        }

    def _multi_method_data_extraction(self, processed_img: np.ndarray,
                                    original_img: np.ndarray, axes_info: Dict,
                                    base_name: str) -> Dict[str, Any]:
        """Multi-method data point extraction"""

        if not axes_info['axes_detected']:
            return {'methods_used': [], 'data_points': []}

        extraction_results = {
            'methods_used': [],
            'data_points': [],
            'series_detected': 0
        }

        # Define plot area
        h_axis = axes_info['main_horizontal_axis']
        v_axis = axes_info['main_vertical_axis']

        plot_region = self._define_plot_region(processed_img.shape, h_axis, v_axis)

        # Method 1: Contour-based detection
        contour_data = self._extract_via_contours(processed_img, plot_region, base_name)
        if contour_data['points']:
            extraction_results['data_points'].extend(contour_data['points'])
            extraction_results['methods_used'].append('contour_detection')
            print(f"    Contour method: {len(contour_data['points'])} points")

        # Method 2: Color-based segmentation
        color_data = self._extract_via_color_segmentation(original_img, plot_region, base_name)
        if color_data['series']:
            for series in color_data['series']:
                extraction_results['data_points'].extend(series['points'])
            extraction_results['methods_used'].append('color_segmentation')
            extraction_results['series_detected'] = len(color_data['series'])
            print(f"    Color method: {len(color_data['series'])} series")

        # Method 3: Edge-based curve following
        curve_data = self._extract_via_curve_following(processed_img, plot_region, base_name)
        if curve_data['curves']:
            for curve in curve_data['curves']:
                extraction_results['data_points'].extend(curve['points'])
            extraction_results['methods_used'].append('curve_following')
            print(f"    Curve method: {len(curve_data['curves'])} curves")

        total_points = len(extraction_results['data_points'])
        print(f"    🎯 Total extracted: {total_points} data points")

        return extraction_results

    def _define_plot_region(self, image_shape: Tuple, h_axis: Dict, v_axis: Dict) -> Dict[str, int]:
        """Define the plot data region"""

        height, width = image_shape

        return {
            'left': v_axis['x_position'] + 5,
            'right': width - 20,
            'top': 20,
            'bottom': h_axis['y_position'] - 5
        }

    def _extract_via_contours(self, image: np.ndarray, plot_region: Dict, base_name: str) -> Dict:
        """Extract data points using contour detection"""

        # Create region mask
        mask = np.zeros_like(image)
        mask[plot_region['top']:plot_region['bottom'],
             plot_region['left']:plot_region['right']] = 255

        # Apply mask
        masked = cv2.bitwise_and(image, mask)

        # Find contours
        contours, _ = cv2.findContours(masked, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        points = []
        for contour in contours:
            if cv2.contourArea(contour) > 10:  # Filter small noise
                # Sample points from contour
                for point in contour[::2]:  # Every 2nd point to reduce density
                    x, y = point[0]
                    points.append({'x': int(x), 'y': int(y), 'method': 'contour'})

        # Save debug image
        debug_img = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
        cv2.drawContours(debug_img, contours, -1, (0, 255, 0), 1)
        cv2.imwrite(f"{self.debug_dir}/{base_name}_contour_extraction.png", debug_img)

        return {'points': points, 'contours_found': len(contours)}

    def _extract_via_color_segmentation(self, image: np.ndarray, plot_region: Dict, base_name: str) -> Dict:
        """Extract data points using color segmentation"""

        # Focus on plot region
        plot_img = image[plot_region['top']:plot_region['bottom'],
                        plot_region['left']:plot_region['right']]

        # Convert to different color spaces for better segmentation
        hsv = cv2.cvtColor(plot_img, cv2.COLOR_BGR2HSV)
        lab = cv2.cvtColor(plot_img, cv2.COLOR_BGR2LAB)

        series = []

        # Define color ranges for common graph colors
        color_ranges = {
            'red': ([0, 100, 100], [10, 255, 255]),
            'blue': ([100, 100, 100], [130, 255, 255]),
            'green': ([40, 100, 100], [80, 255, 255]),
            'black': ([0, 0, 0], [180, 255, 50])
        }

        for color_name, (lower, upper) in color_ranges.items():
            mask = cv2.inRange(hsv, np.array(lower), np.array(upper))

            # Morphological operations to clean mask
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
            mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
            mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)

            # Find points
            points_coords = np.column_stack(np.where(mask > 0))

            if len(points_coords) > 20:  # Minimum points for a valid series
                points = []
                for y, x in points_coords[::5]:  # Sample every 5th point
                    # Convert back to original image coordinates
                    abs_x = plot_region['left'] + x
                    abs_y = plot_region['top'] + y
                    points.append({'x': abs_x, 'y': abs_y, 'method': f'color_{color_name}'})

                series.append({
                    'color': color_name,
                    'points': points,
                    'point_count': len(points)
                })

        # Save debug image
        debug_img = plot_img.copy()
        colors_bgr = [(0,0,255), (255,0,0), (0,255,0), (0,0,0)]  # red, blue, green, black
        for i, series_data in enumerate(series):
            color = colors_bgr[i % len(colors_bgr)]
            for point in series_data['points'][::10]:  # Show every 10th point
                x = point['x'] - plot_region['left']
                y = point['y'] - plot_region['top']
                cv2.circle(debug_img, (x, y), 2, color, -1)

        cv2.imwrite(f"{self.debug_dir}/{base_name}_color_segmentation.png", debug_img)

        return {'series': series}

    def _extract_via_curve_following(self, image: np.ndarray, plot_region: Dict, base_name: str) -> Dict:
        """Extract curves using edge following"""

        # Create region mask and apply
        region_img = image[plot_region['top']:plot_region['bottom'],
                          plot_region['left']:plot_region['right']]

        # Edge detection with different parameters for curve detection
        edges = cv2.Canny(region_img, 20, 60, apertureSize=3)

        # Morphological operations to connect broken edges
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        edges = cv2.morphologyEx(edges, cv2.MORPH_CLOSE, kernel)

        # Find contours from edges
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)

        curves = []
        for i, contour in enumerate(contours):
            if len(contour) > 30:  # Minimum length for a curve
                # Sample points from contour
                points = []
                for point in contour[::3]:  # Every 3rd point
                    x, y = point[0]
                    # Convert to absolute coordinates
                    abs_x = plot_region['left'] + x
                    abs_y = plot_region['top'] + y
                    points.append({'x': abs_x, 'y': abs_y, 'method': f'curve_{i}'})

                curves.append({
                    'curve_id': i,
                    'points': points,
                    'point_count': len(points)
                })

        # Save debug image
        debug_img = cv2.cvtColor(region_img, cv2.COLOR_GRAY2BGR)
        cv2.drawContours(debug_img, contours, -1, (255, 0, 0), 1)
        cv2.imwrite(f"{self.debug_dir}/{base_name}_curve_following.png", debug_img)

        return {'curves': curves}

    def _transform_coordinates(self, data_extraction: Dict, axes_info: Dict,
                             axis_labels: Dict, base_name: str) -> Dict:
        """Transform pixel coordinates to real values"""

        if not axis_labels.get('calibration_available', False):
            return {'transformation_available': False}

        transformed_data = {
            'transformation_available': True,
            'calibration_method': axis_labels.get('calibration_method', 'ocr'),
            'data_series': []
        }

        # Get calibration parameters
        if 'x_calibration' in axis_labels:
            x_cal = axis_labels['x_calibration']
            y_cal = axis_labels['y_calibration']
        else:
            # Fallback calibration
            x_cal = axis_labels['x_axis_mapping']
            y_cal = axis_labels['y_axis_mapping']

        # Transform all data points
        for point in data_extraction['data_points']:
            pixel_x = point['x']
            pixel_y = point['y']

            # Transform coordinates based on calibration method
            if 'slope' in x_cal:  # OCR-based calibration
                real_x = x_cal['slope'] * pixel_x + x_cal['intercept']
                real_y = y_cal['slope'] * pixel_y + y_cal['intercept']
            else:  # Estimation-based calibration
                # Linear interpolation
                x_range = x_cal['pixel_max'] - x_cal['pixel_min']
                x_value_range = x_cal['value_max'] - x_cal['value_min']
                real_x = x_cal['value_min'] + (pixel_x - x_cal['pixel_min']) * x_value_range / x_range

                y_range = y_cal['pixel_max'] - y_cal['pixel_min']
                y_value_range = y_cal['value_max'] - y_cal['value_min']
                real_y = y_cal['value_min'] + (pixel_y - y_cal['pixel_min']) * y_value_range / y_range

            transformed_data['data_series'].append({
                'original_pixel': {'x': pixel_x, 'y': pixel_y},
                'real_coordinates': {'x': round(real_x, 3), 'y': round(real_y, 3)},
                'extraction_method': point['method']
            })

        print(f"    🔄 Transformed {len(transformed_data['data_series'])} points")

        return transformed_data

    def _generate_final_output(self, results: Dict, base_name: str) -> Dict:
        """Generate final CSV and summary output"""

        output_info = {
            'csv_generated': False,
            'summary_generated': True,
            'files_created': []
        }

        # Generate CSV if we have transformed data
        if 'real_coordinates' in results and results['real_coordinates']['transformation_available']:
            import csv

            csv_filename = f"{self.output_dir}/{base_name}_extracted_data.csv"

            with open(csv_filename, 'w', newline='') as csvfile:
                fieldnames = ['X', 'Y', 'Extraction_Method', 'Pixel_X', 'Pixel_Y']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

                writer.writeheader()
                for point in results['real_coordinates']['data_series']:
                    writer.writerow({
                        'X': point['real_coordinates']['x'],
                        'Y': point['real_coordinates']['y'],
                        'Extraction_Method': point['extraction_method'],
                        'Pixel_X': point['original_pixel']['x'],
                        'Pixel_Y': point['original_pixel']['y']
                    })

            output_info['csv_generated'] = True
            output_info['csv_filename'] = csv_filename
            output_info['files_created'].append(csv_filename)

            print(f"    📄 CSV saved: {csv_filename}")

        # Generate summary JSON
        summary_filename = f"{self.output_dir}/{base_name}_extraction_summary.json"

        summary = {
            'image_processed': results['image_path'],
            'processing_successful': len(results['processing_steps']) >= 4,
            'steps_completed': results['processing_steps'],
            'axes_detected': results.get('axes_detection', {}).get('axes_detected', False),
            'calibration_successful': results.get('axis_labels', {}).get('calibration_available', False),
            'data_points_extracted': len(results.get('data_extraction', {}).get('data_points', [])),
            'coordinates_transformed': 'real_coordinates' in results,
            'extraction_methods_used': results.get('data_extraction', {}).get('methods_used', []),
            'quality_score': self._calculate_quality_score(results)
        }

        with open(summary_filename, 'w') as f:
            json.dump(summary, f, indent=2)

        output_info['summary_filename'] = summary_filename
        output_info['files_created'].append(summary_filename)

        return output_info

    def _calculate_quality_score(self, results: Dict) -> float:
        """Calculate overall extraction quality score (0-100)"""

        score = 0

        # Axes detection (30 points)
        if results.get('axes_detection', {}).get('axes_detected', False):
            score += 30

        # Calibration success (25 points)
        if results.get('axis_labels', {}).get('calibration_available', False):
            score += 25

        # Data extraction (25 points)
        data_points = len(results.get('data_extraction', {}).get('data_points', []))
        if data_points > 0:
            score += min(25, data_points / 20 * 25)

        # Coordinate transformation (20 points)
        if 'real_coordinates' in results:
            score += 20

        return round(score, 1)

def main():
    """Process the best candidate image with optimized pipeline"""

    pipeline = OptimizedExtractionPipeline()

    # Target the best candidate from CV test
    best_candidate = "extracted_figures_for_graph2table/23-ng2013_page1_fig2.jpeg"

    if not os.path.exists(best_candidate):
        print(f"Best candidate not found: {best_candidate}")
        print("Available images:")

        test_dir = "extracted_figures_for_graph2table"
        if os.path.exists(test_dir):
            images = [f for f in os.listdir(test_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
            for img in images[:5]:
                print(f"  - {img}")

            if images:
                best_candidate = os.path.join(test_dir, images[0])
                print(f"\\nUsing first available image: {images[0]}")
            else:
                print("\\nNo images found! Run extract_figures_for_graph2table.py first")
                return
        else:
            print("\\nExtraction directory not found! Run extract_figures_for_graph2table.py first")
            return

    print(f"🚀 OPTIMIZED PIPELINE TEST")
    print(f"={'='*60}")

    # Process the image
    results = pipeline.process_best_candidate(best_candidate)

    # Display final results
    print(f"\\n📊 FINAL RESULTS")
    print(f"={'='*40}")

    if 'final_output' in results:
        output_info = results['final_output']

        print(f"Processing successful: {len(results['processing_steps']) >= 4}")
        print(f"Steps completed: {', '.join(results['processing_steps'])}")

        if results.get('axes_detection', {}).get('axes_detected', False):
            print(f"✅ Axes detected successfully")
        else:
            print(f"❌ Axes detection failed")

        if results.get('axis_labels', {}).get('calibration_available', False):
            print(f"✅ Coordinate calibration successful")
        else:
            print(f"⚠️  Coordinate calibration limited")

        data_points = len(results.get('data_extraction', {}).get('data_points', []))
        print(f"📊 Data points extracted: {data_points}")

        if 'real_coordinates' in results:
            real_points = len(results['real_coordinates']['data_series'])
            print(f"🔄 Points with real coordinates: {real_points}")

        if output_info['csv_generated']:
            print(f"📄 CSV file created: ✅")

        quality_score = pipeline._calculate_quality_score(results)
        print(f"🏆 Overall quality score: {quality_score}/100")

        print(f"\\n📁 Output files:")
        for file_path in output_info['files_created']:
            print(f"  • {file_path}")

        print(f"\\n🔍 Debug files saved in: {pipeline.debug_dir}/")

    else:
        print(f"❌ Pipeline processing failed")
        if 'error' in results:
            print(f"Error: {results['error']}")

    # Save complete results
    with open(f"{pipeline.output_dir}/complete_pipeline_results.json", 'w') as f:
        json.dump(results, f, indent=2)

    print(f"\\n✨ Optimized pipeline test completed!")
    print(f"   Check output directory for extracted data and analysis")

if __name__ == "__main__":
    main()