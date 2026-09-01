#!/usr/bin/env python3
"""
Diagnostic script to understand why extraction is finding so little data
"""

import json
import pandas as pd

# Load the extraction results
with open('output_correlation/all_experiments.json', 'r') as f:
    data = json.load(f)

print("=" * 60)
print("EXTRACTION DIAGNOSTIC REPORT")
print("=" * 60)

# Overall statistics
total_papers = len(data)
papers_with_experiments = sum(1 for paper in data if paper['experiments'])
total_experiments = sum(len(paper['experiments']) for paper in data)

print(f"\n📊 Overall Statistics:")
print(f"  Total papers processed: {total_papers}")
print(f"  Papers with experiments: {papers_with_experiments}")
print(f"  Total experiments found: {total_experiments}")

# Extraction method breakdown
pattern_total = sum(paper['extraction_metadata']['pattern_based'] for paper in data)
table_total = sum(paper['extraction_metadata']['table_based'] for paper in data)
llm_total = sum(paper['extraction_metadata']['llm_based'] for paper in data)

print(f"\n🔧 Extraction Methods:")
print(f"  Pattern-based: {pattern_total} experiments")
print(f"  Table-based: {table_total} experiments")
print(f"  LLM-based: {llm_total} experiments")

# Check why LLM experiments aren't in final results
print(f"\n❓ LLM extracted {llm_total} but only {total_experiments} in final dataset")
print("  This suggests experiments are being filtered out during merging")

# Paper-by-paper analysis
print(f"\n📄 Paper-by-Paper Analysis:")
for i, paper in enumerate(data[:5], 1):  # First 5 papers
    print(f"\n  Paper {i}: {paper['file_name']}")
    print(f"    Pattern: {paper['extraction_metadata']['pattern_based']}")
    print(f"    Table: {paper['extraction_metadata']['table_based']}")
    print(f"    LLM: {paper['extraction_metadata']['llm_based']}")
    print(f"    Final: {len(paper['experiments'])} experiments")

    if paper['experiments']:
        for exp in paper['experiments'][:2]:  # First 2 experiments
            temp = exp.get('conditions', {}).get('temperature')
            shrinkage = exp.get('results', {}).get('linear_shrinkage')
            print(f"      Exp {exp.get('exp_id')}: {temp} → {shrinkage}")

# Check for common patterns in papers
print(f"\n🔍 Common Issues:")

# Check if papers are ceramics papers
ceramics_keywords = ['ceramic', 'sintering', 'shrinkage', 'alumina', 'zirconia']
papers_with_keywords = 0
for paper in data:
    file_name = paper['file_name'].lower()
    if any(keyword in file_name for keyword in ceramics_keywords):
        papers_with_keywords += 1

print(f"  Papers with ceramics keywords in filename: {papers_with_keywords}/{total_papers}")

# Check vision data
vision_data_count = sum(len(paper.get('vision_data', [])) for paper in data)
print(f"  Total vision extractions: {vision_data_count}")

# Sample of what was actually extracted
print(f"\n📝 Sample of Extracted Data:")
for paper in data:
    if paper['experiments']:
        print(f"\n  From {paper['file_name']}:")
        for exp in paper['experiments'][:3]:
            print(f"    {exp}")
        break

print("\n" + "=" * 60)
print("DIAGNOSIS COMPLETE")
print("=" * 60)