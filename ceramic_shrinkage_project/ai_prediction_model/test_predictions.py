#!/usr/bin/env python3
"""
Test Different Ceramic Shrinkage Predictions
"""

import sys
sys.path.append('src')
from prediction_api import CeramicShrinkagePredictor, ProcessingParameters

def main():
    # Initialize predictor
    predictor = CeramicShrinkagePredictor()
    predictor.load_model()

    print("=" * 60)
    print(" CERAMIC SHRINKAGE PREDICTION SYSTEM")
    print("=" * 60)

    # Test various conditions
    test_conditions = [
        {"name": "Standard sintering", "temp": 1200, "time": 2, "additives": False},
        {"name": "High temp fast", "temp": 1500, "time": 1, "additives": False},
        {"name": "Low temp long", "temp": 900, "time": 8, "additives": False},
        {"name": "With additives", "temp": 1200, "time": 2, "additives": True},
        {"name": "Optimal (found)", "temp": 803, "time": 8, "additives": False},
    ]

    print("\n📊 PREDICTIONS FOR DIFFERENT CONDITIONS:")
    print("-" * 40)

    for condition in test_conditions:
        params = ProcessingParameters(
            temperature=condition["temp"],
            soaking_time=condition["time"],
            has_additives=condition["additives"]
        )
        result = predictor.predict_shrinkage(params)
        print(f"{condition['name']:20} → {result.predicted_shrinkage:6.2f}% shrinkage")

    # Sensitivity analysis
    print("\n🔍 SENSITIVITY ANALYSIS (at 1200°C):")
    print("-" * 40)

    base_params = ProcessingParameters(temperature=1200, soaking_time=2.0)
    sensitivity = predictor.parameter_sensitivity(base_params, variation_percent=10)

    for param, sens in sorted(sensitivity.items(), key=lambda x: abs(x[1]['sensitivity']), reverse=True)[:5]:
        print(f"{param:20} → {sens['sensitivity']:+.4f} %/unit change")

    # Optimization
    print("\n🎯 OPTIMIZATION RESULTS:")
    print("-" * 40)

    opt = predictor.optimize_parameters()
    if opt['optimization_success']:
        print(f"Minimum shrinkage achievable: {opt['predicted_shrinkage']:.2f}%")
        print("\nOptimal parameters:")
        for key, value in opt['optimal_parameters'].items():
            if isinstance(value, float):
                print(f"  {key:15} = {value:7.2f}")

    # Generate recommendations
    print("\n💡 TOP 3 RECOMMENDATIONS:")
    print("-" * 40)

    recommendations = predictor.generate_recommendations(3)
    for i, rec in enumerate(recommendations, 1):
        print(f"\nRecommendation {i}: {rec['predicted_shrinkage']:.2f}% shrinkage")
        params = rec['parameters']
        print(f"  Temperature: {params['temperature']:.0f}°C")
        print(f"  Soaking time: {params['soaking_time']:.1f}h")
        print(f"  Heating rate: {params['heating_rate']:.1f}°C/min")

if __name__ == "__main__":
    main()