#!/usr/bin/env python3
"""
Comprehensive Visual Data Extraction Pipeline
Process all available cement superplasticizer papers with robust CV+OCR
"""

import os
import json
import csv
import time
from typing import List, Dict, Any
import pandas as pd
from robust_pipeline_test import RobustPipelineTest

class ComprehensiveExtractionPipeline:
    """Complete pipeline for extracting data from all available papers"""

    def __init__(self):
        self.papers_dir = "downloaded_superplasticizer_papers"
        self.figures_dir = "comprehensive_figures"
        self.results_dir = "comprehensive_results"
        self.final_output_dir = "final_extracted_data"

        # Create all necessary directories
        for dir_name in [self.figures_dir, self.results_dir, self.final_output_dir]:
            if not os.path.exists(dir_name):
                os.makedirs(dir_name)

        # Initialize robust pipeline
        self.robust_extractor = RobustPipelineTest()

    def extract_all_figures_from_papers(self) -> Dict[str, Any]:
        """Extract figures from all available papers"""

        print(f"🎯 EXTRACTING FIGURES FROM ALL PAPERS")
        print(f"=" * 60)

        if not os.path.exists(self.papers_dir):
            return {"error": f"Papers directory not found: {self.papers_dir}"}

        pdf_files = [f for f in os.listdir(self.papers_dir) if f.endswith('.pdf')]

        if not pdf_files:
            return {"error": "No PDF files found"}

        print(f"📚 Found {len(pdf_files)} PDF papers to process")

        all_figures = []
        extraction_summary = {
            'total_papers': len(pdf_files),
            'processed_papers': 0,
            'total_figures': 0,
            'papers_processed': []
        }

        for i, pdf_file in enumerate(pdf_files):
            pdf_path = os.path.join(self.papers_dir, pdf_file)
            paper_name = os.path.splitext(pdf_file)[0]

            print(f"\\n{'='*50}")
            print(f"Processing {i+1}/{len(pdf_files)}: {pdf_file}")
            print(f"{'='*50}")

            try:
                figures = self._extract_figures_from_single_paper(pdf_path, paper_name)
                all_figures.extend(figures)

                extraction_summary['processed_papers'] += 1
                extraction_summary['total_figures'] += len(figures)
                extraction_summary['papers_processed'].append({
                    'paper': pdf_file,
                    'figures_extracted': len(figures)
                })

                print(f"  ✅ Extracted {len(figures)} figures from {pdf_file}")

            except Exception as e:
                print(f"  ❌ Error processing {pdf_file}: {e}")
                extraction_summary['papers_processed'].append({
                    'paper': pdf_file,
                    'error': str(e)
                })

        # Save figure extraction results
        with open(f"{self.results_dir}/figure_extraction_summary.json", 'w') as f:
            json.dump({
                'summary': extraction_summary,
                'all_figures': all_figures
            }, f, indent=2)

        print(f"\\n📊 FIGURE EXTRACTION SUMMARY:")
        print(f"  Papers processed: {extraction_summary['processed_papers']}/{extraction_summary['total_papers']}")
        print(f"  Total figures: {extraction_summary['total_figures']}")

        return extraction_summary

    def _extract_figures_from_single_paper(self, pdf_path: str, paper_name: str) -> List[Dict]:
        """Extract figures from a single paper"""

        import fitz

        figures = []

        try:
            doc = fitz.open(pdf_path)

            for page_num in range(min(5, len(doc))):  # Process first 5 pages
                page = doc.load_page(page_num)

                # Method 1: Extract embedded images
                images = page.get_images()

                for img_idx, img in enumerate(images):
                    try:
                        xref = img[0]
                        base_image = doc.extract_image(xref)
                        image_bytes = base_image["image"]
                        image_ext = base_image["ext"]

                        # Save figure
                        filename = f"{paper_name}_page{page_num+1}_fig{img_idx+1}.{image_ext}"
                        filepath = os.path.join(self.figures_dir, filename)

                        with open(filepath, 'wb') as f:
                            f.write(image_bytes)

                        size_mb = len(image_bytes) / (1024 * 1024)

                        if size_mb > 0.01:  # Filter very small images
                            figures.append({
                                'paper': paper_name,
                                'page': page_num + 1,
                                'figure_index': img_idx + 1,
                                'filename': filename,
                                'filepath': filepath,
                                'size_mb': round(size_mb, 3),
                                'extraction_method': 'embedded_image'
                            })

                    except Exception as e:
                        print(f"    Error extracting image {img_idx}: {e}")
                        continue

                # Method 2: Render page as image (for vector graphics)
                try:
                    matrix = fitz.Matrix(2.0, 2.0)  # 2x resolution
                    pix = page.get_pixmap(matrix=matrix)
                    img_data = pix.tobytes("png")

                    filename = f"{paper_name}_page{page_num+1}_rendered.png"
                    filepath = os.path.join(self.figures_dir, filename)

                    with open(filepath, 'wb') as f:
                        f.write(img_data)

                    size_mb = len(img_data) / (1024 * 1024)

                    figures.append({
                        'paper': paper_name,
                        'page': page_num + 1,
                        'figure_index': 'full_page',
                        'filename': filename,
                        'filepath': filepath,
                        'size_mb': round(size_mb, 3),
                        'extraction_method': 'page_render'
                    })

                except Exception as e:
                    print(f"    Error rendering page {page_num}: {e}")

            doc.close()

        except Exception as e:
            print(f"  Error processing PDF: {e}")

        return figures

    def process_all_figures_with_robust_pipeline(self) -> Dict[str, Any]:
        """Process all extracted figures with the robust CV+OCR pipeline"""

        print(f"\\n🔧 PROCESSING ALL FIGURES WITH ROBUST PIPELINE")
        print(f"=" * 60)

        # Get all figures
        if not os.path.exists(self.figures_dir):
            return {"error": f"Figures directory not found: {self.figures_dir}"}

        figure_files = [f for f in os.listdir(self.figures_dir)
                       if f.lower().endswith(('.png', '.jpg', '.jpeg'))]

        if not figure_files:
            return {"error": "No figure files found"}

        print(f"📊 Found {len(figure_files)} figures to process")

        processing_results = {
            'total_figures': len(figure_files),
            'successfully_processed': 0,
            'axes_detected': 0,
            'data_extracted': 0,
            'csv_files_created': 0,
            'processing_details': []
        }

        # Process each figure
        for i, figure_file in enumerate(figure_files):
            figure_path = os.path.join(self.figures_dir, figure_file)

            print(f"\\n{'='*40}")
            print(f"Processing {i+1}/{len(figure_files)}: {figure_file}")
            print(f"{'='*40}")

            try:
                # Use robust pipeline
                result = self.robust_extractor.process_image_robustly(figure_path)

                # Analyze results
                figure_analysis = self._analyze_figure_result(result, figure_file)
                processing_results['processing_details'].append(figure_analysis)

                # Update counters
                processing_results['successfully_processed'] += 1

                if figure_analysis['axes_detected']:
                    processing_results['axes_detected'] += 1

                if figure_analysis['data_extracted']:
                    processing_results['data_extracted'] += 1

                if figure_analysis['csv_created']:
                    processing_results['csv_files_created'] += 1

                print(f"  Result: {figure_analysis['summary']}")

            except Exception as e:
                print(f"  ❌ Error processing {figure_file}: {e}")
                processing_results['processing_details'].append({
                    'figure': figure_file,
                    'error': str(e),
                    'summary': 'Processing failed'
                })

        # Save processing results
        with open(f"{self.results_dir}/comprehensive_processing_results.json", 'w') as f:
            json.dump(processing_results, f, indent=2, default=str)

        return processing_results

    def _analyze_figure_result(self, result: Dict, figure_file: str) -> Dict[str, Any]:
        """Analyze the result from robust pipeline processing"""

        analysis = {
            'figure': figure_file,
            'axes_detected': False,
            'data_extracted': False,
            'csv_created': False,
            'data_points_count': 0,
            'confidence': 0.0,
            'summary': 'Unknown'
        }

        try:
            if 'axis_detection_results' in result:
                best_method = result['axis_detection_results']['best_method']
                analysis['axes_detected'] = best_method.get('axes_detected', False)
                analysis['confidence'] = best_method.get('confidence', 0.0)

            if 'data_extraction_results' in result:
                data_results = result['data_extraction_results']
                analysis['data_points_count'] = len(data_results.get('data_points', []))
                analysis['data_extracted'] = analysis['data_points_count'] > 0

            if 'csv_results' in result:
                csv_results = result['csv_results']
                analysis['csv_created'] = csv_results.get('csv_generated', False)

            # Generate summary
            if analysis['csv_created']:
                analysis['summary'] = f"✅ SUCCESS: {analysis['data_points_count']} points → CSV"
            elif analysis['data_extracted']:
                analysis['summary'] = f"⚠️  PARTIAL: {analysis['data_points_count']} points, no CSV"
            elif analysis['axes_detected']:
                analysis['summary'] = f"🔍 AXES: detected but no data extracted"
            else:
                analysis['summary'] = f"❌ FAILED: no axes detected"

        except Exception as e:
            analysis['summary'] = f"❌ ANALYSIS ERROR: {str(e)}"

        return analysis

    def create_comprehensive_dataset(self, processing_results: Dict) -> Dict[str, Any]:
        """Create comprehensive dataset from all successful extractions"""

        print(f"\\n📊 CREATING COMPREHENSIVE DATASET")
        print(f"=" * 50)

        successful_extractions = [
            detail for detail in processing_results['processing_details']
            if detail.get('csv_created', False)
        ]

        print(f"📄 Found {len(successful_extractions)} successful extractions")

        if not successful_extractions:
            print(f"❌ No successful extractions found!")
            return {"error": "No data to combine"}

        # Combine all CSV files
        combined_data = []
        dataset_metadata = {
            'total_figures_processed': processing_results['total_figures'],
            'successful_extractions': len(successful_extractions),
            'total_data_points': 0,
            'source_files': []
        }

        for extraction in successful_extractions:
            figure_name = extraction['figure']
            base_name = os.path.splitext(figure_name)[0]

            # Look for corresponding CSV file
            csv_path = f"robust_extraction_results/{base_name}_simple_extracted.csv"

            if os.path.exists(csv_path):
                try:
                    df = pd.read_csv(csv_path)

                    # Add metadata columns
                    df['Source_Figure'] = figure_name
                    df['Source_Paper'] = self._extract_paper_name_from_figure(figure_name)
                    df['Extraction_Confidence'] = extraction.get('confidence', 0.0)
                    df['Data_Points_Count'] = len(df)

                    combined_data.append(df)
                    dataset_metadata['total_data_points'] += len(df)
                    dataset_metadata['source_files'].append({
                        'figure': figure_name,
                        'csv_file': csv_path,
                        'data_points': len(df)
                    })

                    print(f"  ✅ Added {len(df)} points from {figure_name}")

                except Exception as e:
                    print(f"  ❌ Error reading {csv_path}: {e}")

        if combined_data:
            # Combine all DataFrames
            final_dataset = pd.concat(combined_data, ignore_index=True)

            # Save comprehensive dataset
            comprehensive_csv = f"{self.final_output_dir}/comprehensive_cement_superplasticizer_data.csv"
            final_dataset.to_csv(comprehensive_csv, index=False)

            # Save metadata
            metadata_file = f"{self.final_output_dir}/dataset_metadata.json"
            with open(metadata_file, 'w') as f:
                json.dump(dataset_metadata, f, indent=2)

            # Generate summary statistics
            summary_stats = self._generate_dataset_summary(final_dataset, dataset_metadata)

            print(f"\\n🎯 COMPREHENSIVE DATASET CREATED!")
            print(f"  📄 File: {comprehensive_csv}")
            print(f"  📊 Total data points: {len(final_dataset)}")
            print(f"  📚 Source figures: {len(successful_extractions)}")

            return {
                'success': True,
                'dataset_file': comprehensive_csv,
                'metadata_file': metadata_file,
                'total_points': len(final_dataset),
                'source_figures': len(successful_extractions),
                'summary_stats': summary_stats
            }

        else:
            return {"error": "No data could be combined"}

    def _extract_paper_name_from_figure(self, figure_name: str) -> str:
        """Extract paper name from figure filename"""

        # Figure names are like: "paper_name_pageX_figY.ext"
        parts = figure_name.split('_')
        if len(parts) >= 2:
            # Join parts until we hit 'page'
            paper_parts = []
            for part in parts:
                if part.startswith('page'):
                    break
                paper_parts.append(part)
            return '_'.join(paper_parts)

        return figure_name.split('_')[0] if '_' in figure_name else figure_name

    def _generate_dataset_summary(self, dataset: pd.DataFrame, metadata: Dict) -> Dict[str, Any]:
        """Generate summary statistics for the dataset"""

        summary = {
            'data_overview': {
                'total_rows': len(dataset),
                'total_columns': len(dataset.columns),
                'unique_figures': len(dataset['Source_Figure'].unique()),
                'unique_papers': len(dataset['Source_Paper'].unique())
            },
            'coordinate_analysis': {
                'pixel_x_range': [int(dataset['Pixel_X'].min()), int(dataset['Pixel_X'].max())],
                'pixel_y_range': [int(dataset['Pixel_Y'].min()), int(dataset['Pixel_Y'].max())],
                'relative_x_range': [float(dataset['Relative_X'].min()), float(dataset['Relative_X'].max())],
                'relative_y_range': [float(dataset['Relative_Y'].min()), float(dataset['Relative_Y'].max())]
            },
            'quality_metrics': {
                'average_confidence': float(dataset['Extraction_Confidence'].mean()),
                'high_confidence_extractions': int((dataset['Extraction_Confidence'] > 0.6).sum()),
                'data_density_per_figure': float(dataset.groupby('Source_Figure').size().mean())
            }
        }

        return summary

def main():
    """Run comprehensive extraction pipeline"""

    pipeline = ComprehensiveExtractionPipeline()

    print(f"🚀 COMPREHENSIVE VISUAL DATA EXTRACTION PIPELINE")
    print(f"=" * 70)

    # Step 1: Extract all figures from PDFs
    figure_extraction = pipeline.extract_all_figures_from_papers()

    if 'error' in figure_extraction:
        print(f"❌ Figure extraction failed: {figure_extraction['error']}")
        return

    # Step 2: Process all figures with robust pipeline
    processing_results = pipeline.process_all_figures_with_robust_pipeline()

    if 'error' in processing_results:
        print(f"❌ Figure processing failed: {processing_results['error']}")
        return

    # Step 3: Create comprehensive dataset
    dataset_results = pipeline.create_comprehensive_dataset(processing_results)

    # Final summary
    print(f"\\n🏆 COMPREHENSIVE EXTRACTION COMPLETED!")
    print(f"=" * 60)

    print(f"📚 Papers processed: {figure_extraction['processed_papers']}")
    print(f"🖼️  Figures extracted: {figure_extraction['total_figures']}")
    print(f"🔧 Figures processed: {processing_results['successfully_processed']}")
    print(f"📐 Axes detected: {processing_results['axes_detected']}")
    print(f"📊 Data extracted: {processing_results['data_extracted']}")
    print(f"📄 CSV files created: {processing_results['csv_files_created']}")

    if dataset_results.get('success', False):
        print(f"\\n🎯 FINAL DATASET:")
        print(f"  📄 File: {dataset_results['dataset_file']}")
        print(f"  📊 Total data points: {dataset_results['total_points']:,}")
        print(f"  📚 Source figures: {dataset_results['source_figures']}")

        if 'summary_stats' in dataset_results:
            stats = dataset_results['summary_stats']
            print(f"  🎯 Unique papers: {stats['data_overview']['unique_papers']}")
            print(f"  📈 Average confidence: {stats['quality_metrics']['average_confidence']:.2f}")
            print(f"  📊 Points per figure: {stats['quality_metrics']['data_density_per_figure']:.1f}")

    else:
        print(f"\\n❌ Dataset creation failed")
        if 'error' in dataset_results:
            print(f"Error: {dataset_results['error']}")

    print(f"\\n📁 All results saved in:")
    print(f"  🖼️  Figures: {pipeline.figures_dir}/")
    print(f"  🔧 Processing: {pipeline.results_dir}/")
    print(f"  📊 Final data: {pipeline.final_output_dir}/")

if __name__ == "__main__":
    main()