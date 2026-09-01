#!/usr/bin/env python3
"""
Enhanced Excel Parser for Numerical Data Extraction
Parse numerical values correctly and identify ML opportunities
"""

import openpyxl
import re
import json
from collections import defaultdict

class EnhancedExcelParser:
    """Enhanced parser for cement superplasticizer Excel data"""

    def __init__(self):
        self.excel_path = "/Users/sarpcnkr/Desktop/Bitirme/50 Article Data Gathering (1).xlsx"

    def extract_numerical_value(self, cell_value):
        """Extract numerical value from various formats"""
        if cell_value is None:
            return None

        text = str(cell_value).strip()
        if not text or text.lower() in ['n/a', 'na', '', '-', 'nan']:
            return None

        # Clean common formatting
        text = text.replace(',', '')  # Remove thousands separator
        text = text.replace(' ', '')  # Remove spaces
        text = text.replace('%', '')  # Remove percentage sign

        # Extract numbers using regex
        number_patterns = [
            r'^([+-]?\d*\.?\d+)$',  # Simple decimal
            r'^([+-]?\d*\.?\d+)[^0-9]*$',  # Number with units
            r'^[^0-9]*([+-]?\d*\.?\d+)[^0-9]*$',  # Number with prefix/suffix
            r'([+-]?\d+\.?\d*)',  # Any number in text
        ]

        for pattern in number_patterns:
            match = re.search(pattern, text)
            if match:
                try:
                    value = float(match.group(1))
                    # Validate reasonable ranges
                    if -1e6 <= value <= 1e6:  # Reasonable range
                        return value
                except ValueError:
                    continue

        return None

    def analyze_excel_data_detailed(self):
        """Detailed analysis with proper numerical parsing"""
        print("🔍 ENHANCED EXCEL DATA ANALYSIS")
        print("=" * 50)

        wb = openpyxl.load_workbook(self.excel_path, data_only=True)
        ws = wb.active

        # Get headers
        headers = []
        for cell in ws[1]:
            headers.append(cell.value if cell.value else "")

        print(f"📋 Dataset Structure:")
        print(f"  Total rows: {ws.max_row}")
        print(f"  Data rows: {ws.max_row - 1}")
        print(f"  Columns: {len(headers)}")

        # Analyze each column with enhanced parsing
        dataset = defaultdict(list)
        column_stats = {}

        for col_idx, header in enumerate(headers, 1):
            if not header.strip():
                continue

            print(f"\n📊 Analyzing: {header}")

            # Extract all values
            raw_values = []
            numerical_values = []
            text_values = []

            for row in range(2, ws.max_row + 1):
                cell_value = ws.cell(row=row, column=col_idx).value
                raw_values.append(cell_value)

                # Try to extract numerical value
                num_val = self.extract_numerical_value(cell_value)
                if num_val is not None:
                    numerical_values.append(num_val)
                    dataset[header].append(num_val)
                elif cell_value is not None and str(cell_value).strip():
                    text_values.append(str(cell_value).strip())
                    dataset[header].append(str(cell_value).strip())
                else:
                    dataset[header].append(None)

            # Determine column type and stats
            total_data_rows = ws.max_row - 1
            filled_count = len([v for v in raw_values if v is not None and str(v).strip()])
            numerical_count = len(numerical_values)
            text_count = len(text_values)

            is_numerical = numerical_count >= text_count and numerical_count > 0
            completeness = (filled_count / total_data_rows) * 100 if total_data_rows > 0 else 0

            column_stats[header] = {
                'total_rows': total_data_rows,
                'filled_count': filled_count,
                'numerical_count': numerical_count,
                'text_count': text_count,
                'completeness': completeness,
                'is_numerical': is_numerical,
                'numerical_values': numerical_values,
                'text_values': text_values[:5],  # Sample text values
            }

            if is_numerical and numerical_values:
                min_val = min(numerical_values)
                max_val = max(numerical_values)
                avg_val = sum(numerical_values) / len(numerical_values)
                print(f"  🔢 NUMERICAL: {numerical_count} values ({completeness:.1f}% complete)")
                print(f"     Range: {min_val:.3f} - {max_val:.3f}, Avg: {avg_val:.3f}")
            else:
                unique_texts = len(set(text_values))
                print(f"  📝 CATEGORICAL: {text_count} values, {unique_texts} unique ({completeness:.1f}% complete)")
                if text_values:
                    print(f"     Samples: {text_values[:3]}")

        return dataset, column_stats, headers

    def identify_ml_features_and_targets(self, column_stats):
        """Identify ML features and targets with proper numerical detection"""
        print(f"\n🎯 ML FEATURE AND TARGET IDENTIFICATION")
        print("=" * 45)

        # Categorize columns
        numerical_features = []
        categorical_features = []
        target_candidates = []

        # Define target keywords
        target_keywords = [
            'slump', 'flow', 'stress', 'strength', 'density', 'workability',
            'viscosity', 'zeta', 'potential', 'modulus', 'retention'
        ]

        # Feature keywords (input parameters)
        feature_keywords = [
            'weight', 'molecular', 'length', 'dosage', 'ratio', 'temperature',
            'fineness', 'density', 'conversion', 'index', 'cement'
        ]

        for header, stats in column_stats.items():
            if stats['completeness'] < 30:  # Skip columns with <30% data
                continue

            if stats['is_numerical']:
                # Check if this should be a target or feature
                is_target = any(keyword in header.lower() for keyword in target_keywords)
                is_feature = any(keyword in header.lower() for keyword in feature_keywords)

                if is_target and len(stats['numerical_values']) >= 10:  # Good target candidate
                    target_candidates.append(header)
                    print(f"  🎯 TARGET: {header}")
                    print(f"       {len(stats['numerical_values'])} values, completeness: {stats['completeness']:.1f}%")
                elif is_feature and len(stats['numerical_values']) >= 10:  # Good feature candidate
                    numerical_features.append(header)
                    print(f"  📊 FEATURE: {header}")
                    print(f"       {len(stats['numerical_values'])} values, completeness: {stats['completeness']:.1f}%")
                elif len(stats['numerical_values']) >= 10:
                    numerical_features.append(header)  # Default to feature
                    print(f"  📈 FEATURE: {header}")
                    print(f"       {len(stats['numerical_values'])} values, completeness: {stats['completeness']:.1f}%")

            else:
                # Categorical features
                if stats['completeness'] >= 50 and len(set(stats['text_values'])) > 1:
                    categorical_features.append(header)
                    print(f"  🏷️  CATEGORICAL: {header}")
                    print(f"       {stats['text_count']} values, {len(set(stats['text_values']))} categories")

        return numerical_features, categorical_features, target_candidates

    def assess_ml_feasibility(self, dataset, numerical_features, categorical_features, target_candidates):
        """Assess ML feasibility with actual data"""
        print(f"\n📈 ML FEASIBILITY ASSESSMENT")
        print("=" * 35)

        # Create clean dataset for analysis
        clean_samples = []
        total_samples = len(next(iter(dataset.values())))

        for i in range(total_samples):
            sample = {}
            is_complete = True

            # Check numerical features
            for feature in numerical_features[:5]:  # Use top 5 numerical features
                value = dataset[feature][i]
                if isinstance(value, (int, float)):
                    sample[feature] = value
                else:
                    is_complete = False
                    break

            # Check at least one target
            target_available = False
            for target in target_candidates[:3]:  # Check top 3 targets
                value = dataset[target][i]
                if isinstance(value, (int, float)):
                    sample[target] = value
                    target_available = True

            if is_complete and target_available:
                clean_samples.append(sample)

        print(f"Data availability:")
        print(f"  📊 Total samples: {total_samples}")
        print(f"  ✅ Complete samples: {len(clean_samples)}")
        print(f"  📈 Numerical features: {len(numerical_features)}")
        print(f"  🏷️  Categorical features: {len(categorical_features)}")
        print(f"  🎯 Target variables: {len(target_candidates)}")

        # Calculate feasibility score
        if len(clean_samples) >= 15 and len(numerical_features) >= 3 and len(target_candidates) >= 1:
            feasibility = "HIGH"
            print(f"  🟢 FEASIBILITY: HIGH")
            print(f"     Sufficient data for reliable ML modeling")
        elif len(clean_samples) >= 10 and len(numerical_features) >= 2:
            feasibility = "MODERATE"
            print(f"  🟡 FEASIBILITY: MODERATE")
            print(f"     Limited but workable for basic modeling")
        else:
            feasibility = "LOW"
            print(f"  🔴 FEASIBILITY: LOW")
            print(f"     Insufficient complete data for reliable modeling")

        return feasibility, clean_samples

    def recommend_strategy(self, feasibility, clean_samples, numerical_features, target_candidates):
        """Recommend ML strategy based on analysis"""
        print(f"\n💡 RECOMMENDED ML STRATEGY")
        print("=" * 30)

        if feasibility == "HIGH":
            print("✅ STRATEGY: Standard ML Pipeline")
            print(f"\n📋 Phase 1: Baseline Models (NO FINETUNING NEEDED INITIALLY)")
            print("  • Linear Regression - interpretable baseline")
            print("  • Random Forest - robust to missing data")
            print("  • XGBoost - excellent for tabular data")
            print("  • Support Vector Regression - non-linear patterns")

            print(f"\n📋 Phase 2: Model Optimization")
            print("  • Hyperparameter tuning with GridSearch")
            print("  • Feature importance analysis")
            print("  • Cross-validation for robust evaluation")

            print(f"\n🔧 Decision Tree for Finetuning:")
            print("  • IF baseline R² > 0.75: Stick with optimized base models")
            print("  • IF baseline R² 0.5-0.75: Try ensemble methods")
            print("  • IF baseline R² < 0.5: Consider domain-specific finetuning")

        elif feasibility == "MODERATE":
            print("⚠️  STRATEGY: Careful Model Selection")
            print(f"\n📋 Phase 1: Simple Models First")
            print("  • Linear/Ridge Regression - avoid overfitting")
            print("  • Random Forest with few trees")
            print("  • Elastic Net for feature selection")

            print(f"\n📋 Phase 2: Data Enhancement")
            print("  • Combine with our automated extraction data")
            print("  • Feature engineering from domain knowledge")
            print("  • Bootstrap sampling for robust evaluation")

            print(f"\n🔧 Finetuning Likely Needed:")
            print("  • Due to limited data, finetuning or transfer learning recommended")
            print("  • Consider physics-informed neural networks")

        else:  # LOW feasibility
            print("❌ STRATEGY: Data-First Approach")
            print(f"\n📋 Immediate Priority: Data Collection")
            print("  • Integrate our automated extraction results")
            print("  • Manual completion of key missing values")
            print("  • Literature-based value imputation")

            print(f"\n🔧 Finetuning ESSENTIAL:")
            print("  • Standard ML won't work - need specialized approaches")
            print("  • Few-shot learning")
            print("  • Transfer learning from larger cement datasets")
            print("  • Meta-learning approaches")

        print(f"\n📊 Recommended Testing Order:")
        print("  1. Test with current clean data ({len(clean_samples)} samples)")
        print("  2. Combine with automated extraction data")
        print("  3. Evaluate performance gap")
        print("  4. Decide on finetuning based on results")

def main():
    parser = EnhancedExcelParser()

    # Detailed analysis
    dataset, column_stats, headers = parser.analyze_excel_data_detailed()

    # Identify features and targets
    numerical_features, categorical_features, target_candidates = parser.identify_ml_features_and_targets(column_stats)

    # Assess feasibility
    feasibility, clean_samples = parser.assess_ml_feasibility(dataset, numerical_features, categorical_features, target_candidates)

    # Recommend strategy
    parser.recommend_strategy(feasibility, clean_samples, numerical_features, target_candidates)

    # Save analysis results
    analysis_results = {
        'feasibility': feasibility,
        'clean_samples_count': len(clean_samples),
        'numerical_features': numerical_features,
        'categorical_features': categorical_features,
        'target_candidates': target_candidates,
        'recommendation': 'START_WITH_BASE_MODELS' if feasibility == 'HIGH' else 'FINETUNING_NEEDED'
    }

    with open('ml_analysis_results.json', 'w') as f:
        json.dump(analysis_results, f, indent=2)

    print(f"\n🎉 Analysis saved to ml_analysis_results.json")

if __name__ == "__main__":
    main()