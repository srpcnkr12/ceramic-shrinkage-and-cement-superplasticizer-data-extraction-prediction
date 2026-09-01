# Concrete Processing Data Extraction System

## 🎯 Project Overview
This system extracts experimental data from concrete research papers to analyze relationships between mix designs, curing conditions, and mechanical properties. Adapted from the ceramic sintering extraction system with concrete-specific schemas and parameters.

## 📊 Key Advantages Over Ceramic Domain
- **Larger datasets** with more standardized reporting formats
- **Explicit mix designs** with clear component specifications
- **Consistent experimental variables** reported in standard units
- **Higher extraction success probability** due to format standardization

## 🏗️ System Architecture

### Core Components
1. **Concrete Data Schema** (`concrete_data_schema.py`)
   - Mix design components (cement, aggregates, water, admixtures)
   - Curing conditions (temperature, humidity, duration, method)
   - Mechanical properties (compressive/tensile strength, elastic modulus)
   - Fresh and durability properties

2. **Extraction Engine** (`concrete_extractor.py`)
   - Dual-pipeline: LLM + Regex extraction
   - Concrete-specific pattern recognition
   - Confidence scoring and validation

3. **Main Processor** (`concrete_main_processor.py`)
   - Google Drive integration for paper access
   - Batch processing capabilities
   - Comprehensive logging and error handling

## 📁 Directory Structure
```
Bitirme/
├── concrete_data_schema.py        # Data structures for concrete experiments
├── concrete_extractor.py          # Core extraction engine
├── concrete_main_processor.py     # Main processing pipeline
├── concrete_requirements.txt      # Python dependencies
├── CONCRETE_README.md             # This file
├── output_concrete/               # Processing outputs
├── downloaded_concrete_papers/    # Downloaded PDFs
└── concrete_results/              # Final analysis results
```

## 🚀 Quick Start

### Prerequisites
```bash
# Install dependencies
pip install -r concrete_requirements.txt

# Set up Google API key
export GOOGLE_API_KEY="your_gemini_api_key"
```

### Google Drive Setup
1. Create Google Cloud project and enable Drive API
2. Download `credentials.json` and place in project root
3. First run will prompt for Google Drive authorization

### Basic Usage

#### Test Setup
```bash
python concrete_main_processor.py --mode test
```

#### Process Concrete Papers
```bash
# Process up to 50 papers from Google Drive
python concrete_main_processor.py --mode process --max-papers 50

# Specify specific Drive folder
python concrete_main_processor.py --mode process --drive-folder-id "your_folder_id"
```

#### Analyze Results
```bash
python concrete_main_processor.py --mode analyze
```

### Direct API Usage
```python
from concrete_extractor import ConcreteDataProcessor

# Initialize processor
processor = ConcreteDataProcessor(api_key="your_api_key")

# Process single paper
experiments = processor.process_paper("paper.pdf", "paper_001")

# Save results
processor.extracted_experiments.extend(experiments)
processor.save_experiments_to_csv("results.csv")
processor.save_experiments_to_json("results.json")
```

## 📊 Extracted Parameters

### Mix Design Components
- **Cement content** (kg/m³)
- **Water content** (kg/m³)
- **Fine/coarse aggregates** (kg/m³)
- **Water/cement ratio**
- **Admixtures** (type and dosage)
- **Slump** (mm)
- **Air content** (%)

### Curing Conditions
- **Method** (water, moist, air, steam curing)
- **Temperature** (°C)
- **Relative humidity** (%)
- **Duration** (days)
- **Environment** (lab, outdoor, controlled)

### Testing Parameters
- **Test age** (days)
- **Loading rate** (MPa/s)
- **Specimen size** (mm)
- **Test standard** (ASTM, BS EN, etc.)

### Mechanical Properties
- **Compressive strength** (MPa)
- **Tensile strength** (MPa)
- **Flexural strength** (MPa)
- **Elastic modulus** (GPa)
- **Poisson's ratio**

### Durability Properties
- **Permeability** (m/s)
- **Chloride penetration** (coulombs)
- **Freeze-thaw resistance** (% retention)
- **Carbonation depth** (mm)

## 🔬 Extraction Methods

### 1. LLM-Based Extraction (Primary)
- **Gemini 1.5 Flash API** for context-aware parsing
- **Concrete-specific prompts** targeting mix designs
- **JSON schema validation** for structured output
- **High accuracy** for complex experimental descriptions

### 2. Regex Pattern Matching (Fallback)
- **Concrete-specific patterns** for common formats
- **Unit-aware extraction** (kg/m³, MPa, etc.)
- **Cross-validation** with LLM results
- **Robust backup** for standardized reports

### 3. Hybrid Processing
- **Multi-tier approach** based on document complexity
- **Confidence scoring** for extraction quality
- **Validation checks** against concrete engineering principles
- **Error handling** and recovery mechanisms

## 📈 Output Formats

### JSON Output
```json
{
  "metadata": {
    "total_papers": 50,
    "successful_papers": 47,
    "total_experiments": 234
  },
  "experiments": [
    {
      "exp_id": "concrete_paper_001_exp_1",
      "mix_design": {
        "components": [
          {"name": "Portland Cement", "type": "cement", "amount": {"value": 350, "unit": "kg/m3"}},
          {"name": "Water", "type": "water", "amount": {"value": 157.5, "unit": "kg/m3"}}
        ],
        "water_cement_ratio": {"value": 0.45, "unit": "ratio"}
      },
      "curing_condition": {
        "method": "water_curing",
        "temperature": {"value": 23, "unit": "°C"},
        "duration": {"value": 28, "unit": "days"}
      },
      "mechanical_properties": {
        "compressive_strength": {"value": 35.2, "unit": "MPa"}
      }
    }
  ]
}
```

### CSV Output
Flattened format with columns:
- `cement_content_kg_m3`, `water_cement_ratio`, `slump_mm`
- `curing_temperature_C`, `curing_duration_days`
- `compressive_strength_MPa`, `test_age_days`
- `confidence_score`, `extraction_method`, `validation_issues`

## 🛠️ Technical Features

### Data Quality Assurance
- **Validation functions** checking experiment completeness
- **Unit standardization** and conversion
- **Outlier detection** for unrealistic values
- **Cross-method verification** between LLM and regex

### Processing Efficiency
- **Batch processing** with rate limiting
- **Intermediate saves** every 10 papers
- **Memory optimization** for large document sets
- **Error recovery** and continuation from interruption

### Analysis Capabilities
- **Parameter coverage statistics**
- **Extraction method comparison**
- **Data quality metrics**
- **Correlation analysis preparation**

## 📊 Expected Improvements Over Ceramics

Based on Progress II report findings, concrete processing should achieve:
- **Higher extraction success rate** (>80% vs ~60% for ceramics)
- **Better parameter completeness** due to standardized reporting
- **More reliable correlations** from larger, consistent datasets
- **Practical engineering applications** with validated results

## 🔧 Configuration Options

### Environment Variables
```bash
GOOGLE_API_KEY="your_gemini_api_key"
DRIVE_FOLDER_ID="optional_specific_folder"
LOG_LEVEL="INFO"  # DEBUG, INFO, WARNING, ERROR
```

### Processing Parameters
```python
# In concrete_main_processor.py
MAX_PAPERS = 100           # Maximum papers per batch
RATE_LIMIT_DELAY = 2       # Seconds between API calls
CONFIDENCE_THRESHOLD = 0.5 # Minimum confidence for inclusion
```

## 📋 Validation and Quality Control

### Experiment Validation
- Required fields: mix_design, curing_condition, testing_condition
- Cement component presence in mix design
- Reasonable value ranges for all parameters
- Unit consistency and conversion

### Data Quality Metrics
- **Completeness score**: Percentage of filled parameters
- **Confidence distribution**: LLM vs regex extraction quality
- **Validation issues**: Count of failed validation checks
- **Cross-method agreement**: Consistency between extraction methods

## 🎓 Academic Integration

### Transition from Ceramics (Progress II Tasks)
- ✅ **Initial adaptation** of pipeline to concrete domain
- ✅ **Schema development** for concrete-specific parameters
- ✅ **Preprocessing tools** for mix design and properties
- ✅ **Pipeline refactoring** for concrete applicability
- 📋 **Documentation preparation** (this file)

### Next Steps (Final Report)
1. **Large-scale processing** of concrete literature corpus
2. **Correlation analysis** on extracted datasets
3. **Comparison with ceramic results** and lessons learned
4. **Optimization recommendations** for future materials domains

## 🤝 Contributing

This is an academic graduation project. For development:
1. Review the ceramic extraction lessons learned
2. Test with concrete papers in your domain
3. Validate extracted parameters against known literature values
4. Report issues or suggestions for improvement

## 📄 License
Academic use only. Research papers remain property of original publishers.

## 📞 Contact
For questions about the concrete extraction transition or technical implementation, refer to the Progress II report and ceramic system documentation.

---

**Note**: This concrete processing system implements the transition strategy outlined in Progress Report II, leveraging lessons learned from ceramic extraction while targeting the concrete domain's superior data standardization characteristics.