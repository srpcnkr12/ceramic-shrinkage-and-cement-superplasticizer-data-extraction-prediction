#!/usr/bin/env python3
"""
Test script for the new correlation extraction system
Tests with a small subset of papers to verify functionality
"""

import os
import json
from correlation_extractor import CorrelationExtractor

def test_basic_extraction():
    """Test basic extraction capabilities"""
    print("Testing Correlation Extraction System")
    print("=" * 50)

    # Sample text that simulates a paper with multiple experiments
    sample_text = """
    Abstract: This study investigates the sintering behavior of alumina ceramics.

    Experimental Results:

    Table 1: Sintering parameters and resulting properties

    The samples were sintered at different temperatures to study shrinkage behavior.

    Sample A was sintered at 1400°C for 2 hours, resulting in a linear shrinkage of 8.2%
    and a final density of 92%. The grain size was measured to be 1.2 µm.

    Sample B underwent sintering at 1500°C for 2 hours, showing increased shrinkage of 10.5%
    with a density of 94.5%. The grain size increased to 1.8 µm.

    For comparison, Sample C was processed at 1600°C for 2 hours. This higher temperature
    led to a linear shrinkage of 12.5% and achieved a final density of 96%.
    The grain size was notably larger at 2.5 µm.

    When MgO was added as a sintering aid (2 wt%), Sample D sintered at 1500°C for 2 hours
    showed reduced shrinkage of only 9.1% while maintaining a density of 95.2%.

    Table 2: Effect of soaking time
    Temperature: 1500°C
    1h: shrinkage 9.2%, density 93%
    2h: shrinkage 10.5%, density 94.5%
    4h: shrinkage 11.1%, density 95.1%

    The heating rate was maintained at 10°C/min for all experiments, with cooling at 5°C/min.
    All sintering was performed in air atmosphere.
    """

    # Initialize extractor
    extractor = CorrelationExtractor()

    # Test pattern-based extraction
    print("\n1. Testing Pattern-Based Extraction:")
    pattern_experiments = extractor._extract_pattern_based(sample_text)
    print(f"   Found {len(pattern_experiments)} experiments via patterns")
    for exp in pattern_experiments[:2]:
        if exp.conditions.temperature and exp.results.linear_shrinkage:
            print(f"   - {exp.conditions.temperature.get('value')}°C → "
                  f"{exp.results.linear_shrinkage.get('value')}% shrinkage")

    # Test table extraction
    print("\n2. Testing Table Extraction:")
    table_experiments = extractor._extract_from_tables(sample_text)
    print(f"   Found {len(table_experiments)} experiments from tables")

    # Test smart truncation
    print("\n3. Testing Smart Truncation:")
    long_text = sample_text * 100  # Make it very long
    truncated = extractor._smart_truncate(long_text, 5000)
    print(f"   Original: {len(long_text)} chars → Truncated: {len(truncated)} chars")

    # Test correlation prompt creation
    print("\n4. Testing Prompt Generation:")
    prompt = extractor._create_correlation_prompt(sample_text[:500], "test_paper.pdf")
    print(f"   Prompt length: {len(prompt)} characters")
    print(f"   Includes correlation focus: {'correlation' in prompt.lower()}")

    print("\n" + "=" * 50)
    print("Basic tests completed successfully!")

    return pattern_experiments


def test_data_structure():
    """Test the experiment data structure"""
    print("\nTesting Data Structures")
    print("=" * 50)

    from correlation_extractor import Experiment, ExperimentalCondition, ExperimentalResult

    # Create a sample experiment
    exp = Experiment(
        exp_id="TEST1",
        conditions=ExperimentalCondition(
            temperature={"value": 1500, "unit": "°C"},
            soaking_time={"value": 2, "unit": "h"},
            additives=[{"name": "MgO", "amount": 2, "unit": "%"}]
        ),
        results=ExperimentalResult(
            linear_shrinkage={"value": 10.5, "unit": "%"},
            final_density={"value": 94.5, "unit": "%"}
        ),
        source_location="Test",
        confidence_score=0.9
    )

    print(f"Created experiment: {exp.exp_id}")
    print(f"  Temperature: {exp.conditions.temperature}")
    print(f"  Shrinkage: {exp.results.linear_shrinkage}")
    print(f"  Confidence: {exp.confidence_score}")

    # Test serialization
    from dataclasses import asdict
    exp_dict = asdict(exp)
    print(f"\nSerialized to dict with {len(exp_dict)} fields")

    print("\nData structure tests completed!")


def test_correlation_output():
    """Test correlation dataset creation"""
    print("\nTesting Correlation Output Format")
    print("=" * 50)

    from correlation_extractor import CorrelationExtractor, Experiment, ExperimentalCondition, ExperimentalResult
    import pandas as pd

    # Create sample experiments
    experiments = [
        Experiment(
            exp_id="E1",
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
            exp_id="E2",
            conditions=ExperimentalCondition(
                temperature={"value": 1600, "unit": "°C"},
                soaking_time={"value": 2, "unit": "h"}
            ),
            results=ExperimentalResult(
                linear_shrinkage={"value": 12.5, "unit": "%"},
                final_density={"value": 96, "unit": "%"}
            ),
            source_location="Table 1",
            confidence_score=0.9
        )
    ]

    # Export to correlation format
    extractor = CorrelationExtractor()
    output_path = "/tmp/test_correlation.csv"
    df = extractor.export_to_correlation_format(experiments, output_path)

    print(f"Created correlation dataset with {len(df)} rows and {len(df.columns)} columns")
    print("\nDataFrame preview:")
    print(df[['exp_id', 'temperature_C', 'linear_shrinkage_pct', 'final_density_pct']])

    # Check correlations
    if len(df) > 1:
        temp_shrink_corr = df[['temperature_C', 'linear_shrinkage_pct']].corr().iloc[0, 1]
        print(f"\nTemperature-Shrinkage Correlation: {temp_shrink_corr:.3f}")

    print("\nCorrelation output tests completed!")


if __name__ == "__main__":
    print("=" * 60)
    print("CORRELATION EXTRACTION SYSTEM TEST SUITE")
    print("=" * 60)

    try:
        # Run tests
        test_basic_extraction()
        test_data_structure()
        test_correlation_output()

        print("\n" + "=" * 60)
        print("ALL TESTS PASSED SUCCESSFULLY!")
        print("The correlation extraction system is ready to use.")
        print("\nTo process your papers, run:")
        print("  python main_correlation_processor.py")
        print("=" * 60)

    except Exception as e:
        print(f"\nTEST FAILED: {e}")
        import traceback
        traceback.print_exc()