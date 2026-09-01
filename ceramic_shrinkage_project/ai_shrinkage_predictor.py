#!/usr/bin/env python3
"""
AI-Powered Shrinkage Prediction and Optimization System
Predicts optimal processing parameters for minimum shrinkage in ceramic sintering
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error, r2_score
from scipy.optimize import minimize, differential_evolution
import warnings
warnings.filterwarnings('ignore')

class ShrinkagePredictor:
    """AI model to predict and optimize ceramic shrinkage"""

    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.feature_names = []
        self.trained = False

    def load_data(self):
        """Load the comprehensive experimental data"""

        # Try to load from both systems
        data_sources = [
            "makale_isleme/output_correlation/COMPREHENSIVE_ALL_PARAMETERS.csv",
            "python_extraction/output_python/correlation_dataset.csv",
            "makale_isleme/output_correlation/vision_extracted_data.csv"
        ]

        all_data = []

        for source in data_sources:
            try:
                df = pd.read_csv(source)
                print(f"Loaded {len(df)} records from {source}")
                all_data.append(df)
            except FileNotFoundError:
                print(f"File not found: {source}")
                continue

        if not all_data:
            raise FileNotFoundError("No data files found for training")

        # Combine all data sources
        combined_df = pd.concat(all_data, ignore_index=True)

        # Standardize column names
        combined_df.columns = combined_df.columns.str.lower().str.replace('_c', '').str.replace('_pct', '').str.replace('_h', '_time').str.replace('_um', '_size')

        return combined_df

    def prepare_features(self, df):
        """Prepare features for machine learning"""

        # Define input features (processing parameters)
        input_features = [
            'temperature', 'soaking_time', 'heating_rate', 'cooling_rate',
            'particle_size', 'green_density', 'final_density'
        ]

        # Find available features in the dataset
        available_features = []
        for feature in input_features:
            possible_names = [
                feature,
                f"{feature}_c",
                f"{feature}_pct",
                f"{feature}_h",
                f"{feature}_um",
                f"{feature}_c_min"
            ]

            for name in possible_names:
                if name in df.columns:
                    available_features.append(name)
                    break

        # Target variable (what we want to minimize)
        target_candidates = ['linear_shrinkage', 'shrinkage', 'linear_shrinkage_pct']
        target_column = None

        for candidate in target_candidates:
            if candidate in df.columns:
                target_column = candidate
                break

        if target_column is None:
            raise ValueError("No shrinkage column found in dataset")

        print(f"Using features: {available_features}")
        print(f"Target variable: {target_column}")

        # Create feature matrix
        X = df[available_features].copy()
        y = df[target_column].copy()

        # Remove rows with missing target values
        valid_mask = y.notna()
        X = X[valid_mask]
        y = y[valid_mask]

        # Fill missing feature values with median
        for col in X.columns:
            if X[col].dtype in ['float64', 'int64']:
                X[col] = X[col].fillna(X[col].median())

        # Remove outliers (shrinkage should be reasonable)
        reasonable_mask = (y >= 0) & (y <= 50)  # 0-50% shrinkage range
        X = X[reasonable_mask]
        y = y[reasonable_mask]

        print(f"Final dataset: {len(X)} samples with {len(X.columns)} features")

        self.feature_names = list(X.columns)
        return X, y

    def train_model(self, X, y):
        """Train the prediction model"""

        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )

        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)

        # Try multiple models and pick the best
        models = {
            'RandomForest': RandomForestRegressor(n_estimators=100, random_state=42),
            'GradientBoosting': GradientBoostingRegressor(n_estimators=100, random_state=42)
        }

        best_model = None
        best_score = -float('inf')

        print("\n🤖 Training AI Models:")
        for name, model in models.items():
            # Cross-validation
            cv_scores = cross_val_score(model, X_train_scaled, y_train, cv=5, scoring='r2')
            avg_score = cv_scores.mean()

            print(f"  {name}: R² = {avg_score:.3f} (±{cv_scores.std()*2:.3f})")

            if avg_score > best_score:
                best_score = avg_score
                best_model = model

        # Train best model
        best_model.fit(X_train_scaled, y_train)

        # Test performance
        y_pred = best_model.predict(X_test_scaled)
        test_r2 = r2_score(y_test, y_pred)
        test_rmse = np.sqrt(mean_squared_error(y_test, y_pred))

        print(f"\n✅ Best Model Performance:")
        print(f"   Test R²: {test_r2:.3f}")
        print(f"   Test RMSE: {test_rmse:.3f}%")

        self.model = best_model
        self.trained = True

        return best_model, test_r2, test_rmse

    def predict_shrinkage(self, parameters):
        """Predict shrinkage for given parameters"""

        if not self.trained:
            raise ValueError("Model not trained yet")

        # Convert parameters to DataFrame
        if isinstance(parameters, dict):
            df = pd.DataFrame([parameters])
        else:
            df = pd.DataFrame(parameters)

        # Ensure all required features are present
        for feature in self.feature_names:
            if feature not in df.columns:
                df[feature] = df.get(feature, 0)  # Default to 0 if missing

        # Select and order features
        X = df[self.feature_names]

        # Scale features
        X_scaled = self.scaler.transform(X)

        # Predict
        predictions = self.model.predict(X_scaled)

        return predictions

    def optimize_for_minimum_shrinkage(self, constraints=None):
        """Find optimal parameters for minimum shrinkage"""

        if not self.trained:
            raise ValueError("Model not trained yet")

        # Define parameter bounds (realistic ranges for ceramic sintering)
        bounds = {
            'temperature': (800, 1800),      # Typical sintering temperatures
            'soaking_time': (0.5, 10),      # Hours
            'heating_rate': (1, 50),        # °C/min
            'cooling_rate': (1, 50),        # °C/min
            'particle_size': (0.1, 10),     # μm
            'green_density': (50, 80),      # % of theoretical
            'final_density': (85, 99)       # % of theoretical
        }

        # Map to available features
        optimization_bounds = []
        for feature in self.feature_names:
            feature_base = feature.replace('_c', '').replace('_pct', '').replace('_h', '').replace('_um', '').replace('_c_min', '')
            if feature_base in bounds:
                optimization_bounds.append(bounds[feature_base])
            else:
                optimization_bounds.append((0, 100))  # Default bounds

        def objective(x):
            """Objective function to minimize (shrinkage)"""
            params = dict(zip(self.feature_names, x))
            prediction = self.predict_shrinkage(params)[0]
            return prediction

        # Use differential evolution for global optimization
        print("\n🎯 Optimizing for Minimum Shrinkage...")
        result = differential_evolution(
            objective,
            optimization_bounds,
            seed=42,
            maxiter=100
        )

        optimal_params = dict(zip(self.feature_names, result.x))
        predicted_shrinkage = result.fun

        print(f"\n✅ Optimal Parameters Found:")
        print(f"   Predicted Minimum Shrinkage: {predicted_shrinkage:.2f}%")
        print(f"\n   Optimal Processing Parameters:")

        for param, value in optimal_params.items():
            if 'temperature' in param:
                print(f"     {param}: {value:.0f}°C")
            elif 'time' in param:
                print(f"     {param}: {value:.1f}h")
            elif 'rate' in param:
                print(f"     {param}: {value:.1f}°C/min")
            elif 'size' in param:
                print(f"     {param}: {value:.2f}μm")
            elif 'density' in param:
                print(f"     {param}: {value:.1f}%")
            else:
                print(f"     {param}: {value:.2f}")

        return optimal_params, predicted_shrinkage

    def generate_parameter_recommendations(self, target_shrinkage=5.0):
        """Generate multiple parameter combinations for target shrinkage"""

        if not self.trained:
            raise ValueError("Model not trained yet")

        print(f"\n🎯 Generating Parameters for {target_shrinkage}% Shrinkage:")

        recommendations = []

        # Try different optimization starting points
        for i in range(5):
            np.random.seed(i)

            # Random starting point within bounds
            bounds = [(800, 1800), (0.5, 10), (1, 50), (1, 50), (0.1, 10), (50, 80), (85, 99)]
            start_point = [np.random.uniform(low, high) for low, high in bounds[:len(self.feature_names)]]

            def objective(x):
                params = dict(zip(self.feature_names, x))
                prediction = self.predict_shrinkage(params)[0]
                return abs(prediction - target_shrinkage)  # Minimize difference from target

            # Optimize
            result = minimize(
                objective,
                start_point,
                bounds=bounds[:len(self.feature_names)],
                method='L-BFGS-B'
            )

            if result.success:
                params = dict(zip(self.feature_names, result.x))
                predicted = self.predict_shrinkage(params)[0]
                recommendations.append((params, predicted))

        # Sort by closest to target
        recommendations.sort(key=lambda x: abs(x[1] - target_shrinkage))

        print(f"\n📋 Top 3 Recommendations:")
        for i, (params, pred_shrinkage) in enumerate(recommendations[:3], 1):
            print(f"\n   Option {i} (Predicted: {pred_shrinkage:.2f}%):")
            for param, value in params.items():
                if 'temperature' in param:
                    print(f"     {param}: {value:.0f}°C")
                elif 'time' in param:
                    print(f"     {param}: {value:.1f}h")
                elif 'rate' in param:
                    print(f"     {param}: {value:.1f}°C/min")

        return recommendations

def main():
    """Main function to demonstrate AI shrinkage prediction"""

    print("="*80)
    print(" 🤖 AI-POWERED SHRINKAGE PREDICTION & OPTIMIZATION")
    print("="*80)

    try:
        # Initialize predictor
        predictor = ShrinkagePredictor()

        # Load and prepare data
        print("\n📊 Loading experimental data...")
        df = predictor.load_data()

        print("\n🔧 Preparing features...")
        X, y = predictor.prepare_features(df)

        # Train model
        print("\n🚀 Training AI model...")
        model, r2, rmse = predictor.train_model(X, y)

        # Optimize for minimum shrinkage
        optimal_params, min_shrinkage = predictor.optimize_for_minimum_shrinkage()

        # Generate recommendations for specific targets
        predictor.generate_parameter_recommendations(target_shrinkage=3.0)
        predictor.generate_parameter_recommendations(target_shrinkage=5.0)

        print("\n" + "="*80)
        print(" ✨ AI ANALYSIS COMPLETE")
        print("="*80)
        print(f"\n🎯 Key Findings:")
        print(f"   • Model Accuracy: R² = {r2:.3f}")
        print(f"   • Prediction Error: ±{rmse:.2f}%")
        print(f"   • Theoretical Minimum Shrinkage: {min_shrinkage:.2f}%")
        print(f"\n🚀 This AI can now predict optimal sintering parameters!")
        print(f"   Use it to minimize shrinkage in ceramic manufacturing.")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nMake sure extraction results are available in:")
        print("  - makale_isleme/output_correlation/COMPREHENSIVE_ALL_PARAMETERS.csv")
        print("  - python_extraction/output_python/correlation_dataset.csv")

if __name__ == "__main__":
    main()