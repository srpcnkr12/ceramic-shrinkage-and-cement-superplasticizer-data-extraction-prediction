#!/usr/bin/env python3
"""
Manual Only ML Test
Test ML models using ONLY the 50 Article Data Gathering Excel file
"""

import openpyxl
import numpy as np
import re

class ManualOnlyMLTest:
    """Test ML with only manual Excel data"""

    def __init__(self):
        self.excel_path = "/Users/sarpcnkr/Desktop/Bitirme/50 Article Data Gathering (1).xlsx"

    def extract_numerical_value(self, cell_value):
        """Extract numerical value from cell"""
        if cell_value is None:
            return None

        text = str(cell_value).strip()
        if not text or text.lower() in ['n/a', 'na', '', '-', 'nan']:
            return None

        # Clean formatting
        text = text.replace(',', '').replace(' ', '').replace('%', '')

        # Extract numbers
        number_patterns = [
            r'^([+-]?\d*\.?\d+)$',
            r'^([+-]?\d*\.?\d+)[^0-9]*$',
            r'([+-]?\d+\.?\d*)',
        ]

        for pattern in number_patterns:
            match = re.search(pattern, text)
            if match:
                try:
                    value = float(match.group(1))
                    if -1e6 <= value <= 1e6:
                        return value
                except ValueError:
                    continue
        return None

    def load_manual_data_only(self):
        """Load and clean ONLY manual Excel data"""
        print("📋 MANUAL ONLY ML TEST")
        print("=" * 30)
        print("Loading ONLY 50 Article Data Gathering Excel file...")

        wb = openpyxl.load_workbook(self.excel_path, data_only=True)
        ws = wb.active

        # Get headers
        headers = []
        for cell in ws[1]:
            headers.append(cell.value.strip() if cell.value else "")

        # Extract data
        manual_data = []
        for row in range(2, ws.max_row + 1):
            row_data = {}
            for col_idx, header in enumerate(headers, 1):
                if header:
                    cell_value = ws.cell(row=row, column=col_idx).value
                    row_data[header] = cell_value

            # Only add rows with paper name
            if row_data.get('Paper', ''):
                manual_data.append(row_data)

        print(f"  ✅ Loaded {len(manual_data)} manual entries")

        # Show sample data
        print(f"\n📊 Sample Papers:")
        for i, entry in enumerate(manual_data[:3], 1):
            paper = str(entry.get('Paper', 'No title'))[:60]
            print(f"  {i}. {paper}...")

        return manual_data

    def prepare_ml_data_manual_only(self, manual_data):
        """Prepare ML data from manual Excel only"""
        print(f"\n🔧 Preparing ML data from manual Excel only...")

        # Define features and targets exactly from Excel columns
        input_features = [
            'Side Chain Length (P)',
            'Molecular Weight (Mw) (g/mol)',
            'Polymer dosage (% bwoc)',
            'Water/Cement Ratio (w/c)',
            'Temperature (°C)'
        ]

        target_features = [
            'Slump Flow (mm)',
            'Yield Stress (Pa)',
            'Zeta Potential (mV)'
        ]

        print(f"Input features: {input_features}")
        print(f"Target features: {target_features}")

        # Analyze data availability
        print(f"\n📈 Data Availability Analysis:")
        feature_stats = {}

        for feature in input_features + target_features:
            values = []
            for entry in manual_data:
                val = self.extract_numerical_value(entry.get(feature))
                if val is not None:
                    values.append(val)

            feature_stats[feature] = {
                'count': len(values),
                'values': values,
                'completeness': len(values) / len(manual_data) * 100
            }

            print(f"  {feature:<35}: {len(values):2d}/{len(manual_data):2d} ({feature_stats[feature]['completeness']:5.1f}%)")
            if values:
                print(f"    Range: {min(values):6.2f} - {max(values):6.2f}")

        # Create ML datasets for each target
        ml_datasets = {}

        for target in target_features:
            print(f"\n🎯 Creating dataset for: {target}")

            # Find complete samples
            X_list = []
            y_list = []

            for entry in manual_data:
                # Get target value
                target_val = self.extract_numerical_value(entry.get(target))
                if target_val is None:
                    continue

                # Get input features
                features = []
                all_valid = True

                for feature in input_features:
                    feat_val = self.extract_numerical_value(entry.get(feature))
                    if feat_val is not None:
                        features.append(feat_val)
                    else:
                        all_valid = False
                        break

                if all_valid and len(features) == len(input_features):
                    X_list.append(features)
                    y_list.append(target_val)

            if len(X_list) >= 5:  # Minimum samples for any analysis
                X = np.array(X_list)
                y = np.array(y_list)

                print(f"    ✅ Complete samples: {len(X)}")
                print(f"    📊 Feature matrix: {X.shape}")
                print(f"    🎯 Target range: {y.min():.2f} - {y.max():.2f}")

                ml_datasets[target] = {
                    'X': X,
                    'y': y,
                    'feature_names': input_features,
                    'sample_count': len(X)
                }
            else:
                print(f"    ❌ Insufficient complete samples: {len(X_list)}")

        return ml_datasets

    def simple_ml_test(self, ml_datasets):
        """Simple ML test with manual data only"""
        print(f"\n🤖 SIMPLE ML TEST - MANUAL DATA ONLY")
        print("=" * 45)

        if not ml_datasets:
            print("❌ No datasets available for ML testing")
            return

        for target, dataset in ml_datasets.items():
            print(f"\n🎯 Testing target: {target}")
            print("-" * 40)

            X = dataset['X']
            y = dataset['y']
            n_samples = len(X)

            print(f"  📊 Samples: {n_samples}")
            print(f"  📈 Features: {len(dataset['feature_names'])}")

            if n_samples < 5:
                print("  ⚠️  Too few samples for reliable testing")
                continue

            # Normalize features
            X_mean = np.mean(X, axis=0)
            X_std = np.std(X, axis=0)
            X_std[X_std == 0] = 1  # Avoid division by zero
            X_norm = (X - X_mean) / X_std

            # Simple train/test split or use all data if very few samples
            if n_samples >= 10:
                # Split data
                split_idx = int(0.7 * n_samples)
                X_train, X_test = X_norm[:split_idx], X_norm[split_idx:]
                y_train, y_test = y[:split_idx], y[split_idx:]
                print(f"  🚂 Training: {len(X_train)} samples")
                print(f"  🧪 Testing: {len(X_test)} samples")
            else:
                # Use all data for both
                X_train, X_test = X_norm, X_norm
                y_train, y_test = y, y
                print(f"  ⚠️  Using all {n_samples} samples for both training and testing")

            # Test simple models
            models_results = {}

            # 1. Mean baseline
            y_pred_mean = np.full_like(y_test, np.mean(y_train))
            r2_mean = self.calculate_r2(y_test, y_pred_mean)
            mae_mean = np.mean(np.abs(y_test - y_pred_mean))
            models_results['Mean Baseline'] = {'r2': r2_mean, 'mae': mae_mean}

            # 2. Linear Regression (simple implementation)
            try:
                # Add bias term
                X_train_bias = np.column_stack([np.ones(len(X_train)), X_train])
                X_test_bias = np.column_stack([np.ones(len(X_test)), X_test])

                # Normal equation
                weights = np.linalg.solve(X_train_bias.T @ X_train_bias, X_train_bias.T @ y_train)
                y_pred_lr = X_test_bias @ weights

                r2_lr = self.calculate_r2(y_test, y_pred_lr)
                mae_lr = np.mean(np.abs(y_test - y_pred_lr))
                models_results['Linear Regression'] = {'r2': r2_lr, 'mae': mae_lr}
            except:
                print("  ❌ Linear Regression failed")

            # Print results
            print(f"\n  📈 Results:")
            for model_name, metrics in models_results.items():
                print(f"    {model_name:<18}: R² = {metrics['r2']:6.3f}, MAE = {metrics['mae']:8.2f}")

            # Best model for this target
            if models_results:
                best_model = max(models_results.keys(), key=lambda x: models_results[x]['r2'])
                best_r2 = models_results[best_model]['r2']
                print(f"  🏆 Best: {best_model} (R² = {best_r2:.3f})")

        return ml_datasets

    def calculate_r2(self, y_true, y_pred):
        """Calculate R-squared"""
        ss_res = np.sum((y_true - y_pred) ** 2)
        ss_tot = np.sum((y_true - np.mean(y_true)) ** 2)
        return 1 - (ss_res / ss_tot) if ss_tot != 0 else 0

    def final_assessment_manual_only(self, ml_datasets):
        """Final assessment with manual data only"""
        print(f"\n🔍 MANUAL DATA ONLY - FINAL ASSESSMENT")
        print("=" * 45)

        if not ml_datasets:
            print("❌ No ML possible with manual data only")
            print("  Recommendation: More data collection needed")
            return

        total_samples = sum(dataset['sample_count'] for dataset in ml_datasets.values())
        targets_available = len(ml_datasets)

        print(f"📊 Manual Data Summary:")
        print(f"  Total ML-ready samples across targets: {total_samples}")
        print(f"  Targets with sufficient data: {targets_available}")

        for target, dataset in ml_datasets.items():
            print(f"  {target:<25}: {dataset['sample_count']} samples")

        # Assessment
        max_samples = max(dataset['sample_count'] for dataset in ml_datasets.values()) if ml_datasets else 0

        if max_samples >= 15:
            print(f"\n✅ MODERATE potential with manual data only")
            print(f"  Best target has {max_samples} samples")
            print(f"  Recommendation: Careful modeling, regularization essential")
        elif max_samples >= 8:
            print(f"\n⚠️  LIMITED potential with manual data only")
            print(f"  Best target has {max_samples} samples")
            print(f"  Recommendation: Simple models only, high uncertainty")
        else:
            print(f"\n❌ INSUFFICIENT data with manual only")
            print(f"  Best target has {max_samples} samples")
            print(f"  Recommendation: Not suitable for reliable ML")

        print(f"\n💡 Comparison with Hybrid Dataset:")
        print(f"  Manual only: {max_samples} best samples")
        print(f"  Hybrid dataset: 315 samples (slump_flow)")
        print(f"  🎯 Conclusion: Automated extraction DID help increase sample count")

def main():
    tester = ManualOnlyMLTest()

    # Load manual data only
    manual_data = tester.load_manual_data_only()

    # Prepare ML data
    ml_datasets = tester.prepare_ml_data_manual_only(manual_data)

    # Test simple ML models
    tester.simple_ml_test(ml_datasets)

    # Final assessment
    tester.final_assessment_manual_only(ml_datasets)

    print(f"\n🎉 Manual-only ML test complete!")

if __name__ == "__main__":
    main()