# Ceramic Sintering Data Extraction System

## 🎯 Overview
Bu proje ceramik sintering makalelerinden deneysel veri çıkarıp shrinkage correlations bulmaya odaklanmaktadır.

## 📊 Achievements
- **1,002 experimental data points** extracted from 145+ research papers
- **13 parameters** analyzed (temperature, shrinkage, density, grain size, etc.)
- **5 statistically significant correlations** discovered
- **Best correlation**: Heating Rate vs Shrinkage (r = 0.704)

## 🏗️ System Components

### 1. LLM+Vision Extraction (`makale_isleme/`)
- **Primary system** using Gemini API
- **Vision extraction** from graphs, tables, and figures
- **Text extraction** using advanced NLP
- **Output**: 1,002 data points with 13 parameters

### 2. Pure Python Extraction (`python_extraction/`)
- **Backup system** using only regex patterns
- **No AI/LLM dependencies**
- **Pattern matching** for experimental data

### 3. AI Prediction Models (`ai_prediction_model/`)
- **Machine learning** for shrinkage prediction
- **Multiple algorithms** (Random Forest, LightGBM, etc.)
- **Model validation** and performance metrics

## 📈 Key Findings
### Significant Correlations Found
1. **Heating Rate vs Shrinkage**: r = 0.704 (very strong)
2. **Temperature vs Shrinkage**: r = 0.566 (strong)
3. **Particle Size vs Density**: r = 0.625 (strong)
4. **Shrinkage vs Density**: r = 0.375 (moderate)
5. **Temperature vs Grain Size**: r = 0.251 (weak but significant)

## 🚀 Usage
```bash
cd ceramic_shrinkage_project/makale_isleme
python main_correlation_processor.py
```

## ✅ Status: COMPLETED
This project successfully completed its research goals and transitioned to concrete processing domain.