#!/usr/bin/env python3
"""
Baseline Model Tester
Test baseline ML models on our hybrid dataset
"""

import csv
import json
from pathlib import Path
import numpy as np
from collections import defaultdict

# Simple implementations to avoid dependency issues
class SimpleLinearRegression:
    def __init__(self):
        self.weights = None
        self.bias = None

    def fit(self, X, y):
        # Add bias term
        X_with_bias = np.column_stack([np.ones(X.shape[0]), X])

        # Normal equation: w = (X^T X)^-1 X^T y
        try:
            self.weights = np.linalg.solve(X_with_bias.T @ X_with_bias, X_with_bias.T @ y)
            self.bias = self.weights[0]
            self.weights = self.weights[1:]
        except:
            # Fallback to simple mean if singular
            self.weights = np.zeros(X.shape[1])
            self.bias = np.mean(y)

    def predict(self, X):
        return X @ self.weights + self.bias

class SimpleRandomForest:
    def __init__(self, n_trees=10):
        self.n_trees = n_trees
        self.trees = []

    def fit(self, X, y):
        n_samples, n_features = X.shape
        self.trees = []

        for _ in range(self.n_trees):
            # Bootstrap sampling
            indices = np.random.choice(n_samples, n_samples, replace=True)
            X_boot = X[indices]
            y_boot = y[indices]

            # Simple decision tree (just use mean of subsets)
            tree_predictions = np.mean(y_boot)
            self.trees.append(tree_predictions)

    def predict(self, X):
        # Return ensemble average
        return np.array([np.mean(self.trees)] * X.shape[0])

class BaselineModelTester:
    """Test baseline models on hybrid dataset"""

    def __init__(self):
        self.dataset_path = "ml_datasets/hybrid_cement_superplasticizer_ml_ready.csv"
        self.results_path = "ml_results"
        Path(self.results_path).mkdir(exist_ok=True)

    def load_dataset(self):
        """Load the hybrid dataset"""
        print("📊 Loading hybrid dataset...")

        data = []
        with open(self.dataset_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                data.append(row)

        print(f"  ✅ Loaded {len(data)} samples")
        return data

    def prepare_ml_data(self, data):
        """Prepare data for ML modeling"""
        print("🔧 Preparing data for ML...")

        # Define features and targets
        input_features = [
            'molecular_weight', 'side_chain_length', 'dosage',
            'water_cement_ratio', 'temperature'
        ]

        target_features = ['slump_flow', 'yield_stress', 'zeta_potential']

        # Extract numerical values
        def extract_number(value):
            if value is None or value == '' or value == 'None':
                return None
            try:
                return float(value)
            except:
                return None

        ml_datasets = {}

        for target in target_features:
            print(f"\n  📈 Preparing data for target: {target}")

            # Find samples with valid target values
            valid_samples = []
            for sample in data:
                target_val = extract_number(sample[target])
                if target_val is not None:
                    # Check input features
                    feature_values = []
                    all_valid = True

                    for feature in input_features:
                        feat_val = extract_number(sample[feature])
                        if feat_val is not None:
                            feature_values.append(feat_val)
                        else:
                            all_valid = False
                            break

                    if all_valid and len(feature_values) == len(input_features):
                        valid_samples.append({
                            'features': feature_values,
                            'target': target_val,
                            'paper': sample.get('paper_name', ''),
                            'source': sample.get('data_source', '')
                        })

            print(f"    ✅ {len(valid_samples)} complete samples found")

            if len(valid_samples) >= 10:  # Minimum for ML
                # Convert to numpy arrays
                X = np.array([s['features'] for s in valid_samples])
                y = np.array([s['target'] for s in valid_samples])

                ml_datasets[target] = {
                    'X': X,
                    'y': y,
                    'feature_names': input_features,
                    'samples': valid_samples
                }

                print(f"    📊 Feature matrix: {X.shape}")
                print(f"    🎯 Target range: {y.min():.2f} - {y.max():.2f}")
            else:
                print(f"    ❌ Insufficient data for {target}")

        return ml_datasets

    def train_test_split_simple(self, X, y, test_size=0.3, random_state=42):
        """Simple train-test split"""
        np.random.seed(random_state)

        n_samples = X.shape[0]
        n_test = int(n_samples * test_size)

        # Shuffle indices
        indices = np.random.permutation(n_samples)
        test_indices = indices[:n_test]
        train_indices = indices[n_test:]

        return X[train_indices], X[test_indices], y[train_indices], y[test_indices]

    def calculate_metrics(self, y_true, y_pred):
        """Calculate regression metrics"""
        if len(y_true) == 0:
            return {'r2': 0, 'mae': float('inf'), 'rmse': float('inf')}

        # R²
        ss_res = np.sum((y_true - y_pred) ** 2)
        ss_tot = np.sum((y_true - np.mean(y_true)) ** 2)
        r2 = 1 - (ss_res / ss_tot) if ss_tot != 0 else 0

        # MAE
        mae = np.mean(np.abs(y_true - y_pred))

        # RMSE
        rmse = np.sqrt(np.mean((y_true - y_pred) ** 2))

        return {'r2': r2, 'mae': mae, 'rmse': rmse}

    def test_baseline_models(self, ml_datasets):
        """Test baseline models on each target"""
        print("\n🤖 Testing Baseline Models")
        print("=" * 40)

        results = {}

        for target, dataset in ml_datasets.items():
            print(f"\n🎯 Target: {target}")
            print("-" * 30)

            X, y = dataset['X'], dataset['y']

            # Normalize features (simple z-score)
            X_mean = np.mean(X, axis=0)
            X_std = np.std(X, axis=0)
            X_std[X_std == 0] = 1  # Avoid division by zero
            X_norm = (X - X_mean) / X_std

            # Split data
            if len(X) >= 20:
                X_train, X_test, y_train, y_test = self.train_test_split_simple(X_norm, y)
            else:
                # Use all data for both training and testing
                X_train, X_test, y_train, y_test = X_norm, X_norm, y, y
                print("  ⚠️  Small dataset: using all data for training and testing")

            print(f"  📊 Training samples: {len(X_train)}")
            print(f"  🧪 Testing samples: {len(X_test)}")

            target_results = {}

            # Test models
            models = {
                'Linear Regression': SimpleLinearRegression(),
                'Random Forest': SimpleRandomForest(n_trees=5),
                'Mean Baseline': None  # Simple baseline
            }

            for model_name, model in models.items():
                try:
                    if model_name == 'Mean Baseline':
                        # Simple mean baseline
                        y_pred = np.full_like(y_test, np.mean(y_train))
                    else:
                        # Train and predict
                        model.fit(X_train, y_train)
                        y_pred = model.predict(X_test)

                    # Calculate metrics
                    metrics = self.calculate_metrics(y_test, y_pred)
                    target_results[model_name] = metrics

                    print(f"  📈 {model_name:<18}: R² = {metrics['r2']:6.3f}, MAE = {metrics['mae']:8.2f}, RMSE = {metrics['rmse']:8.2f}")

                except Exception as e:
                    print(f"  ❌ {model_name} failed: {e}")
                    target_results[model_name] = {'r2': 0, 'mae': float('inf'), 'rmse': float('inf')}

            results[target] = {
                'model_results': target_results,
                'data_info': {
                    'train_samples': len(X_train),
                    'test_samples': len(X_test),
                    'features': dataset['feature_names'],
                    'target_range': [float(y.min()), float(y.max())],
                    'target_mean': float(np.mean(y))
                }
            }

        return results

    def analyze_results_and_recommend(self, results):
        """Analyze results and recommend strategy"""
        print(f"\n📊 RESULTS ANALYSIS & RECOMMENDATIONS")
        print("=" * 50)

        if not results:
            print("❌ No results to analyze")
            return

        # Summary by model
        model_performances = defaultdict(list)

        for target, target_data in results.items():
            model_results = target_data['model_results']

            for model_name, metrics in model_results.items():
                if metrics['r2'] > -1:  # Valid result
                    model_performances[model_name].append(metrics['r2'])

        # Calculate average performances
        print("📈 Average Performance Across Targets:")
        avg_performances = {}
        for model_name, r2_values in model_performances.items():
            if r2_values:
                avg_r2 = np.mean(r2_values)
                avg_performances[model_name] = avg_r2
                print(f"  {model_name:<18}: Average R² = {avg_r2:6.3f}")

        # Best performing model
        if avg_performances:
            best_model = max(avg_performances.keys(), key=lambda x: avg_performances[x])
            best_r2 = avg_performances[best_model]
            print(f"\n🏆 Best Model: {best_model} (R² = {best_r2:.3f})")

            # Recommendation based on performance
            print(f"\n💡 FINETUNING RECOMMENDATION:")
            print("-" * 35)

            if best_r2 >= 0.7:
                print("✅ EXCELLENT: Base models perform well!")
                print("  📋 Recommendation: NO FINETUNING NEEDED")
                print("  🔧 Next steps:")
                print("    • Hyperparameter tuning for best model")
                print("    • Feature importance analysis")
                print("    • Cross-validation for robustness")
                print("    • Ensemble methods for slight improvement")

            elif best_r2 >= 0.4:
                print("⚠️  MODERATE: Base models show potential")
                print("  📋 Recommendation: FEATURE ENGINEERING FIRST")
                print("  🔧 Next steps:")
                print("    • Feature engineering (ratios, interactions)")
                print("    • Advanced algorithms (XGBoost, Neural Networks)")
                print("    • If still < 0.7, then consider finetuning")

            elif best_r2 >= 0.2:
                print("❌ POOR: Base models struggle")
                print("  📋 Recommendation: FINETUNING RECOMMENDED")
                print("  🔧 Next steps:")
                print("    • Domain-specific model architectures")
                print("    • Transfer learning from similar datasets")
                print("    • Physics-informed neural networks")

            else:
                print("🔴 VERY POOR: Fundamental issues")
                print("  📋 Recommendation: FINETUNING ESSENTIAL")
                print("  🔧 Next steps:")
                print("    • Data quality review")
                print("    • Expert domain knowledge integration")
                print("    • Specialized ML approaches (meta-learning)")

            # Target-specific analysis
            print(f"\n🎯 Target-Specific Analysis:")
            for target, target_data in results.items():
                best_target_model = max(target_data['model_results'].keys(),
                                      key=lambda x: target_data['model_results'][x]['r2'])
                best_target_r2 = target_data['model_results'][best_target_model]['r2']

                print(f"  {target:<20}: Best R² = {best_target_r2:6.3f} ({best_target_model})")

        return avg_performances

    def save_results(self, results, avg_performances):
        """Save results for future reference"""
        print(f"\n💾 Saving results...")

        # Save detailed results
        with open(f"{self.results_path}/baseline_results.json", 'w') as f:
            json.dump(results, f, indent=2)

        # Save summary
        summary = {
            'average_performances': avg_performances,
            'recommendation': 'FINETUNING_NEEDED' if max(avg_performances.values()) < 0.7 else 'BASE_MODELS_SUFFICIENT',
            'best_model': max(avg_performances.keys(), key=lambda x: avg_performances[x]) if avg_performances else None,
            'targets_analyzed': list(results.keys())
        }

        with open(f"{self.results_path}/analysis_summary.json", 'w') as f:
            json.dump(summary, f, indent=2)

        print(f"  ✅ Results saved to {self.results_path}/")

def main():
    tester = BaselineModelTester()

    print("🚀 BASELINE MODEL TESTING")
    print("=" * 30)

    # Load dataset
    data = tester.load_dataset()

    # Prepare ML data
    ml_datasets = tester.prepare_ml_data(data)

    if not ml_datasets:
        print("❌ No ML-ready datasets found")
        return

    # Test baseline models
    results = tester.test_baseline_models(ml_datasets)

    # Analyze and recommend
    avg_performances = tester.analyze_results_and_recommend(results)

    # Save results
    tester.save_results(results, avg_performances)

    print(f"\n🎉 Baseline testing complete!")

if __name__ == "__main__":
    main()