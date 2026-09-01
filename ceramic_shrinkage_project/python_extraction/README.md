# Pure Python Extraction System

## Overview
This is a pure Python extraction system that extracts experimental data from ceramic research papers WITHOUT using any LLM or AI. It uses only:
- Regular expressions (regex) for pattern matching
- PDF parsing libraries
- Table extraction
- Text analysis

## Features
- **No LLM Required**: Works entirely with pattern matching
- **Multiple Extraction Methods**:
  - Text pattern extraction
  - Table parsing
  - Correlation detection
- **Comprehensive Data Points**:
  - Temperature, time, heating/cooling rates
  - Shrinkage (linear and volumetric)
  - Density, porosity, grain size
  - Additives and atmosphere
  - Mechanical properties

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Copy credentials from parent directory:
```bash
cp ../credentials.json .
```

## Usage

### Test with Single Paper
```bash
python test_python_extraction.py
```

### Process All Papers from Google Drive
```bash
python main_python_processor.py
```

### Extract from Local PDF
```bash
python pure_python_extractor.py /path/to/paper.pdf
```

## Files

- `pure_python_extractor.py` - Core extraction engine with regex patterns
- `main_python_processor.py` - Google Drive integration and batch processing
- `test_python_extraction.py` - Test script for single paper
- `requirements.txt` - Python dependencies

## Output

The system generates:
- `output_python/all_experiments.json` - All extracted experiments in JSON
- `output_python/correlation_dataset.csv` - CSV for correlation analysis
- `output_python/python_analysis.xlsx` - Excel with statistics
- `output_python/analysis_report.json` - Analysis summary

## How It Works

1. **Text Extraction**: Uses PyMuPDF to extract text from PDFs
2. **Pattern Matching**: Applies regex patterns to find experimental data
3. **Table Parsing**: Uses pdfplumber to extract data from tables
4. **Correlation Detection**: Finds sentences that correlate parameters
5. **Deduplication**: Removes duplicate experiments
6. **Confidence Scoring**: Rates extraction quality based on completeness

## Patterns Used

The system looks for patterns like:
- "sintered at 1400°C for 2 hours"
- "linear shrinkage was 8.2%"
- "density reached 92%"
- "grain size of 1.2 µm"
- Table structures with temperature/shrinkage/density columns

## Limitations

- May miss complex or unusual data formats
- Cannot understand context like an LLM
- Requires consistent formatting in papers
- May extract false positives from similar patterns

## Comparison with LLM System

| Feature | Pure Python | LLM System |
|---------|------------|------------|
| Speed | Fast | Slower |
| Accuracy | Moderate | High |
| Context Understanding | None | Excellent |
| Cost | Free | API costs |
| Offline | Yes | No |
| Customization | Pattern-based | Prompt-based |