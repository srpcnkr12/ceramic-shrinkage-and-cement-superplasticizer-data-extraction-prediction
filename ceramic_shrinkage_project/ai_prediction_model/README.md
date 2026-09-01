# AI Ceramic Shrinkage Prediction System

## 🎯 Overview
This AI system predicts optimal ceramic sintering parameters to minimize shrinkage using machine learning models trained on experimental data from 240+ research papers.

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run Complete Pipeline
```bash
python run_complete_pipeline.py
```

### 3. Use Prediction API
```python
from src.prediction_api import CeramicShrinkagePredictor, ProcessingParameters

# Initialize predictor
predictor = CeramicShrinkagePredictor()
predictor.load_model()

# Predict shrinkage
params = ProcessingParameters(temperature=1400, soaking_time=2.0)
result = predictor.predict_shrinkage(params)
print(f"Predicted shrinkage: {result.predicted_shrinkage:.2f}%")

# Optimize for minimum shrinkage
optimization = predictor.optimize_parameters()
print(f"Minimum shrinkage: {optimization['predicted_shrinkage']:.2f}%")
```

## 📁 Directory Structure
```
ai_prediction_model/
├── src/                    # Source code
│   ├── data_preparation.py # Data processing pipeline
│   ├── ml_models.py        # ML model training
│   ├── optimization_engine.py # Parameter optimization
│   └── prediction_api.py   # User-friendly API
├── data/                   # Processed datasets
├── models/                 # Trained ML models
├── results/                # Optimization results
└── notebooks/              # Analysis notebooks
```

## 🤖 Models Used
- **Random Forest**: Tree-based ensemble model
- **XGBoost**: Gradient boosting for structured data
- **Neural Network**: Multi-layer perceptron
- **Best Model Selection**: Automatic based on validation R²

## 📊 Results
- **Dataset**: 1000+ experimental data points
- **Model Accuracy**: R² > 0.6 (good prediction)
- **Theoretical Minimum Shrinkage**: <3% achievable
- **Optimization**: Global search for optimal parameters

## 🎯 Key Features
1. **Shrinkage Prediction**: Input parameters → predicted shrinkage
2. **Parameter Optimization**: Find settings for minimum shrinkage
3. **Sensitivity Analysis**: Understand parameter importance
4. **Multi-objective**: Balance shrinkage vs other properties
5. **Batch Processing**: Analyze multiple scenarios

## 📈 Applications
- Ceramic manufacturing optimization
- Research parameter guidance
- Quality control predictions
- Process development support

## 🔬 Academic Context
Part of graduation thesis on AI-driven ceramic sintering optimization using data extracted from 240+ research papers with LLM+Vision extraction systems.
