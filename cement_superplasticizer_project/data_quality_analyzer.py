#!/usr/bin/env python3
"""
Data Quality Analyzer
Analyze the quality and ML readiness of our 1275 sample dataset
"""

import csv
from collections import defaultdict, Counter

class DataQualityAnalyzer:
    """Analyze data quality for ML readiness"""

    def __init__(self):
        self.dataset_path = "ml_datasets/hybrid_cement_superplasticizer_ml_ready.csv"

    def load_and_analyze_data(self):
        """Load and analyze dataset quality"""
        print("📊 DATA QUALITY ANALYSIS")
        print("=" * 40)

        # Load data
        data = []
        with open(self.dataset_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            headers = reader.fieldnames
            for row in reader:
                data.append(row)

        print(f"Total samples: {len(data)}")
        print(f"Total features: {len(headers)}")

        # Analyze each column
        print(f"\n📋 COLUMN ANALYSIS:")
        print("-" * 50)

        column_stats = {}
        for col in headers:
            values = [row[col] for row in data]

            # Count filled vs empty
            filled = [v for v in values if v and v.strip() and v not in ['None', 'nan', '']]
            empty = len(values) - len(filled)

            # Try to count numerical values
            numerical_count = 0
            for val in filled:
                try:
                    float_val = float(val)
                    if -1e6 <= float_val <= 1e6:  # Reasonable range
                        numerical_count += 1
                except:
                    pass

            is_numerical = numerical_count > len(filled) * 0.5 if filled else False
            completeness = len(filled) / len(values) * 100 if values else 0

            column_stats[col] = {
                'filled': len(filled),
                'empty': empty,
                'completeness': completeness,
                'is_numerical': is_numerical,
                'unique_values': len(set(filled)) if filled else 0
            }

            status = "NUM" if is_numerical else "CAT"
            print(f"{col:<25}: {len(filled):4d}/{len(values):4d} ({completeness:5.1f}%) - {status}")

            # Show sample values for important columns
            if col in ['slump_flow', 'yield_stress', 'zeta_potential', 'molecular_weight', 'dosage']:
                sample_vals = filled[:5] if filled else ['No data']
                print(f"  Sample values: {sample_vals}")

        return data, column_stats

    def analyze_ml_readiness(self, data, column_stats):
        """Analyze ML readiness of the dataset"""
        print(f"\n🎯 ML READINESS ANALYSIS:")
        print("-" * 35)

        # Define feature categories
        input_features = [
            'molecular_weight', 'side_chain_length', 'dosage',
            'water_cement_ratio', 'temperature', 'cement_fineness'
        ]

        target_features = ['slump_flow', 'yield_stress', 'zeta_potential']

        print(f"Input features ({len(input_features)}):")
        for feat in input_features:
            if feat in column_stats:
                completeness = column_stats[feat]['completeness']
                is_num = column_stats[feat]['is_numerical']
                status = "✅" if completeness > 50 and is_num else "❌"
                print(f"  {status} {feat:<25}: {completeness:5.1f}%")

        print(f"\nTarget features ({len(target_features)}):")
        target_stats = {}
        for feat in target_features:
            if feat in column_stats:
                completeness = column_stats[feat]['completeness']
                is_num = column_stats[feat]['is_numerical']
                status = "✅" if completeness > 10 and is_num else "❌"
                target_stats[feat] = completeness
                print(f"  {status} {feat:<25}: {completeness:5.1f}%")

        # Find ML-ready samples for each target
        print(f"\n📈 ML-READY SAMPLES PER TARGET:")
        print("-" * 40)

        def safe_float(val):
            try:
                return float(val) if val and val.strip() and val != 'None' else None
            except:
                return None

        for target in target_features:
            complete_samples = 0

            for sample in data:
                # Check if target exists
                target_val = safe_float(sample.get(target))
                if target_val is None:
                    continue

                # Check if at least 3 input features exist
                valid_inputs = 0
                for inp_feat in input_features:
                    inp_val = safe_float(sample.get(inp_feat))
                    if inp_val is not None:
                        valid_inputs += 1

                if valid_inputs >= 3:  # Minimum viable for ML
                    complete_samples += 1

            ml_feasible = "✅ FEASIBLE" if complete_samples >= 20 else "❌ INSUFFICIENT"
            print(f"  {target:<20}: {complete_samples:3d} samples - {ml_feasible}")

        return target_stats

    def check_data_sources(self, data):
        """Check data sources distribution"""
        print(f"\n📄 DATA SOURCES:")
        print("-" * 20)

        source_counts = Counter([row.get('data_source', 'unknown') for row in data])

        for source, count in source_counts.items():
            percentage = count / len(data) * 100
            print(f"  {source:<10}: {count:4d} samples ({percentage:5.1f}%)")

        # Check paper distribution
        paper_counts = Counter([row.get('paper_name', 'unknown') for row in data])
        print(f"\nUnique papers: {len(paper_counts)}")
        print("Top 5 papers by sample count:")
        for paper, count in paper_counts.most_common(5):
            paper_short = paper[:50] + "..." if len(paper) > 50 else paper
            print(f"  {count:3d} samples: {paper_short}")

    def final_ml_assessment(self, target_stats):
        """Final assessment for ML viability"""
        print(f"\n🔍 FINAL ML ASSESSMENT:")
        print("=" * 30)

        # Check if any target has sufficient data
        viable_targets = [target for target, completeness in target_stats.items() if completeness > 10]

        if not viable_targets:
            print("❌ NO ML VIABILITY")
            print("  • No targets have sufficient data")
            print("  • Recommendation: Focus on data collection")
            return "NO_ML_POSSIBLE"

        max_completeness = max(target_stats.values())

        if max_completeness >= 50:
            print("✅ GOOD ML POTENTIAL")
            print(f"  • Best target: {max_completeness:.1f}% complete")
            print("  • Recommendation: Standard ML approaches")
            return "STANDARD_ML"

        elif max_completeness >= 20:
            print("⚠️  LIMITED ML POTENTIAL")
            print(f"  • Best target: {max_completeness:.1f}% complete")
            print("  • Recommendation: Regularized models + data augmentation")
            return "CAREFUL_ML"

        else:
            print("🔴 POOR ML POTENTIAL")
            print(f"  • Best target: {max_completeness:.1f}% complete")
            print("  • Recommendation: Specialized techniques (few-shot learning)")
            return "SPECIALIZED_ML"

def main():
    analyzer = DataQualityAnalyzer()

    # Analyze data quality
    data, column_stats = analyzer.load_and_analyze_data()

    # Analyze ML readiness
    target_stats = analyzer.analyze_ml_readiness(data, column_stats)

    # Check data sources
    analyzer.check_data_sources(data)

    # Final assessment
    recommendation = analyzer.final_ml_assessment(target_stats)

    print(f"\n💡 BOTTOM LINE:")
    print("-" * 15)

    if recommendation == "STANDARD_ML":
        print("✅ Dataset is ML-ready!")
        print("  • Can train standard models")
        print("  • Finetuning not immediately necessary")
    elif recommendation == "CAREFUL_ML":
        print("⚠️  Dataset needs careful handling")
        print("  • Use regularized models")
        print("  • Consider data augmentation")
        print("  • Finetuning might help")
    elif recommendation == "SPECIALIZED_ML":
        print("🔧 Dataset requires specialized approaches")
        print("  • Standard ML will likely fail")
        print("  • Finetuning/transfer learning essential")
    else:
        print("❌ Dataset not suitable for ML")
        print("  • Need more data collection")

    print(f"\n🎉 Analysis complete!")

if __name__ == "__main__":
    main()