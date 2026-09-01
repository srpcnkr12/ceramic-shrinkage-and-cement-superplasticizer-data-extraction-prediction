#!/usr/bin/env python3
"""
Cement Superplasticizer Prediction Analysis
Analyze manual Excel data for ML prediction modeling
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import warnings
warnings.filterwarnings('ignore')

class CementPredictionAnalysis:
    """Analyze cement superplasticizer data for ML prediction"""

    def __init__(self):
        self.excel_path = "/Users/sarpcnkr/Desktop/Bitirme/50 Article Data Gathering (1).xlsx"
        self.df = None
        self.numerical_features = []
        self.categorical_features = []
        self.target_variables = []

    def load_and_explore_data(self):
        """Load and explore the manual Excel dataset"""
        print("📊 CEMENT SUPERPLASTICIZER PREDICTION ANALYSIS")
        print("=" * 60)

        # Load data
        print("📋 Loading manual Excel dataset...")
        self.df = pd.read_excel(self.excel_path)
        print(f"  ✅ Loaded {len(self.df)} rows, {len(self.df.columns)} columns")

        # Basic info
        print(f"\n📈 Dataset Overview:")
        print(f"  Shape: {self.df.shape}")
        print(f"  Memory usage: {self.df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")

        # Column analysis
        print(f"\n📋 Columns:")
        for i, col in enumerate(self.df.columns, 1):
            non_null_count = self.df[col].notna().sum()
            print(f"  {i:2d}. {col:<50} ({non_null_count}/{len(self.df)} values)")

        return self.df

    def identify_features_and_targets(self):
        """Identify potential features and prediction targets"""
        print(f"\n🎯 Identifying Features and Prediction Targets...")

        # Potential numerical features (input parameters)
        potential_numerical = [
            'Side Chain Length (P)',
            'Molecular Weight (Mw) (g/mol)',
            'Number-Average Molecular Weight (Mn) (g/mol)',
            'Polydispersity Index (PDI) (Mw/Mn)',
            'Polymer dosage (% bwoc)',
            'Water/Cement Ratio (w/c)',
            'Temperature (°C)',
            'Cement Fineness (m²/kg)'
        ]

        # Potential categorical features
        potential_categorical = [
            'Cement/Matrix Type',
            'Co-monomer Type',
            'Backbone Monomer',
            'Side Chain Type',
            'Synthesis Route',
            'Addition Mode'
        ]

        # Potential target variables (what we want to predict)
        potential_targets = [
            'Slump Flow (mm)',
            'Yield Stress (Pa)',
            'Mortar Density (g/cm3)',
            'Zeta Potential (mV)'
        ]

        # Check which columns exist and have sufficient data
        for col in potential_numerical:
            if col in self.df.columns:
                # Convert to numeric and check data availability
                numeric_data = pd.to_numeric(self.df[col], errors='coerce')
                valid_count = numeric_data.notna().sum()
                if valid_count > len(self.df) * 0.1:  # At least 10% data
                    self.numerical_features.append(col)
                    print(f"  ✅ Numerical feature: {col} ({valid_count} values)")
                else:
                    print(f"  ❌ Insufficient data: {col} ({valid_count} values)")

        for col in potential_categorical:
            if col in self.df.columns:
                valid_count = self.df[col].notna().sum()
                unique_count = self.df[col].nunique()
                if valid_count > len(self.df) * 0.1 and unique_count > 1:
                    self.categorical_features.append(col)
                    print(f"  ✅ Categorical feature: {col} ({valid_count} values, {unique_count} categories)")

        for col in potential_targets:
            if col in self.df.columns:
                numeric_data = pd.to_numeric(self.df[col], errors='coerce')
                valid_count = numeric_data.notna().sum()
                if valid_count > len(self.df) * 0.1:
                    self.target_variables.append(col)
                    print(f"  🎯 Target variable: {col} ({valid_count} values)")

        return self.numerical_features, self.categorical_features, self.target_variables

    def analyze_data_quality(self):
        """Analyze data quality and completeness"""
        print(f"\n🔍 Data Quality Analysis:")

        # Overall completeness
        total_cells = len(self.df) * len(self.df.columns)
        filled_cells = self.df.notna().sum().sum()
        completeness = filled_cells / total_cells * 100
        print(f"  Overall completeness: {completeness:.1f}%")

        # Feature completeness
        all_features = self.numerical_features + self.categorical_features
        if all_features:
            print(f"\n  Feature completeness:")
            for feature in all_features:
                if feature in self.df.columns:
                    filled = self.df[feature].notna().sum()
                    completeness = filled / len(self.df) * 100
                    print(f"    {feature:<50}: {filled:3d}/{len(self.df)} ({completeness:5.1f}%)")

        # Target completeness
        if self.target_variables:
            print(f"\n  Target variable completeness:")
            for target in self.target_variables:
                filled = pd.to_numeric(self.df[target], errors='coerce').notna().sum()
                completeness = filled / len(self.df) * 100
                print(f"    {target:<50}: {filled:3d}/{len(self.df)} ({completeness:5.1f}%)")

    def explore_correlations(self):
        """Explore correlations between features and targets"""
        if not self.numerical_features or not self.target_variables:
            print("❌ Insufficient numerical data for correlation analysis")
            return

        print(f"\n🔗 Correlation Analysis:")

        # Prepare numerical data
        num_data = {}
        for col in self.numerical_features + self.target_variables:
            if col in self.df.columns:
                num_data[col] = pd.to_numeric(self.df[col], errors='coerce')

        corr_df = pd.DataFrame(num_data)
        correlation_matrix = corr_df.corr()

        # Show correlations between features and targets
        for target in self.target_variables:
            if target in correlation_matrix.columns:
                print(f"\n  Correlations with {target}:")
                target_corrs = correlation_matrix[target].drop(target, errors='ignore')
                target_corrs = target_corrs.dropna().sort_values(key=abs, ascending=False)

                for feature, corr in target_corrs.head(5).items():
                    print(f"    {feature:<40}: {corr:6.3f}")

    def test_baseline_models(self):
        """Test baseline ML models on available data"""
        print(f"\n🤖 Testing Baseline ML Models:")

        if not self.numerical_features or not self.target_variables:
            print("❌ Insufficient data for ML modeling")
            return {}

        results = {}

        for target in self.target_variables:
            print(f"\n  🎯 Predicting: {target}")

            # Prepare data
            feature_data = []
            for feature in self.numerical_features:
                if feature in self.df.columns:
                    feature_data.append(pd.to_numeric(self.df[feature], errors='coerce'))

            if not feature_data:
                print("    ❌ No valid features available")
                continue

            X = pd.concat(feature_data, axis=1)
            X.columns = [f for f in self.numerical_features if f in self.df.columns]
            y = pd.to_numeric(self.df[target], errors='coerce')

            # Remove rows with missing data
            valid_mask = X.notna().all(axis=1) & y.notna()
            X_clean = X[valid_mask]
            y_clean = y[valid_mask]

            if len(X_clean) < 10:
                print(f"    ❌ Insufficient clean data: {len(X_clean)} samples")
                continue

            print(f"    📊 Clean data: {len(X_clean)} samples, {len(X_clean.columns)} features")

            # Split data
            if len(X_clean) < 20:
                # Too little data for proper train/test split
                X_train, X_test, y_train, y_test = X_clean, X_clean, y_clean, y_clean
                print("    ⚠️  Using full dataset for both training and testing (insufficient data)")
            else:
                X_train, X_test, y_train, y_test = train_test_split(
                    X_clean, y_clean, test_size=0.3, random_state=42
                )

            # Test models
            models = {
                'Linear Regression': LinearRegression(),
                'Random Forest': RandomForestRegressor(n_estimators=50, random_state=42),
                'Gradient Boosting': GradientBoostingRegressor(n_estimators=50, random_state=42)
            }

            target_results = {}

            for model_name, model in models.items():
                try:
                    # Train model
                    model.fit(X_train, y_train)
                    y_pred = model.predict(X_test)

                    # Calculate metrics
                    mae = mean_absolute_error(y_test, y_pred)
                    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
                    r2 = r2_score(y_test, y_pred)

                    target_results[model_name] = {
                        'MAE': mae,
                        'RMSE': rmse,
                        'R2': r2
                    }

                    print(f"    📈 {model_name:<20}: R² = {r2:6.3f}, MAE = {mae:8.2f}, RMSE = {rmse:8.2f}")

                except Exception as e:
                    print(f"    ❌ {model_name} failed: {e}")

            results[target] = target_results

        return results

    def recommend_ml_strategy(self, results):
        """Recommend ML strategy based on baseline results"""
        print(f"\n💡 ML Strategy Recommendations:")
        print("=" * 50)

        if not results:
            print("❌ No successful model training - insufficient data")
            print("\n🔧 Recommendations:")
            print("  1. Data Collection: Need more complete experimental data")
            print("  2. Data Imputation: Consider advanced imputation techniques")
            print("  3. Feature Engineering: Create synthetic features from available data")
            print("  4. External Data: Augment with theoretical/literature values")
            return

        # Analyze results
        best_performances = {}
        for target, target_results in results.items():
            if target_results:
                best_r2 = max([res['R2'] for res in target_results.values()])
                best_model = max(target_results.items(), key=lambda x: x[1]['R2'])[0]
                best_performances[target] = (best_model, best_r2)

        print(f"📊 Best Model Performance:")
        for target, (model, r2) in best_performances.items():
            print(f"  {target:<30}: {model:<20} (R² = {r2:6.3f})")

        # Strategy recommendation
        avg_r2 = np.mean([r2 for _, r2 in best_performances.values()]) if best_performances else 0

        print(f"\n🎯 Strategy Recommendation:")

        if avg_r2 > 0.7:
            print("✅ EXCELLENT: Base models perform well")
            print("  Recommended approach: Hyperparameter tuning + ensemble methods")
            print("  Finetuning: Not immediately necessary")
        elif avg_r2 > 0.4:
            print("⚠️  MODERATE: Base models show potential")
            print("  Recommended approach: Feature engineering + advanced algorithms")
            print("  Consider: XGBoost, neural networks, or domain-specific models")
        else:
            print("❌ POOR: Base models struggle")
            print("  Recommended approach: Data augmentation + domain expertise")
            print("  Consider: Physics-informed models, transfer learning, or expert systems")

        print(f"\n🔧 Next Steps:")
        print("  1. Feature Engineering: Create domain-specific features")
        print("  2. Data Augmentation: Use theoretical relationships")
        print("  3. Cross-validation: Robust model evaluation")
        print("  4. Interpretability: Understand model decisions")

        if avg_r2 < 0.5:
            print("\n🚨 Critical: Consider finetuning or specialized approaches:")
            print("  - Physics-informed neural networks (PINNs)")
            print("  - Transfer learning from similar cement studies")
            print("  - Hybrid models combining ML with material science equations")

def main():
    """Main execution"""
    analyzer = CementPredictionAnalysis()

    # Load and explore data
    df = analyzer.load_and_explore_data()

    # Identify features and targets
    analyzer.identify_features_and_targets()

    # Analyze data quality
    analyzer.analyze_data_quality()

    # Explore correlations
    analyzer.explore_correlations()

    # Test baseline models
    results = analyzer.test_baseline_models()

    # Recommend strategy
    analyzer.recommend_ml_strategy(results)

    print(f"\n🎉 Analysis Complete!")
    print("=" * 30)

if __name__ == "__main__":
    main()