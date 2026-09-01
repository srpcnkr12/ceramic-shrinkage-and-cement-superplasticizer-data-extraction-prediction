#!/usr/bin/env python3
"""
Simple script to enter lab results into the iterative learning system
"""

import sys
sys.path.append('src')
from iterative_learning import IterativeLearningSystem
from datetime import datetime


def main():
    print("="*60)
    print(" LAB RESULT ENTRY SYSTEM")
    print("="*60)

    system = IterativeLearningSystem()

    # Show current status
    print(f"\nCurrent Status:")
    print(f"  Iteration: {system.iteration_count}")
    print(f"  Lab results collected: {len(system.lab_results)}")

    print("\nWhat would you like to do?")
    print("1. Get parameters for next lab test")
    print("2. Enter lab result for recommended parameters")
    print("3. Enter lab result for custom parameters")
    print("4. View all lab results")

    choice = input("\nSelect (1-4): ").strip()

    if choice == '1':
        # Get recommendation for lab test
        print("\n" + "="*60)
        recommendation = system.start_new_iteration()

        if recommendation:
            print("\n📝 INSTRUCTIONS FOR LAB:")
            print("-" * 40)
            print("1. Set up your ceramic sample with above parameters")
            print("2. Run the sintering process")
            print("3. Measure the actual shrinkage percentage")
            print("4. Run this script again and select option 2 to enter result")

    elif choice == '2':
        # Enter result for recommended parameters
        print("\nEntering result for AI-recommended parameters...")

        try:
            actual_shrinkage = float(input("Enter actual shrinkage measured in lab (%): "))
            notes = input("Any notes about this experiment? (optional): ").strip()

            result = system.add_lab_result(
                actual_shrinkage=actual_shrinkage,
                notes=notes
            )

            print("\n✅ Lab result saved successfully!")

            # Show error analysis
            error = result['error']
            if abs(error) < 0.5:
                print(f"🎉 Excellent accuracy! Error only {error:+.2f}%")
            elif abs(error) < 1.0:
                print(f"✅ Good accuracy! Error {error:+.2f}%")
            elif abs(error) < 2.0:
                print(f"📊 Acceptable. Error {error:+.2f}%")
            else:
                print(f"⚠️ Large deviation ({error:+.2f}%). AI will learn from this.")

            # Ask about retraining
            if len(system.lab_results) >= 5:
                print(f"\nYou have {len(system.lab_results)} lab results.")
                retrain = input("Would you like to retrain the model now? (y/n): ").lower()
                if retrain == 'y':
                    system.retrain_with_feedback()

        except ValueError:
            print("❌ Invalid input. Please enter a number.")

    elif choice == '3':
        # Enter custom parameters and result
        print("\nEnter your custom test parameters:")

        try:
            parameters = {
                'temperature': float(input("Temperature (°C): ")),
                'soaking_time': float(input("Soaking time (hours): ")),
                'heating_rate': float(input("Heating rate (°C/min): ")),
                'cooling_rate': float(input("Cooling rate (°C/min): ")),
                'particle_size': float(input("Particle size (μm) [default=1.0]: ") or 1.0),
                'green_density': float(input("Green density (%) [default=65]: ") or 65),
                'final_density': float(input("Final density (%) [default=95]: ") or 95),
            }

            actual_shrinkage = float(input("\nActual shrinkage measured (%): "))
            notes = input("Notes (optional): ").strip()

            result = system.add_lab_result(
                actual_shrinkage=actual_shrinkage,
                parameters=parameters,
                notes=notes
            )

            print("\n✅ Custom lab result saved!")

        except ValueError:
            print("❌ Invalid input. Please enter numbers.")

    elif choice == '4':
        # View all results
        if len(system.lab_results) > 0:
            print("\n📊 ALL LAB RESULTS:")
            print("="*60)

            for idx, row in system.lab_results.iterrows():
                print(f"\nIteration {int(row['iteration'])}:")
                print(f"  Temperature: {row['temperature']:.0f}°C")
                print(f"  Soaking time: {row['soaking_time']:.1f}h")
                print(f"  Predicted: {row['predicted_shrinkage']:.2f}%")
                print(f"  Actual: {row['actual_shrinkage']:.2f}%")
                print(f"  Error: {row['error']:+.2f}%")
                if row['notes']:
                    print(f"  Notes: {row['notes']}")

            # Summary statistics
            print("\n" + "="*60)
            print("SUMMARY:")
            print(f"  Total tests: {len(system.lab_results)}")
            print(f"  Average error: {system.lab_results['error'].abs().mean():.2f}%")
            print(f"  Best result: {system.lab_results['actual_shrinkage'].min():.2f}% shrinkage")

        else:
            print("\nNo lab results yet. Start by getting parameters (option 1)")

    # Save everything
    system.save_lab_results()
    print(f"\nAll data saved in: {system.feedback_path}")


if __name__ == "__main__":
    main()