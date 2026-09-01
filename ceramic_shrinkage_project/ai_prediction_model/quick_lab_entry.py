#!/usr/bin/env python3
"""
Quick example: How to enter a lab result
"""

import sys
sys.path.append('src')
from iterative_learning import IterativeLearningSystem

# Initialize the system
system = IterativeLearningSystem()

print("="*60)
print(" QUICK LAB RESULT ENTRY EXAMPLE")
print("="*60)

# EXAMPLE 1: Enter result for AI-recommended parameters
print("\n📌 Example 1: After testing AI-recommended parameters")
print("-" * 40)

# Let's say the AI recommended these parameters and you tested them:
# Temperature: 1463°C, Soaking: 8h, Expected: 2.08% shrinkage
# You measured: 1.95% actual shrinkage

actual_measured = 1.95  # What you measured in lab
system.add_lab_result(
    actual_shrinkage=actual_measured,
    notes="First lab test with AI parameters"
)

print(f"✅ Recorded: {actual_measured}% shrinkage")

# EXAMPLE 2: Enter result for your own custom test
print("\n📌 Example 2: After testing your own parameters")
print("-" * 40)

# You decided to test these parameters:
my_test_params = {
    'temperature': 1200,      # °C
    'soaking_time': 4.0,       # hours
    'heating_rate': 10.0,      # °C/min
    'cooling_rate': 10.0,      # °C/min
    'particle_size': 1.0,      # μm
    'green_density': 65.0,     # %
    'final_density': 92.0,     # %
}

# You measured 3.8% shrinkage
actual_measured = 3.8

system.add_lab_result(
    actual_shrinkage=actual_measured,
    parameters=my_test_params,
    notes="Custom test at lower temperature"
)

print(f"✅ Recorded: {actual_measured}% shrinkage at 1200°C")

# EXAMPLE 3: View what you've entered
print("\n📌 Example 3: View your lab results")
print("-" * 40)

if len(system.lab_results) > 0:
    recent = system.lab_results.tail(2)
    for idx, row in recent.iterrows():
        print(f"Test at {row['temperature']:.0f}°C: {row['actual_shrinkage']:.2f}% shrinkage")

print(f"\nTotal lab results stored: {len(system.lab_results)}")
print(f"Data saved in: feedback_data/lab_results.csv")

# EXAMPLE 4: Get next recommendation based on your data
print("\n📌 Example 4: Get AI's next recommendation")
print("-" * 40)

recommendation = system.start_new_iteration()
if recommendation:
    print("\nAI learned from your results and recommends testing these next!")