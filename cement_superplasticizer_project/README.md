# Cement Superplasticizer Data Extraction Project

## 🎯 Overview
Bu proje cement superplasticizer (PCE) makalelerinden deneysel veri çıkarmaya odaklanmaktadır.

## 📊 Target Format
Çıkarılan veriler mevcut Excel formatına uygun şekilde yapılandırılmaktadır:
- Polymer molecular structure (backbone monomer, side chain type, etc.)
- Experimental conditions (dosage, w/c ratio, cement type)
- Performance results (slump flow, yield stress, compressive strength)

## 🗂️ Files
- `cement_superplasticizer_schema.py` - Data schema definitions
- `superplasticizer_extractor.py` - Basic extraction engine
- `enhanced_superplasticizer_extractor.py` - Advanced multi-modal extraction
- `quick_enhanced_extractor.py` - Optimized version
- `test_vision_extraction.py` - Vision API testing

## 📂 Data Source
Google Drive folder: "Cement Superplasticizer - Articles"
- Folder ID: `1EYZ7MA2GB533RpjUESCxqrW_17STDvRy`
- Contains 25+ PDF papers

## 🚀 Usage
```bash
cd cement_superplasticizer_project
python superplasticizer_extractor.py
```

## 📈 Progress
- ✅ Basic text extraction working
- ✅ Google Drive integration
- ✅ Excel output format
- 🔄 Vision extraction (API endpoint updating)
- ⏳ Table extraction optimization

## 🎯 Next Steps
1. Fix vision API with updated Gemini models
2. Improve numerical data extraction
3. Process all 25 papers
4. Validate extracted data quality