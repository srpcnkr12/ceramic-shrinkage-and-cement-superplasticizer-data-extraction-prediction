#!/usr/bin/env python3
"""
REAL LAB WORKFLOW - For Physical Experiments
The AI doesn't iterate itself - YOU do the experiments!
"""

import sys
sys.path.append('src')
from iterative_learning import IterativeLearningSystem
from datetime import datetime


def main():
    system = IterativeLearningSystem()

    print("="*70)
    print(" CERAMIC SINTERING - REAL LAB WORKFLOW")
    print("="*70)
    print()
    print("This system helps you optimize ceramic sintering through REAL experiments")
    print("The workflow:")
    print("  1. AI suggests parameters based on its knowledge")
    print("  2. YOU physically test those parameters in your lab")
    print("  3. YOU measure the actual shrinkage")
    print("  4. YOU enter the real result back to AI")
    print("  5. AI learns from YOUR real data and improves")
    print()

    while True:
        print("\n" + "="*70)
        print(" MAIN MENU")
        print("="*70)
        print()
        print("1. GET PARAMETERS TO TEST (AI suggests what to try next)")
        print("2. ENTER LAB RESULT (After you've done the physical experiment)")
        print("3. VIEW MY LAB HISTORY")
        print("4. SEE AI'S LEARNING PROGRESS")
        print("5. EXIT")
        print()

        choice = input("What would you like to do? (1-5): ").strip()

        if choice == '1':
            # STEP 1: AI SUGGESTS PARAMETERS
            print("\n" + "="*70)
            print(" AI RECOMMENDATION FOR YOUR NEXT EXPERIMENT")
            print("="*70)

            recommendation = system.start_new_iteration()

            if recommendation:
                print("\n" + "📋 WRITE THESE DOWN FOR YOUR LAB:" + "\n" + "-"*40)
                params = recommendation['parameters']

                print(f"""
FURNACE SETTINGS:
  • Temperature:    {params['temperature']:.0f}°C
  • Soaking Time:   {params['soaking_time']:.1f} hours
  • Heating Rate:   {params['heating_rate']:.1f}°C/min
  • Cooling Rate:   {params['cooling_rate']:.1f}°C/min

SAMPLE PREPARATION:
  • Particle Size:  {params['particle_size']:.2f} μm
  • Green Density:  {params['green_density']:.1f}%

EXPECTED RESULT:
  • Predicted Shrinkage: {recommendation['predicted_shrinkage']:.2f}%
  • Confidence Range: {recommendation['confidence_interval'][0]:.2f}% to {recommendation['confidence_interval'][1]:.2f}%
                """)

                print("="*70)
                print("NOW GO TO YOUR LAB:")
                print("  1. Prepare your ceramic sample with these parameters")
                print("  2. Run the sintering process")
                print("  3. Measure the actual shrinkage")
                print("  4. Come back and select option 2 to enter your result")
                print("="*70)

                # Save a lab sheet
                lab_sheet = system.feedback_path / f"lab_sheet_iter_{system.iteration_count}.txt"
                with open(lab_sheet, 'w') as f:
                    f.write(f"LAB EXPERIMENT SHEET - Iteration {system.iteration_count}\n")
                    f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")
                    f.write("="*50 + "\n\n")
                    f.write("PARAMETERS TO TEST:\n")
                    f.write(f"  Temperature: {params['temperature']:.0f}°C\n")
                    f.write(f"  Soaking Time: {params['soaking_time']:.1f} hours\n")
                    f.write(f"  Heating Rate: {params['heating_rate']:.1f}°C/min\n")
                    f.write(f"  Cooling Rate: {params['cooling_rate']:.1f}°C/min\n")
                    f.write(f"  Particle Size: {params['particle_size']:.2f} μm\n")
                    f.write(f"  Green Density: {params['green_density']:.1f}%\n")
                    f.write(f"\nExpected Shrinkage: {recommendation['predicted_shrinkage']:.2f}%\n")
                    f.write("\nACTUAL RESULT:\n")
                    f.write("  Measured Shrinkage: _______% \n")
                    f.write("  Date of Test: _____________ \n")
                    f.write("  Notes: ____________________\n")

                print(f"\n💾 Lab sheet saved to: {lab_sheet}")
                print("   You can print this for your lab notebook")

        elif choice == '2':
            # STEP 2: ENTER YOUR REAL LAB RESULT
            print("\n" + "="*70)
            print(" ENTER YOUR LAB RESULT")
            print("="*70)
            print()
            print("After you've physically done the experiment...")
            print()

            # Check if they tested the recommended parameters
            use_recommended = input("Did you test the AI-recommended parameters? (y/n): ").lower()

            if use_recommended == 'y':
                # They tested what AI suggested
                try:
                    print("\nEnter your measurement from the lab:")
                    actual = float(input("  Actual shrinkage you measured (%): "))

                    print("\nOptional information:")
                    test_date = input("  Date of experiment (YYYY-MM-DD): ") or datetime.now().strftime('%Y-%m-%d')
                    sample_id = input("  Sample ID/Label: ") or f"Sample_{system.iteration_count}"
                    notes = input("  Any observations/notes: ")

                    # Combine notes
                    full_notes = f"Date: {test_date}, Sample: {sample_id}"
                    if notes:
                        full_notes += f", Notes: {notes}"

                    # Record the result
                    result = system.add_lab_result(
                        actual_shrinkage=actual,
                        notes=full_notes
                    )

                    print("\n" + "="*70)
                    print(" RESULT ANALYSIS")
                    print("="*70)
                    print(f"  Your Measurement:  {actual:.2f}%")
                    print(f"  AI Predicted:      {result['predicted_shrinkage']:.2f}%")
                    print(f"  Difference:        {result['error']:+.2f}%")

                    if abs(result['error']) < 0.5:
                        print("\n🎉 EXCELLENT! Very accurate prediction!")
                    elif abs(result['error']) < 1.0:
                        print("\n✅ GOOD! Reasonably accurate prediction")
                    elif abs(result['error']) < 2.0:
                        print("\n📊 OK - Some deviation but within acceptable range")
                    else:
                        print("\n📈 Significant deviation - this data will help AI improve!")

                    print("\n✅ Your lab result has been recorded")
                    print("   The AI will use this to improve future predictions")

                except ValueError:
                    print("❌ Please enter a valid number")

            else:
                # They tested their own parameters
                print("\nEnter the parameters you actually tested:")
                try:
                    params = {
                        'temperature': float(input("  Temperature (°C): ")),
                        'soaking_time': float(input("  Soaking time (hours): ")),
                        'heating_rate': float(input("  Heating rate (°C/min): ")),
                        'cooling_rate': float(input("  Cooling rate (°C/min): ")),
                        'particle_size': float(input("  Particle size (μm): ")),
                        'green_density': float(input("  Green density (%): ")),
                        'final_density': float(input("  Final density (%): "))
                    }

                    actual = float(input("\n  Actual shrinkage measured (%): "))
                    notes = input("  Notes: ")

                    result = system.add_lab_result(
                        actual_shrinkage=actual,
                        parameters=params,
                        notes=notes
                    )

                    print("\n✅ Your custom experiment has been recorded")

                except ValueError:
                    print("❌ Please enter valid numbers")

        elif choice == '3':
            # VIEW LAB HISTORY
            print("\n" + "="*70)
            print(" YOUR LAB EXPERIMENT HISTORY")
            print("="*70)

            if len(system.lab_results) > 0:
                print(f"\nTotal experiments performed: {len(system.lab_results)}")
                print("\nRecent experiments:")
                print("-"*70)

                for idx, row in system.lab_results.tail(5).iterrows():
                    print(f"\nExperiment {int(row['iteration'])}:")
                    print(f"  Date: {row['timestamp'][:10]}")
                    print(f"  Temperature: {row['temperature']:.0f}°C, Time: {row['soaking_time']:.1f}h")
                    print(f"  Result: {row['actual_shrinkage']:.2f}% shrinkage")
                    print(f"  AI predicted: {row['predicted_shrinkage']:.2f}%")
                    print(f"  Error: {row['error']:+.2f}%")

                # Best result
                best = system.lab_results.loc[system.lab_results['actual_shrinkage'].idxmin()]
                print("\n" + "="*70)
                print(f"🏆 BEST RESULT SO FAR:")
                print(f"   Shrinkage: {best['actual_shrinkage']:.2f}%")
                print(f"   At: {best['temperature']:.0f}°C for {best['soaking_time']:.1f} hours")
            else:
                print("\nNo experiments yet. Start with option 1 to get parameters!")

        elif choice == '4':
            # LEARNING PROGRESS
            system.analyze_learning_progress()

            if len(system.lab_results) >= 5:
                print("\n" + "="*70)
                retrain = input("\nWould you like to retrain the AI with your data? (y/n): ").lower()
                if retrain == 'y':
                    system.retrain_with_feedback()
                    print("\n✅ AI model updated with your lab results!")

        elif choice == '5':
            print("\nExiting. Your data is saved in feedback_data/")
            break

        else:
            print("Please select 1-5")


if __name__ == "__main__":
    print("\n🔬 CERAMIC SINTERING OPTIMIZATION")
    print("   For Real Physical Lab Experiments\n")
    main()