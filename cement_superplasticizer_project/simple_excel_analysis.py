#!/usr/bin/env python3
"""
Simple Excel Analysis without pandas dependency issues
"""

import openpyxl
import json
from collections import Counter

class SimpleExcelAnalysis:
    """Simple analysis without dependency conflicts"""

    def __init__(self):
        self.excel_path = "/Users/sarpcnkr/Desktop/Bitirme/50 Article Data Gathering (1).xlsx"

    def analyze_excel_structure(self):
        """Analyze Excel structure and data completeness"""
        print("📊 MANUAL EXCEL DATASET ANALYSIS")
        print("=" * 50)

        wb = openpyxl.load_workbook(self.excel_path, data_only=True)
        ws = wb.active

        # Get headers
        headers = []
        for cell in ws[1]:
            headers.append(cell.value if cell.value else "")

        print(f"📋 Dataset Structure:")
        print(f"  Rows: {ws.max_row}")
        print(f"  Columns: {len(headers)}")
        print(f"  Headers: {len([h for h in headers if h])}")

        # Analyze each column
        column_analysis = {}
        numerical_columns = []
        categorical_columns = []
        target_candidates = []

        print(f"\n📈 Column Analysis:")
        for col_idx, header in enumerate(headers, 1):
            if not header:
                continue

            # Get all values in this column
            values = []
            for row in range(2, ws.max_row + 1):
                cell_value = ws.cell(row=row, column=col_idx).value
                if cell_value is not None and str(cell_value).strip():
                    values.append(str(cell_value).strip())

            # Analyze column type and completeness
            total_rows = ws.max_row - 1  # Excluding header
            filled_count = len(values)
            completeness = (filled_count / total_rows) * 100 if total_rows > 0 else 0

            # Try to determine if numerical
            numerical_count = 0
            for val in values:
                try:
                    float_val = float(val.replace(',', '').replace('%', ''))
                    if 0.001 <= abs(float_val) <= 1000000:  # Reasonable range
                        numerical_count += 1
                except:
                    pass

            is_numerical = (numerical_count / len(values)) > 0.5 if values else False

            column_analysis[header] = {
                'filled_count': filled_count,
                'total_rows': total_rows,
                'completeness': completeness,
                'is_numerical': is_numerical,
                'unique_values': len(set(values)),
                'sample_values': values[:3]
            }

            # Categorize columns
            if is_numerical and completeness >= 50:  # At least 50% filled
                if 'dosage' in header.lower() or 'slump' in header.lower() or 'flow' in header.lower() or 'stress' in header.lower():
                    target_candidates.append(header)
                else:
                    numerical_columns.append(header)
            elif not is_numerical and completeness >= 70:
                categorical_columns.append(header)

            print(f"  {header:<45}: {filled_count:2d}/{total_rows:2d} ({completeness:5.1f}%) - {'NUM' if is_numerical else 'CAT'}")

        return column_analysis, numerical_columns, categorical_columns, target_candidates

    def identify_prediction_opportunities(self, column_analysis, numerical_columns, categorical_columns, target_candidates):
        """Identify prediction opportunities"""
        print(f"\n🎯 ML PREDICTION OPPORTUNITIES:")
        print("=" * 40)

        print(f"Features available:")
        print(f"  Numerical features: {len(numerical_columns)}")
        for col in numerical_columns[:5]:  # Show first 5
            completeness = column_analysis[col]['completeness']
            print(f"    • {col:<40}: {completeness:5.1f}% complete")

        print(f"  Categorical features: {len(categorical_columns)}")
        for col in categorical_columns[:5]:  # Show first 5
            completeness = column_analysis[col]['completeness']
            unique = column_analysis[col]['unique_values']
            print(f"    • {col:<40}: {completeness:5.1f}% complete, {unique} categories")

        print(f"\nTarget candidates: {len(target_candidates)}")
        for col in target_candidates:
            completeness = column_analysis[col]['completeness']
            print(f"  🎯 {col:<40}: {completeness:5.1f}% complete")

        # Calculate feasibility
        total_numerical_completeness = sum([column_analysis[col]['completeness'] for col in numerical_columns])
        avg_numerical_completeness = total_numerical_completeness / len(numerical_columns) if numerical_columns else 0

        print(f"\n📊 FEASIBILITY ASSESSMENT:")
        if len(numerical_columns) >= 3 and avg_numerical_completeness >= 60 and target_candidates:
            print("✅ HIGH: Good ML potential")
            print(f"  • {len(numerical_columns)} numerical features available")
            print(f"  • Average completeness: {avg_numerical_completeness:.1f}%")
            print(f"  • {len(target_candidates)} prediction targets available")
            recommendation = "START_WITH_BASE_MODELS"
        elif len(numerical_columns) >= 2 and target_candidates:
            print("⚠️  MODERATE: Limited but workable")
            print(f"  • {len(numerical_columns)} numerical features (minimum viable)")
            print(f"  • Average completeness: {avg_numerical_completeness:.1f}%")
            print(f"  • {len(target_candidates)} prediction targets available")
            recommendation = "DATA_AUGMENTATION_NEEDED"
        else:
            print("❌ LOW: Insufficient data for reliable ML")
            print(f"  • Only {len(numerical_columns)} numerical features")
            print(f"  • Average completeness: {avg_numerical_completeness:.1f}%")
            recommendation = "COLLECT_MORE_DATA"

        return recommendation

    def recommend_ml_approach(self, recommendation):
        """Recommend ML approach based on data analysis"""
        print(f"\n💡 RECOMMENDED ML STRATEGY:")
        print("=" * 35)

        if recommendation == "START_WITH_BASE_MODELS":
            print("🚀 APPROACH: Start with Base Models")
            print("\n📋 Step 1: Base Model Testing")
            print("  • Linear Regression (interpretable baseline)")
            print("  • Random Forest (handles mixed data types)")
            print("  • XGBoost (robust to missing data)")
            print("  • Support Vector Regression (non-linear)")

            print("\n📋 Step 2: Feature Engineering")
            print("  • One-hot encode categorical variables")
            print("  • Create polymer property ratios")
            print("  • Domain-specific features (charge density, etc.)")

            print("\n📋 Step 3: Validation Strategy")
            print("  • Cross-validation (given small dataset)")
            print("  • Leave-one-out for robustness")
            print("  • Bootstrap sampling for confidence intervals")

            print("\n🎯 FINETUNING DECISION:")
            print("  • IF base models achieve R² > 0.7: Focus on hyperparameter tuning")
            print("  • IF base models achieve R² 0.4-0.7: Try ensemble + feature engineering")
            print("  • IF base models achieve R² < 0.4: Consider finetuning or specialized approaches")

        elif recommendation == "DATA_AUGMENTATION_NEEDED":
            print("⚠️  APPROACH: Data Augmentation + Simple Models")
            print("\n📋 Step 1: Data Augmentation")
            print("  • Imputation of missing values")
            print("  • Synthetic data generation using domain knowledge")
            print("  • Literature-based feature completion")

            print("\n📋 Step 2: Simple Model Testing")
            print("  • Start with Linear/Ridge regression")
            print("  • Try Random Forest with few trees")
            print("  • Avoid complex models (overfitting risk)")

            print("\n🎯 FINETUNING DECISION:")
            print("  • Likely NEEDED due to limited data")
            print("  • Consider: Transfer learning from larger cement datasets")
            print("  • Consider: Physics-informed neural networks")

        else:  # COLLECT_MORE_DATA
            print("❌ APPROACH: Data Collection Priority")
            print("\n📋 Immediate Actions:")
            print("  • Extract more complete data from our automated pipeline")
            print("  • Focus on completing high-value features")
            print("  • Consider manual annotation for key papers")

            print("\n🎯 FINETUNING DECISION:")
            print("  • DEFINITELY NEEDED - insufficient data for standard approaches")
            print("  • Consider: Few-shot learning")
            print("  • Consider: Meta-learning approaches")

        print(f"\n🔧 NEXT STEPS:")
        print("  1. Create unified dataset combining manual + automated extraction")
        print("  2. Implement missing value imputation strategies")
        print("  3. Test baseline models with current data")
        print("  4. Evaluate if finetuning is needed based on baseline performance")

def main():
    analyzer = SimpleExcelAnalysis()

    # Analyze Excel structure
    column_analysis, numerical_columns, categorical_columns, target_candidates = analyzer.analyze_excel_structure()

    # Identify prediction opportunities
    recommendation = analyzer.identify_prediction_opportunities(
        column_analysis, numerical_columns, categorical_columns, target_candidates
    )

    # Recommend ML approach
    analyzer.recommend_ml_approach(recommendation)

    print(f"\n🎉 Analysis Complete!")
    print("=" * 25)

if __name__ == "__main__":
    main()