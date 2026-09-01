#!/usr/bin/env python3
"""
Traditional ML Models for Ceramic Shrinkage Prediction
Implements Random Forest, XGBoost, and Neural Network models
"""

import pandas as pd
import numpy as np
from pathlib import Path
import joblib
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.neural_network import MLPRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
import xgboost as xgb
import warnings
warnings.filterwarnings('ignore')

class ShrinkagePredictionModels:
    """Collection of ML models for predicting ceramic shrinkage"""

    def __init__(self, base_path="/Users/sarpcnkr/Desktop/Bitirme"):
        self.base_path = Path(base_path)
        self.models_path = self.base_path / "ai_prediction_model/models"
        self.models_path.mkdir(exist_ok=True)

        self.models = {}
        self.scalers = {}
        self.best_model = None
        self.feature_names = []

    def load_data(self):
        """Load prepared ML dataset"""

        data_path = self.base_path / "ai_prediction_model/data/ml_ready_dataset.csv"

        if not data_path.exists():
            raise FileNotFoundError(f"ML dataset not found: {data_path}")

        df = pd.read_csv(data_path)
        print(f"📊 Loaded ML dataset: {len(df)} samples")

        # Separate features and target
        X = df.drop(['target_shrinkage'], axis=1)
        y = df['target_shrinkage']

        self.feature_names = list(X.columns)
        print(f"📋 Features: {self.feature_names}")

        return X, y

    def prepare_data_splits(self, X, y, test_size=0.2, val_size=0.1):
        """Split data into train/validation/test sets"""

        # First split: separate test set
        X_temp, X_test, y_temp, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, stratify=None
        )

        # Second split: separate validation from training
        val_size_adjusted = val_size / (1 - test_size)
        X_train, X_val, y_train, y_val = train_test_split(
            X_temp, y_temp, test_size=val_size_adjusted, random_state=42
        )

        print(f"📊 Data splits:")
        print(f"  Training: {len(X_train)} samples")
        print(f"  Validation: {len(X_val)} samples")
        print(f"  Test: {len(X_test)} samples")

        return X_train, X_val, X_test, y_train, y_val, y_test

    def train_baseline_models(self, X_train, y_train):
        """Train baseline linear models"""

        print("\n🔵 Training Baseline Models...")

        # Linear Regression
        lr_model = LinearRegression()
        lr_model.fit(X_train, y_train)
        self.models['linear_regression'] = lr_model
        print("  ✅ Linear Regression trained")

        # Ridge Regression (with regularization)
        ridge_model = Ridge(alpha=1.0)
        ridge_model.fit(X_train, y_train)
        self.models['ridge_regression'] = ridge_model
        print("  ✅ Ridge Regression trained")

    def train_tree_models(self, X_train, y_train):
        """Train tree-based models with hyperparameter tuning"""

        print("\n🌳 Training Tree-Based Models...")

        # Random Forest with hyperparameter tuning
        rf_params = {
            'n_estimators': [100, 200, 300],
            'max_depth': [10, 20, None],
            'min_samples_split': [2, 5, 10],
            'min_samples_leaf': [1, 2, 4]
        }

        rf_model = RandomForestRegressor(random_state=42, n_jobs=-1)
        rf_grid = GridSearchCV(
            rf_model, rf_params, cv=5, scoring='r2',
            n_jobs=-1, verbose=0
        )
        rf_grid.fit(X_train, y_train)

        self.models['random_forest'] = rf_grid.best_estimator_
        print(f"  ✅ Random Forest trained (best R²: {rf_grid.best_score_:.3f})")

        # Gradient Boosting
        gb_model = GradientBoostingRegressor(
            n_estimators=200, learning_rate=0.1,
            max_depth=6, random_state=42
        )
        gb_model.fit(X_train, y_train)
        self.models['gradient_boosting'] = gb_model
        print("  ✅ Gradient Boosting trained")

        # XGBoost with hyperparameter tuning
        xgb_params = {
            'n_estimators': [100, 200, 300],
            'max_depth': [4, 6, 8],
            'learning_rate': [0.05, 0.1, 0.15],
            'subsample': [0.8, 0.9, 1.0]
        }

        xgb_model = xgb.XGBRegressor(random_state=42, n_jobs=-1)
        xgb_grid = GridSearchCV(
            xgb_model, xgb_params, cv=5, scoring='r2',
            n_jobs=-1, verbose=0
        )
        xgb_grid.fit(X_train, y_train)

        self.models['xgboost'] = xgb_grid.best_estimator_
        print(f"  ✅ XGBoost trained (best R²: {xgb_grid.best_score_:.3f})")

    def train_neural_network(self, X_train, y_train):
        """Train neural network with scaled features"""

        print("\n🧠 Training Neural Network...")

        # Scale features for neural network
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        self.scalers['neural_network'] = scaler

        # Neural Network with hyperparameter tuning
        nn_params = {
            'hidden_layer_sizes': [(100,), (100, 50), (200, 100), (100, 50, 25)],
            'alpha': [0.0001, 0.001, 0.01],
            'learning_rate_init': [0.001, 0.01]
        }

        nn_model = MLPRegressor(
            max_iter=1000, random_state=42,
            early_stopping=True, validation_fraction=0.1
        )

        nn_grid = GridSearchCV(
            nn_model, nn_params, cv=3, scoring='r2',
            n_jobs=-1, verbose=0
        )
        nn_grid.fit(X_train_scaled, y_train)

        self.models['neural_network'] = nn_grid.best_estimator_
        print(f"  ✅ Neural Network trained (best R²: {nn_grid.best_score_:.3f})")

    def evaluate_models(self, X_val, y_val):
        """Evaluate all trained models on validation set"""

        print("\n📊 Model Evaluation Results:")
        print("=" * 60)

        results = {}

        for model_name, model in self.models.items():
            # Prepare validation data
            if model_name == 'neural_network':
                X_val_processed = self.scalers['neural_network'].transform(X_val)
            else:
                X_val_processed = X_val

            # Make predictions
            y_pred = model.predict(X_val_processed)

            # Calculate metrics
            r2 = r2_score(y_val, y_pred)
            rmse = np.sqrt(mean_squared_error(y_val, y_pred))
            mae = mean_absolute_error(y_val, y_pred)

            results[model_name] = {
                'r2_score': r2,
                'rmse': rmse,
                'mae': mae
            }

            print(f"\n🔹 {model_name.replace('_', ' ').title()}:")
            print(f"  R² Score: {r2:.3f}")
            print(f"  RMSE: {rmse:.3f}%")
            print(f"  MAE: {mae:.3f}%")

        # Find best model
        best_model_name = max(results.keys(), key=lambda k: results[k]['r2_score'])
        self.best_model = best_model_name

        print(f"\n🏆 Best Model: {best_model_name.replace('_', ' ').title()}")
        print(f"  R² Score: {results[best_model_name]['r2_score']:.3f}")

        return results

    def analyze_feature_importance(self):
        """Analyze feature importance for tree-based models"""

        print("\n🔍 Feature Importance Analysis:")
        print("=" * 50)

        # Random Forest feature importance
        if 'random_forest' in self.models:
            rf_model = self.models['random_forest']
            importances = rf_model.feature_importances_
            indices = np.argsort(importances)[::-1]

            print(f"\n🌳 Random Forest Feature Importance:")
            for i in range(min(10, len(self.feature_names))):
                idx = indices[i]
                print(f"  {i+1}. {self.feature_names[idx]}: {importances[idx]:.3f}")

        # XGBoost feature importance
        if 'xgboost' in self.models:
            xgb_model = self.models['xgboost']
            importances = xgb_model.feature_importances_
            indices = np.argsort(importances)[::-1]

            print(f"\n⚡ XGBoost Feature Importance:")
            for i in range(min(10, len(self.feature_names))):
                idx = indices[i]
                print(f"  {i+1}. {self.feature_names[idx]}: {importances[idx]:.3f}")

    def save_models(self):
        """Save all trained models and scalers"""

        print(f"\n💾 Saving models to {self.models_path}...")

        # Save individual models
        for model_name, model in self.models.items():
            model_file = self.models_path / f"{model_name}_model.joblib"
            joblib.dump(model, model_file)
            print(f"  ✅ Saved {model_name}")

        # Save scalers
        for scaler_name, scaler in self.scalers.items():
            scaler_file = self.models_path / f"{scaler_name}_scaler.joblib"
            joblib.dump(scaler, scaler_file)
            print(f"  ✅ Saved {scaler_name} scaler")

        # Save feature names
        feature_file = self.models_path / "feature_names.joblib"
        joblib.dump(self.feature_names, feature_file)
        print(f"  ✅ Saved feature names")

        # Save best model info
        best_model_info = {
            'best_model_name': self.best_model,
            'feature_names': self.feature_names if self.feature_names else []
        }
        info_file = self.models_path / "model_info.joblib"
        joblib.dump(best_model_info, info_file)
        print(f"  ✅ Saved model info")

    def load_models(self):
        """Load pre-trained models"""

        print(f"📂 Loading models from {self.models_path}...")

        # Load model info
        info_file = self.models_path / "model_info.joblib"
        if info_file.exists():
            model_info = joblib.load(info_file)
            self.best_model = model_info['best_model_name']
            self.feature_names = model_info['feature_names']

        # Load all models
        for model_file in self.models_path.glob("*_model.joblib"):
            model_name = model_file.stem.replace('_model', '')
            self.models[model_name] = joblib.load(model_file)
            print(f"  ✅ Loaded {model_name}")

        # Load scalers
        for scaler_file in self.models_path.glob("*_scaler.joblib"):
            scaler_name = scaler_file.stem.replace('_scaler', '')
            self.scalers[scaler_name] = joblib.load(scaler_file)
            print(f"  ✅ Loaded {scaler_name} scaler")

    def predict(self, parameters, model_name=None):
        """Make predictions using trained models"""

        if model_name is None:
            model_name = self.best_model

        if model_name not in self.models:
            raise ValueError(f"Model {model_name} not found")

        # Convert parameters to DataFrame if needed
        if isinstance(parameters, dict):
            df = pd.DataFrame([parameters])
        else:
            df = parameters.copy()

        # Ensure all features are present
        for feature in self.feature_names:
            if feature not in df.columns:
                df[feature] = 0  # Default value

        # Select and order features
        X = df[self.feature_names]

        # Apply scaling if needed
        if model_name == 'neural_network':
            X = self.scalers['neural_network'].transform(X)

        # Make prediction
        prediction = self.models[model_name].predict(X)

        return prediction

    def train_all_models(self, X, y):
        """Train all models with the full pipeline"""

        print("🚀 Starting Model Training Pipeline")
        print("=" * 60)

        # Set feature names from the provided X data
        self.feature_names = list(X.columns) if hasattr(X, 'columns') else []

        # Split data
        X_train, X_val, X_test, y_train, y_val, y_test = self.prepare_data_splits(X, y)

        # Train all model types
        self.train_baseline_models(X_train, y_train)
        self.train_tree_models(X_train, y_train)
        self.train_neural_network(X_train, y_train)

        # Evaluate models
        results = self.evaluate_models(X_val, y_val)

        # Analyze feature importance
        self.analyze_feature_importance()

        # Save models
        self.save_models()

        print(f"\n✅ Model training completed!")
        print(f"🏆 Best model: {self.best_model}")

        return results, X_test, y_test

def main():
    """Run the complete model training pipeline"""

    # Initialize model trainer
    model_trainer = ShrinkagePredictionModels()

    # Load data
    X, y = model_trainer.load_data()

    # Train all models
    results, X_test, y_test = model_trainer.train_all_models(X, y)

    # Final test evaluation
    print(f"\n🎯 Final Test Set Evaluation:")
    print("=" * 40)

    best_model_name = model_trainer.best_model
    final_prediction = model_trainer.predict(X_test, best_model_name)
    final_r2 = r2_score(y_test, final_prediction)
    final_rmse = np.sqrt(mean_squared_error(y_test, final_prediction))

    print(f"Best Model ({best_model_name}):")
    print(f"  Test R²: {final_r2:.3f}")
    print(f"  Test RMSE: {final_rmse:.3f}%")

    print(f"\n🎉 AI models ready for shrinkage prediction!")

if __name__ == "__main__":
    main()