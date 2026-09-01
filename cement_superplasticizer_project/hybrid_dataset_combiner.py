#!/usr/bin/env python3
"""
Hybrid Dataset Combiner
Combine manual Excel data with our automated extraction results for ML
"""

import openpyxl
import csv
import json
from pathlib import Path
from collections import defaultdict, Counter

class HybridDatasetCombiner:
    """Combine manual and automated extraction data for ML modeling"""

    def __init__(self):
        self.manual_excel_path = "/Users/sarpcnkr/Desktop/Bitirme/50 Article Data Gathering (1).xlsx"
        self.automated_csv_path = "final_hybrid_dataset/comprehensive_cement_superplasticizer_final.csv"
        self.output_path = "ml_datasets/hybrid_cement_superplasticizer_ml_ready.csv"

    def load_manual_excel_data(self):
        """Load and parse manual Excel data"""
        print("📋 Loading manual Excel data...")

        wb = openpyxl.load_workbook(self.manual_excel_path, data_only=True)
        ws = wb.active

        # Get headers
        headers = []
        for cell in ws[1]:
            headers.append(cell.value.strip() if cell.value else "")

        # Load data
        manual_data = []
        for row in range(2, ws.max_row + 1):
            row_data = {}
            for col_idx, header in enumerate(headers, 1):
                if header:
                    cell_value = ws.cell(row=row, column=col_idx).value
                    if cell_value is not None:
                        row_data[header] = str(cell_value).strip()
                    else:
                        row_data[header] = ""

            # Only add rows that have paper name
            if row_data.get('Paper', '').strip():
                manual_data.append(row_data)

        print(f"  ✅ Loaded {len(manual_data)} manual entries")
        return manual_data, headers

    def load_automated_extraction_data(self):
        """Load automated extraction data"""
        print("🤖 Loading automated extraction data...")

        if not Path(self.automated_csv_path).exists():
            print(f"  ❌ Automated data not found: {self.automated_csv_path}")
            return [], []

        automated_data = []
        headers = []

        with open(self.automated_csv_path, 'r', encoding='utf-8') as f:
            csv_reader = csv.DictReader(f)
            headers = csv_reader.fieldnames

            for row in csv_reader:
                automated_data.append(row)

        print(f"  ✅ Loaded {len(automated_data)} automated entries")
        return automated_data, headers

    def extract_numerical_value(self, text):
        """Extract numerical value from text"""
        import re

        if not text or text.strip() in ['', '-', 'n/a', 'N/A', 'nan']:
            return None

        text = str(text).strip().replace(',', '').replace(' ', '')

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
                except:
                    continue

        return None

    def create_unified_features(self, manual_data, automated_data):
        """Create unified feature set combining both data sources"""
        print("🔗 Creating unified feature set...")

        # Define core ML-ready features
        unified_features = {
            # Input features
            'paper_name': 'categorical',
            'molecular_weight': 'numerical',
            'side_chain_length': 'numerical',
            'dosage': 'numerical',
            'water_cement_ratio': 'numerical',
            'temperature': 'numerical',
            'cement_fineness': 'numerical',
            'cement_type': 'categorical',
            'synthesis_route': 'categorical',

            # Target variables
            'slump_flow': 'numerical',
            'yield_stress': 'numerical',
            'zeta_potential': 'numerical',

            # Metadata
            'data_source': 'categorical',  # 'manual' or 'automated'
            'completeness_score': 'numerical'
        }

        # Column mapping from original data to unified features
        manual_column_mapping = {
            'Paper': 'paper_name',
            'Molecular Weight (Mw) (g/mol)': 'molecular_weight',
            'Side Chain Length (P)': 'side_chain_length',
            'Polymer dosage (% bwoc)': 'dosage',
            'Water/Cement Ratio (w/c)': 'water_cement_ratio',
            'Temperature (°C)': 'temperature',
            'Cement Fineness (m²/kg)': 'cement_fineness',
            'Cement/Matrix Type': 'cement_type',
            'Synthesis Route': 'synthesis_route',
            'Slump Flow (mm)': 'slump_flow',
            'Yield Stress (Pa)': 'yield_stress',
            'Zeta Potential (mV)': 'zeta_potential'
        }

        automated_column_mapping = {
            'Paper': 'paper_name',
            'Molecular Weight (Mw) (g/mol)': 'molecular_weight',
            'Side Chain Length (P)': 'side_chain_length',
            'Polymer dosage (% bwoc)': 'dosage',
            'Water/Cement Ratio (w/c)': 'water_cement_ratio',
            'Temperature (°C)': 'temperature',
            'Cement Fineness (m²/kg)': 'cement_fineness',
            'Cement/Matrix Type': 'cement_type',
            'Synthesis Route': 'synthesis_route',
            'Slump Flow (mm)': 'slump_flow',
            'Yield Stress (Pa)': 'yield_stress',
            'Zeta Potential (mV)': 'zeta_potential'
        }

        unified_data = []

        # Process manual data
        print("  📋 Processing manual data...")
        for entry in manual_data:
            unified_entry = {}

            for unified_feature, feature_type in unified_features.items():
                if unified_feature in manual_column_mapping.values():
                    # Find original column name
                    original_col = None
                    for orig, unified in manual_column_mapping.items():
                        if unified == unified_feature:
                            original_col = orig
                            break

                    if original_col and original_col in entry:
                        raw_value = entry[original_col]

                        if feature_type == 'numerical':
                            num_val = self.extract_numerical_value(raw_value)
                            unified_entry[unified_feature] = num_val
                        else:  # categorical
                            unified_entry[unified_feature] = raw_value if raw_value and raw_value != '-' else None
                    else:
                        unified_entry[unified_feature] = None
                elif unified_feature == 'data_source':
                    unified_entry[unified_feature] = 'manual'
                elif unified_feature == 'completeness_score':
                    # Calculate completeness score
                    filled_features = sum(1 for v in unified_entry.values() if v is not None)
                    total_features = len(unified_features) - 2  # Exclude metadata
                    unified_entry[unified_feature] = filled_features / total_features if total_features > 0 else 0
                else:
                    unified_entry[unified_feature] = None

            unified_data.append(unified_entry)

        # Process automated data (sample to avoid memory issues)
        print("  🤖 Processing automated data (sampling)...")

        # Group automated data by paper and sample
        paper_groups = defaultdict(list)
        for entry in automated_data:
            paper_name = entry.get('Paper', '').strip()
            if paper_name:
                paper_groups[paper_name].append(entry)

        # Sample from each paper
        for paper_name, paper_entries in paper_groups.items():
            # Sample up to 50 entries per paper to keep dataset manageable
            sample_size = min(50, len(paper_entries))
            sampled_entries = paper_entries[::len(paper_entries)//sample_size][:sample_size]

            for entry in sampled_entries:
                unified_entry = {}

                for unified_feature, feature_type in unified_features.items():
                    if unified_feature in automated_column_mapping.values():
                        # Find original column name
                        original_col = None
                        for orig, unified in automated_column_mapping.items():
                            if unified == unified_feature:
                                original_col = orig
                                break

                        if original_col and original_col in entry:
                            raw_value = entry[original_col]

                            if feature_type == 'numerical':
                                num_val = self.extract_numerical_value(raw_value)
                                unified_entry[unified_feature] = num_val
                            else:  # categorical
                                unified_entry[unified_feature] = raw_value if raw_value and raw_value != '-' else None
                        else:
                            unified_entry[unified_feature] = None
                    elif unified_feature == 'data_source':
                        unified_entry[unified_feature] = 'automated'
                    elif unified_feature == 'completeness_score':
                        # Calculate completeness score
                        filled_features = sum(1 for k, v in unified_entry.items()
                                            if k not in ['data_source', 'completeness_score'] and v is not None)
                        total_features = len(unified_features) - 2
                        unified_entry[unified_feature] = filled_features / total_features if total_features > 0 else 0
                    else:
                        unified_entry[unified_feature] = None

                unified_data.append(unified_entry)

        print(f"  ✅ Created {len(unified_data)} unified entries")
        return unified_data, unified_features

    def analyze_combined_dataset(self, unified_data, unified_features):
        """Analyze the combined dataset for ML readiness"""
        print("📊 Analyzing combined dataset...")

        total_samples = len(unified_data)

        # Analyze each feature
        feature_stats = {}
        for feature, feature_type in unified_features.items():
            values = [entry[feature] for entry in unified_data if entry[feature] is not None]
            filled_count = len(values)
            completeness = (filled_count / total_samples) * 100 if total_samples > 0 else 0

            feature_stats[feature] = {
                'type': feature_type,
                'filled_count': filled_count,
                'completeness': completeness,
                'unique_values': len(set(str(v) for v in values)) if values else 0
            }

            print(f"  {feature:<25}: {filled_count:5d}/{total_samples:5d} ({completeness:5.1f}%) - {feature_type.upper()}")

        # Identify ML-ready samples
        numerical_features = [f for f, info in unified_features.items()
                            if info == 'numerical' and f not in ['completeness_score']]
        target_features = ['slump_flow', 'yield_stress', 'zeta_potential']
        input_features = [f for f in numerical_features if f not in target_features]

        print(f"\n🎯 ML Readiness Analysis:")
        print(f"  Input features: {len(input_features)} numerical")
        print(f"  Target features: {len(target_features)} numerical")

        # Find complete samples for each target
        ml_ready_counts = {}
        for target in target_features:
            complete_samples = []
            for entry in unified_data:
                # Check if target exists
                if entry[target] is not None:
                    # Check if at least 3 input features exist
                    available_inputs = sum(1 for f in input_features if entry[f] is not None)
                    if available_inputs >= 3:
                        complete_samples.append(entry)

            ml_ready_counts[target] = len(complete_samples)
            print(f"  {target:<20}: {len(complete_samples)} ML-ready samples")

        # Overall assessment
        max_ml_ready = max(ml_ready_counts.values()) if ml_ready_counts else 0

        print(f"\n📈 ML Feasibility Assessment:")
        if max_ml_ready >= 50:
            print(f"  🟢 HIGH: {max_ml_ready} samples available - standard ML approaches viable")
            recommendation = "STANDARD_ML"
        elif max_ml_ready >= 20:
            print(f"  🟡 MODERATE: {max_ml_ready} samples - careful modeling needed")
            recommendation = "REGULARIZED_ML"
        else:
            print(f"  🔴 LOW: {max_ml_ready} samples - specialized approaches needed")
            recommendation = "FEWSHOT_TRANSFER_LEARNING"

        return feature_stats, ml_ready_counts, recommendation

    def save_ml_ready_dataset(self, unified_data, unified_features):
        """Save the ML-ready dataset"""
        print("💾 Saving ML-ready dataset...")

        # Create directory
        Path("ml_datasets").mkdir(exist_ok=True)

        # Save CSV
        with open(self.output_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=list(unified_features.keys()))
            writer.writeheader()
            writer.writerows(unified_data)

        print(f"  ✅ Dataset saved: {self.output_path}")
        print(f"  📊 Total samples: {len(unified_data)}")

        # Save feature metadata
        metadata = {
            'total_samples': len(unified_data),
            'features': unified_features,
            'created_from': ['manual_excel', 'automated_extraction']
        }

        with open('ml_datasets/dataset_metadata.json', 'w') as f:
            json.dump(metadata, f, indent=2)

        return self.output_path

def main():
    combiner = HybridDatasetCombiner()

    print("🔗 HYBRID DATASET COMBINER")
    print("=" * 40)

    # Load data sources
    manual_data, manual_headers = combiner.load_manual_excel_data()
    automated_data, automated_headers = combiner.load_automated_extraction_data()

    if not manual_data and not automated_data:
        print("❌ No data available for combination")
        return

    # Create unified dataset
    unified_data, unified_features = combiner.create_unified_features(manual_data, automated_data)

    # Analyze combined dataset
    feature_stats, ml_ready_counts, recommendation = combiner.analyze_combined_dataset(unified_data, unified_features)

    # Save ML-ready dataset
    output_path = combiner.save_ml_ready_dataset(unified_data, unified_features)

    # Final recommendation
    print(f"\n💡 FINAL ML STRATEGY RECOMMENDATION:")
    print("=" * 40)

    if recommendation == "STANDARD_ML":
        print("✅ RECOMMENDED: Start with standard base models")
        print("  • Random Forest, XGBoost, Linear Regression")
        print("  • No immediate need for finetuning")
        print("  • Focus on hyperparameter optimization")
    elif recommendation == "REGULARIZED_ML":
        print("⚠️  RECOMMENDED: Regularized models + feature engineering")
        print("  • Ridge/Lasso regression to prevent overfitting")
        print("  • Random Forest with limited depth")
        print("  • Consider finetuning if performance < 0.7 R²")
    else:
        print("🔬 RECOMMENDED: Advanced techniques required")
        print("  • Few-shot learning essential")
        print("  • Transfer learning from similar datasets")
        print("  • Physics-informed neural networks")
        print("  • Finetuning definitely needed")

    print(f"\n🎯 Next Steps:")
    print(f"  1. Test baseline models on: {output_path}")
    print(f"  2. Evaluate performance on each target variable")
    print(f"  3. Decide on finetuning based on results")

    print(f"\n🎉 Hybrid dataset ready for ML!")

if __name__ == "__main__":
    main()