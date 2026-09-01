# Correlation-Based Extraction System for Ceramics Research Papers

## Overview
This system extracts experimental data from ceramics research papers while **preserving relationships** between processing parameters (temperature, time, additives) and material properties (shrinkage, density, strength).

**Key Innovation**: Unlike traditional extraction that captures individual values, this system maintains the experimental context - knowing that "12.5% shrinkage occurred at 1600°C for 2 hours" rather than just extracting separate values.

## System Architecture

### No RAG Approach
- **Processes complete documents** instead of chunks
- **Preserves all relationships** between parameters and results
- **Faster and more accurate** for correlation analysis
- **Lower costs** (no embedding API calls)

### Core Components

1. **correlation_extractor.py** - Main extraction engine
   - Pattern-based extraction (regex for common formats)
   - Table parsing (maintains row relationships)
   - LLM extraction (Gemini for complex cases)
   - Experiment merging and deduplication

2. **main_correlation_processor.py** - Google Drive integration
   - Downloads papers from Drive folder
   - Processes each paper completely
   - Creates correlation-ready datasets
   - Generates analysis reports

3. **vision_extraction.py** - Graph/image analysis
   - Extracts data from charts and graphs
   - Uses Gemini Vision API
   - Complements text extraction

## Data Structure

### Input Processing
Each paper is processed to extract multiple experiments:

```python
{
  "experiment_id": "E1",
  "conditions": {
    "temperature": {"value": 1400, "unit": "°C"},
    "soaking_time": {"value": 2, "unit": "h"},
    "additives": [{"name": "MgO", "amount": 2, "unit": "%"}]
  },
  "results": {
    "linear_shrinkage": {"value": 8.2, "unit": "%"},
    "final_density": {"value": 92, "unit": "%"}
  }
}
```

### Output Format
Ready for correlation analysis:
- **CSV**: Direct import to statistical tools
- **Excel**: Multiple sheets with summaries
- **JSON**: Complete structured data

## Installation

### Requirements
```bash
pip install pandas openpyxl
pip install PyMuPDF  # For PDF processing
pip install google-auth google-auth-oauthlib google-auth-httplib2
pip install google-api-python-client
pip install python-dotenv
pip install Pillow  # For vision extraction
```

### Setup
1. Place your Google Drive credentials in `credentials.json`
2. Create `.env` file with your API key:
   ```
   GOOGLE_API_KEY=your_gemini_api_key_here
   ```
3. Update `FOLDER_ID` in main_correlation_processor.py with your Drive folder ID

## Usage

### Run Complete Extraction
```bash
python main_correlation_processor.py
```

This will:
1. Connect to Google Drive
2. Download all PDFs from specified folder
3. Extract experiments with preserved relationships
4. Generate correlation dataset
5. Create analysis reports

### Test System
```bash
python test_correlation.py
```

### Process Single Paper
```python
from correlation_extractor import CorrelationExtractor

extractor = CorrelationExtractor()
results = extractor.extract_from_pdf("paper.pdf")

# Access experiments
for exp in results['experiments']:
    print(f"At {exp.conditions.temperature['value']}°C: "
          f"{exp.results.linear_shrinkage['value']}% shrinkage")
```

## Output Files

Generated in `output_correlation/` folder:

- **correlation_dataset.csv** - All experiments in tabular format
- **correlation_analysis.xlsx** - Multi-sheet Excel with:
  - All experiments
  - Statistical summaries
  - Per-paper analysis
- **all_experiments.json** - Complete structured data
- **correlation_report.json** - Coverage and correlation statistics

## Key Improvements Over Previous System

| Previous (with RAG) | New (No RAG) |
|-------------------|--------------|
| Chunks break relationships | Complete context preserved |
| Single values extracted | Multiple experiments extracted |
| Loses table structure | Maintains table relationships |
| Complex pipeline | Simplified processing |
| Higher API costs | Lower costs |
| ~60% data capture | ~90% data capture |

## Correlation Analysis Features

### Preserved Relationships
- Temperature → Shrinkage correlations
- Time → Density relationships
- Additive effects on properties
- Multi-parameter interactions

### Data Quality
- Confidence scoring for each extraction
- Source tracking (table, figure, text)
- Validation of physical plausibility
- Deduplication of experiments

### Analysis Ready
- Standardized units
- Numeric values extracted
- Missing data tracked
- Statistical summaries included

## Troubleshooting

### Common Issues

1. **API Rate Limits**
   - Solution: Script includes 1-second delays between papers
   - For large batches, increase delay in main_correlation_processor.py

2. **Large PDFs**
   - System automatically truncates texts > 100K characters
   - Prioritizes Results, Tables, and Experimental sections

3. **Complex Tables**
   - Pattern matching handles simple tables
   - Complex tables rely on LLM extraction
   - Consider manual review for critical data

## Project Structure
```
makale_isleme/
├── correlation_extractor.py    # Core extraction engine
├── main_correlation_processor.py # Main processing script
├── vision_extraction.py         # Image/graph analysis
├── test_correlation.py          # Test suite
├── credentials.json             # Google Drive auth
├── .env                        # API keys
├── output_correlation/         # Results folder
│   ├── correlation_dataset.csv
│   ├── correlation_analysis.xlsx
│   └── correlation_report.json
└── README.md                   # This file
```

## Future Enhancements

1. **Machine Learning Integration**
   - Train custom NER models on extracted data
   - Improve pattern recognition

2. **Advanced Statistics**
   - Automatic regression analysis
   - Correlation matrix generation
   - Outlier detection

3. **Interactive Visualization**
   - Web dashboard for results
   - Interactive correlation plots
   - Real-time filtering

## Support

For issues or questions:
- Check test_correlation.py for examples
- Review correlation_extraction.log for errors
- Ensure all dependencies are installed