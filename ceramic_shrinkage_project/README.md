# Ceramic Sintering Data Extraction and Correlation Analysis

## 🎯 Project Overview
This project extracts experimental data from ceramic research papers to find correlations between sintering parameters (temperature, time, etc.) and material properties (shrinkage, density, strength). The system processes PDFs from Google Drive and uses multiple extraction methods to maximize data coverage.

## 📊 Key Results
- **1,002 experimental data points** extracted from 145+ research papers
- **13 parameters** analyzed (temperature, shrinkage, density, grain size, etc.)
- **5 statistically significant correlations** discovered
- **Best correlation**: Heating Rate vs Shrinkage (r = 0.704)

## 🏗️ System Architecture

### 1. LLM+Vision Extraction (`makale_isleme/`)
- **Primary system** using Gemini 1.5 Flash API
- **Vision extraction** from graphs, tables, and figures
- **Text extraction** using advanced NLP
- **Output**: 1,002 data points with 13 parameters

### 2. Pure Python Extraction (`python_extraction/`)
- **Backup system** using only regex patterns
- **No AI/LLM dependencies** (teacher requirement)
- **Pattern matching** for experimental data
- **Output**: Processing in progress

### 3. Comparison Framework
- **Side-by-side analysis** of both extraction methods
- **Parameter coverage comparison**
- **Correlation strength validation**

## 📁 Directory Structure

```
Bitirme/
├── makale_isleme/                    # Main LLM+Vision extraction system
│   ├── correlation_extractor.py     # Core extraction engine
│   ├── main_correlation_processor.py # Google Drive integration
│   ├── vision_extraction.py         # Vision AI for graphs/tables
│   └── output_correlation/          # Results (excluded from git)
│
├── python_extraction/               # Pure Python backup system
│   ├── pure_python_extractor.py     # Regex-based extraction
│   ├── main_python_processor.py     # Main processing script
│   └── output_python/              # Results (excluded from git)
│
├── comparison_analysis.py           # Compare both methods
└── README.md                       # This file
```

## 🚀 Quick Start

### Prerequisites
```bash
pip install -r requirements.txt
```

### Setup Google Drive API
1. Create Google Cloud project
2. Enable Google Drive API
3. Download `credentials.json`
4. Place in project root

### Run LLM+Vision Extraction
```bash
cd makale_isleme/
python main_correlation_processor.py
```

### Run Pure Python Extraction
```bash
cd python_extraction/
python main_python_processor.py
```

### Compare Results
```bash
python comparison_analysis.py
```

## 📈 Key Findings

### Significant Correlations Found
1. **Heating Rate vs Shrinkage**: r = 0.704 (very strong)
2. **Temperature vs Shrinkage**: r = 0.566 (strong)
3. **Particle Size vs Density**: r = 0.625 (strong)
4. **Shrinkage vs Density**: r = 0.375 (moderate)
5. **Temperature vs Grain Size**: r = 0.251 (weak but significant)

### Parameter Coverage
- **Temperature**: 594 measurements (500-2100°C)
- **Linear Shrinkage**: 255 measurements (0-49%)
- **Final Density**: 146 measurements
- **Heating Rate**: 456 measurements
- **Soaking Time**: 301 measurements
- **Grain Size**: 116 measurements
- **Flexural Strength**: 150 measurements
- **Porosity**: 156 measurements

## 🔬 Methodology

### Data Sources
- **242 PDF research papers** from Google Drive
- **Ceramics and materials science journals**
- **Sintering experiments** focus

### Extraction Methods
1. **Pattern Recognition**: Regex patterns for experimental data
2. **Table Parsing**: Structured data extraction from tables
3. **Vision AI**: Graph and figure data extraction
4. **LLM Processing**: Context-aware parameter extraction

### Quality Assurance
- **Confidence scoring** for each extracted experiment
- **Deduplication** algorithms
- **Statistical validation** of correlations
- **Cross-method comparison**

## 🛠️ Technical Details

### Dependencies
- **Google Drive API**: Paper access
- **Gemini 1.5 Flash**: LLM processing
- **PyPDF2/PyMuPDF**: PDF text extraction
- **pdfplumber**: Table extraction
- **pandas/scipy**: Data analysis
- **OpenPyXL**: Excel output

### Features
- **Multi-tier processing** based on document size
- **Vision extraction** from graphs and charts
- **Correlation analysis** with statistical significance
- **Multiple output formats** (CSV, Excel, JSON)
- **Comprehensive logging** and progress tracking

## 📊 Output Files

### Main Results
- `COMPREHENSIVE_ALL_PARAMETERS.csv` - Complete dataset
- `COMPREHENSIVE_ANALYSIS.xlsx` - Excel workbook with analysis
- `vision_extracted_data.csv` - Vision-specific extractions

### Analysis Reports
- Correlation matrices with p-values
- Parameter coverage statistics
- Method comparison reports

## 🎓 Academic Context
This is a graduation thesis project focusing on:
- **Data mining** from scientific literature
- **Materials science** correlation discovery
- **AI/ML applications** in research automation
- **Ceramic sintering** parameter optimization

## 🔒 Privacy & Security
- Credentials and tokens excluded from repository
- Large output files excluded to stay within GitHub limits
- Research papers not included (copyright protection)

## 🤝 Contributing
This is an academic project. For questions or collaboration:
- Review the methodology in source code
- Check analysis results in output files
- Compare extraction methods using comparison framework

## 📄 License
Academic use only. Research papers remain property of original publishers.

---

**Note**: This repository contains the code and methodology only. Actual research papers and large output files are excluded for size and copyright reasons.