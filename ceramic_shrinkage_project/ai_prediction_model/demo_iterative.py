#!/usr/bin/env python3
"""
Demonstration of Iterative Learning System
Shows how the AI improves with each lab feedback cycle
"""

import sys
sys.path.append('src')
from iterative_learning import IterativeLearningSystem
import numpy as np


def simulate_lab_result(predicted, parameters):
    """
    Simulate a lab result with some realistic variance
    In real use, this would be your actual lab measurement
    """
    # Simulate that actual results are slightly different from predictions
    # with some systematic bias and random noise

    # Higher temperatures tend to cause more shrinkage than predicted
    temp_bias = (parameters['temperature'] - 1200) * 0.001

    # Longer times reduce shrinkage more than predicted
    time_bias = -parameters['soaking_time'] * 0.1

    # Random experimental variance
    random_variance = np.random.normal(0, 0.5)

    actual = predicted + temp_bias + time_bias + random_variance
    return actual


def main():
    print("="*60)
    print(" ITERATIVE LEARNING DEMONSTRATION")
    print("="*60)
    print()
    print("This demo shows how the AI learns from lab feedback")
    print("In real use, you would enter actual lab measurements")
    print()

    system = IterativeLearningSystem()

    # Simulate 5 iterations of learning
    for i in range(5):
        print(f"\n{'='*60}")
        print(f" ITERATION {i+1}")
        print(f"{'='*60}")

        # Step 1: Get AI recommendation
        print("\n📋 Step 1: AI recommends parameters")
        recommendation = system.start_new_iteration()

        if recommendation:
            # Step 2: "Test" in lab (simulated here)
            print("\n🔬 Step 2: Testing in lab (simulated)...")
            predicted = recommendation['predicted_shrinkage']
            parameters = recommendation['parameters']

            # Simulate lab result
            actual_shrinkage = simulate_lab_result(predicted, parameters)

            # Step 3: Feed back to AI
            print(f"\n📊 Step 3: Feeding back lab result")
            system.add_lab_result(
                actual_shrinkage=actual_shrinkage,
                parameters=parameters,
                notes=f"Simulated lab test {i+1}"
            )

            # Every 3 iterations, retrain the model
            if (i + 1) % 3 == 0 and len(system.lab_results) >= 5:
                print("\n🔄 Step 4: Retraining model with accumulated feedback")
                system.retrain_with_feedback()

    # Final analysis
    print(f"\n{'='*60}")
    print(" FINAL ANALYSIS AFTER 5 ITERATIONS")
    print(f"{'='*60}")
    system.analyze_learning_progress()

    # Export report
    report_path = system.export_learning_report()
    print(f"\n✅ Demonstration complete!")
    print(f"   Report saved to: {report_path}")


def manual_mode():
    """
    Manual mode for real lab use
    """
    print("="*60)
    print(" ITERATIVE LEARNING - MANUAL MODE")
    print("="*60)
    print()
    print("This mode is for real lab use where you:")
    print("1. Get parameter recommendations from AI")
    print("2. Test those parameters in your lab")
    print("3. Enter actual results back to AI")
    print("4. AI learns and improves for next iteration")
    print()

    from iterative_learning import interactive_session
    interactive_session()


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == '--manual':
        manual_mode()
    else:
        main()
        print("\n💡 Tip: Run with --manual flag for real lab use:")
        print("   python demo_iterative.py --manual")