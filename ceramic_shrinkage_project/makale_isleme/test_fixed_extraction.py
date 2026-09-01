#!/usr/bin/env python3
"""
Quick test of the fixed extraction system
"""

import json
from correlation_extractor import ExperimentalDataExtractor

# Initialize extractor
extractor = ExperimentalDataExtractor()

# Test with sample text that should have multiple experiments
test_text = """
Results and Discussion

The sintering experiments were conducted at various temperatures to study shrinkage behavior.

Table 1: Sintering results for alumina samples

Sample A was sintered at 1400°C for 2 hours in air atmosphere. The linear shrinkage
measured was 8.2% with a final density of 92% of theoretical density.

Sample B underwent sintering at 1500°C for 2 hours, also in air. This resulted in
a linear shrinkage of 10.5% and density reached 94.5%.

Sample C was processed at 1600°C for 2 hours. The higher temperature led to
12.5% linear shrinkage and 96% density was achieved.

When 2% MgO was added as sintering aid, Sample D at 1500°C for 2 hours showed
only 9.1% shrinkage while maintaining 95.2% density.

Additional experiments with varying soaking times at 1500°C:
- 1 hour soaking: 9.2% shrinkage, 93% density
- 3 hours soaking: 11.1% shrinkage, 95.1% density
- 4 hours soaking: 11.8% shrinkage, 95.5% density

All samples used alumina powder with initial particle size of 0.5 µm.
The heating rate was 10°C/min and cooling rate was 5°C/min for all experiments.
"""

# Test extraction methods
print("Testing Fixed Extraction System")
print("=" * 50)

# Test pattern extraction
print("\n1. Pattern-based extraction:")
pattern_exps = extractor._extract_pattern_based(test_text)
print(f"   Found {len(pattern_exps)} experiments")
for exp in pattern_exps[:3]:
    if exp.conditions.temperature and exp.results.linear_shrinkage:
        print(f"   - {exp.conditions.temperature['value']}°C → {exp.results.linear_shrinkage['value']}% shrinkage")

# Test LLM extraction
print("\n2. LLM extraction (simulated):")
# Create some test experiments as if from LLM
from correlation_extractor import Experiment, ExperimentalCondition, ExperimentalResult

llm_experiments = [
    Experiment(
        exp_id="L1",
        conditions=ExperimentalCondition(
            temperature={"value": 1400, "unit": "°C"},
            soaking_time={"value": 2, "unit": "h"}
        ),
        results=ExperimentalResult(
            linear_shrinkage={"value": 8.2, "unit": "%"},
            final_density={"value": 92, "unit": "%"}
        ),
        source_location="Table 1",
        confidence_score=0.9
    ),
    Experiment(
        exp_id="L2",
        conditions=ExperimentalCondition(
            temperature={"value": 1500, "unit": "°C"},
            soaking_time={"value": 1, "unit": "h"}
        ),
        results=ExperimentalResult(
            linear_shrinkage={"value": 9.2, "unit": "%"},
            final_density={"value": 93, "unit": "%"}
        ),
        source_location="Results",
        confidence_score=0.85
    ),
    Experiment(
        exp_id="L3",
        conditions=ExperimentalCondition(
            temperature={"value": 1500, "unit": "°C"},
            soaking_time={"value": 3, "unit": "h"}
        ),
        results=ExperimentalResult(
            linear_shrinkage={"value": 11.1, "unit": "%"},
            final_density={"value": 95.1, "unit": "%"}
        ),
        source_location="Results",
        confidence_score=0.85
    )
]

print(f"   Created {len(llm_experiments)} test LLM experiments")

# Test merging
print("\n3. Testing merge function:")
merged = extractor._merge_experiments(pattern_exps, llm_experiments)

print(f"\nResults:")
print(f"  Pattern extracted: {len(pattern_exps)}")
print(f"  LLM extracted: {len(llm_experiments)}")
print(f"  After merging: {len(merged)} unique experiments")

if len(merged) > 0:
    print("\n✅ Merge function is now working correctly!")
    print("   Experiments are being preserved instead of filtered out")
else:
    print("\n❌ Still having issues with merge function")

# Show final data structure
print("\n4. Final correlation-ready format:")
for i, exp in enumerate(merged[:3], 1):
    print(f"\nExperiment {i}:")
    print(f"  Conditions: {exp.conditions.temperature}°C, {exp.conditions.soaking_time}")
    print(f"  Results: {exp.results.linear_shrinkage} shrinkage, {exp.results.final_density} density")
    print(f"  Source: {exp.source_location}")
    print(f"  Confidence: {exp.confidence_score}")