#!/usr/bin/env python3
"""
Test table + pattern extraction on all available papers
"""

import os
import json
import pandas as pd
from table_focused_extractor import TableFocusedExtractor
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_all_papers():
    """Test extraction on all downloaded papers"""
    papers_dir = "downloaded_superplasticizer_papers"

    if not os.path.exists(papers_dir):
        print(f"Papers directory not found: {papers_dir}")
        return

    # Get all PDF files
    pdf_files = [f for f in os.listdir(papers_dir) if f.endswith('.pdf')]

    if not pdf_files:
        print("No PDF files found")
        return

    print(f"Found {len(pdf_files)} PDF papers to test")

    extractor = TableFocusedExtractor()
    all_results = []

    # Test each paper
    for i, pdf_file in enumerate(pdf_files):
        pdf_path = os.path.join(papers_dir, pdf_file)
        paper_id = f"paper_{i+1:03d}"

        print(f"\n{'='*60}")
        print(f"Testing {i+1}/{len(pdf_files)}: {pdf_file}")
        print(f"{'='*60}")

        try:
            result = extractor.process_single_paper(pdf_path, paper_id)
            result['original_filename'] = pdf_file
            all_results.append(result)

            # Show immediate results
            print(f"Results for {pdf_file}:")
            print(f"  Tables found: {len(result['table_extraction'])}")
            print(f"  Pattern matches: {len(result['pattern_extraction'])}")

            # Show extracted data summary
            combined = result['combined_data']
            print(f"  Polymer data: {len(combined.get('polymer_data', {}))}")
            print(f"  Experimental data: {len(combined.get('experimental_data', {}))}")
            print(f"  Performance data: {len(combined.get('performance_data', {}))}")

            # Show specific extracted values
            if result['pattern_extraction']:
                print("  Pattern matches found:")
                for param, values in result['pattern_extraction'].items():
                    print(f"    {param}: {values}")

            if result['table_extraction']:
                print("  Table data found:")
                for table in result['table_extraction']:
                    if 'extracted_data' in table:
                        for param, values in table['extracted_data'].items():
                            print(f"    {param}: {values}")

        except Exception as e:
            print(f"Error processing {pdf_file}: {e}")
            result = {
                'paper_name': paper_id,
                'original_filename': pdf_file,
                'error': str(e)
            }
            all_results.append(result)

    # Save comprehensive results
    with open("all_papers_extraction_results.json", 'w') as f:
        json.dump(all_results, f, indent=2)

    # Generate summary report
    generate_summary_report(all_results)

    return all_results

def generate_summary_report(results):
    """Generate summary report of extraction results"""
    print(f"\n{'='*80}")
    print("EXTRACTION SUMMARY REPORT")
    print(f"{'='*80}")

    total_papers = len(results)
    successful_papers = len([r for r in results if 'error' not in r])

    print(f"Total papers processed: {total_papers}")
    print(f"Successful extractions: {successful_papers}")
    print(f"Failed extractions: {total_papers - successful_papers}")

    # Parameter coverage analysis
    parameter_stats = {
        'side_chain_length': 0,
        'molecular_weight': 0,
        'polymer_dosage': 0,
        'water_cement_ratio': 0,
        'slump_flow': 0,
        'yield_stress': 0,
        'compressive_strength': 0,
        'pdi': 0
    }

    table_stats = {
        'papers_with_tables': 0,
        'total_tables': 0,
        'relevant_tables': 0
    }

    # Analyze each paper
    extraction_details = []

    for result in results:
        if 'error' in result:
            continue

        paper_detail = {
            'filename': result['original_filename'],
            'tables': len(result['table_extraction']),
            'patterns': len(result['pattern_extraction']),
            'extracted_params': []
        }

        # Count tables
        if result['table_extraction']:
            table_stats['papers_with_tables'] += 1
            table_stats['total_tables'] += len(result['table_extraction'])

            for table in result['table_extraction']:
                if 'extracted_data' in table and table['extracted_data']:
                    table_stats['relevant_tables'] += 1

        # Count pattern matches
        for param in parameter_stats.keys():
            if param in result['pattern_extraction'] and result['pattern_extraction'][param]:
                parameter_stats[param] += 1
                paper_detail['extracted_params'].append(param)

        # Count table extractions
        for table in result['table_extraction']:
            if 'extracted_data' in table:
                for param in table['extracted_data'].keys():
                    if param in parameter_stats:
                        parameter_stats[param] += 1
                        if param not in paper_detail['extracted_params']:
                            paper_detail['extracted_params'].append(param)

        extraction_details.append(paper_detail)

    # Parameter coverage report
    print(f"\nPARAMETER COVERAGE:")
    print(f"{'Parameter':<20} {'Papers':<8} {'Coverage':<10}")
    print("-" * 40)

    for param, count in parameter_stats.items():
        coverage = f"{count}/{successful_papers}" if successful_papers > 0 else "0/0"
        percentage = f"({count/successful_papers*100:.1f}%)" if successful_papers > 0 else "(0%)"
        print(f"{param:<20} {count:<8} {coverage} {percentage}")

    # Table statistics
    print(f"\nTABLE EXTRACTION STATS:")
    print(f"Papers with tables: {table_stats['papers_with_tables']}/{successful_papers}")
    print(f"Total tables found: {table_stats['total_tables']}")
    print(f"Relevant tables: {table_stats['relevant_tables']}")

    # Best performing papers
    print(f"\nTOP PERFORMING PAPERS:")
    sorted_papers = sorted(extraction_details, key=lambda x: len(x['extracted_params']), reverse=True)

    for i, paper in enumerate(sorted_papers[:5]):
        print(f"{i+1}. {paper['filename']}")
        print(f"   Parameters extracted: {len(paper['extracted_params'])}")
        print(f"   Tables: {paper['tables']}, Patterns: {paper['patterns']}")
        print(f"   Params: {', '.join(paper['extracted_params'])}")

    # Create Excel summary
    create_excel_summary(extraction_details, parameter_stats, table_stats)

def create_excel_summary(extraction_details, parameter_stats, table_stats):
    """Create Excel summary of results"""

    # Paper-by-paper results
    papers_df = pd.DataFrame([
        {
            'Filename': detail['filename'],
            'Tables_Found': detail['tables'],
            'Pattern_Matches': detail['patterns'],
            'Parameters_Extracted': len(detail['extracted_params']),
            'Extracted_Parameters': ', '.join(detail['extracted_params'])
        }
        for detail in extraction_details
    ])

    # Parameter coverage
    params_df = pd.DataFrame([
        {
            'Parameter': param,
            'Papers_Found': count,
            'Coverage_Percentage': f"{count/len(extraction_details)*100:.1f}%" if extraction_details else "0%"
        }
        for param, count in parameter_stats.items()
    ])

    # Save to Excel
    with pd.ExcelWriter("Extraction_Summary_Report.xlsx") as writer:
        papers_df.to_excel(writer, sheet_name='Paper_Results', index=False)
        params_df.to_excel(writer, sheet_name='Parameter_Coverage', index=False)

    print(f"\nExcel summary saved: Extraction_Summary_Report.xlsx")

def analyze_image_coverage():
    """Analyze what data might be in images/figures that we're missing"""
    print(f"\nIMAGE/FIGURE DATA ANALYSIS:")
    print("="*50)

    # This would analyze what types of data are typically in figures
    image_data_types = [
        "Molecular structure diagrams",
        "XRD patterns",
        "SEM/TEM images",
        "Rheological curves (shear rate vs viscosity)",
        "Dose-response curves (dosage vs slump flow)",
        "Time-dependent properties",
        "Comparison charts/bar graphs",
        "Synthesis schemes"
    ]

    print("Types of data potentially in images/figures:")
    for i, data_type in enumerate(image_data_types, 1):
        print(f"{i}. {data_type}")

    print("\nNOTE: Table + Pattern extraction cannot capture:")
    print("- Data from graphs/charts")
    print("- Values from figures")
    print("- Molecular structure details")
    print("- Visual experimental setups")

    print("\nTo capture image data, we need working vision API or OCR")

if __name__ == "__main__":
    print("Testing table + pattern extraction on all papers...")
    results = test_all_papers()
    analyze_image_coverage()